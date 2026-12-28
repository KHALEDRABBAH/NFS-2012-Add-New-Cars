# Engine Internals & Pipeline Reference

Last verified against commit `67b73e0` (`NFS13.exe` PC `v1.5.0.0`, PE32 `x86`, Criterion Chameleon / GeneSys Engine).

## 1. Overview & Entry Points

Two separate layers cooperate cleanly with zero modifications to `NFS13.exe` on disk:

1. **Offline Bundle Layer (`scripts/*.py`)**: Mutates local backups of `.BNDL` archives (`VEHICLES/`, `GAMELOGIC/`, `HAWAII/TRIGGERS.BNDL`, `UI/LANGUAGE/`, `UI/SCREENS2/`) while preserving BND2 header, section-alignment, and binary-search invariants.
2. **In-Memory Runtime Layer (`asi/KR_JackspotLimitFix.c`)**: Loaded via `Ultimate ASI Loader` (`dinput8.dll`). Waits for EA DRM unpacking to finish, atomically verifies every instruction signature, and applies 6 scoped phases only for `KR ADD-ON PACK` (`PackID = 2199999` / `0x002191BF`).

See [`../diagrams/engine-pipeline.mmd`](../diagrams/engine-pipeline.mmd) and [`../diagrams/database-erd.mmd`](../diagrams/database-erd.mmd) for visual maps.

## 2. Runtime Stage Contracts (`asi/KR_JackspotLimitFix.c`)

| Phase | Target VA(s) | Input / Condition | Transformation | Failure Handling |
| :---: | :--- | :--- | :--- | :--- |
| **Wait** | `0x0077F79D`, `0x00758C33`, `0x00747D93`, `0x00747AB5` | Poll up to `1500 × 20 ms` (30 s) | Wait until EA exe finishes unpacking | Logs `TIMEOUT` and exits cleanly; writes 0 bytes |
| **1–2** | `226` sites (`0x73A0`, `0x73F0..0x74D0`) | All `226/226` DWORDs must match expected immediates/displacements | Adds `+0x4000` (`sizeof: 0x74D0 → 0xB4D0`, max `286` Jackspots + 1 sentinel) | All-or-nothing: any mismatch logs `MISMATCH` and aborts with 0 bytes written |
| **3** | `0x007037C8`, `0x007EFC62`, `0x007EFF82`, `0x007F017E`, `0x007F0469` | Exact 5-byte `movsx [+0x28]` signatures | If `PackID == 0x002191BF`, returns `5` (`"DLC5"` → `2092095.BNDL`); keeps `Pack[5].Release == 4` on disk to prevent stack overflow at `0x006F32E1` | Logs `WARN` and skips if signature mismatches |
| **4a** | `0x008176CF` (`LiveMapManager`) | Exact 6-byte `push eax; call 0x643C10` | If `PackID == 0x002191BF`, sets `g_curIsKR = 1` and returns `al = 0` (`IsDLC = false`) while keeping `w[8] = 0x2003c` | Logs `WARN` and skips if signature mismatches |
| **4b** | `0x008177E7` (`LiveMapManager`) | Exact 7-byte `mov edi, [esi+ebx*4+0x2298]` | If `g_curIsKR == 1`, clears flag, clones `MapMarkerDef` (`0x80 B`), validates `+0x20/+0x24` hold a known Jackspot Widget ID (`0x000E952E` or `0x0022328D`), and overrides them to `0x002232B5` | Safe fallback: logs DWORD dump and returns original `MapMarkerDef*` if layout differs |
| **5** | `0x006FFCAD` (Minimap resolver) | Exact 5-byte `movsx eax, word ptr [eax+ecx+0x28]` | If `PackID == 0x002191BF`, writes `0x002232B5` directly to `out_ptr ([esp+0x1C])` and returns | Logs `WARN` and skips if signature mismatches |

## 3. Five Mandatory `VEH_*_HI/LO.BNDL` Invariants

1. **5 Unimported Roots**: `(ID, 0x01010001)` (`_HI` Graphics) / `(ID, 0x01020001)` (`_LO`), `(crc32("<ID>_vehiclesound"), 0)` (`_HI`), `(crc32("<ID>_competitorsound"), 0)` (`_HI/_LO`), `(ID, 0x01000000)` (`VehicleComponent`), `(ID, 0x01000002)` (`RaceCarPhysicalDefinition`).
2. **Zero Global & Intra-Car Collisions**: Upward-closed DAG re-hashing across all `209` `VEH_*.BNDL` files (`SAME_RID_DIFF_DATA = 0`, `HI-vs-LO = 0`), plus McLaren `0x501` 7-digit ASCII decimal references to `0x0b3` spoiler clips (prevents the `0x007475ED` crash at 120 mph).
3. **Strict 64-bit Ascending Sort** inside groups `0, 256, 512, 768` (`g_viols = 0`).
4. **Contiguous `sec0` & `sec1` Packing** (`off0_bw = 0, off1_bw = 0, gaps = 0`).
5. **Zero-Shift Section Boundaries** (`delta = 0`, `zlib` level 9 + zero padding).

## 4. Custom UI Map Pin Chain (`POIDisplayScript` `32 → 33`)

To avoid overwriting EA's official `NFS Heroes` pin (`2211118`), `scripts/apply_exp17_red_pin_and_yards.py` clones a 3-resource chain into the 5 `UIScreen` bundles (`371621, 2173025, 371670, 371678, 604153`):

- `2211199` (`0x21bd7f`, `rt=0x1`, `32×32 DXT5`, `1024 B`): `18×12` centered crimson red `KR` (`RGB565 = 0xE8C3` ≈ `#E81818`).
- `2241192` (`0x2232a8`, `rt=0x15`, `512 B`): texture container referencing `2211199`.
- `2241199` (`0x2232af`, `rt=0x15`, `416 B`): widget definition (`WidgetID = 2241205 / 0x002232B5`) referencing `2241192`.

The root entry's `POIDisplayScript` 8-byte import-slot array (`count = 32`) is relocated to `io_r` (immediately before the import table), padded to `0x110 B`, expanded to `count = 33`, and appended with one import entry for `2241199`—avoiding any offset shift inside compiled UI blocks.

## 5. Known Limitations & Edge Cases

- **Target binary version**: Addresses in `KR_JackspotLimitFix.c` are verified for EA PC `v1.5.0.0` (`NFS13.exe` timestamp `0x512cfdc3`) only. Other builds will safely abort during Phase 1 verification.
- **ReShade + `dinput8.dll` startup race**: Running ReShade as `dxgi.dll` with EA App overlay (`IGO32.dll`) deadlocks at ~39 MB. Renaming ReShade to `d3d11.dll` resolves the common deadlock, though an occasional startup race can still happen (kill hung `NFS13.exe` and relaunch). Setting `DontLoadFromDllMain=1` in `scripts/global.ini` triggers a `BEX 0xc0000005` crash on this game and must remain `0`.
- **Speedwall string display**: Online/cached Speedwall popups can display `Unknown vehicle 1085448` for custom cut-slot IDs; this does not affect driving, EasyDrive, races, or stability.
- **Sanitized placeholders**: Scripts use `<GAME_DIR>` and `<BACKUPS_DIR>` placeholders and require a local clean backup before execution.
- **11 remaining cut slots**: `122816, 122818, 122819, 122821, 122822, 122824, 122827, 122828, 122829, 122830, 392322` are unused and available for future add-ons (up to 286 total Jackspots with the `+0x4000` expansion).
