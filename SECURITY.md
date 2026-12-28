# Security & Clean-Room Policy

## Scope & Guarantees
- **No executable modification on disk:** `NFS13.exe` is never altered on disk. All runtime changes in `asi/KR_JackspotLimitFix.c` happen solely in RAM after verifying exact byte signatures.
- **No prebuilt binaries redistributed:** Users compile `asi/KR_JackspotLimitFix.c` locally from readable source using TinyCC (x86) or MSVC (x86).
- **No secrets or personal data:** Scripts use `<GAME_DIR>` / `<BACKUPS_DIR>` placeholders and make no network calls.
- **No DRM bypass:** The runtime patch waits passively for the legitimate EA executable to finish unpacking in memory and aborts cleanly if any signature differs.

## Reporting Issues
If you spot accidentally committed copyrighted assets, personal paths, or a bug in the C/Python tooling, please open a GitHub issue with the affected file path and minimal reproduction details. Do **not** attach copyrighted `.BNDL`, `.exe`, `.dll`, or save files.
