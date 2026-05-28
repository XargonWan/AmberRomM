# Changelog

## v0.1.7

- Downloaded ROMs now also sync EmulationStation metadata by updating the system `gamelist.xml` entry and fetching artwork into the device's existing `images/` and `videos/` layout
- Existing ROM files can now refresh their media and gamelist entry without forcing a second ROM download
- Validation: extracted real gamelist files from the AmberELEC device to match their structure, then confirmed `U.N. Squadron (USA).zip` was downloaded to SNES, `./images/U.N. Squadron (USA)-image.png` was created, and `/storage/roms/snes/gamelist.xml` received the matching entry

## v0.1.6

- Temporarily hid save and state sync controls until RomM exposes the required API support
- Build and release tooling now read the latest changelog version and fall back to `unknown` when no version entry is available.

## v0.1.5

- Better directional input repeat behavior for responsive long-press navigation
- Improved SNES ROM download support and AmberELEC path compatibility

## v0.1.4

- Fixed library pagination so large platforms load fully
- Improved UI layout for platform/game names and selection focus
- Fixed cover download cache handling and UI stability

## v0.1.3

- Fixed ROM size display for valid game entries
- Added game detail view with title, regions, and storage preview
- Improved artwork loading and fallback handling

## v0.1.2

- Fixed HTTP response cleanup to avoid resource leaks
- Added regression coverage for failed API and download flows

## v0.1.1

- Fixed SDL image thread safety and controller input mappings
- Improved runtime exception logging and action dispatch safety

## v0.1.0

- Initial release with RomM browsing, downloads, cover art, and controller navigation
