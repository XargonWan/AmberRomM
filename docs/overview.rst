Overview
========

AmbeRomM lets AmberELEC devices connect directly to a RomM server to browse games and download ROMs.

Key features
------------

- Browse RomM platforms and games by platform.
- Display game metadata including cover art, game title, region flags, description, genre, release year, developer, and file size.
- Download ROMs directly into AmberELEC system folders under `/storage/roms/<system>/`.
- Configure the RomM server URL from within the UI.
- Store login credentials in a local configuration file to avoid repeated sign-in.
- Use native gamepad controls on AmberELEC devices.
- No external Python packages required; the app uses SDL2 through ctypes.

Save and state sync is temporarily hidden in the UI until the RomM APIs fully support that workflow.

Supported devices
-----------------

AmbeRomM was tested on the Anbernic RG351V. It is designed to work on AmberELEC devices that support Python 3 and SDL2.

Application flow
----------------

1. Launch AmbeRomM from the AmberELEC ports menu or by running the launcher script.
2. Enter the RomM server URL and sign in.
3. Browse available platforms and select a game.
4. Download a ROM to the device.

Screens
-------

- Platforms: lists systems available on the RomM server with game counts.
- Game List: shows cover art, title, a summary line, region flags, file size, and a storage preview overlay for the selected ROM.
- Game Detail: shows full metadata and allows ROM download.
- Settings: configure server URL, login/logout, and image preferences.
- Login: enter RomM credentials and authenticate.
