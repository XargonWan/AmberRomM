Thread Safety Fixes
===================

This document describes runtime stability fixes applied to prevent crashes and
resource leaks in AmbeRomM.

Background
----------

The AmbeRomM application uses SDL2 via ctypes (``core/sdl2w.py``) for all
rendering. SDL2 is **not thread-safe** for surface operations. Calling
``SDL_FreeSurface`` or ``SDL_BlitSurface`` from a background thread can
corrupt SDL's internal state, causing crashes (segfaults) without Python
tracebacks.

Multiple issues were identified and fixed:

1. SDL surface creation/destruction in ``ImageWidget``
2. Undefined HAT constants in ``Controller``
3. Runtime error capture in the main loop
4. HTTP error body leaks during cover probing

Fix 1: ImageWidget — SDL surface operations on main thread
-----------------------------------------------------------

**File:** ``ui/widgets.py`` — ``ImageWidget`` class

**Root cause:** ``ImageWidget.load()`` was called from background threads
(in ``screens.py`` lines 155 and 443). The old implementation started a
thread internally that called ``pygame.image.load()`` and
``pygame.transform.smoothscale()`` — both SDL2 surface operations.
When the surface was garbage-collected from the background thread,
``SDL_FreeSurface`` ran off the main thread, corrupting SDL state.

**Fix:**

- ``load(path)`` now merely stores the path in ``_pending_path`` and
  sets ``_loading = True``. No SDL operations are performed.
- ``update(dt)`` (called from the main thread each frame) performs the
  actual ``pygame.image.load()``, scaling, and assigns the result to
  ``self._image``.
- ``clear()`` and ``show_loading()`` defer surface release by storing
  the old image in ``_old_image``, which is released in ``update()``
  on the main thread.
- ``draw()`` falls back to ``_old_image`` if ``_image`` is ``None``,
  providing a smooth visual transition.

**Before (broken):**::

    def load(self, path):
        self._image = None                # SDL_FreeSurface on caller's thread!
        self._loading = True
        self._thread = threading.Thread(target=self._load_from_file, ...)
        self._thread.start()

    def _load_from_file(self, path):
        img = pygame.image.load(path).convert_alpha()     # bg thread!
        self._image = self._scale(img)                    # bg thread!

**After (fixed):**::

    def load(self, path):
        self._loading = True
        self._pending_path = path                         # no SDL ops

    def update(self, dt):
        if self._old_image:
            self._old_image = None                        # main thread
        if self._pending_path:
            if self._image:
                self._old_image = self._image
                self._image = None                        # main thread
            img = pygame.image.load(path).convert_alpha() # main thread
            self._image = self._scale(img)                # main thread

Fix 2: Controller — Thumbstick axis events and HAT constants
--------------------------------------------------------------

**Files:** ``core/controller.py`` — ``_handle_hat()``, ``_handle_axis()``

**Root cause (HAT):** The D-pad handler used bare constants ``HAT_LEFT``,
``HAT_RIGHT``, ``HAT_UP``, ``HAT_DOWN`` without the ``pygame.`` module
prefix. Without the prefix, a ``NameError`` was raised on any D-pad press.

**Root cause (AXIS):** ``JOYAXISMOTION`` events from the analog thumbstick
were not handled at all, leaving the thumbstick non-functional.

**Fix (HAT):** Added ``pygame.`` prefix to all HAT constant references.

**Before:**:
    if hat_value & HAT_LEFT:    # NameError
**After:**:
    if hat_value & pygame.HAT_LEFT:

**Fix (AXIS):** Added ``_handle_axis()`` method with deadzone logic,
queuing ``up``/``down``/``left``/``right`` actions when the stick is
pushed past the ``AXIS_DEADZONE`` threshold (16384 = 50%). Repeat
delay uses the same timer as the hat handler.

Fix 3: Runtime error capture
-----------------------------

**File:** ``ui/app.py`` — ``run_safe()`` method

**Root cause:** Runtime exceptions in the main loop were not caught.
Only ``KeyboardInterrupt`` was handled. All other exceptions propagated
uncaught and were silently lost (no crash log entry).

**Fix:** Added ``except Exception`` clause that writes the full
traceback to ``amberomm_crash.log``.

Additionally, a guard ``if self.sm.current:`` was added before
``handle_action()`` calls to prevent ``AttributeError`` when actions
arrive before any screen is active.

Fix 4: HTTP error bodies are now closed explicitly
--------------------------------------------------

**File:** ``core/api.py`` — ``_request()`` and ``_download_file()``

**Root cause:** Entering a platform starts cover probing for the selected ROMs.
When RomM returned many failed image lookups, the application handled
``urllib.error.HTTPError`` by reading the body but did not close the error
response explicitly. On AmberELEC this could accumulate file descriptors over
time until later requests failed with ``OSError: [Errno 24] Too many open
files`` while browsing a platform.

**Fix:** Added ``_read_http_error_body()`` to read and always close
``HTTPError`` objects before raising a higher-level ``ConnectionError``.

**Validation:**

- Added regression tests in ``tests/test_api.py`` to verify that failed API
    requests and failed asset downloads both close the underlying ``HTTPError``.
- Reproduced the real platform-cover code path on an AmberELEC device using the
    deployed launcher payload and the device ``config.ini``.
- Forced ``RLIMIT_NOFILE`` down to ``128`` and executed 450 cover-download
    attempts for the arcade platform without any descriptor growth
    (``fd_start=5``, ``fd_end=5``, ``fd_max=5``).
