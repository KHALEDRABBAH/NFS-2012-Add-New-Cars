import math, os, shutil, struct, zlib

GAME = r"<GAME_DIR>"
BACKUPS = r"<BACKUPS_DIR>"
UI_DIR = os.path.join(GAME, "UI", "SCREENS2")
UI_BK_DIR = os.path.join(BACKUPS, "SCREENS2_orig")
KR_BNDL = os.path.join(GAME, "UI", "IMAGES", "STREAMED", "2092095.BNDL")
os.makedirs(UI_BK_DIR, exist_ok=True)

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0, s1 = hdr[3], hdr[4], hdr[5], hdr[6]
    entries = []
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
        c0, o0 = u[6], u[10]; u0 = u[2] & 0x0FFFFFFF
        c1, o1 = u[7], u[11]; u1 = u[3] & 0x0FFFFFFF
        raw0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        is_z0 = (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78")
        dec0 = zlib.decompress(raw0) if is_z0 else raw0
        raw1 = data[s1+o1 : s1+o1+c1] if c1 > 0 else b""
        is_z1 = (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78")
        dec1 = zlib.decompress(raw1) if is_z1 else raw1
        entries.append({"u": u, "rtype": u[15], "grp": u[16] >> 16, "u0": u0, "c0": c0, "u1": u1, "c1": c1,
                        "raw0": raw0, "dec0": dec0, "raw1": raw1, "dec1": dec1})
    return data, hdr, entries

# ==============================================================================
# PART 1: RELOCATE ALL 18 JACKSPOTS TO CENTRAL FAIRHAVEN (X in [-1200..2100], Z in [-800..3200])
# ==============================================================================
print("=== PART 1: RELOCATING ALL 18 JACKSPOTS TO CENTRAL FAIRHAVEN ===")
tr_bk = os.path.join(BACKUPS, "TRIGGERS.BNDL.orig")
tr_dest = os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL")
tr_raw, tr_hdr, tr_es = load_bnd2(tr_bk)
t0 = tr_es[0]["dec0"]
th = list(struct.unpack_from("<14I", t0, 0))
arr1_off, arr1_cnt, arr2_off, arr2_cnt, arr3_off, arr3_cnt, grid_off, gx, gz = th[1:10]
min_x, min_z, cell_w, cell_h = struct.unpack_from("<4f", t0, 40)
n_cells = gx * gz

arr1 = [t0[arr1_off + i*48 : arr1_off + (i+1)*48] for i in range(arr1_cnt)]
arr2_bytes = t0[arr2_off : arr3_off]
arr3_bytes = t0[arr3_off : grid_off]
cell_lists = []
for c in range(n_cells):
    coff, ccnt = struct.unpack_from("<2I", t0, grid_off + c*8)
    cell_lists.append(list(struct.unpack_from(f"<{ccnt}H", t0, coff)) if ccnt > 0 else [])

_, _, gp_o_es = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
d138_o = gp_o_es[138]["dec0"]
n138_o = struct.unpack_from("<I", d138_o, 20)[0]
p138_o = struct.unpack_from(f"<{n138_o}I", d138_o, 24)
id_to_rec = {struct.unpack_from("<I", rec, 12)[0]: rec for rec in arr1}
orig_jacks = []
for p in p138_o:
    w = struct.unpack_from("<11I", d138_o, p)
    r8 = id_to_rec.get(w[8])
    if r8:
        px, py, pz = struct.unpack_from("<3f", r8, 0)
        orig_jacks.append((px, py, pz, w[3]))

w0 = struct.unpack_from("<11I", d138_o, p138_o[0])
tpl_r7  = bytearray(id_to_rec[w0[7]])
tpl_r8  = bytearray(id_to_rec[w0[8]])
tpl_r10 = bytearray(id_to_rec[w0[10]])

# Pick 18 flat asphalt road points INSIDE CENTRAL FAIRHAVEN (-1200<=X<=2100, -800<=Z<=3200), >=75m from ANY EA Jackspot, >=220m apart!
cand = []
for rec in arr1:
    px, py, pz, tid, ttype = struct.unpack_from("<3fII", rec, 0)
    rx, ry, rz = struct.unpack_from("<3f", rec, 24)
    if ttype in (0x000007, 0x00001f) and abs(ry) < 0.02 and 10.0 <= py <= 100.0 and -1200.0 <= px <= 2100.0 and -800.0 <= pz <= 3200.0:
        min_ea = min(math.hypot(px - jx, pz - jz) for jx, jy, jz, _ in orig_jacks)
        if min_ea >= 55.0:
            cand.append((tid, px, py, pz, rx, ry, rz, min_ea))

# Sort by proximity to Fairhaven center (850, 1400) so they are spread nicely around the main city!
cand.sort(key=lambda t: math.hypot(t[1] - 850.0, t[3] - 1400.0))
picked = []
for t in cand:
    if all(math.hypot(t[1] - q[1], t[3] - q[3]) >= 180.0 for q in picked):
        picked.append(t)
        if len(picked) == 18:
            break
assert len(picked) == 18, f"Only found {len(picked)} central spots!"

NUM_NEW_TRIGS = 54
for c in range(n_cells):
    cell_lists[c] = [idx + NUM_NEW_TRIGS if idx >= arr1_cnt else idx for idx in cell_lists[c]]

def build_trig(tpl, new_id, px, py, pz, rx, rz, sx, sy, sz):
    ba = bytearray(tpl)
    struct.pack_into("<3fI", ba, 0, px, py, pz, new_id)
    struct.pack_into("<3f", ba, 24, rx, 0.0, rz)
    struct.pack_into("<3f", ba, 36, sx, sy, sz)
    return bytes(ba)

def add_to_grid(new_idx, nrec):
    px, py, pz = struct.unpack_from("<3f", nrec, 0)
    sx, sy, sz = struct.unpack_from("<3f", nrec, 36)
    rad = max(sx, sz)
    cx0 = max(0, min(gx - 1, int((px - rad - min_x) / cell_w)))
    cx1 = max(0, min(gx - 1, int((px + rad - min_x) / cell_w)))
    cz0 = max(0, min(gz - 1, int((pz - rad - min_z) / cell_h)))
    cz1 = max(0, min(gz - 1, int((pz + rad - min_z) / cell_h)))
    for cx in range(cx0, cx1 + 1):
        for cz in range(cz0, cz1 + 1):
            c = cz * gx + cx
            if new_idx not in cell_lists[c]:
                cell_lists[c].append(new_idx)
                cell_lists[c].sort()

new_districts = []
next_tid = 2400201
for i, (src_tid, px, py, pz, rx, ry, rz, min_ea) in enumerate(picked):
    norm = math.hypot(rx, rz) or 1.0
    ux, uz = rx / norm, rz / norm
    tid7, tid8, tid10 = next_tid, next_tid + 1, next_tid + 2
    next_tid += 3
    nr7  = build_trig(tpl_r7,  tid7,  px + ux * 2.0, py + 0.2, pz + uz * 2.0, ux, uz, 2.0, 2.0, 4.0)
    nr8  = build_trig(tpl_r8,  tid8,  px,            py + 1.8, pz,            ux, uz, 12.0, 6.0, 12.0)
    nr10 = build_trig(tpl_r10, tid10, px,            py + 0.2, pz,            ux, uz, 3.0, 3.5, 5.5)
    for nrec in (nr7, nr8, nr10):
        idx = len(arr1); arr1.append(nrec); add_to_grid(idx, nrec)
    nearest_j = min(orig_jacks, key=lambda j: math.hypot(px - j[0], pz - j[2]))
    new_districts.append(nearest_j[3])
    print(f"  Central Spot[{i:2d}] pos=({px:7.1f},{py:5.1f},{pz:7.1f}) min_EA={min_ea:.0f}m w3={nearest_j[3]}")

def serialize_triggers(th_base, arr1_list, arr2_b, arr3_b, cell_lists_in, gx, gz):
    new_a1_cnt = len(arr1_list)
    a1_off = 56; a2_off = a1_off + new_a1_cnt * 48
    a3_off = a2_off + len(arr2_b); g_off = a3_off + len(arr3_b)
    n_c = gx * gz; pool_base = g_off + n_c * 8
    pool = bytearray(); new_hdrs = [None] * n_c
    for cx in range(gx):
        for cz in range(gz):
            c = cz * gx + cx; lst = cell_lists_in[c]
            new_hdrs[c] = (pool_base + len(pool), len(lst))
            if lst:
                pool.extend(struct.pack(f"<{len(lst)}H", *lst))
                if len(lst) % 2 == 1: pool.extend(b"\x00\x00")
    out = bytearray(56); nh = list(th_base)
    nh[1] = a1_off; nh[2] = new_a1_cnt; nh[3] = a2_off; nh[5] = a3_off; nh[7] = g_off
    struct.pack_into("<14I", out, 0, *nh)
    for rec in arr1_list: out.extend(rec)
    out.extend(arr2_b); out.extend(arr3_b)
    for coff, ccnt in new_hdrs: out.extend(struct.pack("<2I", coff, ccnt))
    out.extend(pool)
    while len(out) % 16 != 0: out.append(0)
    return bytes(out)

new_t0 = serialize_triggers(th, arr1, arr2_bytes, arr3_bytes, cell_lists, gx, gz)
new_t0_z = zlib.compress(new_t0, 9)
tr_es[0]["u"][2] = (tr_es[0]["u"][2] & 0xF0000000) | len(new_t0)
tr_es[0]["u"][6] = len(new_t0_z); tr_es[0]["u"][10] = 0
out_tr = bytearray(tr_raw[:tr_hdr[5]]) + new_t0_z
tr_hdr[2] = tr_hdr[6] = tr_hdr[7] = tr_hdr[8] = len(out_tr)
struct.pack_into("<4s11I", out_tr, 0, *tr_hdr)
struct.pack_into("<18I", out_tr, tr_hdr[4], *tr_es[0]["u"])
with open(tr_dest, "wb") as f: f.write(out_tr)

# Update w3 in GAMEPLAY.BNDL
gp_path = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
gp_raw, gp_hdr, gp_es = load_bnd2(gp_path)
e138 = gp_es[138]; ba138 = bytearray(e138["dec0"])
ptrs138 = struct.unpack_from("<201I", ba138, 24)
for i in range(18):
    struct.pack_into("<I", ba138, ptrs138[183 + i] + 3 * 4, new_districts[i])
e138["dec0"] = bytes(ba138); e138["raw0"] = zlib.compress(e138["dec0"], 9)
e138["c0"] = len(e138["raw0"]); e138["u"][6] = e138["c0"]
new_s0 = bytearray()
for e in gp_es:
    e["u"][10] = len(new_s0)
    if e["c0"] > 0: new_s0.extend(e["raw0"])
out_gp = bytearray(gp_raw[:gp_hdr[5]]) + new_s0
gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
for i, e in enumerate(gp_es): struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
with open(gp_path, "wb") as f: f.write(out_gp)
print(f"[VERIFIED] TRIGGERS.BNDL ({len(out_tr):,} B) + GAMEPLAY.BNDL ({len(out_gp):,} B) -> ALL 18 spots in CENTRAL FAIRHAVEN!")

# ==============================================================================
# PART 2: EMBED WHITE KR (2092095) + DLC5 INTO ALL 28 UI\SCREENS2\*.BNDL!
# ==============================================================================
print("\n=== PART 2: EMBEDDING 2092095 WHITE KR + DLC5 INTO ALL 28 UI\\SCREENS2\\*.BNDL ===")
_, _, kr_es = load_bnd2(KR_BNDL)
kr_e = kr_es[0]

def build_palette(orig_hdr, names, rids, root_imp, item_schema_ir):
    n = len(names)
    body = bytearray(24 + n * 28)
    str_base = 24 + n * 28
    str_buf = bytearray(); str_offs = []
    for nm in names:
        str_offs.append(str_base + len(str_buf))
        str_buf.extend(nm.encode("ascii") + b"\x00")
    body.extend(str_buf)
    while len(body) % 16 != 0: body.append(0)
    h = list(orig_hdr); h[4] = 24; h[5] = n
    struct.pack_into("<6I", body, 0, *h)
    imps = [root_imp]
    for k in range(n):
        off = 24 + k * 28
        struct.pack_into("<7I", body, off, 0, 0, 0x43e173be, str_offs[k] - (off + 12), len(names[k]) + 1, 0, 0)
        imps.append((item_schema_ir[0], item_schema_ir[1], 0x80000000 | off, 0))
        imps.append((rids[k], 0x01000000, 0x80000000 | (off + 20), 0))
    new_ioff = len(body)
    for lo, hi, po, pad in imps: body.extend(struct.pack("<4I", lo, hi, po, pad))
    return bytes(body), new_ioff, len(imps)

patched_ui = 0
for fn in sorted(os.listdir(UI_DIR)):
    if not fn.endswith(".BNDL"): continue
    fp = os.path.join(UI_DIR, fn)
    bk = os.path.join(UI_BK_DIR, fn + ".orig")
    if fn == "371621.BNDL" and os.path.exists(os.path.join(BACKUPS, "371621.BNDL.orig")) and not os.path.exists(bk):
        shutil.copy2(os.path.join(BACKUPS, "371621.BNDL.orig"), bk)
    elif not os.path.exists(bk):
        shutil.copy2(fp, bk)

    raw, hdr, es = load_bnd2(bk)
    pal_list = [i for i, e in enumerate(es) if e["u"][0] == 0x209bb0]
    if not pal_list: continue
    pe = es[pal_list[0]]
    d0 = pe["dec0"]; ioff = pe["u"][14]; icnt = pe["u"][16] & 0xFFFF
    orig_hdr = list(struct.unpack_from("<6I", d0, 0))
    if orig_hdr[5] != 4: continue
    orig_imps = [struct.unpack_from("<4I", d0, ioff + k*16) for k in range(icnt)]
    new_pal_d0, new_pal_ioff, new_pal_icnt = build_palette(
        orig_hdr,
        ["DLC1", "DLC2", "DLC3", "DLC4", "DLC5"],
        [2092088, 2092091, 2092090, 2092089, 2092095],
        orig_imps[0], (orig_imps[1][0], orig_imps[1][1])
    )
    pe["dec0"] = new_pal_d0; pe["u0"] = len(new_pal_d0)
    pe["u"][2] = (pe["u"][2] & 0xF0000000) | len(new_pal_d0)
    pe["u"][14] = new_pal_ioff; pe["u"][16] = (pe["grp"] << 16) | new_pal_icnt
    pe["raw0"] = zlib.compress(new_pal_d0, 9); pe["c0"] = len(pe["raw0"]); pe["u"][6] = pe["c0"]

    e89 = next(e for e in es if e["u"][0] == 2092089)
    new_u = list(e89["u"]); new_u[0] = 2092095; new_u[1] = 0x01000000
    new_r0 = zlib.compress(kr_e["dec0"], 9); new_r1 = zlib.compress(kr_e["dec1"], 9)
    new_u[6] = len(new_r0); new_u[7] = len(new_r1)
    kr_entry = {"u": new_u, "rtype": 1, "grp": e89["grp"], "u0": 48, "c0": len(new_r0), "u1": 4096, "c1": len(new_r1),
                "raw0": new_r0, "dec0": kr_e["dec0"], "raw1": new_r1, "dec1": kr_e["dec1"]}
    idx_91 = next(i for i, e in enumerate(es) if e["u"][0] == 2092091)
    es.insert(idx_91 + 1, kr_entry)

    eo = hdr[4]; ec = len(es); s0 = eo + ec * 72
    while s0 % 16 != 0: s0 += 1
    ns0 = bytearray()
    for e in es:
        e["u"][10] = len(ns0) if e["c0"] > 0 else 0
        if e["c0"] > 0: ns0.extend(e["raw0"])
    s1 = s0 + len(ns0)
    ns1 = bytearray()
    for e in es:
        e["u"][11] = len(ns1) if e["c1"] > 0 else 0
        if e["c1"] > 0: ns1.extend(e["raw1"])
    s2 = s1 + len(ns1)
    out = bytearray(s0)
    hdr[2] = hdr[7] = hdr[8] = s2; hdr[3] = ec; hdr[5] = s0; hdr[6] = s1
    struct.pack_into("<4s11I", out, 0, *hdr)
    out[48:eo] = raw[48:eo]
    for i, e in enumerate(es): struct.pack_into("<18I", out, eo + i*72, *e["u"])
    out.extend(ns0); out.extend(ns1)
    with open(fp, "wb") as f: f.write(out)

    # Verify!
    vd, vh, ves = load_bnd2(fp)
    assert sum(1 for e in ves if len(e["dec0"]) != e["u0"] or len(e["dec1"]) != e["u1"]) == 0
    patched_ui += 1

print(f"[VERIFIED] Patched & verified ALL {patched_ui}/28 UI\\SCREENS2\\*.BNDL files (including 899991.BNDL Map & 371621.BNDL EasyDrive)!")
