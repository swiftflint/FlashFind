# Architecture

| Package | Holds | May call Windows |
|---|---|---|
| `engine` | Index, matching, ranking, query language, providers, settings model, calculator | No: pure code |
| `store` | SQLite files for the index, settings and history | No (file access through Blood's standard library) |
| `winfs` | Folder reads, NTFS change journal, NTFS file table | Yes |
| `app` | Window, drawing, workers, shell, installer | Yes |
| `bench` | Measurements | Through `winfs` |

The engine knows nothing about the window, so it is tested and measured alone.

## Threads

| Thread | Owns | Woken by |
|---|---|---|
| Window | All window state; never touches a disk or the index | Windows messages |
| Search | `user.db`, history, settings writes | A keystroke |
| Index | Every change to the index, `index.db` | Opening the launcher |
| Shell | Apps, icons, previews, opening things | Requests from the window |
| Watcher | Folder notifications, only for drives without a change journal | Windows |

They talk through channels, and leave answers in one shared inbox before posting a message to the window. A new keystroke raises a number that running searches check every 4,096 items, so an old search stops at once. That replaces a debounce delay: every key searches immediately.

## The index

Most names on a disk repeat. Each distinct name is stored once; an entry is 17 bytes pointing at its name and its parent folder.

A search has two steps, both shared across cores:

1. Grade every distinct name against the query. A 32-bit letter mask rejects most without reading them.
2. Walk the entries, look up the grade, and keep the best 40.

Scattered-letter matching costs most, so it only runs when clear matches run short. Names in system and tool folders carry a flag that ranks them later.

## Keeping up with changes

Watching a whole drive live would mean constant work, because Windows writes to `C:` all day. Instead the index thread reads the NTFS change journal when the launcher opens, re-reads just the folders it names, and applies them in one pass. While the launcher is open it asks again every three seconds; hidden, nothing runs. The journal can be read without administrator rights through `FSCTL_READ_UNPRIVILEGED_USN_JOURNAL`.

If the journal has wrapped or a drive has none, the drive is read again, or watched with notifications.

## First read

- **Normal:** many readers walk folders at once, your own folders first. Each batch is searchable as it arrives.
- **File table:** a separate `--scan` process, started with administrator approval, reads the NTFS Master File Table (in bulk through `FSCTL_QUERY_FILE_LAYOUT`; if that fails, raw, then record by record), writes `scan.db` and ends. The launcher itself never runs elevated. The volume is opened read-only.

## Design

Ink and flash-yellow, in `app/theme.blood`. The search field and the results are separate panels. The selected result opens into a dark "stage" card, in both themes, that holds its path and its actions; every other row stays on one line. Contrast is checked by a unit test for both themes and every accent.

## Drawing

One layered window per surface. Direct2D draws into a memory bitmap that `UpdateLayeredWindow` puts on screen, which gives the soft shadow and fade without a compositor swap chain. Blood's own `pkg/ui` was tried first and measured at 77 MB and 1.27 s to first show, so it was not used.
