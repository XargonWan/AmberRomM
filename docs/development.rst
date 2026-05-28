Development
===========

This section covers working with the source code, installing for development, and the project layout.

Building and running
--------------------

- `bash build.sh` creates the single-file launcher `AmbeRomM.sh`.
- `bash install.sh --local` installs the source files in an editable layout for debugging.
- `bash install.sh` installs the app directly on the AmberELEC device.
- Build and release tooling derive the app version from the latest ``## v...`` entry in ``CHANGELOG.md`` and fall back to ``unknown`` when no version entry is available.

Project layout
--------------

- `AmbeRomM.py` — main entry point for the application.
- `AmbeRomM.sh` — launcher script for AmberELEC.
- `core/` — application core modules:
  - `api.py` — RomM API client.
  - `config.py` — configuration loader and saver.
  - `controller.py` — input mapping.
  - `log.py` — logging utilities.
  - `sdl2w.py` — SDL2 wrapper.
  - `sync.py` — save and state synchronization logic.
- `ui/` — user interface modules:
  - `app.py` — application loop and screen manager.
  - `screens.py` — screen definitions and UI flow.
  - `theme.py` — visual styling.
  - `widgets.py` — reusable UI widgets.
- `docs/` — documentation files.
- `tests/` — Python tests.

Testing
-------

The repository includes a small test suite in `tests/`.

To run the tests, use the Python test runner available in your environment.

Source control and contributions
--------------------------------

When contributing fixes or features, keep the documentation in `docs/` up to date and preserve the AmberELEC-specific install instructions.
