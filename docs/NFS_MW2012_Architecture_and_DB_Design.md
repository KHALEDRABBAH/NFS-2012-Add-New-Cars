# Need for Speed: Most Wanted (2012) — System Architecture, Database Design & File Relationship Map

> [!NOTE]
> **المرجع الهندسي الكامل للعبة `Need for Speed: Most Wanted (2012)` — PC Build `v1.5.0.0` (`NFS13.exe`, PE32 `x86`, DirectX 11, Criterion Chameleon Engine).**
> كل الأرقام والـ Offsets والعلاقات في الملف ده مستخرجة وموثقة مباشرة من فحص ملفات اللعبة الفعلية على جهازك (`<GAME_DIR>`).

---

## 1. المعمارية العامة للنظام (High-Level System Architecture)

اللعبة مبنية على محرك **Chameleon Engine (Criterion Games)** بمعمارية **32-bit (`x86`)** وواجهة رسوميات **DirectX 11**، وبتعتمد بالكامل على حاويات مضغوطة بامتداد **`.BNDL` (`bnd2`)** مقسمة حسب الوظيفة (العالم، العربيات، الجيمبلاي، الصوت، الواجهة، الفيزياء).

```mermaid
flowchart TD
    EXE["NFS13.exe (PE32 x86, DX11, v1.5.0.0)"]
    AUTH["Core/Activation.dll (EA App / Origin DRM)"]
    CFG["Documents/.../config.NFS13Save (Graphics & Audio INI)"]
    SAVE["Documents/.../Save/*/MUD.29.NFS13Save (264 KB Binary Save)"]

    subgraph MOD_LAYER ["Active Mod & Hook Layer (32-bit)"]
        DINPUT["dinput8.dll (Ultimate ASI Loader)"]
        ASI_NL["scripts/NewLook.asi (Weather, Rain, Clouds, D3D11 Lighting)"]
        ASI_DC["scripts/DroneCam.asi (Dynamic Chase & Free Camera)"]
        ASI_HD["scripts/NFSMW2012HDEffects.asi (4x Reflections, 8x Shadows)"]
        ASI_MM["scripts/MW2012_ModMenu.asi (ImGui Menu, Car Spawner, Arabic UI)"]
        ASI_HR["scripts/NFS13HighRate.asi (120Hz Pacer - Disabled when ModMenu active)"]
        DXGI["dxgi.dll.disabled (ReShade 6.9.1 - Swap via Control Center)"]
    end

    subgraph ENGINE_DATA ["Chameleon Engine BND2 Subsystems (~6.6 GB)"]
        ROOT["Root Core: GLOBALCONFIG, WORLDLIST, SHADERS, POSTFX, CAMERAS"]
        VEH["VEHICLES/ (215 BNDLs - 566 MB)"]
        GL["GAMELOGIC/ (21 BNDLs - 2.07 MB)"]
        MAP["HAWAII/ Fairhaven World (282 BNDLs - 3.8 GB)"]
        PHYS["PHYSICS/ (2 BNDLs - 30 KB)"]
        UI["UI/ & EN_US/ (1,778 Files - 1.91 GB)"]
        SND["SOUND/ (61 Files - 108 MB)"]
    end

    EXE --> AUTH
    EXE --> CFG
    EXE --> SAVE
    EXE --> DINPUT
    DINPUT --> ASI_NL
    DINPUT --> ASI_DC
    DINPUT --> ASI_HD
    DINPUT --> ASI_MM
    DINPUT --> ASI_HR
    EXE -. "Alt Visual Mode" .-> DXGI

    EXE --> ROOT
    ROOT --> VEH
    ROOT --> GL
    ROOT --> MAP
    ROOT --> PHYS
    ROOT --> UI
    ROOT --> SND
```

---

## 2. جرد شامل لملفات وفولدرات اللعبة (Directory & Subsystem Inventory)

| الفولدر / الطبقة | عدد الملفات | الحجم | الامتدادات الأساسية | الوظيفة الهندسية |
| :--- | :---: | :---: | :--- | :--- |
| **`HAWAII/`** | 282 | 3,805.6 MB | `.BNDL` | خريطة مدينة **Fairhaven** مقسمة لـ Chunks (`TRK_UNIT*`, `ARENA_*`) + `GLOBALRESOURCES.BNDL` (التكستشرز العالمية والطرق) + `HAWAII/AI/AIDATA.BNDL` + `HAWAII/GAMELOGIC/ROADDATA.BNDL` + `HAWAII/MAPS/` (الميني ماب). |
| **`UI/`** | 1,537 | 1,633.4 MB | `.BNDL`, `.SPS`, `.VP6` | واجهات القوائم، الخطوط (`FONTS`), الفيديوهات (`MOVIES`), الموسيقى (`SONGS`), اللغات الـ 14 (`UI/LANGUAGE/0001..0014.BNDL`), والصور المتدفقة (`IMAGES`). |
| **`VEHICLES/`** | 215 | 566.1 MB | `.BNDL` | **99** ملف `_HI.BNDL` (جودة عالية للاعب) + **99** ملف `_LO.BNDL` (جودة متوسطة/بعيدة) + **11** ملف `_TR.BNDL` (عربيات المرور) + 6 ملفات تحكم (`VEHICLELIST.BNDL`, `TRAFFICATTRIBS.BNDL`, `VEHICLETEX.BNDL`, `COMPETITORSOUNDS.BNDL`, `RUMBLELIST.BNDL`, `WAVES.BNDL`). |
| **`EN_US/`** | 241 | 280.6 MB | `.BNDL`, `.SPS` | أصوات الشخصيات والراديو والشرطة (`SPEECH`, `FEEDBACKGROUPS`, `STREAMS`). |
| **`SOUND/`** | 61 | 107.8 MB | `.SPS`, `.BNDL` | محرك الصوت العالمي (`GLOBAL.BNDL`, `METALCAR.BNDL`, `REVERB.BNDL`, `SPEEDSOUNDS.BNDL`, `MIXER_CHANNELS.BNDL`). |
| **`Core/`** | 22 | 41.1 MB | `.DLL`, `.EXE` | مكتبات تفعيل EA App / Origin (`Activation.dll`, `ActivationUI.exe`, Qt4). |
| **Root Files** | 21 | 30.4 MB | `.EXE`, `.BNDL`, `.DLL` | `NFS13.exe` + الشيدرز (`SHADERS.BNDL`, `SHADERS0/1.BNDL`) + `GLOBALCONFIG.BNDL` + `WORLDLIST.BNDL` + `CAMERAS.BNDL` + `POSTFX.BNDL` + `GLOBALEFFECTS.BNDL`. |
| **`CHARACTERS/`** | 1 | 3.97 MB | `.BNDL` | موديلات السواقين (`ALL_CHARS.BNDL`). |
| **`GAMELOGIC/`** | 21 | 2.07 MB | `.BNDL` | قلب منطق اللعبة: `GAMEPLAY.BNDL` (السباقات والـ Jackspots), `GAMEMODES.BNDL` (أطوار اللعب), `HL_31208.BNDL`, `HSM/20527.BNDL` (State Machine), `WEAPONS/` (أدوات الشرطة والـ Spike Strips). |
| **`PHYSICS/`** | 2 | 0.03 MB | `.BNDL` | إعدادات الفيزياء العامة (`PHYSICSCONFIG.BNDL`, `DAMPINGCONSTRAINTSLIST.BNDL`). |
| **`Save/` (Documents)** | 3 | 0.52 MB | `.NFS13Save` | `config.NFS13Save` (نصي) + `MUD.29.NFS13Save` (`264,224` بايت Binary ثابت الحجم لحفظ التقدم والعربيات المفتوحة). |

---

## 3. مواصفة حاويات المحرك (`BND2` Binary Container Format)

كل ملف `.BNDL` في اللعبة عبارة عن قاعدة بيانات مضغوطة بصيغة **`bnd2`** بتتكون من 4 مناطق متتالية:

1. **Header (`0x00` – `0x2F`, 48 bytes):**
   * `+0x00`: Magic = `b"bnd2"`
   * `+0x04`: Version = `0x00010005`
   * `+0x0C`: `EntryCount` (عدد الموارد جوه الملف)
   * `+0x10`: `EntriesOffset` (عادة `0x70` أو `0xD0`)
   * `+0x14`: `Sec0Offset` (بداية بيانات الـ CPU المضغوطة بـ Zlib)
   * `+0x18`: `Sec1Offset` (بداية بيانات الـ GPU / Vertex / Texture Buffers)
   * `+0x1C`: `Sec2Offset` (نهاية القسم الثاني / حجم الملف)
2. **Entry Table (`EntriesOffset`, كل Entry طوله `72 bytes` = `0x48`):**
   * `u[0..1]` (`uint64`): **`ResourceID`** (المفتاح الأساسي للمورد — مثلاً `(392074, 0x01000000)` للـ Aventador).
   * `u[2..5]`: Uncompressed sizes (with alignment flags).
   * `u[6..9]`: Compressed sizes (`comp0`, `comp1`, `comp2`).
   * `u[10..13]`: Relative Data Offsets (`doff0` بالنسبة لـ `Sec0Offset`, `doff1` بالنسبة لـ `Sec1Offset`).
   * `u[14]`: `ImportOffset` (جدول الـ Relocation / Pointers جوه المورد بعد فك الضغط).
   * `u[15]`: **`ResourceTypeID`** (نوع المورد).
   * `u[16]`: `ImportCount` & flags.
3. **أهم أنواع الموارد (`ResourceTypeID`) اللي رصدناها في ملفاتك:**
   * `0x1`: Texture (DDS/DXT)
   * `0x2`: Material / Surface
   * `0x5`: Renderable / 3D Mesh
   * `0x14`: **AttribSys Class / Schema** (تعريف الجداول)
   * `0x15`: **AttribSys Vault / Instance** (بيانات الجداول: فيزياء، سباقات، خصائص، جرافيك)
   * `0x51`: Shader | `0x52`: PostFX
   * `0x81`: Sound / Audio Bank
   * `0x105`: **VehicleList Master Table** (جدول العربيات الرئيسي)
   * `0x20D` / `0x20E`: Camera Specs

### 4. القواعد الذهبية وهندسة الـ 5 جذور (5-Root Architecture) لملفات `VEH_*_HI/LO.BNDL`
*(مستخرجة بالكامل من تفكيك الـ 702 كلاس `GeneSys` ومقارنة نسخ EA الرسمية `2076524` vs `2255901` — ومتحققة على **93/93** عربية رسمية بنسبة **100%**):*

كل حزمة `VEH_<ID>_HI.BNDL` مقسمة إلى **4 مجموعات (Sub-bundles)** (`GRAPHICS=0`, `SOUND=256`, `SOUNDGLOBAL=512`, `PHYSICS=768`) وتحتوي على **5 جذور غير مستوردة (`Unimported Roots`)** بالضبط:
1. **`GRAPHICS` (`0x106`):** `(VehicleID, 0x01010001)` في `_HI` و `(VehicleID, 0x01020001)` في `_LO`.
2. **`SOUND` (`0x207` — صوت اللاعب):** `(crc32("<VehicleID>_vehiclesound"), 0x0)` *(في `_HI` فقط — يربط `Genesys.Gen.EngineSound2`؛ نسيانه يسبب Null Pointer عند `0x0059435E`!)*.
3. **`SOUND` (`0x207` — صوت المنافسين/AI):** `(crc32("<VehicleID>_competitorsound"), 0x0)` *(في `_HI` و `_LO`)*.
4. **`PHYSICS` (`0x15`):** `(VehicleID, 0x01000000)` (`Genesys.Gen.VehicleComponent`).
5. **`PHYSICS` (`0x15`):** `(VehicleID, 0x01000002)` (`Genesys.Gen.RaceCarPhysicalDefinition`).

**قواعد سلامة الحزمة الـ 4 (كلها إجبارية معاً):**
1. **عدم زحزحة `Sec1Offset` (`delta = 0`):** أي إزاحة في `Sec1Offset` (قسم الـ GPU) توقع الـ Render Thread.
2. **الفرز التصاعدي داخل كل مجموعة (`g_viols = {256: 0, 512: 0, 768: 0}`):** مجموعات `SOUND` و `SOUNDGLOBAL` و `PHYSICS` يجب أن تكون مرتبة تصاعدياً حسب الـ 64-bit `ResourceID = (rid_hi << 32) | rid_lo` للـ Binary Search.
3. **الترتيب المتصل لقسم `sec0` (`off0_bw = 0`, `off1_bw = 0`, `gaps = 0`):** بعد نقل أي جذر (`0x207` أو `0x15`) لترتيبه الجديد في الجدول، يجب إعادة رصّ بياناته المضغوطة داخل `sec0` بنفس ترتيب الفهارس `0..ecount-1` وإلا يقع الـ Streaming Loader عند `0x00AD2AB1`.
4. **الاعتماد على `ResourceID` فقط:** نقل صفوف الجذور بين الفهارس لا يغيّر بايت واحد في بقية الـ Payloads.

---

## 4. تصميم قاعدة البيانات والعلاقات (Database Design / ER Diagram)

اللعبة بتشتغل فعلياً كـ **Relational Binary Database** مربوطة ببعضها عن طريق **`VehicleID` (`uint32`)** و **`ResourceID` (`uint64`)**:

```mermaid
erDiagram
    VEHICLELIST_ROW ||--|| VEH_BUNDLE_HI : "1:1 via VehicleID (VEH_<ID>_HI.BNDL)"
    VEHICLELIST_ROW ||--|| VEH_BUNDLE_LO : "1:1 via VehicleID (VEH_<ID>_LO.BNDL)"
    VEHICLELIST_ROW ||--o{ GAMEPLAY_ENTRY_88_95 : "1:N Physics/Event Refs"
    VEHICLELIST_ROW ||--o{ GAMEPLAY_ENTRY_138_158_279 : "1:N Jackspots & EasyDrive Roster"
    VEHICLELIST_ROW ||--o| TRAFFICATTRIBS : "0:1 Traffic AI (if Flags=8 -> _TR.BNDL)"
    GAMEPLAY_ENTRY_138_158_279 ||--|| SAVE_MUD_29 : "Fixed Bitmask Unlock State"
    WORLDLIST ||--|{ HAWAII_TRK_UNITS : "1:N Streaming Map Chunks"
    HAWAII_TRK_UNITS ||--|| HAWAII_GLOBALRESOURCES : "Shared World/Road Textures"
    HAWAII_TRK_UNITS ||--|| ROADDATA_AND_AIDATA : "Navigation Graph & Police/AI Paths"
    UI_LANGUAGE ||--o{ VEHICLELIST_ROW : "Localized Names & Descriptions"

    VEHICLELIST_ROW {
        uint32 VehicleID PK "u[0] e.g. 392074 (Aventador)"
        uint32 AttribID FK "u[2] e.g. 392075"
        uint32 PhysicsSpecID FK "u[3]"
        uint32 AudioSpecID FK "u[4]"
        uint32 ManufacturerID FK "u[5]"
        float TopSpeedStockMPH "u[14] e.g. 211.0"
        float TopSpeedProMPH "u[15] e.g. 217.0"
        float ZeroToSixtySec "u[16] e.g. 3.4"
        uint32 HorsepowerBHP "u[17] e.g. 641"
        float Stat_Accel_to_Toughness "u[18..23] 6 EasyDrive Bars (0..10)"
        uint32 PlayableFlags "u[25] 18=Player, 8=Traffic, 1=Cop, 0=Cut"
        uint32 ModelYear "u[27] 2001..2012"
    }

    VEH_BUNDLE_HI {
        uint64 ResourceID_Body PK "(VehicleID, 0x01010001) GraphicsSpec"
        uint64 ResourceID_Spec PK "(VehicleID, 0x01000000) VehicleSpec"
        uint64 ResourceID_Deform PK "(VehicleID, 0x01000002) DeformationSpec"
        blob Meshes_And_Textures "Types 0x1, 0x2, 0x5 (~5-9 MB)"
    }

    GAMEPLAY_ENTRY_138_158_279 {
        uint32 JackspotID PK "Fixed-size binary relocation table"
        uint32 VehicleID FK "Must exist in VEHICLELIST & Save bitmask"
        vec3 WorldCoords "Spawn point in Fairhaven"
        uint32 EasyDriveIndex "Position in Change Car menu"
    }

    SAVE_MUD_29 {
        bytes Fixed264KB "264,224 bytes fixed layout"
        bitmask UnlockedVehicles "Indexed by EasyDrive/Jackspot slot"
        blob UpgradesAndSpeedPoints "Pro Mods, Nitrous, SP"
    }
```

---

## 5. التشريح الدقيق لجدول `VEHICLELIST.BNDL` (Row Schema = 112 Bytes)

ملف `VEHICLES/VEHICLELIST.BNDL` يحتوي على `Entry[4]` (من نوع `0x105`, حجمه بعد فك الضغط `13,072` بايت) وفيه **110 صف (Slot)** كل صف **112 بايت** (`28 × uint32/float`):

| Offset | Index | النوع | المعنى الفعلي (مثال: Aventador `392074`) |
| :--- | :---: | :--- | :--- |
| `+0x00` | `u[0]` | `uint32` | **`VehicleID` (Primary Key)** — يطابق اسم الملف `VEH_<ID>_HI.BNDL` و `LO.BNDL` (وفي الـ DLC variants يكون هو Base ID). |
| `+0x04` | `u[1]` | `uint32` | **`VariantID` / DLC Livery Bundle ID** — `0` للعربيات العادية؛ وللـ 20 عربية DLC (Slots 80–99 مثل `2255901` و BMW M3 GTR `2277252`) يحمل رقم ملف `VEH_<u1>_HI.BNDL` الفعلي! |
| `+0x08` | `u[2]` | `uint32` | **`LocalizedNameID` / AttribID** (`392075` = مفتاح الاسم في ملفات اللغات الـ 14 `UI/LANGUAGE/0001..0014.BNDL` — **يجب أن يكون فريداً** وإلا يحدث Infinite Hang!). |
| `+0x0C` | `u[3]` | `uint32` | `PhysicsSpecID` |
| `+0x10` | `u[4]` | `uint32` | `AudioSpecID` |
| `+0x14` | `u[5]` | `uint32` | **`ManufacturerID` (FK)** لجدول الـ 36 ماركة في ذيل الملف (`offset 12352`, `36 × 20 bytes`؛ مثلاً `126411` = Lamborghini). |
| `+0x18` | `u[6]` | `uint32` | `VehicleClassID` (`1085279` = Exotic, `1085272` = Sports, `1085264` = Muscle, `1085289` = Everyday/SUV). |
| `+0x20` | `u[8]` | `uint32` | `UIThumbnailID` → `UI/IMAGES/STREAMED/<u8>.BNDL`. |
| `+0x2C` | `u[11]` | `uint32` | **`DLCPackID`** (`17127` = Base Game؛ `2115003`/`2196330`/`2196660`/`2196661` = الـ 4 حزم DLC في `Entry[279]`). |
| `+0x30` | `u[12]` | `uint32` | `DamageSpecID` (`435615` للاعب، `1007021` للمرور). |
| `+0x34` | `u[13]` | `uint32` | **`PaintAndLiveryGroupID` (FK)** في `GAMEPLAY.BNDL → Entry[220]` — جدول الألوان (`2033014, 1197608, ...`) **أو** الـ 5 نسخ/Liveries البديلة للعربية (مثل `2277266` للـ BMW M3 / M3 GTR `2277252`، و `2277500` للـ Aventador J `2277456..2277489`). *تنبيه:* `Cut47` الأصلي `1589007` ألوانه كلها `0` ومعرفات ميتة `1106795` فتسبب Null Pointer عند `0x0059435E`! |
| `+0x38` | `u[14]` | `float32` | **السرعة القصوى (Stock)** بالميل/ساعة (`211.0 mph`). |
| `+0x3C` | `u[15]` | `float32` | **السرعة القصوى (Pro Upgraded)** بالميل/ساعة (`217.0 mph`). |
| `+0x40` | `u[16]` | `float32` | **التسارع 0–60 ميل/ساعة** بالثانية (`3.4 s`). |
| `+0x44` | `u[17]` | `uint32` | **قوة الموتور (Horsepower)** (`641 HP`). |
| `+0x48` – `+0x5C` | `u[18..23]` | `float32 × 6` | **الـ 6 بارات في قائمة `EASYDRIVE`**: `Acceleration`, `Top Speed`, `Control`, `Weight`, `Offroad`, `Toughness` (من `0.0` إلى `10.0`). |
| `+0x64` | `u[25]` | `uint32` | **Flag التصنيف والتشغيل**: `18` = عربية لاعب، `8` = مرور (`_TR`), `1` = شرطة/خاصة، `0` = خانة محذوفة (`Cut Slot`). |
| `+0x68` | `u[26]` | `uint32` | Packed class / tier bits (`0x1F400001`). |
| `+0x6C` | `u[27]` | `uint32` | **سنة الموديل** (`2001` – `2012`). |

### توزيع الـ 110 خانة + الجداول المرتبطة في `GAMELOGIC/GAMEPLAY.BNDL`:
* **93 خانة**: عربيات اللاعب (`_HI` + `_LO`) وتشمل 20 صف DLC Variant تستخدم `u[1]` (Slots 80–99).
* **11 خانة**: عربيات المرور (`_TR`).
* **6 خانات محذوفة (`Cut Slots`)**: `1085089` (Slot 44), `1085448` (Slot 47), `1097663` (Slot 56), `1097968` (Slot 57), `1160687` (Slot 63), `1644846` (Slot 74).
* **جدول `Entry[279]` (`cls = 0x1F8695D5`, `201` عنصر `UnlockableItem`):** يتحكم في حالة قفل/فتح العربيات والسباقات وحزم DLC:
  * `w[16] = 0xFFFF0000, w[17] = 0x01010000`: عربية أساسية مقفولة حتى اكتشاف أحد الـ 3 Jackspots في `Entry[138]`.
  * `w[16] = 0xFFFF0000, w[17] = 0x00010001` (+ `w[19] = BossEventID`): عربية Most Wanted Boss.
  * `w[16] = 0x00040000, w[17] = 0x00010000` (`byte3 = 0`): عربية مفتوحة فوراً في `EASYDRIVE` بدون Jackspot.
  * `w[16] = 0x00090000`: الـ 4 حزم DLC (`2115003`, `2196330`, `2196660`, `2196661`).

---

## 6. خريطة ارتباط الملفات وقت التشغيل (Runtime File Relationship Map)

```mermaid
flowchart LR
    BOOT["1. Boot: NFS13.exe"] --> CONFIG["2. Load config.NFS13Save + GLOBALCONFIG.BNDL"]
    CONFIG --> SHADERS["3. Compile SHADERS*.BNDL + POSTFX.BNDL"]
    SHADERS --> WORLD["4. WORLDLIST.BNDL -> Stream HAWAII/TRK_UNIT*.BNDL + GLOBALRESOURCES.BNDL"]
    WORLD --> LOGIC["5. Load GAMELOGIC/GAMEPLAY.BNDL + GAMEMODES.BNDL + PHYSICS/*.BNDL"]
    LOGIC --> VEHLIST["6. Load VEHICLES/VEHICLELIST.BNDL (110 Slots) + TRAFFICATTRIBS.BNDL"]
    VEHLIST --> SAVE_LOAD["7. Load Save/MUD.29.NFS13Save (Unlocks + Current Car)"]
    SAVE_LOAD --> SPAWN["8. Spawn Car: Read VEH_<ID>_HI.BNDL (5 Roots + Global 64-bit ResourceID Table) + SOUND/*.SPS"]
    LOGIC -. "Entries 138/158/279 + Save Bitmask" .-> EASYDRIVE["EASYDRIVE -> CHANGE CAR Menu"]
    VEHLIST -. "Custom ID (SpawnVehicle Hook)" .-> MODMENU["MW2012_ModMenu Car Spawner"]
```

### القوانين الخمسة الإلزامية لملفات `VEH_<ID>_HI/LO.BNDL` (مثبتة هندسياً 100%):
1. **الـ 5 جذور غير المستوردة (5 Unimported Roots):** `(ID, 0x01010001)` (`0x106` Graphics `_HI` / `0x01020001` `_LO`) + `(crc32("<ID>_vehiclesound"), 0)` (`0x207` `_HI`) + `(crc32("<ID>_competitorsound"), 0)` (`0x207` `_HI/_LO`) + `(ID, 0x01000000)` (`VehicleComponent`) + `(ID, 0x01000002)` (`RaceCarPhysicalDefinition`).
2. **صفر تصادم في الـ Global ResourceManager (`SAME_RID_DIFF_DATA = 0`):** أي مورد (`0x001`, `0x002`, `0x005`, `0x051`, `0x0b2`, `0x0b3`, `0x501`, `0x015`) يختلف محتواه عن العربية الأصلية — وكل أسلافه في شجرة الـ Imports — يجب منحه 64-bit `ResourceID` فريد (مع الحفاظ على `rid_hi` وتحديث الـ Import Tables والـ Self-IDs الداخلية، **والانتباه أن `0x501` Spoiler State Machine يشير إلى كليبات `0x0b3` كنصوص عشرية ASCII من 7 خانات مثل `"1478706"` = `0x169032`**!).
3. **الفرز التصاعدي بـ 64-bit `(rid_hi << 32) | rid_lo` داخل كل المجموعات الـ 4 (`0, 256, 512, 768`)** (`g_viols = 0`) لضمان نجاح الـ Binary Search.
4. **الرصّ المتصل لقسمي `sec0` و `sec1`** (`off0_bw = 0, off1_bw = 0, gaps = 0`) مطابقاً لترتيب جدول الهيدر تماماً.
5. **ثبات حدود الأقسام (`delta = 0`):** الحفاظ على `sec1` و `sec2` و `file_size` ثابتة بدون أي زحزحة (باستخدام إعادة ضغط `zlib level 9` و padding صفري).

### خريطة النظام البيئي الكامل للعربية (Full Vehicle Ecosystem — مثبتة بمسح كل الـ 1,541 ملف BNDL):
* **`UI/LANGUAGE/0001.BNDL` (`0x201`):** جدول نصوص `UTF-16LE` (`header[0..3]=(1, 12432, 16, 49744)` ثم مصفوفة IDs ثم أزواج `(byte_offset, char_len)`). كل خانة Cut Slot لها سترينج مستقل محذوف يمكن استبداله In-Place بالاسم الحقيقي للعربية (`u[2]` و `u[4]` في `VEHICLELIST.BNDL`)، إضافة لسترينج حزمة **`KR ADD-ON PACK`** (`128150`).
* **`GAMELOGIC/GAMEPLAY.BNDL → GP[53]` (`Genesys.Gen.GamePack`) ↔ `UI/IMAGES/STREAMED/<ID>.BNDL` ↔ `UI/SCREENS2/371621.BNDL`:**
  * كل حزمة `GamePack` (`48 B`) تحدد `PackID` (`w[7]`), `NameStringID` (`w[6]`), `GamePackIcon` (`w[8]` → ملف `UI/IMAGES/STREAMED/<w8>.BNDL` بصيغة `32×32 RGBA8888`, `DXGI_FORMAT=28` أبيض على خلفية شفافة)، `Entitlement` (`w[9]`), و `IsDLC | RibbonStyle` (`w[10]`, مثل `0x00010004` للشريط الأحمر).
  * شاشة `EASYDRIVE` (`371621.BNDL idx=523`) تقرأ `JSMODEL.GamePackIcon` و `JSMODEL.IsDLC` وتسحب الأيقونة تلقائياً عبر `ImageStreamer` (`JackSpots.GamePackImageIds`) — وبذلك يمكن إضافة **`Pack[5]` (`2199999` → `2092095.BNDL` `KR`)** بدون المساس بأي شارة من حزم EA الأربع (`2092088..2092091`)!
* **`GAMELOGIC/GAMEPLAY.BNDL → GP[95]` (`Genesys.Gen.Rollout`):** جدول الـ Rollout الافتراضي لكل عربية في EasyDrive (`116+ B`, المؤشرات الداخلية عند `w[10]/w[15]/w[18]`, `w[14]=RolloutPK`, `w[22]=VehicleID`). **شرط إلزامي:** يجب أن تملك كل عربية مضافة صفاً في `GP[95]` (الـ 4 خانات `1085448/1097663/1160687/1097968` كانت موجودة أصلاً، وأضفنا صفّين لـ `1085089` و `1644846` ليصبح العدد `118 → 120`).
* **`GAMELOGIC/GAMEPLAY.BNDL → GP[279]` (`Genesys.Gen.GameUnlockList`):** يتحكم في ظهور العربية في **`EASYDRIVE → CHANGE CAR`**. للفتح الفوري داخل قائمة EasyDrive بدون الحاجة لـ Save-Bitmask، يُستخدم مخطط `Diablo SV` (`GU[85]`): `w[16] = 0x00040000` (`Progression=4`), `w[17] = 0x00010000` (`Vehicle, Instant`), و Import في `+0x0C` على `Entitlement` مملوك شرعياً للمستخدم (`0x2195ae` `NFSHeroesPack`).
* **`GAMELOGIC/GAMEPLAY.BNDL → GP[158]` (`AllowedVehicleList`) ↔ `GAMELOGIC/GAMEMODES.BNDL → Entry[20]` (`OfflineEvent`):** كل سباق في `GAMEMODES Entry[20]` يشير في `+0x5c` إلى `AllowedVehicleList` في `GP[158]`. إضافة العربية في 8 قوائم `AllowedVehicleList` يمنحها فوراً **8 سباقات قابلة للعب (`EASYDRIVE → RACES`)** + فتح كل الـ **10 تطويرات Standard + Pro (`CUSTOMIZE CAR` عبر `GP[159] OfflineUpgrade`)**.
* **`GAMELOGIC/GAMEPLAY.BNDL → GP[138]` (`CarSwapSpot`) ↔ `HAWAII/TRIGGERS.BNDL` (`0x202`, `437,680 B`):**
  * بنية `TRIGGERS.BNDL`: هيدر `56 B` (`ver=8`, `arr1` مصفوفة مرتبة تصاعدياً `6404 × 48 B` بأقصى ID `2,318,125`، `arr2` `53 × 24 B`، `arr3` `2585 × 32 B`، ثم **Spatial Grid `45 × 39 = 1,755` خلية** بأبعاد `250×250m` تبدأ من `(-4794.63, -4303.21)` وتُخزَّن Column-Major `cx` خارجي / `cz` داخلي بفهارس موحّدة `u16`: `0..arr1_cnt-1` ثم `arr2` ثم `arr3`، وتنتهي بمحاذاة 16 بايت).
  * عند إضافة `54` Trigger جديد في ذيل `arr1` (`2400201..2400254` = 18 Jackspot × 3 Triggers)، يتم إزاحة كل فهارس `u16 >= 6404` داخل الشبكة بمقدار `+54`، وإدراج الفهارس الجديدة في خلاياها المكانية الصحيحة.
* **`Genesys.Gen.HandlingBehaviour` (فيزياء القيادة الحقيقية داخل `VEH_*_HI/LO.BNDL`):**
  * التحكم الفعلي بالقيادة منفصل عن بارات العرض في `VEHICLELIST.BNDL` ويُقرأ من كائن `Genesys.Gen.HandlingBehaviour`: `+0x58` السرعة القصوى (`mph`), `+0x88` سرعة النيترو, `+0xa4` سرعة الإبحار, `+0x114/+0x128` عزم التسارع المنخفض/المتوسط, `+0x154/+0x158` السحب العالي, `+0x17c` توزيع الدفع الرباعي AWD/RWD, `+0x1b8` تماسك الانطلاق الأمامي, `+0x244` قوة الدفع/التماسك. **يجب منحه `ResourceID` فريد لكل عربية معدّلة** وتحديث الـ Import داخل `VEH_*_HI/LO.BNDL` لمنع التصادم مع العربية المانحة!

---

## 7. مصفوفة أمان التعديل (Modding Risk & Safety Matrix)

| مستوى الأمان | الملفات / الطبقة | إيه اللي تقدر تعدله بأمان؟ | ملاحظات هندسية مهمة |
| :---: | :--- | :--- | :--- |
| 🟢 **آمن 100%** | `scripts/*.asi`, `dinput8.dll`, `dxgi.dll`, `config.NFS13Save` | الإضاءة والطقس (`NewLook`), الكاميرا (`DroneCam`), الجرافيك (`ReShade` / `HD Effects`), الفريمات (`120Hz`), قوائم المود (`MW2012_ModMenu`). | لا تلمس `NFS13.exe` أبداً عشان توقيع EA. لا تشغّل `ReShade` مع `NewLook` في نفس الوقت، ولا `NFS13HighRate` مع `MW2012_ModMenu`. |
| 🟢 **آمن 100%** | `HAWAII/GLOBALRESOURCES.BNDL`, `UI/LANGUAGE/0001.BNDL`, `UI/IMAGES/STREAMED/*.BNDL` | تكستشرز العالم + أسماء العربيات والماركات الحقيقية (`UTF-16LE` In-Place) + أيقونات شارات الحزم (`32×32 RGBA8888`, مثل `2092095.BNDL` شارة `KR`). | دايماً احتفظ بنسخة `.orig` وتأكد من هيدر `bnd2` (`hdr[2]=hdr[6]=hdr[7]=hdr[8]=len`). |
| 🟢 **مثبت وناجح 100%!** | `VEHICLES/VEH_<ID>_HI/LO.BNDL` + `VEHICLELIST.BNDL` | **إضافة 6 عربيات Add-on حقيقية على الـ 6 Cut Slots** (`1085448`, `1097663`, `1160687`, `1097968`, `1085089`, `1644846`) بمواصفات وفيزياء `HandlingBehaviour` مستقلة بدون استبدال أي عربية من الـ 93 عربية الرسمية بتاعة EA. | يجب تطبيق القوانين الخمسة (5 جذور + `SAME_RID_DIFF_DATA = 0` بما فيها `HandlingBehaviour` + تحديث نصوص `0x501` للـ `0x0b3` + فرز المجموعات الـ 4 + رصّ `sec0/sec1` + `delta = 0`). |
| 🟢 **مُطبَّق ومُتحقَّق 100% (Exp #12)** | `GAMELOGIC/GAMEPLAY.BNDL` (`GP[53]`, `GP[95]`, `GP[138]`, `GP[158]`, `GP[279]`) + `HAWAII/TRIGGERS.BNDL` | حزمة `KR ADD-ON PACK` (`Pack[5]` + شارة `KR` الحمراء) + إدراج الـ 6 عربيات في **`EASYDRIVE → CHANGE CAR`** + **18 موقع Jackspot حقيقي** في Fairhaven + **8 سباقات/عربية (`RACES`)** وفتح التطويرات (`CUSTOMIZE CAR`). | يتطلب **Serializers كاملة** تم التحقق من مطابقتها **100.000% بايت ببايت في Round-Trip** على كل جدول وعلى الـ Spatial Grid (`437,680 B`) قبل أي تعديل. |

---

## 8. هندسة الذاكرة الحية وقت التشغيل (Runtime Memory Breakthrough — Exp #13 → Exp #14e)

### 8.1 كسر قيد الـ 185 Jackspot في `HSMBehaviourCarSwapLogic` (`vtable = 0x00fdb4c8`)
- يُنشأ الكائن عند **`0x0077f79c`** داخل `"Gameplay"` heap بحجم ثابت **`sizeof = 0x74D0`** (`29,904 B`):
  - `+0x50 .. +0x73EF`: مصفوفة مدمجة `SpotEntry m_spots[185]` (عرض كل عنصر `0xA0 = 160 B`).
  - `+0x73F0`: `m_spotCount` (عدد الـ Jackspots الفعلي + 1 sentinel).
  - `+0x7400 .. +0x7417`: مصفوفات `BadgeIds` و `GamePackImageIds`.
  - `+0x74B4`: `m_realCount` (عدد الـ Jackspots الفعلي).
- بما أن اللعبة الأصلية + 4 حزم DLC تستهلك `183 + 1 = 184` خانة، تبقى **خانة واحدة فقط**!
- **الحل المفتوح المصدر ([`asi/KR_JackspotLimitFix.c`](../asi/KR_JackspotLimitFix.c)):** يتحقق ذرياً من **كل `226/226` تعليمة** في الرام ويضيف `+0x4000` لكل الإزاحات (`0x74D0 → 0xB4D0`)، مما يفتح حتى **`286` Jackspot فعلي (`34` عربية Add-on × 3)** بدون أي تعديل لملف `NFS13.exe` على الهارد!

### 8.2 فلتر الخريطة الكاملة (`LiveMapManager 0x00817500`) + شارة `KR` البيضاء (`2092095.BNDL`)
- فحص **كل الـ 183 Jackspot الأصليين بتوع EA** أثبت إن **183/183** يستخدمون `w[8] = 0x2003c` (تغييرها لـ `0x2004e` يُظهرها عالخريطة لكنه يُعطّل ظهور الـ 3D parked car!).
- **الحل المزدوج النظيف في `KR_JackspotLimitFix.c` (صفر تعديل على `NFS13.exe` على الهارد و93/93 عربية EA سليمة):**
  - **إبقاء `w[8] = 0x2003c`** لكل الـ 18 نقطة مع دوران 90° وأبعاد EA الدقيقة (`w7: 2×2×4`, `w8: 20×6.2×20`, `w10: 2.5×2.0×4.8`).
  - **Hook عند `0x008176CF` (`LiveMapManager`):** يفحص `PackID == 2199999 (0x002191BF)` ويرجّع `al = 0` (`IsDLC = false`) فتظهر كل الـ 18 نقطة على **`MAP → JACK SPOTS`** والميني ماب (`mapKR = 36 = 18 × 2`)!
  - **5 Hooks لشعار `KR` الأبيض (`0x007037C8`, `0x007EFC62`, `0x007EFF82`, `0x007F017E`, `0x007F0469`):** مع إبقاء `Pack[5].w[10] = 0x10004` (`Release = 4`) لتفادي الـ Stack Overflow في `0x006F32E1` (`imul eax, eax, 0xf4` على مصفوفة 5 عناصر)، تفحص الـ 5 مواقع `PackID == 2199999` وتمرر `5` (`"DLC5"` → **`2092095.BNDL` `KR` الأبيض** من `UIImagePalette 2137008`) في **EasyDrive / HUD** بينما تحتفظ كل عربيات EA DLC1–4 بشاراتها الأصلية (`2092088..2092091`).
  - **Phase 5 — Hook لأيقونة `KR` الحمراء الصغيرة على الخريطة والميني ماب (`0x006FFCAD` + `0x008177E7`):** يتم استنساخ `2211118 → 2211199` (`32×32 DXT5` بحجم مصغّر **`18×12`** ولون أحمر قرمزي **`RGB565 = 0xE8C3`**) و `2241152 → 2241192` و `2241159 → 2241199` (`WidgetID = 2241205 / 0x002232B5`) داخل الـ 5 ملفات شاشة (`371621, 2173025, 371670, 371678, 604153`) عبر نقل مصفوفة `POIDisplayScript` (`32 → 33` عنصر، بدون زحزحة أي Block offset وبدون المساس بـ `EA 2211118`!). عند `0x006FFCAD` (الميني ماب) يتم إرجاع `0x002232B5` فقط عند `PackID == 2199999 (0x002191BF)`، وعند `0x008177E7` (الخريطة الكاملة `LiveMapManager`) يتم استنساخ `MapMarkerDef` وتعديل `+0x20/+0x24` إلى `0x002232B5` لعربيات `KR` فقط.
- **مواقع الساحات الجانبية المسوّرة (`0x30` Security Gates — `Exp #17`):** بدلاً من `0x20034` (بوابات إصلاح على الطريق) تم وضع الـ 18 Jackspot داخل **18 ساحة جانبية مسوّرة (`0x30` بـ `≥ 5` أعمدة `0x7`)** بإزاحة `+10m` عمودياً إلى الجهة الأبعد عن طرق `S3 (0x10204)` (`d_S3 = 18m..93m`, `d_EA = 48.7m..245.3m`, **`3/3` أحياء مختلفة** لكل عربية)، بما فيها **`tid=1023623`** (`MCCLANE`) لـ `Lamborghini Revuelto`.

### 8.3 قواعد التوزيع المكاني النظيف وتوافق `ReShade`
- **تجنّب `0x1f`:** علامات `0x1f` (`185` علامة Freeburn) قد تقع ورا بوابات `RESTRICTED AREA` أو جوه مواقع بناء (`ONSLOW CONSTRUCTION`) أو أنفاق مظلمة.
- **ساحات `Auto Repair` المفتوحة (`0x20034`):** `38` محطة مفتوحة ومضيئة في Fairhaven؛ حساب ارتفاع الأرض `car_y = py - sy/2 + 1.15` مع **إزاحة جانبية `+5.5m`** (`px + uz * 5.5, pz - ux * 5.5`) يُبعد العربية عن الخط الأصفر المزدوج ويضمن 3 أحياء إنجليزية مختلفة لكل عربية (`0001.BNDL` أزواج 8 بايت UTF-16LE `(byte_offset, char_len)`).
- **منع تعارض Loader Lock (`ReShade` + `EA App Overlay`):** إعادة تسمية ReShade من `dxgi.dll` إلى **`d3d11.dll`** مع إبقاء Ultimate ASI Loader كـ **`dinput8.dll`** يمنع تعليق `NFS13.exe` عند `39 MB` نهائياً.
