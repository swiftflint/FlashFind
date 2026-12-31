"""Times any launcher from outside, the same way for each: python tests/onscreen.py EXE_NAME "ctrl+alt+f9" [SHOT.png]
Black backdrop, shortcut, text sent in one go, then the moment the result area first and last changed."""
import ctypes, ctypes.wintypes as w, statistics as st, sys, time, tkinter as tk
u = ctypes.WinDLL("user32"); g = ctypes.WinDLL("gdi32"); k = ctypes.WinDLL("kernel32"); ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
for f in ("GetDC", "GetForegroundWindow", "GetAncestor"): getattr(u, f).restype = ctypes.c_void_p
for f in ("CreateCompatibleDC", "CreateDIBSection", "SelectObject"): getattr(g, f).restype = ctypes.c_void_p
g.CreateCompatibleDC.argtypes = [ctypes.c_void_p]; g.SelectObject.argtypes = [ctypes.c_void_p] * 2
g.CreateDIBSection.argtypes = [ctypes.c_void_p, ctypes.c_void_p, w.UINT, ctypes.c_void_p, ctypes.c_void_p, w.DWORD]
g.BitBlt.argtypes = [ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, w.DWORD]
u.GetAncestor.argtypes = [ctypes.c_void_p, w.UINT]; u.GetWindowThreadProcessId.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.c_void_p]; k.OpenProcess.restype = ctypes.c_void_p
k.QueryFullProcessImageNameW.argtypes = [ctypes.c_void_p, w.DWORD, ctypes.c_void_p, ctypes.c_void_p]; k.CloseHandle.argtypes = [ctypes.c_void_p]
class KI(ctypes.Structure): _fields_ = [("vk", w.WORD), ("scan", w.WORD), ("flags", w.DWORD), ("time", w.DWORD), ("x", ctypes.c_size_t), ("pad", ctypes.c_byte * 8)]
class IN(ctypes.Structure): _fields_ = [("type", w.DWORD), ("k", KI)]
def send(items):
    a = (IN * len(items))(*[IN(1, KI(vk, sc, fl, 0, 0)) for vk, sc, fl in items]); assert u.SendInput(len(a), a, ctypes.sizeof(IN)) == len(a)
VK = {"ctrl": 0x11, "alt": 0x12, "shift": 0x10, "space": 0x20, "f9": 0x78, "f24": 0x87, "esc": 0x1B}
def combo(s): v = [VK[x] for x in s.split("+")]; send([(x, 0, 0) for x in v] + [(x, 0, 2) for x in v[::-1]])
def text(s): send([(0, ord(c), f) for c in s for f in (4, 6)])
def front():
    h = u.GetForegroundWindow()
    if not h: return "", 0
    p = w.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p)); q = k.OpenProcess(0x1000, 0, p.value)
    if not q: return "", h
    b = ctypes.create_unicode_buffer(400); n = w.DWORD(400); k.QueryFullProcessImageNameW(q, 0, b, ctypes.byref(n)); k.CloseHandle(q)
    return b.value.rsplit("\\", 1)[-1].lower(), h
class BMI(ctypes.Structure): _fields_ = [("size", w.DWORD), ("w", w.LONG), ("h", w.LONG), ("pl", w.WORD), ("bc", w.WORD), ("rest", w.DWORD * 6)]
class Eye:
    def __init__(s, x, y, cx, cy):
        s.r = x, y, cx, cy; s.src = u.GetDC(None); s.dc = g.CreateCompatibleDC(s.src); s.p = ctypes.c_void_p()
        s.bmp = g.CreateDIBSection(s.dc, ctypes.byref(BMI(40, cx, -cy, 1, 32)), 0, ctypes.byref(s.p), None, 0); g.SelectObject(s.dc, s.bmp)
    def look(s): x, y, cx, cy = s.r; g.BitBlt(s.dc, 0, 0, cx, cy, s.src, x, y, 0xCC0020); return ctypes.string_at(s.p, cx * cy * 4)
exe, keys = sys.argv[1].lower(), sys.argv[2]
root = tk.Tk(); root.configure(bg="black"); root.attributes("-fullscreen", True); root.update()
W, H = root.winfo_screenwidth(), root.winfo_screenheight()
def rest(t):
    e = time.perf_counter() + t
    while time.perf_counter() < e: root.update(); time.sleep(.005)
def back():
    for _ in range(6):
        if front()[0] != exe: break
        combo("esc"); rest(.35)
    root.focus_force(); rest(.35)
root.lift(); root.focus_force(); rest(1); opens, bad = [], 0
def up():
    t = time.perf_counter(); combo(keys)
    while front()[0] != exe:
        if time.perf_counter() - t > 3: return None
        root.update()
    return (time.perf_counter() - t) * 1000
back(); up(); rest(1.5); back()
rows = {}
for q in ("report", "chrome", "invoice", "package json"):
    for n in range(5):
        o = up()
        if o is None: bad += 1; back(); continue
        opens.append(o); rest(.6); name, h = front()
        if name != exe: bad += 1; continue
        r = w.RECT(); u.GetWindowRect(h, ctypes.byref(r)); f = u.GetDpiForSystem() / 96
        top = max(r.top, 0) + int((110 if "flash" in exe else 90) * f)
        eye = Eye(max(r.left, 0), top, min(r.right, W) - max(r.left, 0), min(int(500 * f), H - top))
        was = eye.look(); t = time.perf_counter(); text(q); first = last = None
        while time.perf_counter() - t < 1.6:
            now = eye.look(); at = (time.perf_counter() - t) * 1000
            if now != was: first = first or at; last = at; was = now
        if first: rows.setdefault(q, []).append((first, last))
        else: bad += 1
        if len(sys.argv) > 3 and n == 0 and q == "report":
            from PIL import Image
            Image.frombuffer("RGB", eye.r[2:], was, "raw", "BGRX", 0, 1).save(sys.argv[3])
        back()
print(f"{exe}: shortcut to focused window, median {st.median(opens):.0f} ms, worst {max(opens):.0f} ms, failed {bad}" if opens else f"{exe}: never opened")
for q, v in rows.items(): print(f"  '{q}': first change {st.median(x[0] for x in v):.0f} ms, finished {st.median(x[1] for x in v):.0f} ms, worst {max(x[1] for x in v):.0f} ms  ({len(v)} runs)")
