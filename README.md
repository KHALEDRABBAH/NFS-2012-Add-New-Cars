# NFS Most Wanted (2012) — True Add-On Cars Reverse Engineering

![Status](https://img.shields.io/badge/Status-WORLD--FIRST%20201%20Jackspots%20Live%20In--Game!-brightgreen)
![Zero Replacement](https://img.shields.io/badge/EA%20Vanilla%20%2B%20DLC%20Cars-93%2F93%20Untouched-blue)
![Runtime Fix](https://img.shields.io/badge/ASI%20Fix-KR__JackspotLimitFix.c%20(226%2F226%20sites)-red)
![Engine](https://img.shields.io/badge/Engine-Criterion%20Chameleon%20(BND2%20%2F%20GeneSys)-orange)
![Platform](https://img.shields.io/badge/Target-PC%20v1.5.0.0%20(PE32%20x86%2C%20DX11)-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

> **WORLD-FIRST BREAKTHROUGH: Adding 6 brand-new standalone vehicles (*true add-ons — zero replacement!*) into _Need for Speed: Most Wanted (2012)_ with full `EASYDRIVE → CHANGE CAR` support, 18 open-road Fairhaven Jackspots (`201` total = `183` EA + `18` add-ons) visible on the Full Map & Minimap, working `JUMP TO CAR` / `PRESS Y TO DRIVE CAR`, 8 playable races + unlockable mods per car, unique `HandlingBehaviour` physics, and 0 crashes!**

> [!NOTE]
> **Legal & Clean-Room Notice:** This repository contains **only** original reverse-engineering documentation, binary format specifications, clean-room open-source C/Python tooling (`asi/KR_JackspotLimitFix.c`, `scripts/`, `research/`), and custom user-created emblem art (`assets/kr_32x32.png`). **Zero** copyrighted EA/Criterion game assets (`.BNDL`, `.exe`, `.dll`, `.asi`, `.SPS`, saves, or dumps) are included, and `NFS13.exe` is **never** modified on disk. You must own a legitimate copy of *Need for Speed: Most Wanted (2012)* (`v1.5.0.0`) to use these tools.

---

## 🏆 Proven In-Game Breakthrough (All 6 Add-On Cars + 201 Jackspots)

All **6 downloaded community car mods** are injected into the **6 unused/cut vehicle slots** inside `VEHICLES/VEHICLELIST.BNDL` alongside all **93/93 untouched EA vanilla & DLC cars**, with **0/99 global `ResourceID` collisions**, **8 playable races + unlockable mods per car**, **unique real-world stats & `HandlingBehaviour` driving physics**, **3 distinct Fairhaven districts per car**, and **full Full-Map + EasyDrive integration**:

| Add-On Car (Cut Slot ID) | Brand | Year | HP | Top Speed (Stock / Pro / NOS) | Unique `HandlingBehaviour` RID | 3 Distinct Open-Road Fairhaven Districts (`S3 0x10204`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Lamborghini Revuelto** (`1085448`) | LAMBORGHINI | 2024 | 1001 | 225 / 242 / 268 mph | `0x86d75798` | `MCCLANE` • `HUGHES PARK` • `BELTWAY CENTRAL` |
| **Koenigsegg Agera RS** (`1097663`) | KOENIGSEGG | 2017 | 1341 | 268 / 278 / 292 mph | `0xb1f4892d` | `HUGHES PARK` • `MCCLANE` • `BELTWAY EAST` |
| **McLaren P1** (`1160687`) | MCLAREN | 2013 | 903 | 218 / 238 / 262 mph | `0x71c5160d` | `MCCLANE` • `BELTWAY CENTRAL` • `HUGHES PARK` |
| **Ferrari 296 GTB** (`1097968`) | FERRARI | 2022 | 819 | 208 / 226 / 252 mph | `0x3ff1f11d` | `HUGHES PARK` • `BURNETT PLACE DOWNTOWN` • `MCCLANE` |
| **Nissan GT-R Nismo** (`1085089`) | NISSAN | 2024 | 600 | 206 / 222 / 246 mph | `0x384324d7` | `MCCLANE` • `DOWNTOWN` • `BELTWAY WEST` |
| **Toyota Supra** (`1644846`) | TOYOTA | 2020 | 480 | 182 / 205 / 232 mph | `0x832a27c5` | `BELTWAY CENTRAL` • `FAIRHAVEN CENTRAL` • `BURNETT PLACE DOWNTOWN` |

### Visual Proof

| **EasyDrive `KR` White Badge** (Right Below Untouched EA `Diablo SV`!) | **3D `McLaren P1` + Logo + `Lamborghini Revuelto`** (Open Street!) |
| :---: | :---: |
| ![KR White Badge in EasyDrive](assets/screenshots/kr_white_badge_easydrive.jpg) | ![McLaren P1 and Revuelto 3D](assets/screenshots/mclaren_p1_revuelto_3d_open_road.jpg) |

| `EASYDRIVE → CHANGE CAR`: Lamborghini Revuelto + Unique Green Bars | `EASYDRIVE`: All 3 Jackspot Slots Live (`201` Total!) |
| :---: | :---: |
| ![Revuelto EasyDrive](assets/screenshots/revuelto_easydrive_change_car.jpg) | ![Revuelto 3 Jackspots](assets/screenshots/revuelto_jackspots_3slots.jpg) |

| Full Map (`MAP → JACK SPOTS`): All 18 Add-On Jackspots Live (`0x2003c` + `0x008176CF` Hook) | In-World Swap & Milestone: `McLaren P1` (`CARS DRIVEN 10/11`) |
| :---: | :---: |
| ![Full Map Live](assets/screenshots/full_map_jackspots_live.jpg) | ![McLaren P1 Milestone](assets/screenshots/mclaren_p1_driven_milestone.jpg) |

| Lamborghini Revuelto (`1085448`) — Real HUD Name | 8 Playable Races & Unlockable Mods (`GP[158]`) |
| :---: | :---: |
| ![Lamborghini Revuelto HUD](assets/screenshots/revuelto_hud.jpg) | ![Revuelto Races](assets/screenshots/revuelto_races.jpg) |

| Koenigsegg Agera RS (`1097663`) @ 267 KM/H | Toyota Supra (`1644846`) Open-Road Fairhaven Swap |
| :---: | :---: |
| ![Agera RS](assets/screenshots/agera_rs_267kmh.jpg) | ![Toyota Supra Swap](assets/screenshots/supra_open_road_swap.jpg) |

---

## 🔥 The 3 World-First Runtime & Engine Discoveries

### 1. Defeating the Hardcoded 185-Slot Jackspot Limit (`asi/KR_JackspotLimitFix.c`)
- Live disassembly of decrypted `NFS13.exe` (`v1.5.0.0`) revealed why adding >1 Jackspot to `GP[138]` (`CarSwapSpot`) always crashed inside `"Gameplay"` heap (`0x00cbd2c2`, `0x00775ce3`):
  - **`HSMBehaviourCarSwapLogic`** (`vtable = 0x00fdb4c8`, allocated at `0x0077f79c` with `sizeof = 0x74D0`) embeds a **fixed inline array `SpotEntry m_spots[185]`** (stride `0xA0 = 160 B`, offsets `+0x50..+0x73EF`), immediately followed by `m_spotCount (+0x73F0)` and trailing fields (`+0x7400..+0x74CC`).
  - Vanilla + 4 EA DLCs = `183` real Jackspots + `1` sentinel = `184` slots (**only 1 free slot left!**). Adding 18 Jackspots (`201 + 1 = 202`) overflowed `0x74D0` by **2,720 bytes**, corrupting the `"Gameplay"` heap free-list!
- **Open-Source Solution ([`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c)):**
  - Atomically verifies **all `226/226`** exact `HSMBehaviourCarSwapLogic` immediates/displacements (`0x73A0`, `0x73F0..0x74D0`) in RAM after EA DRM decryption, then shifts every single one by **`+0x4000`** (`sizeof: 0x74D0 → 0xB4D0`).
  - Unlocks up to **286 real Jackspots (`+103` new Jackspots = 34 true add-on cars × 3!)** with **zero edits to `NFS13.exe` on disk**.
  - Verified live: `OK: 226/226 verified & patched`, `HSMBehaviourCarSwapLogic @ 0x18a4ca40`, `sz=0xB4D8`, **`m_realCount = 201`**, **`m_spotCount = 202`**, **0 crashes**.

#### Compiling `KR_JackspotLimitFix.asi` (TinyCC 32-bit or MSVC x86)
```powershell
# Using portable 32-bit TinyCC (tcc-0.9.27-win32):
tcc.exe -shared -o "<GAME_DIR>\scripts\KR_JackspotLimitFix.asi" asi\KR_JackspotLimitFix.c -lkernel32 -luser32
```

### 2. Full Map (`0x008176CF`) + White `KR` EasyDrive Badge (`2092095.BNDL` `"DLC5"`)
- Inspecting all **183/183** vanilla+DLC EA Jackspots proved that **100%** use `w[8] = 0x2003c` (changing `w[8]` to `0x2004e` reveals pins on the Full Map but **breaks 3D parked car spawning**!).
- Furthermore, setting `Pack[5].Release = 5` crashes at `0x006F32E1` (`imul eax, eax, 0xf4` into a 5-slot stack array).
- **Clean In-Memory Solution in [`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) (zero EA DLC1–4 edits!):**
  - Keep `w[8] = 0x2003c` (90° rotated, EA-exact dims) and `Pack[5].w[10] = 0x10004` (`Release = 4`).
  - **5 EasyDrive/HUD Badge Hooks** (`0x007037C8`, `0x007EFC62`, `0x007EFF82`, `0x007F017E`, `0x007F0469`): pass `5` (`"DLC5"` → **`2092095.BNDL` crisp white `KR`**) **only** when `PackID == 2199999` (`0x002191BF`).
  - **LiveMapManager + Map Pin Hooks** (`0x008176CF`, `0x006FFCAD`): returns `IsDLC = 0` **only** for `PackID == 2199999` (so all **18 add-on `0x2003c` Jackspots** appear on Full Map & Minimap AND spawn 3D parked cars!), and returns custom white **`KR` Map Pin `WidgetID = 2241205`** (`0x002232B5` → `2241199 → 2241192 → 2211199` `32×32 DXT5`, cloned into all 5 `UIScreen` bundles with `POIDisplayScript` expanded `32 → 33`, zero edits to EA's `2211118`!).

### 3. Open `Auto Repair` Placement (`0x20034`, `+5.5m` Curb Offset) + ReShade `d3d11.dll` Fix
- **Open Sunlit Lots (Zero `0x1f` Traps):** Criterion's `0x1f` Freeburn markers can sit behind `RESTRICTED AREA` gates, inside construction pipes (`ONSLOW CONSTRUCTION`), or dark tunnels. Sourcing coordinates from **`0x20034` Auto Repair forecourts** (`sy >= 6.7m`, `car_y = py - sy/2 + 1.15`) with a **`+5.5m` sideways curb offset** (`px + uz * 5.5, pz - ux * 5.5`) places cars cleanly on open sunlit concrete away from the double yellow line (`≥ 33m` from any EA car, `≥ 140m` apart).
- **14/14 Language Files (`0001..0014.BNDL`):** All 9 custom strings (`KR ADD-ON PACK`, 6 car names, `FERRARI`, `TOYOTA`) are patched identically across all 14 language bundles using UTF-16LE `(byte_offset, char_length)` pairs with `0` EA string collisions.
- **Exact UTF-16LE District Decoding:** `UI/LANGUAGE/0001.BNDL` stores `(byte_offset, char_length)` **8-byte pairs** at `off_off` (`49744`). Filtering by the **decoded UTF-16LE display name** guarantees every add-on car has **3 genuinely different Fairhaven districts** in EasyDrive.
- **ReShade + EA App Overlay Deadlock Fix:** Running ReShade as `dxgi.dll` alongside Ultimate ASI Loader (`dinput8.dll`) and EA App In-Game Overlay (`IGO32.dll`) triggers a Windows Loader Lock deadlock at `~39 MB` (`ReShade.log` stops at `Installing delayed hooks for dinput8.dll`). Renaming ReShade from `dxgi.dll` → **`d3d11.dll`** eliminates the deadlock 100%!

---

## 🧠 The 5 Mandatory `VEH_*_HI/LO.BNDL` Invariants (Proven on 93/93 EA Cars)

1. **5 Unimported Roots:** `(ID, 0x01010001)` (`_HI` Graphics) / `(ID, 0x01020001)` (`_LO`), `(crc32("<ID>_vehiclesound"), 0)` (`_HI`), `(crc32("<ID>_competitorsound"), 0)` (`_HI/_LO`), `(ID, 0x01000000)` (`VehicleComponent`), `(ID, 0x01000002)` (`RaceCarPhysicalDefinition`).
2. **Zero Global `ResourceManager` RAM Collisions (`SAME_RID_DIFF_DATA = 0`, `HI-vs-LO = 0`):** Upward-closed DAG re-hashing of every colliding resource across all **209 `VEH_*.BNDL` files** (including intra-car `_HI` vs `_LO` conflicts like `0x51` Renderables and `0x1`/`0x2` Material/Texture chains!), plus McLaren `0x501` 7-digit ASCII decimal string references to `0x0b3` spoiler clips (`0x007475ED` @ 120 mph).
3. **Strict 64-bit Ascending Sort Inside All 4 Sub-Bundle Groups (`0, 256, 512, 768`)** (`g_viols = 0`).
4. **Contiguous `sec0` & `sec1` Packing** (`off0_bw = 0, off1_bw = 0, gaps = 0`, prevents `0x00AD2AB1`).
5. **Zero-Shift Section Boundaries (`delta = 0`)** (`zlib` level 9 + zero padding, prevents `0x006d2a8d`).

---

## 📂 Repository Structure

- [`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) — Clean-room C runtime ASI patcher (`226/226` verified sites, expands `HSMBehaviourCarSwapLogic` `0x74D0 → 0xB4D0` for up to 286 Jackspots).
- [`docs/NFS_MW2012_Architecture_and_DB_Design.md`](docs/NFS_MW2012_Architecture_and_DB_Design.md) — Complete BND2 spec, ER diagram, `GAMEPLAY.BNDL` tables, `TRIGGERS.BNDL` `S3` + spatial grid, `HSMBehaviourCarSwapLogic` & `LiveMapManager` memory layouts.
- [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md) — Complete chronological lab log (`Exp #0` → `Exp #14e` World-First Breakthrough).
- [`scripts/`](scripts/) — Sanitized Python builders (`build_all_6_addons_v2.py`, `apply_exp11_full_ecosystem.py`, `apply_exp12_kr_edition.py`, `apply_exp13_all6_kr.py`, `apply_exp14c_ui_kr_badge_all28.py`, `apply_exp14e_full_map_and_s3_open_roads.py`, `apply_exp15b_open_repairs.py`).
- [`research/`](research/) — Read-only RE, verification, spatial-grid, and crash-dump analysis scripts.
- [`assets/`](assets/) — Custom `KR` badge (`kr_32x32.png`, `kr_preview_red.png`) and verified in-game screenshots.

---

## 🇪🇬 ملخص سريع بالعربي

المشروع ده بيوثّق **إنجاز هندسي أول من نوعه في تاريخ لعبة Need for Speed: Most Wanted (2012)**: إضافة **6 عربيات جديدة كـ True Add-on (بدون استبدال ولا عربية من الـ 93 عربية الرسمية بتاعة EA!)** شغالة بالكامل كأنها DLC رسمي:
- ✅ **كسر قيد الـ 185 Jackspot الصلب** داخل `HSMBehaviourCarSwapLogic` (`0x74D0 → 0xB4D0`) عبر أداة مفتوحة المصدر [`KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) (`226/226` موقع متحقق في الرام — بدون تعديل `NFS13.exe` على الهارد!) لرفع الحد الأقصى إلى **286 Jackspot (34 عربية إضافية × 3)**.
- ✅ **ظهور الـ 6 عربيات في `EASYDRIVE → CHANGE CAR`** مع **18 موقع Jackspot حقيقي (`201` إجمالي)**، كل عربية في **3 أحياء مختلفة بالاسم الفعلي** على **شوارع أسفلت مفتوحة ومستوية 100%** (`S3 0x10204`) بعيدة `95m–317m` عن أي عربية EA!
- ✅ **ظهور الـ 18 Jackspot على الخريطة الكاملة (`MAP → JACK SPOTS`) والـ Minimap** عبر `LiveMapManager (0x008176CF)` مع إبقاء `w[8] = 0x2003c` (عشان كل العربيات الـ 3D ترسبن تحت اللوجو!) + **أيقونة `KR` البيضاء المخصصة على الخريطة (`0x006FFCAD → 2241205`)** دون لمس أي ملف من أيقونات EA الرسمية (`2211118`).
- ✅ **صفر تعارضات عالمية أو بين `_HI` و `_LO` (`0` من `209` ملف `VEH_*.BNDL`)** + تحديث **14/14 ملف لغة (`0001..0014.BNDL`)** + **18 موقف `Auto Repair` مفتوح بارتفاع `sy ≥ 6.7m`** وإزاحة `+5.5m` للرصيف بعيد عن نص الشارع!
- ✅ **مواصفات وفيزياء قيادة (`HandlingBehaviour`) مستقلة + 8 سباقات وتطويرات لكل عربية + أسماء وماركات حقيقية + حل تعارض `ReShade (d3d11.dll)` مع EA Overlay — وصفر كراش!**
