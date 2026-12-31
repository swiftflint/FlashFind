"""Measures the running launcher: python tests/measure.py EXE INDEX_DB. Uses an index kept by `bench walk C:\\ --keep`."""
import ctypes, ctypes.wintypes as w, os, shutil, sqlite3, statistics as st, struct, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import e2e
k32 = ctypes.WinDLL("kernel32", use_last_error=True); u32 = e2e.u32; psapi = ctypes.WinDLL("psapi")
k32.CreateFileW.restype = ctypes.c_void_p
k32.DeviceIoControl.argtypes = [ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.c_void_p]
u32.SendMessageTimeoutW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM, w.UINT, w.UINT, ctypes.c_void_p]

def mark():
    h = k32.CreateFileW("C:\\", 0x100020, 7, None, 3, 0x02000000, None)
    b = ctypes.create_string_buffer(80); n = w.DWORD()
    assert k32.DeviceIoControl(h, 0x900F4, None, 0, b, 80, ctypes.byref(n), None)
    return struct.unpack_from("<QQQ", b.raw)[0::2]

class MEM(ctypes.Structure):
    _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [(n, ctypes.c_size_t) for n in ("peak", "ws", "a", "b", "c", "d", "pf", "ppf", "private", "private_ws", "shared")]

def mem(p):
    m = MEM(); m.cb = ctypes.sizeof(m)
    if not psapi.GetProcessMemoryInfo(w.HANDLE(int(p._handle)), ctypes.byref(m), m.cb): return "unavailable"
    return f"task manager {m.private_ws / 2**20:.1f} MB, committed {m.private / 2**20:.1f} MB, working set {m.ws / 2**20:.1f} MB, peak {m.peak / 2**20:.1f} MB"

def cpu(p):
    t = [w.FILETIME() for _ in range(4)]
    k32.GetProcessTimes(w.HANDLE(int(p._handle)), *map(ctypes.byref, t))
    return sum((x.dwHighDateTime << 32 | x.dwLowDateTime) for x in t[2:]) / 1e7

dir = os.path.join(e2e.ROOT, "build", "data", "measure"); shutil.rmtree(dir, ignore_errors=True)
e2e.seed(dir, "C:\\")
db = os.path.join(dir, "index.db"); shutil.copy(sys.argv[2], db)
c = sqlite3.connect(db); j, n = mark()
c.execute("INSERT OR REPLACE INTO meta VALUES('key', ?)", ("5|C:\\|$RECYCLE.BIN\nSystem Volume Information|1",))
c.execute("INSERT OR REPLACE INTO meta VALUES('marks', ?)", (f"C: {j} {n}\n",)); c.commit(); c.close()
a = e2e.App(dir, wait=False, show=True)
try:
    while not u32.IsWindowVisible(a.h): time.sleep(.001)
    print(f"start to visible: {(time.perf_counter() - a.t0) * 1000:.0f} ms")
    s = a.until(lambda s: int(s["records"]) > 1e6, 40)
    print(f"start to whole drive searchable: {time.perf_counter() - a.t0:.2f} s, records {s['records']}, load and catch-up {s['index_ms']} ms")
    print("shown:", mem(a.p))
    for q in ("r", "report", "invoice march", "chrome", "ext:pdf plan", "rprt", "package json"):
        ts = []
        for _ in range(5):
            a.search(""); s = a.search(q); ts.append(int(s["search_us"]) / 1000)
        print(f"search '{q}': median {st.median(ts):.1f} ms, worst {max(ts):.1f} ms, rows {len(s['items'])}")
    print("after searches:", mem(a.p))
    lat = []
    for _ in range(10):
        a.key(e2e.ESC); a.until(lambda s: s["shown"] == "false"); time.sleep(.15)
        t = time.perf_counter(); a.post(0x9003)
        while not u32.IsWindowVisible(a.h): pass
        lat.append((time.perf_counter() - t) * 1000); time.sleep(.3)
    print(f"open: median {st.median(lat):.1f} ms, worst {max(lat):.1f} ms")
    a.key(e2e.ESC); time.sleep(4); c0 = cpu(a.p); time.sleep(15)
    print(f"hidden for 15 s: {cpu(a.p) - c0:.3f} s of CPU;", mem(a.p))
    t = time.perf_counter(); a.post(0x9003); s = a.search("report")
    print(f"first search after hiding: {(time.perf_counter() - t) * 1000:.0f} ms including opening")
    a.quit()
finally:
    if a.p.poll() is None: a.p.kill()
