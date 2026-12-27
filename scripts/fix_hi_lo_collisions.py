import hashlib, os, shutil, struct, zlib
from collections import defaultdict

GAME = r"<GAME_DIR>"
VEH_DIR = os.path.join(GAME, "VEHICLES")
BK_DIR = r"<BACKUPS_DIR>\VEH_LO_pre_fix"
ADDONS = [1085448, 1097663, 1160687, 1097968, 1085089, 1644846]
FIX_CARS = [1097663, 1160687, 1097968, 1085089, 1644846]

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
            "grp": u[16] >> 16, "imp_off": u[14], "imp_cnt": u[16] & 0xFFFF,
            "u0": u0, "u1": u1, "z0": z0, "z1": z1,
            "dec0": dec0, "dec1": dec1, "raw0": r0, "raw1": r1,
            "dirty0": False, "dirty1": False,
        })
    return data, hdr, entries

def write_bnd2(path, orig_data, hdr, entries):
    # CRITICAL: Preserve exact group ordering and sort each group by 64-bit (rid_hi<<32)|rid!
    grp_order = []
    by_grp = defaultdict(list)
    for e in entries:
        g = e["u"][16] >> 16
        if g not in by_grp:
            grp_order.append(g)
        by_grp[g].append(e)
    sorted_entries = []
    for g in grp_order:
        grp_list = sorted(by_grp[g], key=lambda x: ((x["u"][1] << 32) | x["u"][0]))
        sorted_entries.extend(grp_list)

    # Recompress dirty entries (keep untouched raw bytes byte-exact!)
    sec0 = bytearray()
    sec1 = bytearray()
    for e in sorted_entries:
        # Section 0
        if e["dirty0"]:
            dec0 = e["dec0"]
            e["u"][2] = (e["u"][2] & 0xF0000000) | len(dec0)
            if e["z0"]:
                raw0 = zlib.compress(dec0, 9)
                if len(raw0) >= len(dec0):
                    raw0 = dec0
            else:
                raw0 = dec0
            e["raw0"] = raw0
            e["u"][6] = len(raw0)
        # Align section 0 to 16 bytes for clean packing? Preserve contiguous packing!
        raw0 = e["raw0"]
        if len(raw0) > 0:
            while len(sec0) % 16 != 0:
                sec0.append(0)
            e["u"][10] = len(sec0)
            sec0.extend(raw0)
            e["u"][6] = len(raw0)
        else:
            e["u"][10] = 0
            e["u"][6] = 0

    for e in sorted_entries:
        if e["dirty1"]:
            dec1 = e["dec1"]
            e["u"][3] = (e["u"][3] & 0xF0000000) | len(dec1)
            if e["z1"]:
                raw1 = zlib.compress(dec1, 9)
            else:
                raw1 = dec1
            e["raw1"] = raw1
            e["u"][7] = len(raw1)
        raw1 = e["raw1"]
        if len(raw1) > 0:
            while len(sec1) % 16 != 0:
                sec1.append(0)
            e["u"][11] = len(sec1)
            sec1.extend(raw1)
            e["u"][7] = len(raw1)
        else:
            e["u"][11] = 0
            e["u"][7] = 0

    # Rebuild file keeping header + prefix before entries, then entries table, then sec0, then sec1
    ec = len(sorted_entries)
    eo = hdr[4]
    new_hdr = list(hdr)
    prefix = bytearray(orig_data[:eo])
    ent_tbl = bytearray(ec * 72)
    for i, e in enumerate(sorted_entries):
        struct.pack_into("<18I", ent_tbl, i * 72, *e["u"])

    # Align s0 to 128 bytes (matching standard BND2 alignment)
    s0_off = eo + len(ent_tbl)
    pad0 = (128 - (s0_off % 128)) % 128
    # Wait: keep exact original s0 offset if it already fits!
    if s0_off <= hdr[5]:
        pad0 = hdr[5] - s0_off
    s0 = s0_off + pad0
    s1_off = s0 + len(sec0)
    pad1 = (128 - (s1_off % 128)) % 128
    s1 = s1_off + pad1

    out = prefix + ent_tbl + (b"\x00" * pad0) + sec0 + (b"\x00" * pad1) + sec1
    new_hdr[3] = ec
    new_hdr[5] = s0
    new_hdr[6] = s1
    new_hdr[7] = len(out)
    new_hdr[8] = len(out)
    # Match orig hdr[2] semantics: some BND2s have hdr[2]==len(out), others ==0x...; check orig!
    if hdr[2] == len(orig_data):
        new_hdr[2] = len(out)
    struct.pack_into("<4s11I", out, 0, *new_hdr)
    with open(path, "wb") as f:
        f.write(out)

# Collect ALL existing (rid, hi) across ALL 209 VEH_*.BNDL files to guarantee 0 collisions!
used_keys = set()
all_veh = sorted(f for f in os.listdir(VEH_DIR) if f.startswith("VEH_") and f.endswith(".BNDL"))
for fn in all_veh:
    _, _, es = load_bnd2(os.path.join(VEH_DIR, fn))
    for e in es:
        used_keys.add((e["rid"], e["hi"]))
print(f"Loaded {len(all_veh)} VEH_*.BNDL files, {len(used_keys)} unique (rid, hi) keys in global pool.")

def alloc_rid(tag_str, hi):
    idx = 0
    while True:
        cand = zlib.crc32(f"KRLO_{tag_str}_{idx}".encode()) & 0xFFFFFFFF
        if cand != 0 and (cand, hi) not in used_keys:
            used_keys.add((cand, hi))
            return cand
        idx += 1

os.makedirs(BK_DIR, exist_ok=True)
for vid in FIX_CARS:
    lo_path = os.path.join(VEH_DIR, f"VEH_{vid}_LO.BNDL")
    bk_path = os.path.join(BK_DIR, f"VEH_{vid}_LO.BNDL")
    if not os.path.exists(bk_path):
        shutil.copy2(lo_path, bk_path)
    # Always read from clean pre-fix backup so script is idempotent!
    raw_hi, hdr_hi, ehi = load_bnd2(os.path.join(VEH_DIR, f"VEH_{vid}_HI.BNDL"))
    raw_lo, hdr_lo, elo = load_bnd2(bk_path)
    mh = {(e["rid"], e["hi"]): e for e in ehi}

    # Find ALL (rid, hi) in LO that collide with HI (different dec0 or dec1)
    to_rehash = {}   # (old_rid, hi) -> new_rid
    synced_0x15 = 0

    for e in elo:
        k = (e["rid"], e["hi"])
        if k not in mh:
            continue
        eh = mh[k]
        same0 = (hashlib.md5(e["dec0"]).digest() == hashlib.md5(eh["dec0"]).digest())
        same1 = (hashlib.md5(e["dec1"]).digest() == hashlib.md5(eh["dec1"]).digest())
        if same0 and same1:
            continue
        if e["rt"] == 0x15 and vid == 1644846:
            # Sync the 6 wheel/track physics floats in LO to match HI identically!
            assert len(e["dec0"]) == len(eh["dec0"]) and len(e["dec1"]) == len(eh["dec1"])
            e["dec0"] = eh["dec0"]
            e["dec1"] = eh["dec1"]
            e["dirty0"] = True
            if e["u1"] > 0:
                e["dirty1"] = True
            synced_0x15 += 1
        else:
            new_r = alloc_rid(f"{vid}_{e['rt']:x}_{e['rid']:x}", e["hi"])
            to_rehash[k] = new_r

    # Also on Supra 1644846, verify all 0x2 Materials referencing a re-hashed 0x1 Texture get re-hashed too (upward closure)!
    changed = True
    while changed:
        changed = False
        for e in elo:
            k = (e["rid"], e["hi"])
            if k in to_rehash:
                continue
            io, ic = e["imp_off"], e["imp_cnt"]
            refs_rehashed = False
            for j in range(ic):
                if io + j*16 + 16 <= len(e["dec0"]):
                    tid, thi, _, _ = struct.unpack_from("<4I", e["dec0"], io + j*16)
                    if (tid, thi) in to_rehash:
                        refs_rehashed = True
                        break
            if refs_rehashed and k in mh:
                # Only re-hash the parent if the parent itself also exists in HI! (If LO-only like 0x106 or 0xf7079eeb, just update its import table!)
                new_r = alloc_rid(f"{vid}_up_{e['rt']:x}_{e['rid']:x}", e["hi"])
                to_rehash[k] = new_r
                changed = True

    # Apply re-hash to self IDs (u[0] and Material dec0+0x00 if matching old_rid)
    for e in elo:
        k = (e["rid"], e["hi"])
        if k in to_rehash:
            old_r = e["rid"]
            new_r = to_rehash[k]
            e["u"][0] = new_r
            e["rid"] = new_r
            # Update self-ID at dec0+0x00 for 0x2 Materials (and any resource whose dec0[0:4] == old_r)
            if e["rt"] == 0x2 and len(e["dec0"]) >= 4 and struct.unpack_from("<I", e["dec0"], 0)[0] == old_r:
                ba = bytearray(e["dec0"])
                struct.pack_into("<I", ba, 0, new_r)
                e["dec0"] = bytes(ba)
                e["dirty0"] = True

    # Apply import-table updates across ALL entries in LO
    imp_updates = 0
    for e in elo:
        io, ic = e["imp_off"], e["imp_cnt"]
        if ic == 0 or io >= len(e["dec0"]):
            continue
        ba = None
        for j in range(ic):
            off = io + j * 16
            if off + 16 <= len(e["dec0"]):
                tid, thi = struct.unpack_from("<2I", e["dec0"], off)
                if (tid, thi) in to_rehash:
                    if ba is None:
                        ba = bytearray(e["dec0"])
                    struct.pack_into("<I", ba, off, to_rehash[(tid, thi)])
                    imp_updates += 1
        if ba is not None:
            e["dec0"] = bytes(ba)
            e["dirty0"] = True

    write_bnd2(lo_path, raw_lo, hdr_lo, elo)
    print(f"Fixed VEH_{vid}_LO.BNDL: rehashed={len(to_rehash)}, synced_0x15={synced_0x15}, imp_updates={imp_updates}")

print("\nDONE! Run full_re_audit.py to verify.")
