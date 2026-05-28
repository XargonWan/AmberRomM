## AmbeRomM
This software scoped and general information is described in README.txt

### General rules
- The device is available on `ssh root:351elec@192.168.1.103` the address might change, if so, please update this document.
- If you fail multiple times just ask the user to correct the address but generally before doing so try at least 3 time per address, you can try `.100, .101, .102 ~ .110` before asking user actions.
- Do you changes locally and then copy them on the target device inside the folder `/storage/roms/ports/AmbeRomM_test`
- Refrain to copy unuseful files for the program execution such as build.sh and install.sh. `AmbeRomM.sh` is needed.
- In some cases you might even want to update the README.md
- If the build structure is changed, udate the GitHub workflow to relfect the changes.
- preserve config.ini on device

### Development loop
The development loop is:
- run the software from ssh
- gather the logs
- correct the software
- copy the software on the device
- run the software again
- gather the logs
- continue the loop until you can confirm and prove that the fix or feature is working
Continue this loop until the feature or the fix you're implementing is working correctly.
When you finish kill AmberRomM, EmulationStation (all instances) and restart EmulationStation.

### After Development loop
- When a  code task is completed update the `CHANGELONG.md`, be simple: is meant to be red by users, not by devs. Also do not include specific details of my own setup such as number of roms and ip addresses.
- Every time you do a new implementation update the documentation in `docs` folder, in English, ReadTheDocs format

### Saves and States Sync
At the moment of writing the RomM APIs from are not yet updated to fully handle the sync, they are being added in the development branch of RomM, but this is a wished feature that we can implement when it will be available.
For the moment just comment the code and the associated functions and buttons on the UI to be decommented and fully implemented later on.
