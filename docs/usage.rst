Usage
=====

Controller navigation
---------------------

AmbeRomM is designed for gamepad operation on AmberELEC devices.

- D-Pad Up / Down: navigate lists and menus
- A / Confirm button: select, confirm, or download a ROM
- B / Back button: return to the previous screen or cancel
- Start: open Settings
- Select: currently unused

A USB keyboard can be used for text input on the login and settings screens.

Holding a directional control now repeats movement automatically, with a gradual speed-up capped at a conservative minimum interval so longer lists remain fast to browse without becoming uncontrollable.

Screens and features
--------------------

Platforms
^^^^^^^^^

The Platforms screen lists every system available from the RomM server, along with the number of games for that platform.

Platform artwork is loaded from the platform logo URL returned by RomM when available, with the older asset-path probing kept as a fallback.

Long platform names in the right-side selection panel now wrap onto a second line instead of being truncated.

Game List
^^^^^^^^^

Select a platform to view games. The right panel shows the selected game's cover art, a wrapped title, region flags derived from RomM metadata, and the corrected ROM file size.

When RomM paginates a larger platform library, AmbeRomM now follows the additional pages so the full ROM list is shown instead of stopping at the first response page.

The storage bar at the top still shows current usage, and now adds a blue preview segment to show how the bar would change if the selected ROM were downloaded.

Game Detail
^^^^^^^^^^^

The Game Detail screen shows full metadata for the selected ROM. Press the action button to download the ROM into the configured AmberELEC library path.

When a ROM download completes, AmbeRomM now also refreshes the target system's ``gamelist.xml`` entry and downloads available artwork into the same ``images/`` and ``videos/`` folders already used by EmulationStation on the device.

Settings
^^^^^^^^

The Settings screen lets you configure the RomM server URL, manage authentication, and choose the preferred image type.

Login
^^^^^

Enter your RomM username and password to authenticate. After a successful login, the OAuth2 token is saved in the local configuration file.

Save sync
^^^^^^^^^

Save and state sync is temporarily hidden in the UI until the RomM APIs fully support that workflow.

The original screen and handlers remain in the codebase so the feature can be re-enabled once the upstream API support is ready.

Status indicators
-----------------

A storage usage bar is displayed in the UI, showing used and total space on the game partition. When a ROM is selected, a blue preview segment shows the additional space that would be consumed by installing it.
