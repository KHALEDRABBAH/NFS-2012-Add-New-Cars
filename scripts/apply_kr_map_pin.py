import os, shutil, struct, zlib
from collections import defaultdict

GAME = r"<GAME_DIR>"
UI_DIR = os.path.join(GAME, "UI", "SCREENS2")
BK_DIR = r"<BACKUPS_DIR>\SCREENS2_pin_pre_fix"
TARGET_BUNDLES = ["371621.BNDL", "2173025.BNDL", "371670.BNDL", "371678.BNDL", "604153.BNDL"]

NEW_TEX_RID  = 2211199   # 0x21bd7f (hi=0x01010000), clone of 2211118 (32x32 DXT5 1024B)
NEW_CONT_RID = 2241192   # 0x2232a8 (hi=0x01000000), clone of 2241152 (texture container)
NEW_PIN_RID  = 2241199   # 0x2232af (hi=0x01000000), clone of 2241159 (UI pin resource)
NEW_WID_ID   = 2241205   # 0x2232b5, new WidgetID looked up by 0x006FFBA0!

def load_bnd2(path):
    with open(path, "rb") as f:
        data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0, s1 = hdr[3], hdr[4], hdr[5], hdr[6]
    entries = []
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
        c0, o0, u0 = u[6], u[10], u[2] & 0x0FFFFFFF
        c1, o1, u1 = u[7], u[11], u[3] & 0x0FFFFFFF
        r0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        z0 = (c0 > 0 and c0 != u0 and r0[:1] == b"\x78")
        dec0 = zlib.decompress(r0) if z0 else r0
        r1 = data[s1+o1 : s1+o1+c1] if c1 > 0 else b""
        z1 = (c1 > 0 and c1 != u1 and r1[:1] == b"\x78")
        dec1 = zlib.decompress(r1) if z1 else r1
        entries.append({
            "u": u, "rid": u[0], "hi": u[1], "rt": u[15],
            "grp": u[16] >> 16, "u0": u0, "u1": u1, "z0": z0, "z1": z1,
            "dec0": dec0, "dec1": dec1, "raw0": r0, "raw1": r1,
            "dirty0": False, "dirty1": False,
        })
    return data, hdr, entries

def encode_white_kr_dxt5(bgra_bytes, w=32, h=32):
    out = bytearray()
    for by in range(h // 4):
        for bx in range(w // 4):
            alphas = []
            for py in range(4):
                for px in range(4):
                    idx = ((by * 4 + py) * w + (bx * 4 + px)) * 4
                    alphas.append(bgra_bytes[idx + 3])
            a_max, a_min = max(alphas), min(alphas)
            if a_max == a_min:
                out.extend(bytes([a_max, a_min, 0, 0, 0, 0, 0, 0]))
            else:
                pal = [a_max, a_min] + [(a_max * (7 - k) + a_min * k) // 7 for k in range(1, 7)]
                abits = 0
                for i, a in enumerate(alphas):
                    best_k = min(range(8), key=lambda k: abs(pal[k] - a))
                    abits |= (best_k << (3 * i))
                out.extend(bytes([a_max, a_min]))
                out.extend(abits.to_bytes(6, "little"))
            # Pure crisp white RGB565 (0xFFFF, 0xFFFF, all indices=0)
            out.extend(struct.pack("<HHI", 0xFFFF, 0xFFFF, 0))
    assert len(out) == 1024
    return bytes(out)

# Read white KR 32x32 BGRA from 2092095.BNDL and encode DXT5
_, _, kr_es = load_bnd2(os.path.join(GAME, "UI", "IMAGES", "STREAMED", "2092095.BNDL"))
kr_dxt5 = encode_white_kr_dxt5(kr_es[0]["dec1"])

def write_ui_bnd2(path, orig_data, hdr, entries):
    grp_order = []
    by_grp = defaultdict(list)
    for e in entries:
        g = e["u"][16] >> 16
        if g not in by_grp:
            grp_order.append(g)
        by_grp[g].append(e)
    sorted_entries = []
    for g in grp_order:
        sorted_entries.extend(sorted(by_grp[g], key=lambda x: ((x["u"][1] << 32) | x["u"][0])))

    sec0 = bytearray()
    sec1 = bytearray()
    for e in sorted_entries:
        if e["dirty0"]:
            dec0 = e["dec0"]
            e["u"][2] = (e["u"][2] & 0xF0000000) | len(dec0)
            e["raw0"] = zlib.compress(dec0, 9) if e["z0"] else dec0
            e["u"][6] = len(e["raw0"])
        r0 = e["raw0"]
        if len(r0) > 0:
            e["u"][10] = len(sec0)
            sec0.extend(r0)
            e["u"][6] = len(r0)
        else:
            e["u"][10] = 0
            e["u"][6] = 0

    for e in sorted_entries:
        if e["dirty1"]:
            dec1 = e["dec1"]
            e["u"][3] = (e["u"][3] & 0xF0000000) | len(dec1)
            e["raw1"] = zlib.compress(dec1, 9) if e["z1"] else dec1
            e["u"][7] = len(e["raw1"])
        r1 = e["raw1"]
        if len(r1) > 0:
            e["u"][11] = len(sec1)
            sec1.extend(r1)
            e["u"][7] = len(r1)
        else:
            e["u"][11] = 0
            e["u"][7] = 0

    ec = len(sorted_entries)
    eo = hdr[4]
    prefix = bytearray(orig_data[:eo])
    ent_tbl = bytearray(ec * 72)
    for i, e in enumerate(sorted_entries):
        struct.pack_into("<18I", ent_tbl, i * 72, *e["u"])

    s0_off = eo + len(ent_tbl)
    pad0 = (16 - (s0_off % 16)) % 16
    s0 = s0_off + pad0
    s1 = s0 + len(sec0)
    out = prefix + ent_tbl + (b"\x00" * pad0) + sec0 + sec1

    new_hdr = list(hdr)
    new_hdr[2] = len(out)
    new_hdr[3] = ec
    new_hdr[5] = s0
    new_hdr[6] = s1
    new_hdr[7] = len(out)
    new_hdr[8] = len(out)
    struct.pack_into("<4s11I", out, 0, *new_hdr)
    with open(path, "wb") as f:
        f.write(out)
    return len(out)

os.makedirs(BK_DIR, exist_ok=True)
for fn in TARGET_BUNDLES:
    src = os.path.join(UI_DIR, fn)
    bk = os.path.join(BK_DIR, fn)
    if not os.path.exists(bk):
        shutil.copy2(src, bk)
    raw, hdr, es = load_bnd2(bk)
    by_id = {e["rid"]: e for e in es}
    # Assert clean (not already patched)
    assert NEW_TEX_RID not in by_id and NEW_CONT_RID not in by_id and NEW_PIN_RID not in by_id

    # 1. Clone 2211118 -> 2211199 (white KR DXT5 texture)
    e18 = by_id[2211118]
    u_tex = list(e18["u"])
    u_tex[0] = NEW_TEX_RID
    new_tex = {
        "u": u_tex, "rid": NEW_TEX_RID, "hi": u_tex[1], "rt": u_tex[15],
        "grp": u_tex[16] >> 16, "u0": len(e18["dec0"]), "u1": 1024, "z0": True, "z1": True,
        "dec0": e18["dec0"], "dec1": kr_dxt5, "raw0": b"", "raw1": b"",
        "dirty0": True, "dirty1": True,
    }

    # 2. Clone 2241152 -> 2241192 (texture container referencing 2211199)
    e52 = by_id[2241152]
    d52 = bytearray(e52["dec0"])
    assert struct.unpack_from("<I", d52, 0x0c)[0] == 2241152
    assert struct.unpack_from("<I", d52, 0x128)[0] == 2211118
    struct.pack_into("<I", d52, 0x0c, NEW_CONT_RID)
    struct.pack_into("<I", d52, 0x128, NEW_TEX_RID)
    io52, ic52 = e52["u"][14], e52["u"][16] & 0xFFFF
    upd52 = 0
    for k in range(ic52):
        off = io52 + k * 16
        if struct.unpack_from("<I", d52, off)[0] == 2211118:
            struct.pack_into("<I", d52, off, NEW_TEX_RID)
            upd52 += 1
    assert upd52 == 1
    u_cont = list(e52["u"])
    u_cont[0] = NEW_CONT_RID
    new_cont = {
        "u": u_cont, "rid": NEW_CONT_RID, "hi": u_cont[1], "rt": u_cont[15],
        "grp": u_cont[16] >> 16, "u0": len(d52), "u1": 0, "z0": True, "z1": False,
        "dec0": bytes(d52), "dec1": b"", "raw0": b"", "raw1": b"",
        "dirty0": True, "dirty1": False,
    }

    # 3. Clone 2241159 -> 2241199 (WidgetID=2241205, referencing 2241192)
    e59 = by_id[2241159]
    d59 = bytearray(e59["dec0"])
    assert struct.unpack_from("<I", d59, 0x50)[0] == 2241159
    assert struct.unpack_from("<I", d59, 0x54)[0] == 2241165
    struct.pack_into("<I", d59, 0x50, NEW_PIN_RID)
    struct.pack_into("<I", d59, 0x54, NEW_WID_ID)
    io59, ic59 = e59["u"][14], e59["u"][16] & 0xFFFF
    upd59 = 0
    for k in range(ic59):
        off = io59 + k * 16
        if struct.unpack_from("<I", d59, off)[0] == 2241152:
            struct.pack_into("<I", d59, off, NEW_CONT_RID)
            upd59 += 1
    assert upd59 == 1
    u_pin = list(e59["u"])
    u_pin[0] = NEW_PIN_RID
    new_pin = {
        "u": u_pin, "rid": NEW_PIN_RID, "hi": u_pin[1], "rt": u_pin[15],
        "grp": u_pin[16] >> 16, "u0": len(d59), "u1": 0, "z0": True, "z1": False,
        "dec0": bytes(d59), "dec1": b"", "raw0": b"", "raw1": b"",
        "dirty0": True, "dirty1": False,
    }

    # 4. Expand POIDisplayScript array inside root entry (32 -> 33 widgets, ZERO block shifts!)
    stem = int(fn.split(".")[0])
    er = by_id[stem]
    dr = bytearray(er["dec0"])
    io_r, ic_r = er["u"][14], er["u"][16] & 0xFFFF
    assert io_r + ic_r * 16 == len(dr)
    k59 = next(k for k in range(ic_r) if struct.unpack_from("<I", dr, io_r + k * 16)[0] == 2241159)
    tgt59 = struct.unpack_from("<I", dr, io_r + k59 * 16 + 8)[0] & 0x7FFFFFFF
    arr_start = tgt59
    while arr_start >= 8 and dr[arr_start - 8 : arr_start] == b"\x00" * 8:
        arr_start -= 8
    arr_end = tgt59 + 8
    cnt = (arr_end - arr_start) // 8
    assert cnt == 32
    # Locate POIDisplayScript header referencing arr_start
    ctx_off = next(off for off in range(0, io_r, 4) if struct.unpack_from("<I", dr, off)[0] == arr_start)
    assert struct.unpack_from("<H", dr, ctx_off + 18)[0] == 32

    # Relocate array to io_r (aligned to 16 B), append 1 new slot (8 B) + 8 B pad = 0x110 B
    new_arr_off = io_r
    new_arr_bytes = bytes(dr[arr_start:arr_end]) + (b"\x00" * 16)  # 32*8 + 8 + 8 pad = 272 B
    assert len(new_arr_bytes) == 0x110

    # Update POIDisplayScript pointer + count
    struct.pack_into("<I", dr, ctx_off, new_arr_off)
    struct.pack_into("<H", dr, ctx_off + 18, 33)

    # Copy & update existing import table targets for the 32 relocated slots
    imps = bytearray(dr[io_r : io_r + ic_r * 16])
    reloc_imps = 0
    for k in range(ic_r):
        po = struct.unpack_from("<I", imps, k * 16 + 8)[0]
        tgt = po & 0x7FFFFFFF
        if arr_start <= tgt < arr_end:
            new_tgt = new_arr_off + (tgt - arr_start)
            struct.pack_into("<I", imps, k * 16 + 8, (po & 0x80000000) | new_tgt)
            reloc_imps += 1
    assert reloc_imps == 32
    # Append 1 new import entry pointing to slot 32 (new_arr_off + 256)
    imps.extend(struct.pack("<4I", NEW_PIN_RID, 0x01000000, 0x80000000 | (new_arr_off + 256), 0))

    new_dr = bytes(dr[:io_r]) + new_arr_bytes + bytes(imps)
    er["dec0"] = new_dr
    er["u"][14] = io_r + 0x110
    er["u"][16] = (er["u"][16] & 0xFFFF0000) | (ic_r + 1)
    er["dirty0"] = True

    es.extend([new_tex, new_cont, new_pin])
    out_sz = write_ui_bnd2(src, raw, hdr, es)

    # Verify round-trip!
    _, vh, ves = load_bnd2(src)
    assert vh[2] == vh[7] == vh[8] == out_sz
    vrids = {e["rid"] for e in ves}
    assert {NEW_TEX_RID, NEW_CONT_RID, NEW_PIN_RID, 2211118, 2241152, 2241159}.issubset(vrids)
    # Check sort order per group
    prev_by_g = {}
    for e in ves:
        g = e["u"][16] >> 16
        k64 = (e["u"][1] << 32) | e["u"][0]
        assert g not in prev_by_g or k64 >= prev_by_g[g]
        prev_by_g[g] = k64
    print(f"  OK {fn}: ec={len(ves)} (+3), root_imps={ic_r}->{ic_r+1}, arr={arr_start:#x}->{new_arr_off:#x} (32->33), sz={out_sz:,} B, EA 2211118 untouched!")

print("\n[VERIFIED] All 5 UIScreen bundles now carry custom white KR Map Pin (WidgetID=2241205 / 0x2232B5)!")
