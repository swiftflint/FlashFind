"""Compares two saved indexes path by path: python tests/compare_index.py SLOW.db FAST.db"""
import collections, sqlite3, sys
import numpy as np
class Ix:
    def __init__(s, p):
        c = sqlite3.connect(p)
        col = lambda k, t: np.frombuffer(b"".join(r[0] for r in c.execute("select data from seg where kind=? order by n", (k,))), dtype=t)
        s.names = col("names", "u1").tobytes(); s.off = col("off", "<u4"); s.word = col("word", "<u4"); s.parent = col("parent", "<u4")
        s.flags = col("flags", "u1"); s.size = col("size", "<u4"); s.mtime = col("mtime", "<u4")
        o = s.off.tolist()
        wh = np.array([hash(s.names[a:b]) for a, b in zip(o, o[1:])], dtype=np.int64).astype(np.uint64)[s.word]
        root = s.parent == 0xFFFFFFFF; par = np.where(root, 0, s.parent); h = wh.copy()
        with np.errstate(over="ignore"):
            for _ in range(200):
                n = np.where(root, wh, (h[par] * np.uint64(0x9E3779B97F4A7C15) + np.uint64(12345)) ^ wh)
                if (n == h).all(): break
                h = n
        s.h = h; s.live = (s.flags & 2) == 0
    def path(s, i):
        out = []
        while i != 0xFFFFFFFF: w = s.word[i]; out.append(s.names[s.off[w]:s.off[w + 1]].decode("utf8", "replace")); i = s.parent[i]
        return "\\".join(out[::-1])
a, b = Ix(sys.argv[1]), Ix(sys.argv[2])
print(f"entries: slow {a.live.sum():,}, fast {b.live.sum():,}; same path twice: {len(a.h) - len(np.unique(a.h)):,} and {len(b.h) - len(np.unique(b.h)):,}")
_, ia, ib = np.intersect1d(a.h, b.h, return_indices=True)
print(f"in both {len(ia):,}; folder flag differs {((a.flags[ia] ^ b.flags[ib]) & 1).sum():,}, size differs {(a.size[ia] != b.size[ib]).sum():,}, date differs {(a.mtime[ia] != b.mtime[ib]).sum():,}")
for what, x, y in (("only in slow", a, b), ("only in fast", b, a)):
    ids = np.nonzero(~np.isin(x.h, y.h) & x.live)[0]
    print(f"{what}: {len(ids):,}")
    top = collections.Counter("\\".join(x.path(i).replace("\\\\", "\\").split("\\")[:5]) for i in ids[:: max(len(ids) // 4000, 1)])
    for k, n in top.most_common(8): print("   ", n, k)
