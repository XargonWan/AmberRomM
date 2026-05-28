Installation
============

Quick install
-------------

The easiest way to install AmbeRomM on AmberELEC is to extract the packaged archive into `/storage/roms/ports/`.

The repository workflow produces a `AmbeRomM-v<version>.tar.gz` package containing the port files. On the AmberELEC device, extract it directly into the ports folder.

Example:

```bash
cd /storage/roms/ports/
 tar xzf /path/to/AmbeRomM-v<version>.tar.gz
```

Ennsure the extracted folder is named `AmbeRomM` and contains `AmbeRomM.sh` and `AmbeRomM.py`, `core` folder, and `ui` folder.

Then launch AmbeRomM from EmulationStation: Ports → AmbeRomM → AmbeRomM.


Development install
-------------------

For development or debugging, you can install the source in an editable layout:

```bash
bash install.sh --local
```

On AmberELEC, a direct install may still be performed by copying or extracting the source tree into `/storage/roms/ports/`.


Dependencies
------------

- Python 3.8 or newer
- SDL2, SDL2_ttf, SDL2_image installed by AmberELEC

AmbeRomM uses SDL2 via ctypes and does not require additional Python packages.
