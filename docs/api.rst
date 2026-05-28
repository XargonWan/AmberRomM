RomM API Integration
=====================

AmbeRomM communicates with a RomM server over HTTP using the RomM REST API.

Authentication
--------------

The app authenticates with RomM using OAuth2 password bearer tokens. After a successful login, the token is saved in the local configuration file and reused for future API requests.

Key endpoints
-------------

- `GET /api/platforms`
  - Retrieve the list of available platforms.
- `GET /api/roms?platform_id=<id>`
  - Retrieve the list of ROMs for a selected platform.
- `GET /api/roms/{id}/content/{filename}`
  - Download the selected ROM file.
- `GET /api/saves`
  - List available saves on the RomM server.
- `POST /api/saves?rom_id=<id>`
  - Upload a save file for a ROM.
- `GET /api/states`
  - List available save states on the RomM server.
- `POST /api/states?rom_id=<id>`
  - Upload a save state for a ROM.
- `POST /api/token`
  - Exchange username and password for an access token.

Compatibility
-------------

AmbeRomM is built to work with RomM v3.x and v4.x API endpoints.

Error handling
--------------

The application displays UI messages when network requests fail, when authentication is invalid, or when the RomM server is unreachable. A failed login requires re-entering credentials and confirming the server URL.
