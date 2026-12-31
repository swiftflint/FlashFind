# Benchmarks and memory

Measured 31 December 2026 (tables without another date) on one Windows 11 PC with a fast 24-core processor, 32 GB of memory and an NVMe disk. Other programs were running. Every number comes from `build/bench.exe` or `tests/measure.py`.

## A real, full C: drive: 9.7 million files and folders

| | Target | Measured |
|---|---|---|
| Process start to visible | under 300 ms | 211 ms |
| Shortcut to visible, already running | under 100 ms | 3.8 ms median, 5.3 ms worst of 10 |
| Start to whole drive searchable, index stored | | 1.1 s |
| Search in the running app, 7 queries, 5 runs each | under 50 ms | 6 to 41 ms median, 42 ms worst |
| First search after a pause, including opening | | 133 ms |
| CPU while hidden | near zero | 0.03 s in 15 s |
| Memory while hidden, Task Manager figure | 10 to 20 MB | 3.5 MB |
| Memory while open | | 240 to 253 MB |
| Committed memory | | 432 to 466 MB |

"Shortcut to visible" is timed from the message the shortcut leads to, until Windows reports the window visible. The fade that follows takes 120 ms.

**Read the memory figures together.** The index of a full drive takes 228 MB. While hidden, FlashFind hands those pages back to Windows, so little counts against it; they return on the next open, which is why the first search after a pause is slower. Committed memory stays the same throughout. An index of this many files cannot fit in 20 MB.

## Search engine alone, 90th percentile of 15 runs, worst of 10 queries

| Records | 1 thread | 4 threads | 16 threads |
|---|---|---|---|
| 10,000 made up | 0.4 ms | | |
| 100,000 made up | 5.2 ms | 1.7 ms | 1.2 ms |
| 1,000,000 made up | 50.5 ms | 17.8 ms | 9.3 ms |
| 9.7 million real | 298 ms | 105 ms | 34 ms |

The app uses half the processor's threads, up to 16. The made-up names hardly repeat, which is the worst case for this design; on the real drive only 1,624,676 of 9.7 million names were different.

## Reading the drive

| | Time | Per second |
|---|---|---|
| C:, first run | 691 s | 14,086 |
| C:, second run, partly cached by Windows | 233 s | 41,736 |
| `C:\Program Files`, cached, 258,016 records | 0.7 s | 368,882 |
| File table in bulk (used now), started from the app | 97 s to searchable (one run; 86 s reading, 4.4 s assembling, 5.3 s saving) | 9.7 million |
| File table record by record (used only if the bulk request fails) | 45 s (one run, warm; 31 s reading, 7.5 s assembling, 7 s saving; 1.2 GB peak memory, in a process that then ends) | 9.7 million |

Windows refused raw reads of this drive (error 50). Asking for each record was faster in its one run, but missed some existing files in a Windows system folder. The bulk request finds them all: compared with an ordinary read finished two hours earlier, 32,023 of the 32,030 entries it lacked no longer existed, and the other 7 were rewritten files or test folders shown under a redirected path. The two runs were not made under the same cache conditions, so their times are not a strict comparison.

**Loading the saved index**, old and new version in turns, three rounds, 9.78 million entries: 2,061, 2,127 and 2,211 ms before; 874, 983 and 586 ms after. SQLite no longer walks the whole file first; FlashFind checks every number itself, and 400 deliberately damaged files were loaded or refused without a crash. Search on 16 threads stayed within 10 % either way.

## What the bottlenecks were

| Problem | Change | Effect on the real drive |
|---|---|---|
| Each file's name matched on its own | Distinct names stored and matched once | Worst search 211 to 71 ms, index 481 to 231 MB |
| Several words marked every folder first | Only climb the folders above a match | 71 to 34 ms |
| One reader stuck with the largest folder | Readers hand work back every 48 folders | Not measured on its own |

| Files with the wrong ending were still matched by name | Endings are checked first | `ext:pdf plan` 23 to 12.5 ms |

## Other launchers, 1 January 2027, same PC and drive

**Search time, median in ms.** Everything 1.4.1.1032 was asked through its own message interface for the first 40 paths (7 runs). FlashFind is the time its running app reports (5 runs). Windows Search was asked through its query interface for the first 40 names that start with the word (5 runs).

| Search | FlashFind | Everything | Windows Search |
|---|---|---|---|
| `r` | 15.3 | 67.6 | 1,542 |
| `report` | 9.2 | 135.3 | 270 |
| `chrome` | 6.8 | 118.6 | 236 |
| `invoice march` | 38.0 | 112.1 | 165 |
| `ext:pdf plan` | 12.5 | 21.0 | not run |
| `package json` | 18.7 | 112.6 | 313 |

These are not identical jobs. Everything counts and sorts every match (5.8 million for `r`), while FlashFind keeps the best 40. The Everything figures include passing the question and answer between programs; FlashFind's do not. Windows Search covers fewer places, and searching inside a word timed out.

**On screen, from outside, median in ms** (`tests/onscreen.py`, 5 runs each): text sent in one go until the result area stopped changing.

| Search | FlashFind | Flow Launcher 2.1.4 |
|---|---|---|
| `report` | 71 | 1,433 |
| `chrome` | 73 | 353 |
| `invoice` | 79 | 430 |
| `package json` | 186 | 688 |
| Shortcut to focused window | 13 | 15 |

Flow Launcher ran as installed, where file results come from Windows Search. It can be set to use Everything; that was not tested.

**Where FlashFind loses or ties**

| | FlashFind | Everything | Flow Launcher |
|---|---|---|---|
| First read of the drive | 4 to 13 minutes, no administrator rights; 97 s with them | about 2 minutes, with administrator rights | does not read the drive |
| Memory, working set | 281 to 298 MB open, 7 MB hidden | about 1,000 MB | 291 to 384 MB |

Everything's memory was read minutes after its first index and may settle lower. The slowest first read, 12.8 minutes, was made while installers ran.

**PowerToys was not measured.** Its installer failed on the test PC (error 1603), and its launcher, run from the unpacked files, never opened its window.
