# NFS Most Wanted (2012) — True Add-On Cars Reverse Engineering

![Status](https://img.shields.io/badge/Status-100%25%20WORKING%20IN--GAME-brightgreen)
![Zero Replacement](https://img.shields.io/badge/EA%20Vanilla%20%2B%20DLC%20Cars-93%2F93%20Untouched-blue)
![Collisions](https://img.shields.io/badge/VEH%20Collisions%20(209%20files)-0%20Global%20%7C%200%20HI--LO-success)
![Languages](https://img.shields.io/badge/Languages-14%2F14%20Synced-informational)
![Runtime Fix](https://img.shields.io/badge/ASI%20Fix-KR__JackspotLimitFix.c%20(6%20Phases)-red)
![Engine](https://img.shields.io/badge/Engine-Criterion%20Chameleon%20(BND2%20%2F%20GeneSys)-orange)
![Platform](https://img.shields.io/badge/Target-PC%20v1.5.0.0%20(PE32%20x86%2C%20DX11)-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

> **WORLD-FIRST BREAKTHROUGH:** Adding **6 brand-new standalone vehicles (*true add-ons — zero replacement!*)** into *Need for Speed: Most Wanted (2012)* alongside all **93/93 untouched EA vanilla & DLC cars** — complete with `EASYDRIVE → CHANGE CAR`, custom **white `KR` EasyDrive badge** (`2092095.BNDL`), custom **small crimson red `KR` Map & Minimap pin** (`2211199` `18×12 DXT5`), **18 true off-road fenced Fairhaven Jackspots** (`201` total = `183` EA + `18` add-ons), **8 playable races + unlockable mods per car**, unique **`HandlingBehaviour`** physics, **14/14 language files**, **0 global & 0 `HI`-vs-`LO` collisions across all 209 `VEH_*.BNDL` files**, and **0 crashes!**

> [!NOTE]
> **Legal & Clean-Room Notice:** This repository contains **only** original reverse-engineering documentation, binary format specifications, clean-room open-source C/Python tooling ([`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c), [`scripts/`](scripts/), [`research/`](research/)), custom user-created emblem art ([`assets/kr_32x32.png`](assets/kr_32x32.png), [`assets/kr_map_pin_red_32x32.png`](assets/kr_map_pin_red_32x32.png)), and in-game proof screenshots. **Zero** copyrighted EA/Criterion game assets (`.BNDL`, `.exe`, `.dll`, `.asi`, `.SPS`, saves, or dumps) are included, and `NFS13.exe` is **never** modified on disk. You must own a legitimate copy of *Need for Speed: Most Wanted (2012)* (`v1.5.0.0`) to use these tools.

---

## Custom `KR ADD-ON PACK` Identity (`2199999`)

<p align="center">
  <img src="assets/kr_badges_showcase.png" alt="KR EasyDrive White Badge vs KR Small Red Map & Minimap Pin" width="720" />
</p>

All **6 downloaded community car mods** are injected into the **6 unused/cut vehicle slots** inside `VEHICLES/VEHICLELIST.BNDL` while keeping **100% of EA's 93 vanilla & DLC cars and badges untouched** (`2092088..2092091`, `2211118`, `2241159`):

| Add-On Car (Cut Slot ID) | Brand | Year | HP | Top Speed (Stock / Pro / NOS) | 0–60 | Unique `HandlingBehaviour` RID | 3 Distinct Off-Road `0x30` Fenced Yard Districts |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Lamborghini Revuelto** (`1085448`) | LAMBORGHINI | 2024 | 1001 | 225 / 242 / 268 mph | 2.5s | `0x86d75798` | `MCCLANE` (`tid=1023623`)* • `CALLAHAN INDUSTRIAL` • `RIPLEY'S POINT` |
| **Koenigsegg Agera RS** (`1097663`) | KOENIGSEGG | 2017 | 1341 | 268 / 278 / 292 mph | 2.6s | `0xb1f4892d` | `MCCLANE` • `RIPLEY'S POINT` • `CALLAHAN INDUSTRIAL` |
| **McLaren P1** (`1160687`) | MCLAREN | 2013 | 903 | 218 / 238 / 262 mph | 2.7s | `0x71c5160d` | `MCCLANE` • `CALLAHAN INDUSTRIAL` • `RIPLEY'S POINT` |
| **Ferrari 296 GTB** (`1097968`) | FERRARI | 2022 | 819 | 208 / 226 / 252 mph | 2.7s | `0x3ff1f11d` | `CALLAHAN INDUSTRIAL` • `MCCLANE` • `DOWNTOWN` |
| **Nissan GT-R Nismo** (`1085089`) | NISSAN | 2024 | 600 | 206 / 222 / 246 mph | 2.5s | `0x384324d7` | `MCCLANE` • `RIPLEY'S POINT` • `CALLAHAN INDUSTRIAL` |
| **Toyota Supra** (`1644846`) | TOYOTA | 2020 | 480 | 182 / 205 / 232 mph | 3.5s | `0x832a27c5` | `RIPLEY'S POINT` • `MCCLANE` • `CALLAHAN INDUSTRIAL` |

*\*`11` additional unused/cut vehicle slots remain documented for future Hypercar add-ons (`122816, 122818, 122819, 122821, 122822, 122824, 122827, 122828, 122829, 122830, 392322`).*

---

## Visual Proof Gallery

| **EasyDrive White `KR` Badge** (Below Untouched EA `Diablo SV`!) | **Nissan GT-R Nismo + Revuelto + `KR` Minimap Pin** |
| :---: | :---: |
| ![KR White Badge in EasyDrive](assets/screenshots/kr_white_badge_easydrive.jpg) | ![GT-R Nismo and Revuelto with KR Minimap Pin](assets/screenshots/gtr_nismo_revuelto_kr_minimap.jpg) |

| **3D `McLaren P1` + Logo + `Lamborghini Revuelto`** | **Off-Road `MCCLANE` Fenced Yard (`tid=1023623`)** |
| :---: | :---: |
| ![McLaren P1 and Revuelto 3D](assets/screenshots/mclaren_p1_revuelto_3d_open_road.jpg) | ![GT-R Nismo inside MCCLANE fenced yard](assets/screenshots/gtr_nismo_mcclane_yard.jpg) |

| `EASYDRIVE → CHANGE CAR`: Unique Performance Bars | `EASYDRIVE`: All 3 Jackspot Slots Live (`201` Total!) |
| :---: | :---: |
| ![Revuelto EasyDrive](assets/screenshots/revuelto_easydrive_change_car.jpg) | ![Revuelto 3 Jackspots](assets/screenshots/revuelto_jackspots_3slots.jpg) |

| Full Map (`MAP → JACK SPOTS`): All 18 Add-On Jackspots Live (`0x2003c` + `0x008176CF`) | In-World Swap & Milestone: `McLaren P1` (`CARS DRIVEN 10/11`) |
| :---: | :---: |
| ![Full Map Live](assets/screenshots/full_map_jackspots_live.jpg) | ![McLaren P1 Milestone](assets/screenshots/mclaren_p1_driven_milestone.jpg) |

| **Koenigsegg Agera RS (`1097663`) @ 267 KM/H** | **Toyota Supra (`1644846`) Open-Road Swap** |
| :---: | :---: |
| ![Agera RS](assets/screenshots/agera_rs_267kmh.jpg) | ![Toyota Supra Swap](assets/screenshots/supra_open_road_swap.jpg) |

| **Lamborghini Revuelto (`1085448`) Real HUD Name** | **8 Playable Races & Unlockable Mods (`GP[158]`)** |
| :---: | :---: |
| ![Lamborghini Revuelto HUD](assets/screenshots/revuelto_hud.jpg) | ![Revuelto Races](assets/screenshots/revuelto_races.jpg) |

---

## Key Reverse-Engineering Breakthroughs

### 1. In-Memory Runtime Engine Expansion ([`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c))
No edits to `NFS13.exe` on disk. After EA DRM finishes unpacking in RAM, the open-source 32-bit ASI atomically verifies every instruction signature before patching:

| Phase | Target VA(s) | Purpose |
| :---: | :--- | :--- |
| **1–2** | `226` verified sites (`0x73A0`, `0x73F0..0x74D0`) | Expands `HSMBehaviourCarSwapLogic` (`sizeof: 0x74D0 → 0xB4D0`, **+0x4000**), defeating EA's hardcoded `m_spots[185]` inline-array limit and unlocking up to **286 real Jackspots (`34` add-on cars × 3)**. Verified live: `m_realCount = 201`, `m_spotCount = 202`. |
| **3** | `0x007037C8`, `0x007EFC62`, `0x007EFF82`, `0x007F017E`, `0x007F0469` | Keeps `Pack[5].w[10] = 0x10004` (`Release = 4` — avoiding the 5-slot stack overflow crash at `0x006F32E1`), while returning `5` (`"DLC5"` → **`2092095.BNDL` white `KR`**) **only** for `PackID == 2199999` (`0x002191BF`). |
| **4a** | `0x008176CF` (`LiveMapManager`) | Keeps all 18 Jackspots at EA's exact `w[8] = 0x2003c` (so **all 3D parked cars spawn!**), while returning `IsDLC = 0` and setting `g_curIsKR = 1` **only** for `PackID == 2199999`. |
| **4b** | `0x008177E7` (`LiveMapManager`) | Clones the `MapMarkerDef` pointer passed to `0x007ED5F0` for KR markers only, overriding `+0x20 / +0x24` → **`0x002232B5`** so the **Full Map (`MAP → JACK SPOTS`)** displays our small crimson red `KR` pin instead of the vanilla white steering wheel. |
| **5** | `0x006FFCAD` (Minimap / HUD resolver) | Returns **`WidgetID = 0x002232B5` (`2241205`)** directly to `out_ptr` for `PackID == 2199999`, rendering the **small red `KR` (`18×12 DXT5`)** on the Minimap while leaving EA DLC1–4 pins (`2241165 / 2211118`) untouched. |

### 2. Custom `UIScreen` Map Pin Cloning (`POIDisplayScript` `32 → 33`)
Instead of replacing EA's official `NFS Heroes` pin (`2211118`), [`scripts/apply_exp17_red_pin_and_yards.py`](scripts/apply_exp17_red_pin_and_yards.py) cleanly clones the full 3-resource chain into all **5 `UIScreen` bundles** (`371621, 2173025, 371670, 371678, 604153`):
- **`2211199` (`0x21bd7f`)**: `32×32 DXT5` (`1024 B`), downscaled **`18×12`** centered crisp crimson red **`KR` (`RGB565 = 0xE8C3` ≈ `#E81818`)**.
- **`2241192` (`0x2232a8`)**: texture container referencing `2211199`.
- **`2241199` (`0x2232af`)**: UI pin widget (`WidgetID = 2241205 / 0x002232B5`) referencing `2241192`.
- Relocates each screen root's `POIDisplayScript` 8-byte widget array to `io_r` (end of blocks, **zero block-offset shifts!**) and expands `count` from **`32 → 33`**.

### 3. True Off-Road Fenced Yard Placement (`0x30` Security Gates vs `0x20034` Road Gates)
- `0x1f` Freeburn markers often sit behind `RESTRICTED AREA` walls, construction pipes, or tunnels.
- `0x20034` Auto Repair boxes turned out to be **drive-through road archways**, placing cars in traffic lanes even with a `+5.5m` curb offset.
- **Final Solution:** Sourced all **18 Jackspots** from **`0x30` Security Gates** bordered by `≥ 5` `0x7` fence posts, stepping **`+10m` perpendicularly into the side further from `S3 (0x10204)` road respawns** (`d_S3 = 18.0m..92.7m` off-road, `d_EA = 48.7m..245.3m` from EA cars, `≥ 100m` apart, **`3/3` distinct English districts per car**).

### 4. Complete Data Integrity & `HI`-vs-`LO` Collision Elimination
- **`scripts/fix_hi_lo_collisions.py`**: Eliminated **all 52 intra-car `_HI`-vs-`_LO` same-`ResourceID` collisions** (`6 × 0x51` Renderables each on Agera RS / P1 / 296 GTB / GT-R Nismo, plus `28` diffs on Toyota Supra including the `0x90904701..0x9090472e` Material/Texture chain and `6 × 0x15` wheel-track/dimension floats synced `_LO → _HI`). Result across **all 209 `VEH_*.BNDL` files**: **`0` global collisions, `0` inter-addon collisions, `0` `HI`-vs-`LO` diffs, `0` dangling import deltas**.
- **`scripts/patch_all_languages.py`**: Synced all **9 custom UTF-16LE strings** across **all 14/14 language files (`0001.BNDL..0014.BNDL`)** with `0` EA string collisions (`12,369/12,369` EA strings byte-exact per bundle).

---

## The 5 Mandatory `VEH_*_HI/LO.BNDL` Invariants

1. **5 Unimported Roots:** `(ID, 0x01010001)` (`_HI` Graphics) / `(ID, 0x01020001)` (`_LO`), `(crc32("<ID>_vehiclesound"), 0)` (`_HI`), `(crc32("<ID>_competitorsound"), 0)` (`_HI/_LO`), `(ID, 0x01000000)` (`VehicleComponent`), `(ID, 0x01000002)` (`RaceCarPhysicalDefinition`).
2. **Zero Global & Intra-Car Collisions (`SAME_RID_DIFF_DATA = 0`, `HI-vs-LO = 0`):** Upward-closed DAG re-hashing across all `209` `VEH_*.BNDL` files (plus McLaren `0x501` 7-digit ASCII decimal string references to `0x0b3` spoiler clips — preventing the `0x007475ED` 120 mph crash!).
3. **Strict 64-bit Ascending Sort Inside All 4 Sub-Bundle Groups (`0, 256, 512, 768`)** (`g_viols = 0`).
4. **Contiguous `sec0` & `sec1` Packing** (`off0_bw = 0, off1_bw = 0, gaps = 0`, prevents `0x00AD2AB1`).
5. **Zero-Shift Section Boundaries (`delta = 0`)** (`zlib level 9` + zero padding, prevents `0x006d2a8d`).

---

## Quick-Start & Reproducibility

> Always back up `VEHICLES/`, `GAMELOGIC/`, `HAWAII/TRIGGERS.BNDL`, `UI/LANGUAGE/`, and `UI/SCREENS2/` before running any script, and replace `<GAME_DIR>` / `<BACKUPS_DIR>` placeholders in the sanitized scripts.

1. **Compile `KR_JackspotLimitFix.asi`** (portable 32-bit TinyCC `tcc-0.9.27-win32` or MSVC x86):
   ```powershell
   tcc.exe -shared -O2 -o "<GAME_DIR>\scripts\KR_JackspotLimitFix.asi" asi\KR_JackspotLimitFix.c -lkernel32 -luser32
   ```
   *(Place `Ultimate ASI Loader` as `dinput8.dll` with `DontLoadFromDllMain=0` in `<GAME_DIR>\scripts\global.ini`; if using ReShade alongside EA App overlay, rename ReShade from `dxgi.dll` → **`d3d11.dll`**.)*
2. **Build the 6 clean zero-collision cars & ecosystem** (in order):
   - `scripts/build_all_6_addons_v2.py` → 12 `VEH_*_HI/LO.BNDL` + `VEHICLELIST.BNDL`
   - `scripts/apply_exp11_full_ecosystem.py` → `0001.BNDL`, McLaren `0x501` spoiler fix, 8 races/car
   - `scripts/apply_exp12_kr_edition.py` + `scripts/apply_exp13_all6_kr.py` → `Pack[5]`, `2092095.BNDL`, independent `HandlingBehaviour`
   - `scripts/apply_exp14c_ui_kr_badge_all28.py` → `"DLC5"` / `2092095` in all 28 `UIImagePalette` bundles
   - `scripts/fix_hi_lo_collisions.py` → eliminate all 52 `HI`-vs-`LO` collisions
   - `scripts/patch_all_languages.py` → sync all 14/14 language bundles
   - `scripts/apply_exp17_red_pin_and_yards.py` → small red `KR` Map Pin (`18×12 DXT5`) in 5 `UIScreen` bundles + 18 true off-road `0x30` fenced yards

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) | Open-source C runtime patcher (6 phases: `226/226` HSM + `5/5` EasyDrive badge + `0x008176CF` + `0x008177E7` + `0x006FFCAD`). |
| [`docs/NFS_MW2012_Architecture_and_DB_Design.md`](docs/NFS_MW2012_Architecture_and_DB_Design.md) | Complete BND2 spec, ER diagram, `GAMEPLAY.BNDL` tables, `TRIGGERS.BNDL` spatial grid, and runtime memory layouts. |
| [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md) | Full chronological lab notebook from `Exp #0` → `Exp #17b`. |
| [`scripts/`](scripts/) | Sanitized Python builders (`build_all_6_addons_v2.py` → `apply_exp17_red_pin_and_yards.py`, `fix_hi_lo_collisions.py`, `patch_all_languages.py`, plus historical `exp12_test*` isolation scripts). |
| [`research/`](research/) | Read-only reverse-engineering, 5-root auditing, spatial-grid verification, and crash-dump analysis scripts. |
| [`assets/`](assets/) | Custom `KR` badges (`kr_badges_showcase.png`, `kr_32x32.png`, `kr_map_pin_red_32x32.png`, `kr_preview_red.png`) and verified in-game screenshots. |

---

## 🇪🇬 ملخص سريع بالعربي

المشروع ده بيوثّق **إنجاز هندسي أول من نوعه في تاريخ لعبة Need for Speed: Most Wanted (2012)**: إضافة **6 عربيات جديدة كـ True Add-on (صفر استبدال من الـ 93 عربية الرسمية بتاعة EA!)** شغالة بالكامل كأنها DLC رسمي:

- ✅ **كسر قيد الـ 185 Jackspot الصلب** داخل `HSMBehaviourCarSwapLogic` (`0x74D0 → 0xB4D0`) عبر [`KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) (`226/226` موقع في الرام — **بدون لمس `NFS13.exe` على الهارد!**) لفتح حتى **286 Jackspot (34 عربية Add-on × 3)**.
- ✅ **هوية بصرية كاملة لحزمة `KR ADD-ON PACK`:** شعار **`KR` الأبيض** في EasyDrive (`2092095.BNDL` عبر 5 هوكات) + أيقونة **`KR` الحمراء الصغيرة (`18×12 DXT5`)** على **الخريطة الكاملة والميني ماب** (`2211199 → 2241192 → 2241199`, `0x006FFCAD` + `0x008177E7`) بدون المساس بأي أيقونة رسمية لـ EA!
- ✅ **18 ساحة جانبية مسوّرة (`0x30` Security Gates)** بعيداً عن نص الطريق (`18m–93m` من الطريق، `48m–245m` من عربيات EA، **`3/3` أحياء مختلفة** لكل عربية)، بما فيها ساحة `MCCLANE` (`tid=1023623`) للـ **Lamborghini Revuelto**.
- ✅ **صفر تعارضات عالمية أو بين `_HI` و `_LO`** عبر كل الـ **`209` ملف `VEH_*.BNDL`** + تحديث **14/14 ملف لغة (`0001..0014.BNDL`)** + **فيزياء قيادة `HandlingBehaviour` مستقلة + 8 سباقات وتطويرات لكل عربية + صفر كراش!**
