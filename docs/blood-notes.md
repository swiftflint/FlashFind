# Blood 0.0.28: what an upgrade should re-check

The compiler is pinned. These points shaped the code and may change in a later version.

| Found | What the code does |
|---|---|
| `toolchain:` and `grants:` are accepted only in `workspace.blood` | Both live there |
| Using a package with capabilities passes them to every user | SQLite sits in `store`, so `engine` stays free of capabilities |
| Naming a dependency's error type needs a direct dependency | `app` lists `bsqlite` |
| The `watch` package needs a grant and `.Env` | Granted in `workspace.blood` |
| Closures that capture cannot be stored in a variable | Small helper functions |
| Values shared between threads are passed one by one, not in a struct | Long worker parameter lists |
| `std.sys.Clock.now()` is monotonic; the date is `wall()` | History uses `wall()` |
| No `.min()` or `.max()` methods | `std.num.min`, `std.num.max` |
| `pkg/ui` used 77 MB and took 1.27 s to show; its shortcut did not show the window a second time | Own drawing layer. Worth measuring again on upgrade |

To upgrade: install the new version, change `toolchain` in `workspace.blood`, run `blood pkg lock`, then `sh tools/check.sh` and compare `docs/benchmarks.md`.
