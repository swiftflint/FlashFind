"""Runs the Store edition from an installed package: tools/store.ps1, then
Add-AppxPackage -Register build/store/AppxManifest.xml, then python tests/store.py.
Remove it afterwards: Get-AppxPackage FlashFind.Test | Remove-AppxPackage"""
import ctypes, ctypes.wintypes as w, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, here); sys.argv = sys.argv[:1]
import e2e

def shell(c): return subprocess.run(["powershell", "-NoProfile", "-Command", c], capture_output=True, text=True, check=True).stdout.strip()
FAMILY = shell("(Get-AppxPackage FlashFind.Test).PackageFamilyName")
assert FAMILY, "the test package is not installed"
EXE = os.path.join(root, "build", "store", "FlashFind.exe")
k32 = ctypes.WinDLL("kernel32"); k32.OpenProcess.restype = ctypes.c_void_p
k32.WaitForSingleObject.argtypes = [ctypes.c_void_p, w.DWORD]; k32.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
k32.TerminateProcess.argtypes = [ctypes.c_void_p, w.UINT]

def running(): return {int(x) for x in shell("(Get-Process FlashFind -ErrorAction Ignore).Id").split()}

class Packed:
    """Enough of subprocess.Popen for the tests."""
    def __init__(self, args):
        old = running()
        shell(f"Invoke-CommandInDesktopPackage -PackageFamilyName '{FAMILY}' -AppId FlashFind -Command '{EXE}' -Args '{subprocess.list2cmdline(args[1:])}'")
        new = running() - old
        while not new: new = running() - old
        self.pid = new.pop(); self.h = k32.OpenProcess(0x101001, False, self.pid)
        assert self.h
        n = w.UINT(0)
        assert k32.GetPackageFamilyName(ctypes.c_void_p(self.h), ctypes.byref(n), None) == 122, "it does not run as a package"
    def poll(self): return self.wait(0)
    def wait(self, secs=None):
        if k32.WaitForSingleObject(self.h, int((secs or 0) * 1000)): return None
        c = w.DWORD(); k32.GetExitCodeProcess(self.h, ctypes.byref(c)); return c.value
    def kill(self): k32.TerminateProcess(self.h, 1)

e2e.subprocess = type("S", (), {"Popen": Packed})

def no_administrator(dir, files):
    """Nothing in this edition may ask for administrator rights to read the drive."""
    e2e.seed(dir, "C:\\")
    a = e2e.App(dir, wait=False, show=True)
    s = a.until(lambda s: s["first"] == "true" and int(s["reading"]) > 0, 15)
    assert "fast-index" not in str(s["items"]), s["items"]
    assert "fast-index" not in str(a.search("read the whole drive at once")["items"])
    a.quit()

base = os.path.join(root, "build", "store-test"); bad = 0
for t in (e2e.test_apps_files_folders, e2e.test_live_while_open, e2e.test_settings, no_administrator):
    shutil.rmtree(base, ignore_errors=True); os.makedirs(os.path.join(base, "files"))
    try: t(os.path.join(base, "data"), os.path.join(base, "files")); print("ok   ", t.__name__, flush=True)
    except Exception as x: bad += 1; print("FAIL ", t.__name__, repr(x)[:400], flush=True)
    finally:
        for p in e2e.STARTED:
            if p.poll() is None: p.kill(); p.wait(3)
shutil.rmtree(base, ignore_errors=True)
sys.exit(bad)
