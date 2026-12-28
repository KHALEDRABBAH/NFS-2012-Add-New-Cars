# Changelog

All notable milestones in this reverse-engineering project are recorded here, matching [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md).

## [1.0.0] — 2026-12-28 (`Exp #17b`)
- Added **Phase 4b hook (`0x008177E7`)** in `asi/KR_JackspotLimitFix.c` so the Full Map (`LiveMapManager`) uses the custom small crimson red `KR` marker (`0x002232B5`) for `PackID == 2199999` only.
- Replaced `2211199` texture in all 5 `UIScreen` bundles with a crisp **small crimson red `KR` (`18×12` centered in `32×32 DXT5`, `RGB565 = 0xE8C3`)**.
- Relocated all **18 Jackspots** from `0x20034` road archways into **18 true off-road `0x30` fenced yards** (`d_S3 = 18.0m..92.7m`, `d_EA = 48.7m..245.3m`, `3/3` distinct English districts per car), placing Revuelto Spot 1 at `tid=1023623` (`MCCLANE`).
- Eliminated all **52 intra-car `HI`-vs-`LO` same-`ResourceID` collisions** (`scripts/fix_hi_lo_collisions.py`), achieving `0` global and `0` `HI`-vs-`LO` diffs across all `209` `VEH_*.BNDL` files.
- Synced all **9 custom UTF-16LE strings across 14/14 language files (`0001..0014.BNDL`)** (`scripts/patch_all_languages.py`).
- Added showcase presentation: hero banner, GitHub social preview (`1280×640`), KR badge comparison card, Mermaid diagrams (`diagrams/`), `docs/ENGINE_INTERNALS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CITATION.cff`, and CI quality workflow.

## [0.9.0] — 2026-12-27 (`Exp #15b`)
- Added **Phase 3 (`5/5` EasyDrive/HUD white `KR` badge hooks)** keeping `Pack[5].Release == 4` on disk to avoid the `0x006F32E1` 5-slot stack overflow.
- Added **Phase 4a (`0x008176CF` `LiveMapManager`)** keeping `w[8] = 0x2003c` so all 3D parked cars spawn underneath their floating logos.

## [0.8.0] — 2026-12-26 (`Exp #14`)
- First working release of `asi/KR_JackspotLimitFix.c` expanding `HSMBehaviourCarSwapLogic` (`0x74D0 → 0xB4D0`, `226/226` verified sites, max `286` Jackspots).
- All 6 true add-on cars live alongside `93/93` untouched EA vanilla & DLC cars (`m_realCount = 201, m_spotCount = 202`).

## [0.5.0] — 2026-12-25 (`Exp #10–#11`)
- Built Universal Zero-Collision 5-Root Builder (`scripts/build_all_6_addons_v2.py`).
- Solved McLaren P1 `0x501` 7-digit ASCII spoiler clip crash (`0x007475ED` at 120 mph) and enabled 8 playable races/car.
