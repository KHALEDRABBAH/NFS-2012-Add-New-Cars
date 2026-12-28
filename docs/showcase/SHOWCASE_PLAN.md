# Repository Showcase Plan

## Repository snapshot
- Project name: `NFS-2012-Add-New-Cars`
- Primary archetype: Game reverse-engineering / runtime systems tool (hybrid: research artifact + open-source C/Python tooling)
- Primary audience: Reverse engineers, NFS MW 2012 modders, technical recruiters / portfolio reviewers
- Current maturity/status: Working in-game (`v1.0.0`, `Exp #17b`)
- Commit inspected: `18d533d`
- Existing documentation/assets: `README.md`, `docs/NFS_MW2012_Architecture_and_DB_Design.md`, `docs/NFS_MW2012_Addon_Car_Experiment_Log.md`, `assets/screenshots/` (14 real captures), `assets/kr_badges_showcase.png`

## Evidence inventory
| Claim / feature | Evidence | Status | Public-safe? |
| :--- | :--- | :---: | :---: |
| 6 standalone add-on cars, 93/93 EA untouched | `full_re_audit.py` + live screenshots | verified | Yes |
| `0` global & `0` HI-vs-LO collisions across 209 `VEH_*.BNDL` files | `fix_hi_lo_collisions.py` + `audit_part2_deep.py` | verified | Yes |
| `HSMBehaviourCarSwapLogic` expanded `0x74D0 → 0xB4D0` (`226/226` sites) | `KR_JackspotLimitFix.log` + live RAM read (`m_spotCount=202, m_realCount=201`) | verified | Yes |
| EasyDrive white `KR` badge (`2092095.BNDL` `"DLC5"`) | `kr_white_badge_easydrive.jpg` | verified | Yes |
| Small red `KR` Minimap pin (`2211199`, `18×12 DXT5`) | `gtr_nismo_revuelto_kr_minimap.jpg` + `apply_exp17_red_pin_and_yards.py` | verified (red recolor verified on disk; white pin captured in video) | Yes |
| Full Map `KR` override (`0x008177E7`) | `KR_JackspotLimitFix.log` hook OK + user in-game confirmation | verified | Yes |
| 18 off-road `0x30` fenced yards (`d_S3 = 18..93m`, `3/3` districts/car) | `full_re_audit.py` (`KR GP[138] issues=0`, `602/602` unique IDs) | verified | Yes |
| 14/14 language files (`0001..0014.BNDL`) | `patch_all_languages.py` round-trip check (`12,369/12,369` EA exact) | verified | Yes |
| Speedwall popup vehicle name lookup | Observed `Unknown vehicle 1085448` in `f_05.jpg` | known limitation | Yes |
| 11 additional cut slots for future hypercars | Identified IDs; not yet built | planned | Yes |

## Reader journey
- What is it? Hero banner + one-sentence tagline + badges on first screen.
- What does it look like? Visual Proof Gallery + KR Badges Showcase card.
- Why is it useful? Zero replacement alongside 93/93 EA cars + 286 Jackspot limit unlock.
- Can I run it? Exact TinyCC compile command + ordered script pipeline + backup/ReShade warnings.
- How does the engine work? Compact Mermaid diagram + `docs/ENGINE_INTERNALS.md` + `diagrams/*.mmd`.
- What evidence/limitations matter? Audit metrics, `docs/NFS_MW2012_Addon_Car_Experiment_Log.md`, honest limitations.

## Verification commands
- `python scripts/validate_showcase.py --repo .`
- `python -m py_compile scripts/*.py research/*.py`
- PowerShell privacy/copyright audit (zero personal paths, zero `.BNDL/.exe/.dll/.asi/.dmp/.mp4/.sps`)
