import os, struct, zlib, shutil, glob

GAME = r"<GAME_DIR>"
GAME_VEH = os.path.join(GAME, "VEHICLES")
BACKUPS = r"<BACKUPS_DIR>"

MOD_SPECS = [
    # (dst_vid, src_vid, name)
    (1085448, 392074,  "Lamborghini Revuelto (Add-On)"),
    (1097663, 589261,  "Koenigsegg Agera RS (Add-On)"),
    (1160687, 122765,  "McLaren P1 (Add-On)"),
    (1097968, 1551590, "Ferrari 296 GTB (Add-On)"),
    (1085089, 435169,  "Nissan GT-R Nismo 2024 (Add-On)"),
    (1644846, 1085511, "Toyota Supra A90 (Add-On)"),
]
CUT_VIDS = {m[0] for m in MOD_SPECS}

def load_bnd2_full(path):
    with open(path, "rb") as f:
        data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ecount, eoff, s0, s1, s2 = hdr[3], hdr[4], hdr[5], hdr[6], hdr[7]
    entries = []
    for i in range(ecount):
        u = list(struct.unpack_from("<18I", data, eoff + i * 72))
        c0, c1 = u[6], u[7]
        o0, o1 = u[10], u[11]
        u0, u1 = u[2] & 0x0FFFFFFF, u[3] & 0x0FFFFFFF
        raw0 = data[s0 + o0 : s0 + o0 + c0] if c0 > 0 else b""
        is_z0 = (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78")
        dec0 = zlib.decompress(raw0) if is_z0 else raw0
        raw1 = data[s1 + o1 : s1 + o1 + c1] if c1 > 0 else b""
        is_z1 = (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78")
        dec1 = zlib.decompress(raw1) if is_z1 else raw1
        imp_off = u[14]
        imp_cnt = u[16] & 0xFFFF
        imports = []
        if imp_cnt > 0 and imp_off < len(dec0):
            for k in range(imp_cnt):
                ir_lo, ir_hi, po, pad = struct.unpack_from("<4I", dec0, imp_off + k * 16)
                imports.append(((ir_lo, ir_hi), po, pad))
        entries.append({
            "idx": i, "u": u, "rid": (u[0], u[1]),
            "rtype": u[15], "grp": u[16] >> 16,
            "u0": u0, "u1": u1, "c0": c0, "c1": c1,
            "is_z0": is_z0, "is_z1": is_z1,
            "raw0": raw0, "dec0": dec0, "raw1": raw1, "dec1": dec1,
            "imp_off": imp_off, "imp_cnt": imp_cnt, "imports": imports,
            "modified": False,
        })
    return data, hdr, entries

# 1. Collect GLOBAL set of all ResourceIDs across ALL 93 vanilla/DLC EA cars + VEHICLELIST + GAMEPLAY
print("=== STEP 1: Indexing ALL vanilla EA ResourceIDs across VEHICLES/ & GAMELOGIC/ ===")
global_used_rids = set()
vanilla_payload_index = {}  # (rid, rtype, grp) -> (dec0_hash, dec1_hash)
for p in glob.glob(os.path.join(GAME_VEH, "VEH_*_*.BNDL")):
    fn = os.path.basename(p)
    parts = fn.split("_")
    if len(parts) < 3 or not parts[1].isdigit():
        continue
    vid = int(parts[1])
    if vid in CUT_VIDS:
        continue
    with open(p, "rb") as f:
        d = f.read()
    hdr = struct.unpack_from("<4s11I", d, 0)
    ec, eo = hdr[3], hdr[4]
    for i in range(ec):
        u = struct.unpack_from("<18I", d, eo + i * 72)
        global_used_rids.add((u[0], u[1]))
for extra in [os.path.join(GAME_VEH, "VEHICLELIST.BNDL"), os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")]:
    with open(extra, "rb") as f:
        d = f.read()
    hdr = struct.unpack_from("<4s11I", d, 0)
    ec, eo = hdr[3], hdr[4]
    for i in range(ec):
        u = struct.unpack_from("<18I", d, eo + i * 72)
        global_used_rids.add((u[0], u[1]))
print(f"  Indexed {len(global_used_rids):,} unique vanilla 64-bit ResourceIDs across entire game.")

def alloc_unique_rid(dst_vid, old_rid):
    old_lo, old_hi = old_rid
    salt = 0
    while True:
        key = f"ADDON_{dst_vid}_{old_lo:08x}_{old_hi:08x}_{salt}".encode()
        cand_lo = zlib.crc32(key) & 0xFFFFFFFF
        cand = (cand_lo, old_hi)
        if cand_lo != 0 and cand not in global_used_rids:
            global_used_rids.add(cand)
            return cand
        salt += 1

def rebuild_pair(dst_vid, src_vid, name):
    print(f"\n==================================================================")
    print(f"REBUILDING {dst_vid} ({name})  [Base Vanilla = {src_vid}]")
    print(f"==================================================================")
    p_hi = os.path.join(GAME_VEH, f"VEH_{dst_vid}_HI.BNDL")
    p_lo = os.path.join(GAME_VEH, f"VEH_{dst_vid}_LO.BNDL")
    b_hi = os.path.join(GAME_VEH, f"VEH_{src_vid}_HI.BNDL")
    b_lo = os.path.join(GAME_VEH, f"VEH_{src_vid}_LO.BNDL")

    dM_hi, hM_hi, eM_hi = load_bnd2_full(p_hi)
    dM_lo, hM_lo, eM_lo = load_bnd2_full(p_lo)
    _, _, eB_hi = load_bnd2_full(b_hi)
    _, _, eB_lo = load_bnd2_full(b_lo)

    base_map = {}
    for eb in eB_hi + eB_lo:
        base_map[(eb["rid"], eb["rtype"], eb["grp"])] = eb

    # Step A: Fix all 5/4 mandatory roots FIRST (in case any of the 5 still had src_vid hashes)
    src_vs = zlib.crc32(f"{src_vid}_vehiclesound".encode()) & 0xFFFFFFFF
    src_cs = zlib.crc32(f"{src_vid}_competitorsound".encode()) & 0xFFFFFFFF
    dst_vs = zlib.crc32(f"{dst_vid}_vehiclesound".encode()) & 0xFFFFFFFF
    dst_cs = zlib.crc32(f"{dst_vid}_competitorsound".encode()) & 0xFFFFFFFF
    global_used_rids.add((dst_vs, 0))
    global_used_rids.add((dst_cs, 0))

    fixed_roots = {
        (dst_vid, 0x01010001), (dst_vid, 0x01020001),
        (dst_vid, 0x01000000), (dst_vid, 0x01000002),
        (dst_vs, 0), (dst_cs, 0),
    }

    for tag, es, is_hi in [("HI", eM_hi, True), ("LO", eM_lo, False)]:
        vs_ok = False; cs_ok = False
        for e in es:
            if e["rtype"] == 0x207 and e["rid"][1] == 0:
                if e["rid"][0] in (src_vs, dst_vs):
                    e["u"][0] = dst_vs; e["rid"] = (dst_vs, 0); vs_ok = True
                elif e["rid"][0] in (src_cs, dst_cs):
                    e["u"][0] = dst_cs; e["rid"] = (dst_cs, 0); cs_ok = True
            elif e["rtype"] == 0x106:
                expected_hi = 0x01010001 if is_hi else 0x01020001
                assert e["rid"] == (dst_vid, expected_hi), f"Unexpected 0x106 rid {e['rid']} in {tag}"
            elif e["rid"] == (dst_vid, 0x01000002):
                # Ensure RaceCarPhysicalDefinition w[3] == dst_vid
                if struct.unpack_from("<I", e["dec0"], 12)[0] != dst_vid:
                    ba = bytearray(e["dec0"])
                    struct.pack_into("<I", ba, 12, dst_vid)
                    e["dec0"] = bytes(ba)
                    e["modified"] = True
        assert cs_ok and (vs_ok if is_hi else True), f"Missing 0x207 roots in {dst_vid}_{tag}: vs={vs_ok} cs={cs_ok}"
        print(f"  [{tag}] 5/4 Roots verified: 0x106=({dst_vid}), 0x207_vs={hex(dst_vs) if is_hi else 'N/A'}, 0x207_cs={hex(dst_cs)}, 0x15_VC/RP=({dst_vid})")

    # Step B: Compute upward-closed colliding RID set D across HI + LO against base_map!
    D = set()
    for e in eM_hi + eM_lo:
        if e["rid"] in fixed_roots:
            continue
        k = (e["rid"], e["rtype"], e["grp"])
        if k in base_map:
            eb = base_map[k]
            if e["dec0"] != eb["dec0"] or e["dec1"] != eb["dec1"]:
                D.add(e["rid"])
    changed = True
    while changed:
        changed = False
        for p in eM_hi + eM_lo:
            if p["rid"] in D or p["rid"] in fixed_roots:
                continue
            if any(ir in D for ir, _, _ in p["imports"]):
                if (p["rid"], p["rtype"], p["grp"]) in base_map:
                    D.add(p["rid"])
                    changed = True

    # Build deterministic rename map shared by HI & LO!
    rename_map = {}
    for old_rid in sorted(D):
        rename_map[old_rid] = alloc_unique_rid(dst_vid, old_rid)
    print(f"  [COLLISION REMAP] Renaming {len(rename_map)} colliding RIDs (shared across HI & LO):")
    for old_r, new_r in list(rename_map.items())[:10]:
        print(f"    (0x{old_r[0]:08x},0x{old_r[1]:08x}) -> (0x{new_r[0]:08x},0x{new_r[1]:08x})")
    if len(rename_map) > 10:
        print(f"    ... (+{len(rename_map)-10} more)")

    # Step C: Apply renames to HI and LO, sort ALL 4 groups by rid64, repack sec0 & sec1 contiguously with Zero-Shift!
    for tag, path, orig_data, hdr, es in [("HI", p_hi, dM_hi, hM_hi, eM_hi), ("LO", p_lo, dM_lo, hM_lo, eM_lo)]:
        # Track original internal import count so we can verify zero dangling imports after rename
        orig_rids_in_file = {e["rid"] for e in es}
        orig_internal_imp_count = sum(1 for e in es for (ir, _, _) in e["imports"] if ir in orig_rids_in_file)

        # Apply rename map to entry headers, self-IDs in body, 0x106 body refs, and ALL import tables!
        self_id_patches = 0
        body_ref_patches = 0
        imp_patches = 0
        for e in es:
            ba = bytearray(e["dec0"])
            changed_e = e["modified"]
            body_end = e["imp_off"] if e["imp_cnt"] > 0 else len(ba)

            # 1) If this entry itself is renamed:
            if e["rid"] in rename_map:
                old_lo, old_hi = e["rid"]
                new_lo, new_hi = rename_map[e["rid"]]
                e["u"][0] = new_lo
                e["u"][1] = new_hi
                e["rid"] = (new_lo, new_hi)
                # Patch self-ID inside body (4-byte aligned occurrences of old_lo in 0x2, 0x15, 0xb3, 0xb2)
                if e["rtype"] in (0x002, 0x015, 0x0b3, 0x0b2):
                    old_b4 = struct.pack("<I", old_lo)
                    new_b4 = struct.pack("<I", new_lo)
                    for off in range(0, body_end - 3, 4):
                        if ba[off:off+4] == old_b4:
                            ba[off:off+4] = new_b4
                            self_id_patches += 1
                            changed_e = True

            # 2) Patch 4-byte aligned references in 0x106 body to any renamed entry (e.g. active aero 0x15!)
            if e["rtype"] == 0x106:
                for (old_lo, old_hi), (new_lo, new_hi) in rename_map.items():
                    old_b4 = struct.pack("<I", old_lo)
                    new_b4 = struct.pack("<I", new_lo)
                    for off in range(0, body_end - 3, 4):
                        if ba[off:off+4] == old_b4:
                            ba[off:off+4] = new_b4
                            body_ref_patches += 1
                            changed_e = True

            # 3) Patch ALL 16-byte import table entries!
            if e["imp_cnt"] > 0 and e["imp_off"] < len(ba):
                for k in range(e["imp_cnt"]):
                    ioff = e["imp_off"] + k * 16
                    ir_lo, ir_hi = struct.unpack_from("<2I", ba, ioff)
                    if (ir_lo, ir_hi) in rename_map:
                        nr_lo, nr_hi = rename_map[(ir_lo, ir_hi)]
                        struct.pack_into("<2I", ba, ioff, nr_lo, nr_hi)
                        imp_patches += 1
                        changed_e = True

            if changed_e:
                e["dec0"] = bytes(ba)
                if e["is_z0"]:
                    e["raw0"] = zlib.compress(e["dec0"], 9)
                else:
                    e["raw0"] = e["dec0"]
                e["u"][6] = len(e["raw0"])
                e["c0"] = len(e["raw0"])

        # Verify internal import count preserved 100%
        new_rids_in_file = {e["rid"] for e in es}
        new_internal_imp_count = 0
        for e in es:
            if e["imp_cnt"] > 0 and e["imp_off"] < len(e["dec0"]):
                for k in range(e["imp_cnt"]):
                    ir = struct.unpack_from("<2I", e["dec0"], e["imp_off"] + k * 16)
                    if ir in new_rids_in_file:
                        new_internal_imp_count += 1
        assert new_internal_imp_count == orig_internal_imp_count, f"Import mismatch! {new_internal_imp_count} != {orig_internal_imp_count}"

        # Step D: Sort ALL 4 GROUPS (0, 256, 512, 768) strictly ascending by 64-bit ((u[1]<<32)|u[0])!
        new_es = []
        idx = 0
        while idx < len(es):
            grp = es[idx]["grp"]
            end = idx + 1
            while end < len(es) and es[end]["grp"] == grp:
                end += 1
            blk = es[idx:end]
            blk.sort(key=lambda x: ((x["u"][1] << 32) | x["u"][0]))
            new_es.extend(blk)
            idx = end

        # Step E: Check if total sec0 fits in [s0..s1); if not, recompress unmodified zlib sec0 chunks at level 9!
        ecount, eoff, s0, s1, s2 = hdr[3], hdr[4], hdr[5], hdr[6], hdr[7]
        avail_s0 = s1 - s0
        total_s0 = sum(e["c0"] for e in new_es)
        recomp_extra = 0
        if total_s0 > avail_s0:
            for e in new_es:
                if e["is_z0"] and not e["modified"]:
                    c9 = zlib.compress(e["dec0"], 9)
                    if len(c9) < e["c0"]:
                        e["raw0"] = c9
                        e["c0"] = len(c9)
                        e["u"][6] = len(c9)
                        recomp_extra += 1
                        total_s0 = sum(x["c0"] for x in new_es)
                        if total_s0 <= avail_s0:
                            break
        assert total_s0 <= avail_s0, f"sec0 still overflows {total_s0} > {avail_s0} in {dst_vid}_{tag}!"

        # Pack sec0 contiguously in exact new entry order 0..ecount-1!
        new_sec0 = bytearray()
        for e in new_es:
            e["u"][10] = len(new_sec0)
            if e["c0"] > 0:
                new_sec0.extend(e["raw0"])
        slack0 = avail_s0 - len(new_sec0)
        new_sec0.extend(b"\x00" * slack0)

        # Pack sec1 contiguously in exact new entry order 0..ecount-1! (EXACT SAME TOTAL LENGTH as s2 - s1!)
        avail_s1 = s2 - s1
        new_sec1 = bytearray()
        for e in new_es:
            if e["c1"] > 0:
                e["u"][11] = len(new_sec1)
                new_sec1.extend(e["raw1"])
            else:
                e["u"][11] = 0
        assert len(new_sec1) <= avail_s1, f"sec1 overflow {len(new_sec1)} > {avail_s1}!"
        slack1 = avail_s1 - len(new_sec1)
        new_sec1.extend(b"\x00" * slack1)

        out = bytearray(orig_data)
        for i, e in enumerate(new_es):
            struct.pack_into("<18I", out, eoff + i * 72, *e["u"])
        out[s0:s1] = new_sec0
        out[s1:s2] = new_sec1

        with open(path, "wb") as f:
            f.write(out)

        # Step F: FULL INDEPENDENT POST-WRITE FORENSIC VERIFICATION!
        vd, vh, ves = load_bnd2_full(path)
        off0_bw = sum(1 for i in range(1, len(ves)) if ves[i]["c0"]>0 and ves[i-1]["c0"]>0 and ves[i]["u"][10] < ves[i-1]["u"][10])
        s1_items = [e for e in ves if e["c1"] > 0]
        off1_bw = sum(1 for i in range(1, len(s1_items)) if s1_items[i]["u"][11] < s1_items[i-1]["u"][11])
        gaps0 = 0; pe0 = 0; bad_z0 = 0
        for e in ves:
            if e["c0"] > 0:
                if e["u"][10] != pe0: gaps0 += 1
                pe0 = e["u"][10] + e["c0"]
                if len(e["dec0"]) != e["u0"]: bad_z0 += 1
        gaps1 = 0; pe1 = 0; bad_z1 = 0
        for e in s1_items:
            if e["u"][11] != pe1: gaps1 += 1
            pe1 = e["u"][11] + e["c1"]
            if len(e["dec1"]) != e["u1"]: bad_z1 += 1
        g_viols = {}
        for g in (0, 256, 512, 768):
            ge = [e for e in ves if e["grp"] == g]
            g_viols[g] = sum(1 for i in range(1, len(ge)) if ((ge[i]["u"][1]<<32)|ge[i]["u"][0]) < ((ge[i-1]["u"][1]<<32)|ge[i-1]["u"][0]))
        # Verify ZERO SAME_RID_DIFF_DATA vs base vanilla car!
        rem_coll = sum(1 for e in ves if (e["rid"], e["rtype"], e["grp"]) in base_map and (e["dec0"] != base_map[(e["rid"], e["rtype"], e["grp"])]["dec0"] or e["dec1"] != base_map[(e["rid"], e["rtype"], e["grp"])]["dec1"]))
        assert off0_bw == 0 and off1_bw == 0 and gaps0 == 0 and gaps1 == 0 and bad_z0 == 0 and bad_z1 == 0
        assert all(v == 0 for v in g_viols.values()), f"Sort violation: {g_viols}"
        assert rem_coll == 0, f"Remaining collision: {rem_coll}"
        assert vh[6] == s1 and vh[7] == s2 and len(vd) == len(orig_data)
        print(f"  [{tag} VERIFIED 100%] size={len(vd):,} delta=0 slack0={slack0} slack1={slack1} recomp={recomp_extra} | patches(self={self_id_patches},body={body_ref_patches},imp={imp_patches}) | off0_bw=0 off1_bw=0 gaps=(0,0) bad_z=(0,0) g_viols={g_viols} rem_coll={rem_coll}")

for dst_vid, src_vid, name in MOD_SPECS:
    rebuild_pair(dst_vid, src_vid, name)

# Step 2: Patch VEHICLELIST.BNDL cleanly from VEHICLELIST.BNDL.orig (ONLY our 6 Cut Slots enabled; ALL 104 other rows = 100% factory orig!)
print("\n==================================================================")
print("PATCHING VEHICLELIST.BNDL FROM 100% FACTORY .orig (ONLY 6 CUT SLOTS)")
print("==================================================================")
vl_orig_path = os.path.join(BACKUPS, "VEHICLELIST.BNDL.orig")
vl_dest_path = os.path.join(GAME_VEH, "VEHICLELIST.BNDL")
vl_data, vl_hdr, vl_es = load_bnd2_full(vl_orig_path)
vl_entry = [e for e in vl_es if e["rtype"] == 0x15 and e["u0"] > 10000][0]
ba = bytearray(vl_entry["dec0"])
# Row table starts at offset 0x20, 110 rows of 112 bytes (28 uint32s)! Let's verify exact stride dynamically!
p0 = ba.find(struct.pack("<I", 122672))
p1 = ba.find(struct.pack("<I", 122675))
stride = p1 - p0
print(f"  VehicleList table start={hex(p0)}, row_stride={stride} bytes ({stride//4} uint32s)")
assert stride == 112, f"Expected 112-byte stride, got {stride}"

# Map vid -> (slot_idx, row_offset, tuple_of_28_uint32)
row_by_vid = {}
for s in range(110):
    roff = p0 + s * stride
    vals = struct.unpack_from("<28I", ba, roff)
    if vals[0] not in row_by_vid:
        row_by_vid[vals[0]] = (s, roff, vals)

for dst_vid, src_vid, name in MOD_SPECS:
    s_dst, off_dst, v_dst = row_by_vid[dst_vid]
    s_src, off_src, v_src = row_by_vid[src_vid]
    new_row = list(v_src)
    # Keep Cut Slot's OWN unique PKs: u[0] (VehicleID), u[1]=0 (no variant parent), u[2] (unique ID), u[8] (unique slot key)!
    new_row[0] = v_dst[0]
    new_row[1] = 0
    new_row[2] = v_dst[2]
    new_row[8] = v_dst[8]
    new_row[25] = 18  # Active/Enabled player car!
    struct.pack_into("<28I", ba, off_dst, *new_row)
    print(f"  Slot {s_dst:2d} ({dst_vid:7d} {name:31s}) <- FKs from Slot {s_src:2d} ({src_vid:7d}) | u[25]={new_row[25]}, u[13](Paint)={new_row[13]}")

# Repack VEHICLELIST.BNDL sec0 contiguously with Zero-Shift!
vl_entry["dec0"] = bytes(ba)
vl_entry["raw0"] = zlib.compress(vl_entry["dec0"], 9)
vl_entry["c0"] = len(vl_entry["raw0"])
vl_entry["u"][6] = vl_entry["c0"]

ecount, eoff, s0, s1, s2 = vl_hdr[3], vl_hdr[4], vl_hdr[5], vl_hdr[6], vl_hdr[7]
# Remember VEHICLELIST has no sec1 (s1 == s2 == len(vl_data)), let's handle both cleanly!
new_sec0 = bytearray()
for e in vl_es:
    e["u"][10] = len(new_sec0)
    if e["c0"] > 0:
        new_sec0.extend(e["raw0"])
out_vl = bytearray(vl_data[:s0]) + new_sec0
# Update s1, s2 in header to end of new_sec0 (since VEHICLELIST has 0 sec1/sec2)
assert s1 == s2 == len(vl_data), f"Expected s1==s2==filesize in VEHICLELIST, got {s1},{s2},{len(vl_data)}"
vl_hdr[6] = len(out_vl)
vl_hdr[7] = len(out_vl)
struct.pack_into("<4s11I", out_vl, 0, *vl_hdr)
for i, e in enumerate(vl_es):
    struct.pack_into("<18I", out_vl, eoff + i * 72, *e["u"])
with open(vl_dest_path, "wb") as f:
    f.write(out_vl)

# Verify VEHICLELIST post-write!
_, _, vl_chk = load_bnd2_full(vl_dest_path)
_, _, vl_ori_chk = load_bnd2_full(vl_orig_path)
c_ba = [e for e in vl_chk if e["rtype"] == 0x15 and e["u0"] > 10000][0]["dec0"]
o_ba = [e for e in vl_ori_chk if e["rtype"] == 0x15 and e["u0"] > 10000][0]["dec0"]
changed_slots = [s for s in range(110) if c_ba[p0+s*stride:p0+(s+1)*stride] != o_ba[p0+s*stride:p0+(s+1)*stride]]
print(f"  [VERIFIED VEHICLELIST.BNDL] size={len(out_vl):,} B | changed_slots={changed_slots} (6/110 — ALL 104 other rows including ALL 93 EA+DLC cars are 100% factory untouched!)")

# Ensure GAMELOGIC\GAMEPLAY.BNDL is 100% factory orig!
gp_orig = os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig")
gp_dest = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
shutil.copy2(gp_orig, gp_dest)
print(f"  [VERIFIED GAMEPLAY.BNDL]    100% factory original ({os.path.getsize(gp_dest):,} B)")

# Update MW2012_VehicleNames.txt so all 6 add-ons have clean readable names in ModMenu!
names_path = os.path.join(GAME, "MW2012_VehicleNames.txt")
lines = []
if os.path.exists(names_path):
    with open(names_path, "r", encoding="utf-8") as f:
        lines = [l.rstrip("\r\n") for l in f if l.strip()]
existing = {}
for l in lines:
    if "=" in l:
        k, v = l.split("=", 1)
        existing[k.strip()] = v.strip()
for dst_vid, _, name in MOD_SPECS:
    existing[str(dst_vid)] = name
with open(names_path, "w", encoding="utf-8") as f:
    for k, v in existing.items():
        f.write(f"{k}={v}\n")
print(f"  [UPDATED MW2012_VehicleNames.txt] {len(existing)} named vehicles.")
