# Contributing

Contributions that improve documentation, read-only reverse-engineering scripts, safety checks, or support for additional unused vehicle slots are welcome.

## Ground Rules (Non-Negotiable)
1. **No copyrighted EA/Criterion assets:** Never commit `.BNDL`, `.exe`, `.dll`, `.asi`, `.SPS`, `.NFS13Save`, crash dumps (`.dmp`), or game audio/video files.
2. **True add-ons only:** Keep all `93/93` official EA vanilla and DLC cars and official badges (`2092088..2092091`, `2211118`, `2241159`) untouched.
3. **No DRM bypass or unowned DLC unlocking:** Never bypass EA DRM or unlock paid content the user does not legally own.
4. **Sanitize local paths:** Replace machine-specific paths with `<GAME_DIR>` and `<BACKUPS_DIR>`.
5. **Back up and verify:** Every bundle script must verify `bad_z = (0, 0)`, group sort order, header lengths, and zero `ResourceID` collisions.

## Local Checks Before Opening a PR
```powershell
python scripts/validate_showcase.py --repo .
python -m py_compile scripts/*.py research/*.py
```
