# Contributing

1. Build and test first: [docs/build.md](docs/build.md). `sh tools/check.sh` must pass.
2. Keep a change to one topic, with a test that fails without it.
3. Speed claims need numbers. `python tests/ab.py OLD.exe NEW.exe INDEX.db` runs two versions in turns on one saved index.
4. FlashFind has no network access. Changes that add any will be discussed first.
5. `tests/damage.py` feeds damaged index files to the loader. Run it after changing `store`.

Report a security problem privately to the maintainers, not in a public issue.
