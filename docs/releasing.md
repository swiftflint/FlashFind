# Releasing and signing

## A release

1. Raise the version in `app/package.blood` and `VERSION` in `app`.
2. `sh tools/check.sh`, then copy `build/FlashFind.exe` to `build/FlashFindSetup.exe`.
3. Sign the setup file (below). It is the program itself, so one signature covers both.
4. Publish it with its SHA-256 and `THIRD-PARTY-NOTICES.md`. Pushing a tag such as `v0.1.0` does steps 2 and 4 on GitHub as a draft release (`.github/workflows/build.yml`), without the window tests.

## Signing

Checked on 1 January 2027. No signature removes the SmartScreen warning at once: Microsoft says [reputation still has to build up](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation), and that extended-validation certificates no longer skip it. A signature shows a verified publisher and lets reputation carry over from one version to the next.

| Service | Cost | Publisher shown | Conditions |
|---|---|---|---|
| [Microsoft Store](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) | Free | Your account name | MSIX package; the Store signs it, and Store installs get no SmartScreen warning. Identity check with ID and selfie (individuals) |
| [SignPath Foundation](https://signpath.org/terms) | Free | SignPath Foundation | OSI license for every part, already released, publicly known, automated builds, multi-factor sign-in, a signing policy on the home page |
| [Certum Open Source](https://shop.certum.eu/open-source-code-signing-on-simplysign.html) | EUR 49 | "Open Source Developer" and your name | Identity check; signing through their app |
| [Azure Artifact Signing](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart) | From $9.99 a month | You or your company | Individuals only in the USA and Canada; companies also in the EU, UK and some other countries |

### Microsoft Store edition

1. Register at https://storedeveloper.microsoft.com (free) and reserve the name FlashFind.
2. Copy the three values from Product identity:
   `powershell -File tools/store.ps1 -Name ... -Publisher ... -PublisherName ...`
3. Upload `build/FlashFind.msix`. The Store asks why it needs `runFullTrust`: it is a desktop program with a global shortcut that reads the folders you choose.

It is the same program. Inside a package it never offers the fast read, because the Store takes no program that needs administrator rights. The normal read works. `python tests/store.py` tests it.

### A certificate for the setup file

With a certificate in the Windows certificate store (Certum):

    signtool sign /n "Open Source Developer" /fd SHA256 /tr http://time.certum.pl /td SHA256 build\FlashFindSetup.exe
    signtool verify /pa build\FlashFindSetup.exe

Never put a certificate password or key in this repository.
