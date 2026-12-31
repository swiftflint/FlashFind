# Windows calls

All calls sit in four files. Each service states its contract at the top.

| Where | Used for | Why not Blood's library |
|---|---|---|
| `winfs/ffi.blood` | `FindFirstFileExW`, `DeviceIoControl`, `OpenFileById`, `ReadFile` on a volume | The library has no sizes and dates in listings, no journal, no volume access |
| `app/ffi.blood`, `User` | Window, input, shortcut, tray, clipboard, monitors | `pkg/ui` was too heavy (see architecture) |
| `app/ffi.blood`, `Draw` and `Com` | Direct2D, DirectWrite and shell COM objects through their method tables | No library binding |
| `app/ffi.blood`, `Shell` | Known folders, icons, opening, registry | No library binding |

Rules kept everywhere:

- Text passed to Windows is zero-terminated UTF-16 made by `winfs.wide`.
- Whoever opens a handle closes it in the same function. COM objects are released with `drop_com`.
- The window procedure only forwards messages to the loop; it holds no state.
- Buffers are borrowed for the length of a call.
- Raw memory access (`std.Unsafe`) is limited to reading COM method tables, strings that Windows allocated, and drawing buffers.
