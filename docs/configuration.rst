Configuration
=============

AmbeRomM stores configuration in `config.ini` by default. The application reads and writes this file from the installation directory unless the `AMBEROMM_EXEC_DIR` environment variable is set.

Config file location
--------------------

- Default path: `config.ini`
- Override with: `AMBEROMM_EXEC_DIR=/path/to/config/dir`

Configuration sections
----------------------

The file contains a `[RomM]` section with application settings.

Example `config.ini`:

.. code-block:: ini

   [RomM]
   server_url = http://192.168.1.100:3000
   token = eyJ...
   username = your_user
   roms_path = /storage/roms
   saves_path = /storage/roms/saves
   states_path = /storage/roms/states
   last_sync = 0
   cache_max_mb = 50
   image_type = screenshot

Key settings
------------

- `server_url`: the URL of your RomM server.
- `token`: OAuth2 bearer token used for authenticated API calls.
- `username`: saved username for convenience.
- `roms_path`: root directory for ROM storage.
- `saves_path`: root directory for SRAM save files.
- `states_path`: root directory for save states.
- `last_sync`: timestamp of the last completed sync operation.
- `cache_max_mb`: maximum local cache size in megabytes.
- `image_type`: type of artwork requested from RomM (`screenshot`, `cover`, etc.).

Advanced platform path mapping
------------------------------

AmbeRomM supports a `[platforms]` section in `config.ini` to override platform paths.

Example:

.. code-block:: ini

   [platforms]
   snes = $roms/SuperNES
   ps1 = $roms/PlayStation

The `$roms` placeholder is replaced with the value of `roms_path`.

Authentication and logout
-------------------------

After logging in from the application, the OAuth2 token is stored in `config.ini`. Use the Settings screen to log out and clear saved authentication data.
