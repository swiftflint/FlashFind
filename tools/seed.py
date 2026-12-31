"""Prepares a separate test data folder in build/data: seed.py NAME key=value ... (repeat root= for each folder)."""
import os, sqlite3, sys
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "data", sys.argv[1])
os.makedirs(d, exist_ok=True)
c = sqlite3.connect(os.path.join(d, "user.db"))
c.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
c.execute("DELETE FROM settings")
# Ctrl+Alt+Shift+F24 leaves the real Alt+Space alone.
pairs = [("hotkey_mods", "7"), ("hotkey_key", "135")] + [a.split("=", 1) for a in sys.argv[2:]]
roots = "\n".join(v for k, v in pairs if k == "root")
c.executemany("INSERT OR REPLACE INTO settings VALUES(?,?)", [p for p in pairs if p[0] != "root"] + ([("roots", roots)] if roots else []))
c.commit()
