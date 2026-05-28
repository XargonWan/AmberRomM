import sys
import os
import threading
from core import sdl2w as pygame
from core.config import Config
from core.api import RommAPI
from core.controller import Controller
from ui import theme
from ui.screens import (
    PlatformListScreen, GameListScreen, GameDetailScreen,
    SettingsScreen, LoginScreen
)
# from core.sync import SyncEngine
# from ui.screens import SaveSyncScreen


class _FifoQueue:
    """FIFO queue — one active task, rest wait in order."""

    def __init__(self, tag="FIFO"):
        self._tag = tag
        import queue
        self._q = queue.Queue()
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def submit(self, fn, *args, **kwargs):
        self._q.put((fn, args, kwargs))

    def clear(self):
        import queue
        while not self._q.empty():
            try:
                self._q.get_nowait()
            except queue.Empty:
                break

    def _run(self):
        import queue
        while True:
            try:
                fn, args, kwargs = self._q.get()
                try:
                    fn(*args, **kwargs)
                except Exception as e:
                    print(f"[{self._tag}] task error: {e}", file=sys.stderr)
            except Exception:
                pass


class _MediaQueue:
    """LIFO queue for media downloads — only the latest pending task survives."""

    def __init__(self):
        self._lock = threading.Lock()
        self._pending = None
        self._active = False
        self._cancelled = False
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def submit(self, fn, *args, **kwargs):
        with self._lock:
            self._pending = (fn, args, kwargs)
            self._cancelled = False

    def clear(self):
        with self._lock:
            self._pending = None
            self._cancelled = True

    def _run(self):
        while True:
            fn = args = kwargs = None
            with self._lock:
                if not self._active and self._pending is not None:
                    fn, args, kwargs = self._pending
                    self._pending = None
                    self._active = True
                    self._cancelled = False
            if fn is not None:
                try:
                    fn(*args, **kwargs)
                except Exception as e:
                    print(f"[MEDIA] task error: {e}", file=sys.stderr)
                with self._lock:
                    self._active = False
            else:
                threading.Event().wait(0.1)


class ScreenManager:
    def __init__(self, media_queue=None, service_queue=None, rom_queue=None):
        self._screens = {}
        self._current = None
        self._next = None
        self._transition_data = None
        self._media_queue = media_queue
        self._service_queue = service_queue
        self._rom_queue = rom_queue

    def add(self, name, screen):
        self._screens[name] = screen

    def switch(self, name, **kwargs):
        self._next = name
        self._transition_data = kwargs
        if self._service_queue:
            self._service_queue.clear()
        if self._media_queue:
            self._media_queue.clear()

    @property
    def current(self):
        return self._current

    def update(self, dt):
        if self._next:
            self._transition_data = self._transition_data or {}
            self._current = self._screens.get(self._next)
            if self._current:
                self._current.on_enter(**self._transition_data)
            self._next = None
            self._transition_data = None

    def handle_event(self, event):
        if self._current:
            self._current.handle_event(event)

    def draw(self, surface):
        if self._current:
            self._current.draw(surface)


class AmbeRommApp:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("AmbeRomM")
        theme.init()

        self.surface = pygame.display.set_mode((theme.SCREEN_W, theme.SCREEN_H))
        self.clock = pygame.time.Clock()
        self.running = True
        self.needs_rescan = False

        self.config = Config()
        self.api = RommAPI(self.config)
        # Save sync is temporarily disabled until the RomM save/state APIs land.
        # self.sync_engine = SyncEngine(self.config, self.api)
        self.sync_engine = None
        self.controller = Controller()
        self.media_queue = _MediaQueue()
        self.service_queue = _FifoQueue(tag="SRV")
        self.rom_queue = _FifoQueue(tag="ROM")
        self.sm = ScreenManager(media_queue=self.media_queue, service_queue=self.service_queue, rom_queue=self.rom_queue)

        self._init_screens()
        self._check_auth()

    def _init_screens(self):
        self.sm.add("loading", PlatformListScreen(self))
        self.sm.add("platforms", PlatformListScreen(self))
        self.sm.add("games", GameListScreen(self))
        self.sm.add("detail", GameDetailScreen(self))
        self.sm.add("settings", SettingsScreen(self))
        # self.sm.add("sync", SaveSyncScreen(self))
        self.sm.add("login", LoginScreen(self))

    def _check_auth(self):
        if not self.api.is_authenticated or not self.config.get("server_url"):
            self.sm.switch("settings")
        else:
            self.sm.switch("platforms")

    def quit(self):
        if self.needs_rescan:
            try:
                _d = os.environ.get("AMBEROMM_EXEC_DIR", os.getcwd())
                with open(os.path.join(_d, "amberomm_rescan"), "w") as f:
                    f.write("1")
            except Exception:
                pass
        self.running = False

    def run(self):
        while self.running:
            try:
                dt = self.clock.tick(theme.FPS)
            except KeyboardInterrupt:
                break

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.controller.handle_event(event)
                self.sm.handle_event(event)

            self.controller.update()
            action = self.controller.pop_action()
            while action:
                if action == "quit":
                    self.running = False
                    break
                if self.sm.current:
                    self.sm.current.handle_action(action)
                action = self.controller.pop_action()

            self.sm.update(dt)
            if self.sm.current:
                self.sm.current.update(dt)

            self.surface.fill(theme.DARK_BG)
            self.sm.draw(self.surface)
            pygame.display.flip()

        pygame.quit()

    def run_safe(self):
        try:
            self.run()
        except KeyboardInterrupt:
            pass
        except Exception as e:
            import traceback
            _log_dir = os.environ.get("AMBEROMM_EXEC_DIR", os.getcwd())
            _crash_log = os.path.join(_log_dir, "amberomm_crash.log")
            msg = f"RUNTIME ERROR: {e}\n{traceback.format_exc()}"
            print(msg, file=sys.stderr)
            try:
                with open(_crash_log, "a") as f:
                    f.write(msg + "\n")
            except Exception:
                pass
        pygame.quit()
