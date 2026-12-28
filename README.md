# NFS Most Wanted (2012) — True Add-On Cars

[![Showcase Quality](https://github.com/KHALEDRABBAH/NFS-2012-Add-New-Cars/actions/workflows/showcase-quality.yml/badge.svg)](https://github.com/KHALEDRABBAH/NFS-2012-Add-New-Cars/actions/workflows/showcase-quality.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Target: PC v1.5.0.0](https://img.shields.io/badge/Target-PC%20v1.5.0.0%20(x86%20DX11)-lightgrey)
[![Changelog](https://img.shields.io/badge/Release-v1.0.0-blue)](CHANGELOG.md)

Add **6 standalone community vehicles (*zero replacement*)** to *Need for Speed: Most Wanted (2012)* alongside all **93/93 untouched EA vanilla & DLC cars** — with EasyDrive integration, custom `KR` UI badges and map pins, 18 off-road fenced Fairhaven Jackspots (`201` total), 8 playable races per car, independent driving physics, and an open-source in-memory runtime expander ([`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c)).

<p align="center">
  <img src="assets/hero_banner.png" alt="Split in-game showcase: McLaren P1 and Lamborghini Revuelto on the left, Nissan GT-R Nismo with KR minimap pin on the right" width="100%" />
</p>

> [!NOTE]
> **Clean-Room & Legal Notice:** This repository contains only original reverse-engineering documentation, clean-room C/Python source code, custom `KR` emblem art, and captured proof screenshots. **Zero** copyrighted EA/Criterion assets (`.BNDL`, `.exe`, `.dll`, `.asi`, `.SPS`, saves, or dumps) are included, and `NFS13.exe` is never modified on disk. Requires a legitimate PC `v1.5.0.0` copy.

---

## What It Delivers

- **Zero replacement:** All 6 add-ons occupy unused cut slots in `VEHICLES/VEHICLELIST.BNDL`; all 93 official EA vanilla & DLC cars and badges stay untouched.
- **Hardcoded limit defeated:** [`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) expands `HSMBehaviourCarSwapLogic` in RAM (`0x74D0 → 0xB4D0`, `226/226` verified sites), raising the cap from `185` to **`286` Jackspots**.
- **Custom `KR ADD-ON PACK` (`2199999`) identity:** White `KR` EasyDrive badge (`2092095.BNDL` `"DLC5"`) and small crimson red `KR` Map & Minimap pin (`2211199`, `18×12 DXT5`).
- **True off-road placement:** All 18 Jackspots sit inside `0x30` fenced yards (`18m–93m` off roads, `48m–245m` from EA cars, `3/3` distinct districts per car).
- **Verified data hygiene:** `0` global and `0` `HI`-vs-`LO` collisions across all `209` `VEH_*.BNDL` files, `14/14` language bundles synced (`0001..0014.BNDL`), and `8` playable races + unlockable mods per car.

<p align="center">
  <img src="assets/kr_badges_showcase.png" alt="Side-by-side comparison of the EasyDrive white KR badge (2092095.BNDL) and the small crimson red KR Map and Minimap pin (2211199)" width="680" />
</p>

## The 6 True Add-On Cars

| Car (Cut Slot ID) | Brand | Year | HP | Top Speed (Stock / Pro / NOS) | `HandlingBehaviour` RID | 3 Distinct Off-Road `0x30` Districts |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Lamborghini Revuelto** (`1085448`) | LAMBORGHINI | 2024 | 1001 | 225 / 242 / 268 mph | `0x86d75798` | `MCCLANE` (`tid=1023623`) • `CALLAHAN INDUSTRIAL` • `RIPLEY'S POINT` |
| **Koenigsegg Agera RS** (`1097663`) | KOENIGSEGG | 2017 | 1341 | 268 / 278 / 292 mph | `0xb1f4892d` | `MCCLANE` • `RIPLEY'S POINT` • `CALLAHAN INDUSTRIAL` |
| **McLaren P1** (`1160687`) | MCLAREN | 2013 | 903 | 218 / 238 / 262 mph | `0x71c5160d` | `MCCLANE` • `CALLAHAN INDUSTRIAL` • `RIPLEY'S POINT` |
| **Ferrari 296 GTB** (`1097968`) | FERRARI | 2022 | 819 | 208 / 226 / 252 mph | `0x3ff1f11d` | `CALLAHAN INDUSTRIAL` • `MCCLANE` • `DOWNTOWN` |
| **Nissan GT-R Nismo** (`1085089`) | NISSAN | 2024 | 600 | 206 / 222 / 246 mph | `0x384324d7` | `MCCLANE` • `RIPLEY'S POINT` • `CALLAHAN INDUSTRIAL` |
| **Toyota Supra** (`1644846`) | TOYOTA | 2020 | 480 | 182 / 205 / 232 mph | `0x832a27c5` | `RIPLEY'S POINT` • `MCCLANE` • `CALLAHAN INDUSTRIAL` |

*11 additional unused cut slots remain documented for future add-ons (`122816, 122818, 122819, 122821, 122822, 122824, 122827, 122828, 122829, 122830, 392322`).*

## Proof Gallery

| EasyDrive White `KR` Badge (Below EA `Diablo SV`) | GT-R Nismo + Revuelto + `KR` Minimap Pin |
| :---: | :---: |
| ![EasyDrive menu displaying white KR badge next to Lamborghini Revuelto below EA Diablo SV](assets/screenshots/kr_white_badge_easydrive.jpg) | ![Yellow Nissan GT-R Nismo behind white Lamborghini Revuelto with KR pin on minimap](assets/screenshots/gtr_nismo_revuelto_kr_minimap.jpg) |

| 3D `McLaren P1` + Logo + `Lamborghini Revuelto` | `MCCLANE` Fenced Yard (`tid=1023623`) |
| :---: | :---: |
| ![White 3D McLaren P1 under McLaren logo beside yellow Lamborghini Revuelto](assets/screenshots/mclaren_p1_revuelto_3d_open_road.jpg) | ![Yellow Nissan GT-R Nismo parked inside the open MCCLANE fenced yard](assets/screenshots/gtr_nismo_mcclane_yard.jpg) |

| EasyDrive Change Car (Unique Performance Bars) | Full Map: 18 Add-On Jackspots (`0x2003c` + `0x008176CF`) |
| :---: | :---: |
| ![EasyDrive Change Car menu showing Lamborghini Revuelto with custom performance bars](assets/screenshots/revuelto_easydrive_change_car.jpg) | ![Fairhaven Full Map displaying Jackspot icons across the city](assets/screenshots/full_map_jackspots_live.jpg) |

<details>
<summary>More verified captures (Agera RS, Supra, P1 milestone, 3 Jackspot slots, 8 races)</summary>

| Koenigsegg Agera RS @ 267 km/h | Toyota Supra Open-Road Swap |
| :---: | :---: |
| ![Koenigsegg Agera RS driving at 267 km/h](assets/screenshots/agera_rs_267kmh.jpg) | ![Toyota Supra swapped in on an open Fairhaven road](assets/screenshots/supra_open_road_swap.jpg) |

| McLaren P1 Cars Driven Milestone | Lamborghini Revuelto — 3 Jackspot Slots |
| :---: | :---: |
| ![McLaren P1 triggering Cars Driven milestone](assets/screenshots/mclaren_p1_driven_milestone.jpg) | ![EasyDrive listing three Jackspot locations for Lamborghini Revuelto](assets/screenshots/revuelto_jackspots_3slots.jpg) |

| Lamborghini Revuelto HUD Name | 8 Playable Races & Unlockable Mods |
| :---: | :---: |
| ![Lamborghini Revuelto HUD showing real vehicle name](assets/screenshots/revuelto_hud.jpg) | ![EasyDrive Races menu for Lamborghini Revuelto](assets/screenshots/revuelto_races.jpg) |

</details>

## How It Works

```mermaid
flowchart LR
    B["Offline Python Pipeline\n(5 roots + 0 collisions + 14 languages\n+ 18x12 red KR DXT5 + 0x30 yards)"] --> G["Local Game Bundles\n(EA 93/93 untouched)"]
    A["KR_JackspotLimitFix.asi\n(compiled locally from C)"] --> M["In-Memory Patch\n226/226 HSM (+0x4000)\n+ 5 Badge Hooks\n+ Map/Minimap KR Pin"]
    G --> E["NFS13.exe v1.5.0.0\n(201 Jackspots, 0 crashes)"]
    M --> E
```

For full hook contracts, VAs, byte signatures, BND2 invariants, and ER diagrams, see [`docs/ENGINE_INTERNALS.md`](docs/ENGINE_INTERNALS.md) and [`diagrams/`](diagrams/README.md).

## Quickstart

**Prerequisites:** Legitimate PC `NFS13.exe v1.5.0.0`, Python 3.10+, Ultimate ASI Loader (`dinput8.dll`), and portable 32-bit TinyCC (`tcc-0.9.27-win32`) or MSVC x86. Always back up `VEHICLES/`, `GAMELOGIC/`, `HAWAII/TRIGGERS.BNDL`, `UI/LANGUAGE/`, and `UI/SCREENS2/` first.

1. **Compile the runtime ASI patcher** (keep `DontLoadFromDllMain=0` in `<GAME_DIR>\scripts\global.ini`):
   ```powershell
   tcc.exe -shared -O2 -o "<GAME_DIR>\scripts\KR_JackspotLimitFix.asi" asi\KR_JackspotLimitFix.c -lkernel32 -luser32
   ```
2. **Replace `<GAME_DIR>` / `<BACKUPS_DIR>` placeholders and run the ordered builders:**
   - `scripts/build_all_6_addons_v2.py` — inject 6 cars with 5 valid roots and zero EA collisions.
   - `scripts/apply_exp11_full_ecosystem.py` — real names, McLaren `0x501` spoiler fix, 8 races/car.
   - `scripts/apply_exp12_kr_edition.py` + `scripts/apply_exp13_all6_kr.py` — `Pack[5]`, `2092095.BNDL`, unique `HandlingBehaviour`.
   - `scripts/apply_exp14c_ui_kr_badge_all28.py` — add `"DLC5"` / `2092095` to all 28 `UIImagePalette` bundles.
   - `scripts/fix_hi_lo_collisions.py` — eliminate all 52 `HI`-vs-`LO` collisions.
   - `scripts/patch_all_languages.py` — sync all 14/14 language bundles.
   - `scripts/apply_exp17_red_pin_and_yards.py` — clone `18×12` red `KR` Map Pin into 5 `UIScreen` bundles + place 18 off-road `0x30` fenced yards.
3. **Verify in `scripts/KR_JackspotLimitFix.log`:** all 6 phases report `OK:` (226/226 HSM, 5/5 badge, `0x008176CF`, `0x008177E7`, `0x006FFCAD`).

*Note: When using ReShade alongside EA App's in-game overlay, rename ReShade from `dxgi.dll` to `d3d11.dll` to avoid a Loader Lock hang at ~39 MB.*

## Known Limitations

- Tested exclusively on **PC `v1.5.0.0`** (`NFS13.exe` timestamp `0x512cfdc3`). Other builds safely abort during Phase 1 verification.
- Cached/online Speedwall popups can show `Unknown vehicle 1085448` for custom cut slots (cosmetic only).
- See [`docs/ENGINE_INTERNALS.md`](docs/ENGINE_INTERNALS.md#5-known-limitations--edge-cases) for full details.

## Documentation & Repository Map

- [`docs/README.md`](docs/README.md) — full documentation index.
- [`docs/ENGINE_INTERNALS.md`](docs/ENGINE_INTERNALS.md) — English runtime/bundle architecture & contracts.
- [`docs/NFS_MW2012_Architecture_and_DB_Design.md`](docs/NFS_MW2012_Architecture_and_DB_Design.md) — Arabic deep BND2/DB reference.
- [`docs/NFS_MW2012_Addon_Car_Experiment_Log.md`](docs/NFS_MW2012_Addon_Car_Experiment_Log.md) — full chronological log (`Exp #0` → `Exp #17b`).
- [`diagrams/`](diagrams/README.md) — source-controlled Mermaid diagrams (`.mmd`).
- [`asi/KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c) — open-source C runtime patcher.
- [`scripts/`](scripts/) & [`research/`](research/) — sanitized offline builders and read-only RE/verification tools.
- [`CHANGELOG.md`](CHANGELOG.md) • [`CONTRIBUTING.md`](CONTRIBUTING.md) • [`SECURITY.md`](SECURITY.md) • [`CITATION.cff`](CITATION.cff) • [`LICENSE`](LICENSE)

## 🇪🇬 ملخص سريع بالعربي

المشروع ده بيوثّق إضافة **6 عربيات جديدة كـ True Add-on (صفر استبدال من الـ 93 عربية الرسمية بتاعة EA!)** في *Need for Speed: Most Wanted (2012)*:

- ✅ **كسر حد الـ 185 Jackspot** في الرام (`0x74D0 → 0xB4D0` عبر [`KR_JackspotLimitFix.c`](asi/KR_JackspotLimitFix.c)) بدون لمس `NFS13.exe` على الهارد — حتى **286 Jackspot**.
- ✅ **شعار `KR` الأبيض** في EasyDrive (`2092095.BNDL`) + **أيقونة `KR` الحمراء الصغيرة (`18×12 DXT5`)** على الخريطة والميني ماب (`0x006FFCAD` + `0x008177E7`).
- ✅ **18 ساحة جانبية مسوّرة (`0x30`)** بعيد عن الطريق (`18m–93m`) + **`0` تعارضات في 209 ملف `VEH_*.BNDL`** + **14/14 لغة** + **8 سباقات وفيزياء قيادة مستقلة لكل عربية!**
