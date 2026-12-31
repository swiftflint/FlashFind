"""Damages copies of a small saved index in many ways; loading must refuse or work, never crash.
python tests/damage.py BENCH.exe [tries]"""
import concurrent.futures as cf, os, random, subprocess, sys, tempfile
exe = os.path.abspath(sys.argv[1]); tries = int(sys.argv[2]) if len(sys.argv) > 2 else 200
with tempfile.TemporaryDirectory() as d:
    subprocess.run([exe, "synth", "20000", "--keep"], cwd=d, capture_output=True, check=True)
    good = open(f"{d}/kept-index.db", "rb").read()
    def one(i):
        r = random.Random(i); b = bytearray(good); how = i % 4
        if how == 0:
            for _ in range(r.choice((1, 8, 200))): b[r.randrange(len(b))] = r.randrange(256)
        elif how == 1: b = b[: r.randrange(len(b))]
        elif how == 2:
            a = r.randrange(len(b)); n = r.choice((64, 4096, 70000)); b[a:a + n] = bytes(len(b[a:a + n]))
        else:
            for _ in range(r.choice((1, 4))): b[r.randrange(8192)] = r.randrange(256)
        p = f"{d}/{i}.db"; open(p, "wb").write(b)
        try: q = subprocess.run([exe, "load", p], capture_output=True, text=True, timeout=30); return i, how, q.returncode, (q.stdout[:60] + q.stderr[:200]).replace("\n", " ")
        except subprocess.TimeoutExpired: return i, how, "HANG", ""
    with cf.ThreadPoolExecutor(6) as ex: out = list(ex.map(one, range(tries)))
ok = [x for x in out if x[2] in (0, 1) and "trap" not in x[3] and "panic" not in x[3]]
print(f"{len(out)} damaged files: {sum(x[2] == 0 for x in out)} loaded, {sum(x[2] == 1 for x in out)} refused, {len(out) - len(ok)} crashed or hung")
for x in [x for x in out if x not in ok][:10]: print("BAD", x)
import collections; print(collections.Counter(x[3][-90:] for x in out if x[2] == 1).most_common(5))
