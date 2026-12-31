"""Presses the first-start "read the whole drive at once" button in the real app and times it.
Needs someone to approve the Windows prompt. The data stays in build/data/fast for comparing.
python tests/fastread.py"""
import os, shutil, sys, time
sys.argv = sys.argv[:1]
import e2e
d = os.path.join(e2e.ROOT, "build", "data", "fast")
shutil.rmtree(d, ignore_errors=True)
e2e.seed(d, "C:\\")
a = e2e.App(d, wait=False, show=True)
try:
    s = a.until(lambda s: s["first"] == "true" and s["items"], 10)
    assert s["items"][0][3] == "fast-index"
    a.key(e2e.ENTER)
    print("button pressed; waiting for approval", flush=True)
    s = a.until(lambda s: s["scanning"] == "true" or "Not started" in s["note"] or "did not work" in s["note"], 150)
    t = time.time()
    if s["scanning"] != "true": print("ended:", s["note"])
    else:
        print("approved; scanning", flush=True)
        s = a.until(lambda s: s["scanning"] == "false" and s["indexing"] == "false" and int(s["records"]) > 5_000_000 or "did not work" in s["note"], 400)
        print(f"{time.time() - t:.1f} s from approval to searchable, {int(s['records']):,} entries, note: {s['note']}")
        print("search for notepad:", a.search("notepad")["titles"][:3])
    a.quit()
finally:
    if a.p.poll() is None: a.p.kill()
    p = os.path.join(d, "scan.log")
    print(open(p, encoding="utf8").read() if os.path.exists(p) else "no scan.log")
