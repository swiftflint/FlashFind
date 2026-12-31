"""Times Everything through its documented message interface. python tests/everything.py EXE CONFIG_DIR [quit]"""
import ctypes, ctypes.wintypes as w, statistics as st, struct, subprocess, sys, time
u = ctypes.WinDLL("user32", use_last_error=True); k = ctypes.WinDLL("kernel32", use_last_error=True); psapi = ctypes.WinDLL("psapi")
LR = ctypes.c_ssize_t
PROC = ctypes.WINFUNCTYPE(LR, w.HWND, w.UINT, w.WPARAM, w.LPARAM)
u.DefWindowProcW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]; u.DefWindowProcW.restype = LR
u.FindWindowW.restype = w.HWND; u.CreateWindowExW.restype = w.HWND
u.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD] + [ctypes.c_int] * 4 + [w.HWND, w.HMENU, w.HINSTANCE, w.LPVOID]
u.SendMessageTimeoutW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM, w.UINT, w.UINT, ctypes.c_void_p]
class CDS(ctypes.Structure): _fields_ = [("tag", ctypes.c_size_t), ("n", w.DWORD), ("p", ctypes.c_void_p)]
class WC(ctypes.Structure): _fields_ = [("style", w.UINT), ("proc", PROC), ("a", ctypes.c_int), ("b", ctypes.c_int), ("inst", w.HINSTANCE), ("i", w.HANDLE), ("c", w.HANDLE), ("bg", w.HANDLE), ("menu", w.LPCWSTR), ("name", w.LPCWSTR)]
got = []
@PROC
def proc(h, m, a, b):
    if m == 0x4A:
        c = ctypes.cast(b, ctypes.POINTER(CDS))[0]
        got.append(struct.unpack_from("<II", ctypes.string_at(c.p, 8))); return 1
    return u.DefWindowProcW(h, m, a, b)
wc = WC(proc=proc, name="ff_cmp"); u.RegisterClassW(ctypes.byref(wc)); me = u.CreateWindowExW(0, "ff_cmp", "", 0, 0, 0, 0, 0, None, None, None, None)
exe, d = sys.argv[1], sys.argv[2]
def server(): return u.FindWindowW("EVERYTHING_TASKBAR_NOTIFICATION_(ffbench)", None)
def ask(n):
    r = ctypes.c_size_t(); u.SendMessageTimeoutW(server(), 0x400, n, 0, 2, 3000, ctypes.byref(r)); return r.value
def find(q):
    data = struct.pack("<7I", me & 0xFFFFFFFF, 1, 0, 0, 40, 4, 1) + q.encode("utf-16le") + b"\0\0"
    b = ctypes.create_string_buffer(data, len(data)); c = CDS(18, len(data), ctypes.addressof(b)); r = ctypes.c_size_t(); got.clear()
    t = time.perf_counter()
    if not u.SendMessageTimeoutW(server(), 0x4A, me, ctypes.addressof(c), 2, 10000, ctypes.byref(r)): raise SystemExit("query refused")
    m = w.MSG()
    while not got and time.perf_counter() - t < 10: u.PeekMessageW(ctypes.byref(m), None, 0, 0, 1)
    return (time.perf_counter() - t) * 1000, got[0]
if not server():
    a = f'-NoProfile -Command "Start-Process \'{exe}\' -Verb RunAs -ArgumentList \'-instance ffbench -config \"\"{d}\\bench.ini\"\" -db \"\"{d}\\bench.db\"\" -startup\'"'
    r = subprocess.run("powershell " + a, capture_output=True, text=True); print("launch", r.returncode, r.stderr[:300])
    t = time.perf_counter()
    while not server() and time.perf_counter() - t < 60: time.sleep(.01)
    if not server(): raise SystemExit("Everything did not start")
    while not ask(401) and time.perf_counter() - t < 90: time.sleep(.01)
    print(f"first index, from approval: {time.perf_counter() - t:.1f} s, loaded {ask(401)}")
print("version", ".".join(str(ask(i)) for i in range(4)), "loaded", ask(401), "total items", find("")[1][0])
for q in ("r", "report", "chrome", "invoice march", "ext:pdf plan", "package json"):
    ts = []
    for _ in range(7): find(""); x, n = find(q); ts.append(x)
    print(f"search '{q}': first {ts[0]:.1f} median {st.median(ts):.1f} worst {max(ts):.1f} ms, matches {n[0]}")
