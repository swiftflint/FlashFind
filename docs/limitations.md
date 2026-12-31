# Known limitations

- **The file-table read lists about 3,900 names that cannot be opened** on the test PC, all in one Windows system folder. NTFS reports them; ordinary listings do not. If the file table cannot be read, the scan stops, writes the reason to `scan.log`, and the ordinary read carries on.
- **The first normal read of a full drive takes minutes** (4 to 13 on the test PC) and keeps the disk busy meanwhile.
- **Changes appear within about three seconds** while the launcher is open, and when it opens. After many changes they take a moment longer.
- **`content:` reads files as you search.** It checks the 4,000 best candidates up to 8 MB each, leaves out clutter folders and online-only files, and does not read PDF.
- **USB and network drives** are not included until you add them in settings.
- **The file-table reader lists names in folders your account cannot open**, because NTFS keeps them in one table.
- **Screen readers get the selected result only.** Its name, place and position are announced through the window name. There is no full UI Automation, and it was not tried with a real screen reader.
- **Asian text input** places its candidate window at the caret, but no input method was tested.
- **Several monitors and other scaling levels** are handled in code but were tried on one monitor at 125 %.
- **No automatic updates or update checks.** Run a newer setup file.
- **Needs a processor with AVX2**, roughly 2013 or later. `BLOOD_CPU=generic` builds for older ones; that was not tested.
- **The programs are not signed,** so Windows SmartScreen may warn on first start.
- **Not built:** clipboard history, browser bookmarks, plugins.
- The installer was tested from a development tool that gives programs a private copy of AppData and the registry, not yet from an ordinary desktop start.
- **Windows only.** `engine` and `store` compile for Linux and macOS (Apple silicon), but the window, file reading, change watching and setup use Windows calls. That output was not linked or run.
- **The Store edition has no fast read**, and its start at sign-in is switched on in Windows Settings.
