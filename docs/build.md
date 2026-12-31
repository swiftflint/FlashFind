# Building and testing

Needs Windows 10 or 11 x64, Blood **0.0.28** (pinned in `workspace.blood`) and, for the end-to-end tests, Python 3.

| Task | Command |
|---|---|
| Type-check | `blood check` |
| Unit tests | `blood test` |
| Program | `blood build flashfind.main -o build/FlashFind.exe` |
| Benchmarks | `blood build bench.main -o build/bench.exe` |
| Build and every test | `sh tools/check.sh` |

`blood` is `~/.blood/toolchains/v0.0.28/bin/blood.exe`. A running `FlashFind.exe` locks its file, so quit it before building.

**End-to-end tests** (`python tests/e2e.py`) start the real program on throwaway data and post messages to its own window only. They use the shortcut Ctrl+Alt+Shift+F24, never confirm a power command and leave the clipboard alone. Run them on an idle disk: a heavy scan elsewhere makes them time out.

`python tests/fastread.py` presses the fast-read button in the real app; someone has to approve the Windows prompt. `tests/ab.py` compares two versions and `tests/damage.py` loads damaged index files.

**Program options**

| Option | Does |
|---|---|
| `--hidden` | Starts without showing the window (used by "Start with Windows") |
| `--data NAME` or `--data C:\path` | Uses separate settings and index |
| `--install`, `--uninstall`, `--quiet` | Setup |
| `--fast-read` | Starts and asks for the file-table read at once (used by setup) |
| `--scan` | Reads the file tables and leaves `scan.db`; needs administrator rights |

`tools/seed.py` prepares test data in `build/data`, and `tools/drive.ps1` pictures FlashFind's own windows.
