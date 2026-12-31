"""Runs two bench programs in turns over one saved index: python tests/ab.py OLD.exe NEW.exe INDEX.db [rounds]"""
import os, re, subprocess, sys
old, new, db = map(os.path.abspath, sys.argv[1:4]); rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 3
best = {}
for r in range(rounds):
    for who, exe in ((0, old), (1, new)) if r % 2 == 0 else ((1, new), (0, old)):
        out = subprocess.run([exe, "load", db], capture_output=True, text=True).stdout
        t = "load"
        for l in out.splitlines():
            if m := re.search(r"load_ms=(\d+)", l): best.setdefault(("load", "", "ms"), [[], []])[who].append(int(m[1]))
            if m := re.search(r"threads=(\d+)", l): t = m[1]
            if m := re.search(r'query "(.*)" median_us=(\d+).*hits=(\d+)', l): best.setdefault((t, m[1], m[3]), [[], []])[who].append(int(m[2]))
print(f"{'threads':8}{'search':28}{'hits':>5}{'old':>9}{'new':>9}{'gain':>7}")
for (t, q, h), (a, b) in best.items():
    if a and b and t in ("load", "16"): print(f"{t:8}{q:28}{h:>5}{min(a):9}{min(b):9}{min(a) / min(b):6.2f}x")
    elif not (a and b): print("ONLY ONE SIDE", t, q, h)
