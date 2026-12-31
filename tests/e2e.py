"""End-to-end tests: start the real FlashFind.exe on throwaway data and drive it through its own window.

python tests/e2e.py [path to FlashFind.exe] [name filter]

Messages go only to FlashFind's window. Nothing is typed into other programs, the clipboard is left
alone, and no power command is ever confirmed. The launcher does show on screen for a few seconds.
"""
import ctypes, ctypes.wintypes as w, os, shutil, sqlite3, subprocess, sys, tempfile, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "build", "FlashFind.exe")
u32 = ctypes.WinDLL("user32")
# Without this Windows rescales the coordinates of posted clicks.
ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
u32.PostMessageW.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
PROC = ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
ENTER, ESC, DOWN, UP, BACK, TAB = 13, 27, 40, 38, 8, 9


STARTED = []


class App:
    def __init__(self, dir, wait=True, show=False):
        self.dir, self.n = dir, 0
        self.t0 = time.perf_counter()
        self.p = subprocess.Popen([EXE, "--data", dir] + ([] if show else ["--hidden"]))
        STARTED.append(self.p)
        self.h = self.sh = None
        while time.perf_counter() - self.t0 < 10 and not (self.h and self.sh):
            self.find()
            time.sleep(0.002)
        assert self.h, "no window appeared"
        if wait:
            self.until(lambda s: s["indexing"] == "false" and int(s["records"]) > 0 and int(s["apps"]) > 0, 20)

    def find(self):
        def each(h, _):
            pid = w.DWORD()
            u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == self.p.pid:
                b = ctypes.create_unicode_buffer(64)
                u32.GetClassNameW(h, b, 64)
                if b.value == "FlashFindWindow": self.h = h
                if b.value == "FlashFindSettings": self.sh = h
            return True
        u32.EnumWindows(PROC(each), 0)

    def post(self, m, a=0, b=0, h=None): assert u32.PostMessageW(h or self.h, m, a, b)
    def key(self, vk, again=False, h=None): self.post(0x100, vk, 0x40000000 if again else 0, h)
    def type(self, s, h=None):
        b = s.encode("utf-16-le")
        for i in range(0, len(b), 2): self.post(0x102, b[i] | b[i + 1] << 8, 0, h)

    def state(self):
        self.n += 1
        f = os.path.join(self.dir, f"state-{self.n}.txt")
        self.post(0x9006, self.n)
        end = time.time() + 5
        text, again = None, time.time() + 1
        while text is None:
            # The answer is a file, and a virus scanner sometimes keeps it from being written.
            if time.time() > again: self.post(0x9006, self.n); again += 1
            assert self.p.poll() is None, f"the program ended with {self.p.poll()}"
            assert time.time() < end, "the window stopped answering"
            try:
                # Missing until written, and briefly locked while virus scanners look at it.
                text = open(f, encoding="utf8").read()
                os.remove(f)
            except OSError: time.sleep(0.005)
        s = {"items": []}
        for line in text.split("\n"):
            k, _, v = line.partition(" ")
            if k == "item": s["items"].append(v.split("\t"))
            elif k: s[k] = v
        s["titles"] = [i[2] for i in s["items"]]
        return s

    def until(self, ok, secs=5):
        end = time.time() + secs
        while True:
            s = self.state()
            if ok(s): return s
            assert time.time() < end, f"still waiting; last state: { {k: v for k, v in s.items() if k != 'items'} }"
            time.sleep(0.03)

    def search(self, text):
        for _ in range(len(self.state()["text"])): self.key(BACK)
        self.type(text)
        return self.until(lambda s: s["text"] == text and s["settled"] == "true")

    def quit(self):
        self.post(0x9004)
        assert self.p.wait(5) == 0


def seed(dir, files, **set):
    os.makedirs(dir)
    c = sqlite3.connect(os.path.join(dir, "user.db"))
    c.execute("CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT)")
    set = {"roots": files, "tray": "0", "hide_on_blur": "0", "theme": "dark",
           # Ctrl+Alt+Shift+F24, so a test never takes Alt+Space from the person at the keyboard.
           "hotkey_mods": "7", "hotkey_key": "135", **set}
    c.executemany("INSERT INTO settings VALUES(?,?)", set.items())
    c.commit()
    c.close()


def make(files, *names):
    for n in names:
        p = os.path.join(files, n)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf8") as f: f.write("The quarterly budget is attached.\n" if "budget" in n else "x")


def rows(dir, sql):
    c = sqlite3.connect(os.path.join(dir, "user.db"))
    try: return c.execute(sql).fetchall()
    finally: c.close()


def test_apps_files_folders(dir, files):
    import zipfile
    make(files, "Trip/x.txt")
    with zipfile.ZipFile(os.path.join(files, "Trip/minutes.docx"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "<w:p><w:t>The heli</w:t><w:t>copter landed</w:t></w:p>")
    make(files, "Trip/zebra plan.docx", "Trip/budget zebra.txt", "Zebra pictures/a.jpg", "node_modules/zebra.js")
    seed(dir, files)
    a = App(dir)
    s = a.search("zebra")
    assert s["titles"][:3].count("zebra plan.docx") == 1 and "Zebra pictures" in s["titles"], s["titles"]
    assert s["titles"].index("zebra plan.docx") < s["titles"].index("zebra.js"), "clutter must rank after the user's own files"
    assert "Notepad" in a.search("notepad")["titles"][:2]
    assert a.search("kind:folder zebra")["titles"] == ["Zebra pictures"]
    assert a.search("content:quarterly")["titles"] == ["budget zebra.txt"]
    assert a.search("content:helicopter")["titles"] == ["minutes.docx"]
    assert a.search("ext:jpg")["titles"] == ["a.jpg"]
    assert a.search("2^10+1")["titles"][0] == "1,025"
    a.quit()


def test_live_changes(dir, files):
    make(files, "one.txt")
    seed(dir, files)
    a = App(dir)
    make(files, "New folder/deep/quokka.txt")
    a.post(0x9003)  # opening the launcher is what reads the change journal
    a.until(lambda _: "quokka.txt" in a.search("quokka")["titles"], 8)
    os.rename(os.path.join(files, "New folder/deep/quokka.txt"), os.path.join(files, "New folder/deep/wombat.txt"))
    a.post(0x9003)
    a.until(lambda _: "wombat.txt" in a.search("wombat")["titles"], 8)
    assert "quokka.txt" not in a.search("quokka")["titles"]
    os.remove(os.path.join(files, "New folder/deep/wombat.txt"))
    a.post(0x9003)
    a.until(lambda _: "wombat.txt" not in a.search("wombat")["titles"], 8)
    a.quit()


def test_live_while_open(dir, files):
    make(files, "old-otter.txt")
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    a.until(lambda s: s["shown"] == "true")
    t = a.search("otter")["titles"]; assert "old-otter.txt" in t and "new-otter.txt" not in t
    make(files, "new-otter.txt")
    # Nothing is typed or reopened: the list has to grow by itself.
    a.until(lambda s: "new-otter.txt" in s["titles"], 12)
    a.quit()


def test_screen_reader_text(dir, files):
    make(files, "alpaca one.txt", "alpaca two.txt")
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    a.until(lambda s: s["shown"] == "true")
    def title():
        b = ctypes.create_unicode_buffer(400)
        u32.GetWindowTextW(a.h, b, 400)
        return b.value
    a.search("alpaca")
    a.until(lambda _: title().startswith("alpaca") and title().endswith("1 of 3"))
    a.key(DOWN)
    a.until(lambda _: title().endswith("2 of 3"))
    a.search("zzqxjv")
    a.until(lambda _: "zzqxjv" in title() or title() == "Nothing found")
    a.quit()


def test_first_start_message(dir, files):
    """Starts reading the real drive, which takes long enough to see the message, and stops early."""
    seed(dir, "C:\\")
    a = App(dir, wait=False, show=True)
    s = a.until(lambda s: s["first"] == "true", 10)
    assert s["items"] and s["items"][0][3] == "fast-index", s["items"][:1]
    n = int(a.until(lambda s: int(s["reading"]) > 0, 15)["reading"])
    a.until(lambda s: int(s["reading"]) > n, 15)
    if "shot" in sys.argv:
        time.sleep(4)
        from PIL import ImageGrab
        r = w.RECT(); u32.GetWindowRect(a.h, ctypes.byref(r))
        ImageGrab.grab((r.left, r.top, r.right, r.bottom), all_screens=True).save(os.path.join(ROOT, "build", "shots", "first-start.png"))
    a.type("notepad")
    a.until(lambda s: s["first"] == "false")
    a.quit()
    # Read once, the message must not come back.
    c = sqlite3.connect(os.path.join(dir, "user.db")); c.execute("UPDATE settings SET value=? WHERE key='roots'", (files,)); c.commit(); c.close()
    make(files, "x.txt")
    a = App(dir); a.quit()
    a = App(dir, show=True)
    assert a.state()["first"] == "false"
    a.quit()


def test_changes_while_closed(dir, files):
    make(files, "Sub/first.txt", "Sub/gone-platypus.txt")
    seed(dir, files)
    a = App(dir)
    a.quit()
    make(files, "Sub/late-narwhal.txt")
    os.remove(os.path.join(files, "Sub/gone-platypus.txt"))
    a = App(dir)
    a.until(lambda _: "late-narwhal.txt" in a.search("narwhal")["titles"], 8)
    assert "gone-platypus.txt" not in a.search("platypus")["titles"]
    a.quit()


def test_keyboard(dir, files):
    make(files, *[f"lemur {i}.txt" for i in range(12)])
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    n = len(a.search("lemur")["titles"])
    assert n >= 12
    a.key(DOWN); a.key(DOWN); a.key(UP)
    assert a.state()["selected"] == "1"
    a.key(UP); a.key(UP)
    assert a.state()["selected"] == str(n - 1), "Up from the first row goes to the last"
    a.type("\U0001F98A")
    assert a.state()["text"] == "lemur\U0001F98A"
    a.key(BACK)
    assert a.state()["text"] == "lemur"
    a.key(ESC)
    a.until(lambda s: s["shown"] == "false" and s["text"] == "")
    a.post(0x9003)
    a.until(lambda s: s["shown"] == "true")
    a.quit()


def test_filters_and_card(dir, files):
    make(files, "tapir plan.docx", "tapir plan.png", os.path.join("tapir plans", "x.txt"))
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    assert len(a.search("tapir plan")["titles"]) >= 3
    k = u32.GetDpiForWindow(a.h) / 96
    def click(x, y): a.post(0x201, 1, int(y * k) << 16 | int(x * k))
    click(230, 136)  # Documents
    s = a.until(lambda s: s["text"] == "kind:document tapir plan" and s["settled"] == "true")
    assert any("tapir plan.docx" in t for t in s["titles"]) and not any(".png" in t for t in s["titles"]), s["titles"]
    click(70, 136)  # All
    a.until(lambda s: s["text"] == "tapir plan")
    a.search("kind:image tapir")
    a.quit()


def test_power_needs_second_enter(dir, files):
    make(files, "x.txt")
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    s = a.search("shut down")
    assert s["items"][0][3] == "shutdown", s["items"][:2]
    # Repeats of a held key only: the launcher must ignore every one of them.
    for _ in range(5): a.key(ENTER, again=True)
    s = a.state()
    assert s["confirm"] == "" and s["shown"] == "true"
    a.key(ESC)
    a.quit()


def test_open_is_remembered(dir, files):
    make(files, "x.txt")
    mark = os.path.join(files, "opened.flag")
    with open(os.path.join(files, "capybara.cmd"), "w") as f: f.write(f'@echo ok> "{mark}"\n@exit\n')
    seed(dir, files)
    a = App(dir)
    a.post(0x9003)
    assert a.search("capybara")["titles"][0] == "capybara.cmd"
    a.key(ENTER)
    a.until(lambda s: s["shown"] == "false")
    end = time.time() + 8
    while not os.path.exists(mark):
        assert time.time() < end, "the file was not opened"
        time.sleep(0.05)
    a.post(0x9003)
    a.until(lambda s: s["shown"] == "true" and s["titles"][:1] == ["capybara.cmd"])
    a.quit()
    assert rows(dir, "SELECT title,count FROM usage") == [("capybara.cmd", 1)]


def test_settings(dir, files):
    make(files, "x.txt")
    seed(dir, files)
    a = App(dir)
    a.post(0x9005, 1)
    s = a.until(lambda s: s["settings"] == "true")
    assert s["page"] == "1" and s["dark"] == "true"
    # Reach "Light" with the keyboard: ten pages, close button, System, Light.
    for _ in range(13): a.key(TAB, h=a.sh)
    a.key(32, h=a.sh)
    a.until(lambda s: s["dark"] == "false")
    a.key(ESC, h=a.sh)
    a.until(lambda s: s["settings"] == "false")
    a.quit()
    assert rows(dir, "SELECT value FROM settings WHERE key='theme'") == [("light",)]
    a = App(dir)
    assert a.state()["dark"] == "false"
    a.quit()


def test_damaged_data(dir, files):
    make(files, "axolotl.txt")
    seed(dir, files)
    with open(os.path.join(dir, "index.db"), "wb") as f: f.write(b"not a database" * 500)
    a = App(dir)
    assert "axolotl.txt" in a.search("axolotl")["titles"]
    a.quit()


def main():
    pick = sys.argv[2] if len(sys.argv) > 2 else ""
    failed = 0
    if not pick:
        # Each test has its own data and process, so four can run at once.
        from concurrent.futures import ThreadPoolExecutor
        run = lambda n: subprocess.run([sys.executable, __file__, EXE, n], capture_output=True, text=True).stdout
        names = [n for n in globals() if n.startswith("test_")]
        with ThreadPoolExecutor(4) as pool:
            for out in pool.map(run, names):
                print(out.rsplit("\n", 2)[0], flush=True)
                failed += not out.startswith("ok")
        print(f"{len(names) - failed} of {len(names)} passed")
        return failed
    tests = [(n, f) for n, f in globals().items() if n.startswith("test_") and pick in n]
    for name, f in tests:
        top = tempfile.mkdtemp(prefix="flashfind-", dir=os.path.join(ROOT, "build"))
        files = os.path.join(top, "files")
        os.makedirs(files)
        t = time.time()
        try:
            f(os.path.join(top, "data"), files)
            print(f"ok    {name}  {time.time() - t:.1f} s", flush=True)
        except Exception as e:
            failed += 1
            print(f"FAIL  {name}: {e}", flush=True)
            if not isinstance(e, AssertionError): traceback.print_exc()
        finally:
            for p in STARTED:
                if p.poll() is None: p.kill(); p.wait()
            shutil.rmtree(top, ignore_errors=True)
    print(f"{len(tests) - failed} of {len(tests)} passed")
    return failed


if __name__ == "__main__": sys.exit(1 if main() else 0)
