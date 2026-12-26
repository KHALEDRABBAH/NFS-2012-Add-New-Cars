# NFS Most Wanted (2012) — True Add-On Cars Reverse Engineering

![Status](https://img.shields.io/badge/Status-6%20True%20Add--On%20Cars%20Driving%20In--Game-success)
![Zero Replacement](https://img.shields.io/badge/EA%20Vanilla%20%2B%20DLC%20Cars-93%2F93%20Untouched-blue)
![Engine](https://img.shields.io/badge/Engine-Criterion%20Chameleon%20(BND2%20%2F%20GeneSys)-orange)
![Platform](https://img.shields.io/badge/Target-PC%20v1.5.0.0%20(PE32%20x86%2C%20DX11)-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

> **Adding brand-new standalone vehicles (*true add-ons — zero replacement!*) into _Need for Speed: Most Wanted (2012)_ by reverse-engineering Criterion's `BND2` container format, `GeneSys` schemas, 5-Root vehicle graph, `HandlingBehaviour` physics, `UI\LANGUAGE\0001.BNDL`, `GAMEPLAY.BNDL`, and `HAWAII\TRIGGERS.BNDL` spatial grids.**

> [!NOTE]
> **Legal & Clean-Room Notice:** This repository contains **only** original reverse-engineering documentation, binary format specifications, Python tooling, and custom user-created emblem art (`assets/kr_32x32.png`). **Zero** copyrighted EA/Criterion game assets (`.BNDL`, `.exe`, `.dll`, `.SPS`, saves, or dumps) are included. You must own a legitimate copy of *Need for Speed: Most Wanted (2012)* (`v1.5.0.0`) to use these tools.

---

## 🏆 Proven In-Game Results

All **6 downloaded community car mods** were injected into the **6 unused/cut vehicle slots** inside `VEHICLES/VEHICLELIST.BNDL` with **0/93 EA vanilla & DLC cars replaced or modified**, **0/99 global `ResourceID` collisions**, real HUD names, **8 playable races + unlockable mods per car**, and **unique real-world stats & `HandlingBehaviour` driving physics**:

| Add-On Car (Cut Slot ID) | Brand | Year | HP | Top Speed (Stock / Pro / NOS) | 0–60 | Unique `HandlingBehaviour` RID | EasyDrive Bars (`Acc/Spd/Ctrl/Wt/Off/Tgh`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Lamborghini Revuelto** (`1085448`) | LAMBORGHINI | 2024 | 1001 | 225 / 242 / 268 mph | 2.5s | `0x86d75798` | `9.1 / 8.6 / 8.2 / 4.9 / 2.5 / 4.4` |
| **Koenigsegg Agera RS** (`1097663`) | KOENIGSEGG | 2017 | 1341 | 268 / 278 / 292 mph | 2.6s | `0xb1f4892d` | `9.3 / 10.0 / 8.0 / 4.1 / 1.5 / 3.8` |
| **McLaren P1** (`1160687`) | MCLAREN | 2013 | 903 | 218 / 238 / 262 mph | 2.7s | `0x71c5160d` | `8.9 / 8.4 / 9.4 / 4.2 / 1.8 / 3.9` |
| **Ferrari 296 GTB** (`1097968`) | FERRARI | 2022 | 819 | 208 / 226 / 252 mph | 2.7s | `0x3ff1f11d` | `8.5 / 7.9 / 9.1 / 4.0 / 2.2 / 3.5` |
| **Nissan GT-R Nismo** (`1085089`) | NISSAN | 2024 | 600 | 206 / 222 / 246 mph | 2.5s | `0x384324d7` | `8.8 / 7.5 / 8.6 / 5.4 / 5.8 / 5.2` |
| **Toyota Supra** (`1644846`) | TOYOTA | 2020 | 480 | 182 / 205 / 232 mph | 3.5s | `0x832a27c5` | `7.4 / 6.8 / 8.4 / 3.8 / 3.6 / 4.2` |

### Visual Proof

| Lamborghini Revuelto (`1085448`) — Real HUD Name | 8 Playable Races & Unlockable Mods (`GP[158]`) |
| :---: | :---: |
| ![Lamborghini Revuelto HUD](assets/screenshots/revuelto_hud.jpg) | ![Revuelto Races](assets/screenshots/revuelto_races.jpg) |

| Koenigsegg Agera RS (`1097663`) @ 267 KM/H | McLaren P1 (`1160687`) — 120 MPH Spoiler Bug Fixed |
| :---: | :---: |
| ![Agera RS](assets/screenshots/agera_rs_267kmh.jpg) | ![McLaren P1](assets/screenshots/mclaren_p1_192kmh.jpg) |

| Toyota Supra (`1644846`) @ 202 KM/H | ReShade Vivid (0.002s Load, Test C Asphalt Proof) |
| :---: | :---: |
| ![Toyota Supra](assets/screenshots/toyota_supra_202kmh.jpg) | ![ReShade Test C](assets/screenshots/reshade_vivid_testc.jpg) |

<p align="center">
  <img src="assets/kr_preview_red.png" width="96" alt="Custom KR Pack Badge Preview" />
  <br />
  <em>Custom 32×32 RGBA8888 white-on-transparent <strong>KR</strong> pack emblem built for <code>UI/IMAGES/STREAMED/2092095.BNDL</code> (<code>KR ADD-ON PACK</code>)</em>
</p>

---

## 🧠 The 5 Mandatory Engine Rules (Proven on 93/93 EA Cars)

Every `VEH_<ID>_HI/LO.BNDL` bundle in NFS MW 2012 must satisfy **all 5 invariants simultaneously**:

1. **5 Unimported Roots (exact match on 93/93 vanilla + DLC cars):**
   - `GRAPHICS` (`0x106`): `(VehicleID, 0x01010001)` in `_HI` / `(VehicleID, 0x01020001)` in `_LO`
   - `SOUND` (`0x207` player): `(crc32("<VehicleID>_vehiclesound"), 0x0)` in `_HI` *(forgetting this causes Null Pointer crash `0x0059435E` inside `EngineSound2`!)*
   - `SOUND` (`0x207` AI): `(crc32("<VehicleID>_competitorsound"), 0x0)` in `_HI` & `_LO`
   - `PHYSICS` (`0x15`): `(VehicleID, 0x01000000)` (`Genesys.Gen.VehicleComponent`)
   - `PHYSICS` (`0x15`): `(VehicleID, 0x01000002)` (`Genesys.Gen.RaceCarPhysicalDefinition`)
2. **Zero Global `ResourceManager` RAM Collisions (`SAME_RID_DIFF_DATA = 0`):**
   - Upward-closed DAG re-hashing of every colliding resource (`0x001`, `0x002`, `0x005`, `0x051`, `0x0b2`, `0x0b3`, `0x501`, `0x015`) including `HandlingBehaviour`!
   - **Critical trap discovered in Exp #10 (`0x007475ED` @ 193 km/h / 120 mph):** McLaren MP4-12C's `0x501` active-spoiler state machine stores `0x0b3` clip RIDs as **7-digit ASCII decimal strings** (`"1478706"`, `"1478708"`, `"1478710"`). They must be renamed to matching 7-digit decimal RIDs (`8169032`, `8169034`, `8169036`) + updated in-place!
3. **Strict 64-bit Ascending Sort Inside All 4 Sub-Bundle Groups (`0, 256, 512, 768`):**
   - Sorted by `(rid_hi << 32) | rid_lo` for binary search (`bsearch`). Failure causes `0x0059435E`.
4. **Contiguous `sec0` & `sec1` Packing (`off0_bw = 0, off1_bw = 0, gaps = 0`):**
   - Data streams inside `sec0`/`sec1` must appear in the exact same order as the sorted entry table. Failure crashes the streaming loader at `0x00AD2AB1`.
5. **Zero-Shift Section Boundaries (`delta = 0`):**
   - Re-compress with `zlib` level 9 and pad slack with zeros so `sec1`, `sec2`, and total bundle file size stay unchanged.

---

## 🔬 The Story: Exp #0 → Exp #12 (`Test A / B / C / D`)

Full chronological details live in [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md). Highlights of the journey:

- **Exp #0–#4:** Solved `NFS13HighRate.asi` ↔ `MW2012_ModMenu.asi` tick-hook conflict, built relocation-safe `GAMEPLAY.BNDL` vault patchers, avoided Jackspot/Name PK duplication infinite hangs, discovered `delta = 0` eliminating GPU Render Thread crash `0x006d2a8d`.
- **Exp #5–#8:** Discovered BND2 Block 5 64-bit sort invariant (`VEH_2076524` vs `VEH_2255901` diff), contiguous `sec0` rule (`0x00AD2AB1`), and `Entry[220]` `PaintPackGroup`. Reverse-engineered all 702 `GeneSys` classes (`0x14`) and cracked `crc32("<ID>_vehiclesound")` / `crc32("<ID>_competitorsound")`!
- **Exp #9:** `1085448` spawned (`0.5 KM → 0.0 KM`) with **zero crash** (`0x0059435E` defeated!), revealing global RAM `ResourceID` collision with Aventador (`392074`).
- **Exp #10 (Breakthrough!):** Built `build_all_6_addons_v2.py` → **all 6 add-on cars** built with `0/99` collisions. Revuelto, Agera RS (`267 KM/H`), and McLaren P1 (`192 KM/H`) drove in Fairhaven as true add-ons! Diagnosed McLaren P1's `120 MPH` spoiler crash (`0x007475ED`).
- **Exp #11 (3-Min Zero-Crash Ecosystem):** Fixed McLaren P1 spoiler `0x501` ↔ `0x0b3`, localized real car & brand names (`FERRARI`, `TOYOTA`) in `UI/LANGUAGE/0001.BNDL`, added **8 playable races + unlockable mods per car** in `GP[158]`.
- **Exp #12 (`KR Edition` + Binary Search Isolation):**
  - Added unique real-world stats/bars/years (`VEHICLELIST.BNDL`), real distinct `HandlingBehaviour` physics (`VEH_*_HI/LO.BNDL`), missing `GP[95]` `Rollout` rows (`GT-R Nismo` & `Toyota Supra`), custom `KR` pack badge (`UI/IMAGES/STREAMED/2092095.BNDL` + `GP[53]` `Pack[5]`), 54 sorted triggers in `HAWAII/TRIGGERS.BNDL` (`437,680 B` 100.000% byte-exact round-trip!), and 18 `CarSwapSpot` entries in `GP[138]` (`183 → 201`).
  - Hit deterministic crash **`0x00cbd2c2`** (`RVA 0x008bd2c2`, doubly-linked free-list unlink inside **`"Gameplay"` heap `0x010fdba8` at exact offset `base + 0x605b8`** with `EAX=0x00fdb4c8`, `ECX=0xcdcdcdcd`, `EDI=0x30`) + under-map spawn.
  - **Surgical Binary Search (`Test A / B / C`):**

| Test | `TRIGGERS.BNDL` | `GP[138]` (`CarSwapSpot`) | `GP[53]` (`GamePack`) | Unique Physics / Stats / `GP[95]` / `GP[158]` / `GP[279]` | Result |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Exp #12 Full`** | `6458` | `201` (`+18`) | `6` (`+Pack[5]`) | ✅ Active | ❌ Void fall + Crash `0x00cbd2c2` (`Gameplay+0x605b8`) |
| **`Test A`** | `6404` (orig) | `183` (orig) | `5` (orig) | ✅ Active | ✅ **9 min clean, 0 crashes!** (not in EasyDrive) |
| **`Test B`** | `6458` | `201` (`+18`) | `5` (orig) | ✅ Active | ❌ Void fall + Crash `0x00cbd2c2` (`Gameplay+0x605b8`) |
| **`Test C`** | **`6458`** | **`183` (orig)** | `5` (orig) | ✅ Active | ✅ **On asphalt, 0 crashes!** (not in EasyDrive) |
| **`Test D`** | `6458` | **`184` (`+1` Revuelto)** | `5` (orig) | ✅ Active | ⏳ *Ready for testing (tests if `183` is a hardcoded array cap)* |

  - **Conclusion:** `HAWAII/TRIGGERS.BNDL` (`6404 → 6458`), unique `HandlingBehaviour` physics, unique `VEHICLELIST.BNDL` stats/bars, `GP[95]`, `GP[158]`, and `GP[279]` are **all 100% crash-free**. The sole trigger of `0x00cbd2c2` is **`GP[138]` (`CarSwapSpot` > 183)**.

---

## 🧭 Open Frontier / Next Steps

1. **Finish `Test D` (`GP[138]: 183 → 184`)** to determine whether `183` (`61 × 3`) is a hardcoded runtime array limit in `NFS13.exe`'s `"Gameplay"` heap (`0x010fdba8`) or caused by a specific entry/per-car count.
2. **Solve EasyDrive (`CHANGE CAR`) Listing** for all 6 add-ons without replacing any of EA's 93 cars (either via fixing the `GP[138]` cap / allocator hook in ASI or alternate `JackspotScript` hook).
3. **Restore Custom Red `KR` Badge (`2092095.BNDL`)** safely via `GP[53]` (`Pack[5]`) once `GP[138]` is resolved.

---

## 📂 Repository Structure

- [`docs/NFS_MW2012_Architecture_and_DB_Design.md`](docs/NFS_MW2012_Architecture_and_DB_Design.md) — Full BND2 format spec, ER database diagram, `VEHICLELIST` 112-byte schema, `GAMEPLAY.BNDL` tables (`GP[53/95/138/158/220/279]`), `HAWAII/TRIGGERS.BNDL` spatial grid, `HandlingBehaviour` physics offsets, and `ImageStreamer` badge pipeline.
- [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md) — Complete chronological lab log (`Exp #0` → `Exp #12` + `Test A/B/C/D`).
- [`scripts/`](scripts/) — Main Python builders & isolation test scripts (paths sanitized to `<GAME_DIR>`, `<BACKUPS_DIR>`, `<USER_SAVE_DIR>`).
- [`research/`](research/) — Read-only RE, verification, spatial-grid, and crash-dump analysis scripts.
- [`assets/`](assets/) — Custom `KR` badge (`kr_32x32.png`, `kr_preview_red.png`) and verified in-game screenshots.

---

## 🇪🇬 ملخص سريع بالعربي

المشروع ده بيوثّق رحلة هندسة عكسية كاملة للعبة **Need for Speed: Most Wanted (2012)** عشان نضيف **6 عربيات جديدة كـ True Add-on (بدون استبدال ولا عربية من الـ 93 عربية الرسمية بتاعة EA!)**:
- ✅ **الـ 6 عربيات شغالة فعلياً داخل Fairhaven** بمجسمات 3D كاملة، **صفر تصادم (`0/99`)**، أسماء وماركات حقيقية (`FERRARI` و `TOYOTA`)، **8 سباقات + تطويرات لكل عربية**، ومواصفات وفيزياء قيادة (`HandlingBehaviour`) مستقلة لكل عربية!
- ✅ تم إصلاح كراش الجناح المتحرك للـ **McLaren P1** عند `193 km/h` (`0x501 ↔ 0x0b3`)، وكراش `EngineSound2` (`0x0059435E`)، وكراش التحميل (`0x00AD2AB1`)، ومشكلة تهنيج شيدرات `NewLook` (التحول لـ ReShade بـ `0.002s` تحميل) والكاميرا الأصلية.
- ✅ تم عزل سبب كراش **`0x00cbd2c2`** بالبحث الثنائي (`Test A / B / C`) وتحديد إنه محصور حصرياً في **`GP[138]` (`CarSwapSpot > 183`)** بينما `TRIGGERS.BNDL` (`6458`) وباقي كل الأنظمة سليمة 100%.
- ⏳ الخطوة الجاية: اختبار **`Test D`** (`183 → 184`) وتخطي قيد `EASYDRIVE → CHANGE CAR` مع تفعيل شارة **`KR`** الحمراء المخصصة (`2092095.BNDL`).
