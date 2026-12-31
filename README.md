<div align="center">

<img src="docs/img/logo.svg" width="128" alt="FlashFind logo">

# FlashFind

**Find anything on your PC before you finish typing.**

Every file, folder, app and Windows setting, one shortcut away. Free and open source.

<a href="https://blood-lang.org/"><img src="docs/img/blood.svg" width="168" alt="Made in Blood"></a>

<a href="https://github.com/swiftflint/FlashFind/releases/latest/download/FlashFindSetup.exe"><img src="docs/img/download.svg" width="300" alt="Download for Windows"></a>

Windows 10 and 11, 64-bit · 6 MB · no administrator rights needed · [all releases](https://github.com/swiftflint/FlashFind/releases)

<img src="docs/img/screenshot.png" width="820" alt="FlashFind showing results for the word note">

</div>

## Fast, with numbers

In our tests on one PC with 9.7 million files, FlashFind answered faster than Everything, Windows Search and Flow Launcher in every search we timed.

| Search | FlashFind | Everything | Windows Search |
|---|---:|---:|---:|
| `chrome` | **7 ms** | 119 ms | 236 ms |
| `report` | **9 ms** | 135 ms | 270 ms |
| `package json` | **19 ms** | 113 ms | 313 ms |
| `invoice march` | **38 ms** | 112 ms | 165 ms |

| | FlashFind |
|---|---|
| Shortcut to focused window | 13 ms |
| Start to whole drive searchable, after the first time | 1.1 s |
| Memory while hidden, as Task Manager shows it | 4 MB |

The programs do not do identical jobs: Everything counts and sorts every match, and its time includes passing the answer between programs, while FlashFind keeps the best 40. Everything also reads a new drive sooner than our normal first scan. [How we measured, and where FlashFind loses](docs/benchmarks.md).

## What it does

- **Searches the whole drive**, not just your documents. New files show up within seconds while it is open.
- **Forgives typing.** `rprt` finds `report`, and several words can match the name or its folders.
- **Looks inside files** with `content:budget`, including Word documents.
- **Opens apps and settings, and does sums**: `2^10+1`.
- **Stays private.** No network code, no usage data, no account. [What it stores](PRIVACY.md).
- **Stays small.** Written in [Blood](https://blood-lang.org/), drawn with Direct2D. No browser engine, no .NET, no background service.

## Made in Blood

The whole program is written in [Blood](https://blood-lang.org/) 0.0.28: the search engine, the index, the drive reader, the window and the setup. GitHub does not recognize the language yet, so its language bar cannot show it. The Python and PowerShell files are only tests and build tools. [What we learned about Blood](docs/blood-notes.md).

## Install

1. [Download FlashFindSetup.exe](https://github.com/swiftflint/FlashFind/releases/latest/download/FlashFindSetup.exe) and run it. It installs for your account only.
2. Press **Alt + Space**, type, press **Enter**.

**Windows may warn you**, because the file is not signed yet. If you trust it, choose **More info**, then **Run anyway**. Each release lists a SHA-256 to compare.

The first start reads your drive. You can search while that runs, but a full disk can take 4 to 13 minutes. Setup offers a faster way (97 seconds for 9.8 million files on the test PC); Windows then asks for administrator approval, once.

It needs a processor with AVX2, about 2013 or later. **There is no Mac or Linux version yet.** Remove it from Windows Settings, Apps.

## Keys

| Key | Does |
|---|---|
| Enter | Open |
| Ctrl + Enter | Show in folder |
| Ctrl + Shift + Enter | Run an app as administrator |
| Ctrl + C | Copy the path |
| Alt + 1 to 9 | Open that row |
| Up, Down, Page Up, Page Down | Move |
| Ctrl + 1 to 6 | Filter: all, apps, folders, documents, pictures, video |
| Ctrl + , | Settings |
| Escape | Close |

## Searching

Several words may match the name or any folder above it: `invoices march` finds `march.pdf` inside `Invoices`.

| Filter | Example |
|---|---|
| Type | `ext:pdf`, `kind:image`, `kind:folder`, `kind:document` |
| Place | `in:downloads` |
| Size | `size:>10mb` |
| Date | `date:week` |
| Inside files | `content:budget` (text, code, Word, Excel, PowerPoint, OpenDocument) |

Files in places such as `AppData`, `node_modules` and `C:\Windows` are found too, but rank after your own files.

Also: a calculator (`12*(3+4)/5`), Windows settings pages, commands (lock, sleep, restart) and a web search row that opens your browser.

## Build

    ~/.blood/toolchains/v0.0.28/bin/blood.exe build flashfind.main -o build/FlashFind.exe
    cp build/FlashFind.exe build/FlashFindSetup.exe

The setup file is the program itself: a name ending in `setup.exe` makes it install. `sh tools/check.sh` builds and runs every test. More in [docs/build.md](docs/build.md).

## Privacy

This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. [What it stores and where](PRIVACY.md).

## Documents

[Contributing](CONTRIBUTING.md) · [Releasing and signing](docs/releasing.md) · [Architecture](docs/architecture.md) · [Benchmarks and memory](docs/benchmarks.md) · [Windows calls](docs/windows-ffi.md) · [Blood notes](docs/blood-notes.md) · [Known limitations](docs/limitations.md)

## License

[MIT](LICENSE). The program also contains parts of Blood and its standard packages (MIT License, Copyright (c) 2026 Anomaly), which include some third-party work under other licenses, such as Unicode data: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
