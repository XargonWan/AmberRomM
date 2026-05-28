# AmbeRomM

> [!WARNING] This project is uploaded just for preservation matters as there is a more complete and multiplatform software that is doing the same thing. Check GROUT: https://grout.romm.app/
> I won't update this project anymore.

An **AmberELEC** client for **RomM** — browse your RomM library and download ROMs directly from your Anbernic RG351V (or possibly any AmberELEC device).
At the moment of writing it was tested only on an RG351V.

![screenshot](https://img.shields.io/badge/platform-AmberELEC%20%7C%20RG351V%20%7C%20RG552-blue)
![python](https://img.shields.io/badge/python-3.8%2B-green)

## Features

- **Browse Platforms & Games** — fetch your full RomM library, including paginated platform ROM lists, and navigate by platform
- **Cover Art & Metadata** — display cover art, wrapped titles, region flags, genre, release year, developer and file size
- **Download ROMs** — download any ROM from RomM directly into the correct AmberELEC system folder (`/storage/roms/<system>/`), fetch its artwork, and refresh the matching EmulationStation `gamelist.xml` entry
- **Server Configuration** — set your RomM server URL from the UI
- **Login Persistence** — OAuth2 token stored in `config.json`, no repeated logins
- **Logout** — clear credentials from the settings screen
- **Storage Indicator** — always-visible bar showing used / total space on the games partition
- **Controller Navigation** — full D-pad and button support for the RG351V built-in gamepad
- **Zero Python Dependencies** — uses SDL2 via ctypes (SDL2 is pre-installed on AmberELEC). No pip, no compilation, just works on ROFS.

Save and state sync is temporarily hidden in the UI until the RomM APIs fully support that workflow.

## Screens

| Screen | Purpose |
|--------|---------|
| **Platforms** | List of all systems on your RomM server with game count |
| **Game List** | Left: game names · Right: cover art + wrapped title + regions + file size |
| **Game Detail** | Full metadata + [A] Download ROM, media, and gamelist metadata |
| **Settings** | Server URL, login/logout, and image type selection |
| **Login** | Username and password entry |

## Changelog
Changelog is available in `CHANGELOG.md`.

## Installation

### Quick install (single file)

1. **Build** on any PC with Python 3:
   ```bash
   git clone https://github.com/yourusername/AmbeRomM.git
   cd AmbeRomM
   bash build.sh
   ```
   This produces `AmbeRomM.sh` (~24 KB).

2. **Copy** to your AmberELEC device:
   ```bash
   cp AmbeRomM.sh /storage/roms/ports/
   ```

3. **Launch** from EmulationStation → Ports → AmbeRomM, or run from SSH:
   ```bash
   /storage/roms/ports/AmbeRomM.sh
   ```

   No dependencies to install. The app uses SDL2 via Python ctypes — SDL2 is already
   part of AmberELEC (used by EmulationStation and RetroArch).

### Development install (multi-file)

```bash
bash install.sh --local   # keeps files editable at project root
```

Or on the device directly:

```bash
bash install.sh           # copies all files to /storage/roms/ports/amberomm/
```

## Controller Mapping (RG351V)

| Button | Action |
|--------|--------|
| D-Pad ↑ / ↓ | Navigate lists |
| D-Pad ← / → | (reserved) |
| **A** (face right) | Confirm, Download, Select |
| **B** (face down) | Back, Cancel |
| **Start** | Open Settings |
| **Select** | Currently unused |

A USB keyboard also works for text input (server URL, credentials).

## RomM API

AmbeRomM connects to any RomM instance (v3.x / v4.x) via its REST API:

- Platform list: `GET /api/platforms`
- ROM list: `GET /api/roms?platform_id=X`
- ROM download: `GET /api/roms/{id}/content/{filename}`
- Saves: `GET /api/saves`, `POST /api/saves?rom_id=X`
- States: `GET /api/states`, `POST /api/states?rom_id=X`
- Authentication: `POST /api/token` (OAuth2 password bearer)

## Configuration

Configuration is stored in `config.json` next to the application:

```json
{
  "server_url": "http://192.168.1.100:3000",
  "token": "eyJ...",
  "username": "your_user",
  "roms_path": "/storage/roms",
  "saves_path": "/storage/roms/saves",
  "states_path": "/storage/roms/states"
}
```

Edit directly on the filesystem or via the Settings screen.

## Directory Layout on AmberELEC

```
/storage/roms/
├── <system>/          # ROMs (e.g. snes/, psx/, gba/)
├── saves/<system>/    # SRAM save files
├── states/<system>/   # Save states
├── ports/
│   ├── AmbeRomM.sh    # ← executable (drop this)
│   └── .amberomm/     # ← extracted application (auto-created)
```

## Building from Source

```bash
git clone https://github.com/yourusername/AmbeRomM.git
cd AmbeRomM

# Build single-file executable
bash build.sh

# Or install multi-file for development
bash install.sh --local
```

### Dependencies

- **Python 3.8+** (included with AmberELEC)
- **SDL2, SDL2_ttf, SDL2_image** (pre-installed on AmberELEC; used by EmulationStation and RetroArch)
- **Zero external Python packages** — the GUI uses SDL2 via Python ctypes (`sdl2w.py`). Stdlib only (`urllib`, `json`, `threading`, `os`, `ctypes`).

## Disclaimer

This software was written in **vibe coding** mode — meaning it was produced entirely through conversation with an AI assistant without manual editing of the source code. It works, but it was not *crafted* line by line by human hands. Use at your own risk, and always keep backups of your saves and ROMs before syncing.

## License

GNU General Public License v3.0
