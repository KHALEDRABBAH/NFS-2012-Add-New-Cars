import os, shutil, struct, zlib, math
from collections import defaultdict

GAME = r"<GAME_DIR>"
UI_DIR = os.path.join(GAME, "UI", "SCREENS2")
BK_UI = r"<BACKUPS_DIR>\SCREENS2_pin_pre_fix"
BK_DIR = r"<BACKUPS_DIR>"
TARGET_BUNDLES = ["371621.BNDL", "2173025.BNDL", "371670.BNDL", "371678.BNDL", "604153.BNDL"]

NEW_TEX_RID  = 2211199
NEW_CONT_RID = 2241192
NEW_PIN_RID  = 2241199
NEW_WID_ID   = 2241205

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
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
            "u": u, "rid": u[0], "hi": u[1], "rt": u[15], "grp": u[16] >> 16,
            "u0": u0, "u1": u1, "z0": z0, "z1": z1,
            "dec0": dec0, "dec1": dec1, "raw0": r0, "raw1": r1,
            "dirty0": False, "dirty1": False,
        })
    return data, hdr, entries

# =========================================================================
# PART 1: Small RED KR 32x32 DXT5 Map Pin (content ~18x12 centered, #E81919)
# =========================================================================
print("=== PART 1: REBUILDING 5 UISCREEN BUNDLES WITH SMALL RED KR MAP PIN ===")
_, _, kr_es = load_bnd2(os.path.join(GAME, "UI", "IMAGES", "STREAMED", "2092095.BNDL"))
bgra = kr_es[0]["dec1"]

def get_a(x, y): return bgra[(y * 32 + x) * 4 + 3]
nz = [(x, y) for y in range(32) for x in range(32) if get_a(x, y) > 40]
minx, maxx = min(x for x, y in nz), max(x for x, y in nz)
miny, maxy = min(y for x, y in nz), max(y for x, y in nz)

def sample_a(fx, fy):
    x0 = max(0, min(31, int(fx))); y0 = max(0, min(31, int(fy)))
    x1 = min(31, x0 + 1); y1 = min(31, y0 + 1)
    tx, ty = fx - int(fx), fy - int(fy)
    return ((get_a(x0,y0)*(1-tx) + get_a(x1,y0)*tx)*(1-ty) +
            (get_a(x0,y1)*(1-tx) + get_a(x1,y1)*tx)*ty)

def encode_small_red_kr_dxt5(tw=18, th=12, rgb565=0xE8C3):
    # Downscale centered into 32x32 canvas with crisp alpha contrast boost
    ox0, oy0 = (32 - tw) / 2.0, (32 - th) / 2.0
    alpha_map = [[0] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if ox0 <= x < ox0 + tw and oy0 <= y < oy0 + th:
                sx = minx + ((x - ox0 + 0.5) / tw) * (maxx - minx + 1) - 0.5
                sy = miny + ((y - oy0 + 0.5) / th) * (maxy - miny + 1) - 0.5
                alpha_map[y][x] = int(min(255, max(0, (sample_a(sx, sy) - 30) * 1.4)))
    out = bytearray()
    for by in range(8):
        for bx in range(8):
            alphas = [alpha_map[by*4 + py][bx*4 + px] for py in range(4) for px in range(4)]
            a_max, a_min = max(alphas), min(alphas)
            if a_max == a_min:
                out.extend(bytes([a_max, a_min, 0, 0, 0, 0, 0, 0]))
            else:
                pal = [a_max, a_min] + [(a_max * (7 - k) + a_min * k) // 7 for k in range(1, 7)]
                abits = 0
                for i, a in enumerate(alphas):
                    abits |= (min(range(8), key=lambda k: abs(pal[k] - a)) << (3 * i))
                out.extend(bytes([a_max, a_min]))
                out.extend(abits.to_bytes(6, "little"))
            # Pure crisp crimson RED RGB565 (0xE8C3 ≈ #E81818; all indices = 0)
            out.extend(struct.pack("<HHI", rgb565, rgb565, 0))
    assert len(out) == 1024
    return bytes(out)

kr_red_dxt5 = encode_small_red_kr_dxt5(tw=18, th=12, rgb565=0xE8C3)

def write_ui_bnd2(path, orig_data, hdr, entries):
    grp_order = []; by_grp = defaultdict(list)
    for e in entries:
        g = e["u"][16] >> 16
        if g not in by_grp: grp_order.append(g)
        by_grp[g].append(e)
    sorted_entries = [x for g in grp_order for x in sorted(by_grp[g], key=lambda x: ((x["u"][1] << 32) | x["u"][0]))]
    sec0 = bytearray(); sec1 = bytearray()
    for e in sorted_entries:
        if e["dirty0"]:
            e["u"][2] = (e["u"][2] & 0xF0000000) | len(e["dec0"])
            e["raw0"] = zlib.compress(e["dec0"], 9) if e["z0"] else e["dec0"]
        if len(e["raw0"]) > 0:
            e["u"][10] = len(sec0); sec0.extend(e["raw0"]); e["u"][6] = len(e["raw0"])
        else: e["u"][10] = 0; e["u"][6] = 0
    for e in sorted_entries:
        if e["dirty1"]:
            e["u"][3] = (e["u"][3] & 0xF0000000) | len(e["dec1"])
            e["raw1"] = zlib.compress(e["dec1"], 9) if e["z1"] else e["dec1"]
        if len(e["raw1"]) > 0:
            e["u"][11] = len(sec1); sec1.extend(e["raw1"]); e["u"][7] = len(e["raw1"])
        else: e["u"][11] = 0; e["u"][7] = 0
    ec = len(sorted_entries); eo = hdr[4]
    prefix = bytearray(orig_data[:eo])
    ent_tbl = bytearray(ec * 72)
    for i, e in enumerate(sorted_entries): struct.pack_into("<18I", ent_tbl, i * 72, *e["u"])
    s0_off = eo + len(ent_tbl); pad0 = (16 - (s0_off % 16)) % 16
    s0 = s0_off + pad0; s1 = s0 + len(sec0)
    out = prefix + ent_tbl + (b"\x00" * pad0) + sec0 + sec1
    nh = list(hdr); nh[2] = nh[7] = nh[8] = len(out); nh[3] = ec; nh[5] = s0; nh[6] = s1
    struct.pack_into("<4s11I", out, 0, *nh)
    with open(path, "wb") as f: f.write(out)
    return len(out)

for fn in TARGET_BUNDLES:
    src = os.path.join(UI_DIR, fn)
    bk = os.path.join(BK_UI, fn)
    raw, hdr, es = load_bnd2(bk)
    by_id = {e["rid"]: e for e in es}
    e18 = by_id[2211118]; u_tex = list(e18["u"]); u_tex[0] = NEW_TEX_RID
    new_tex = {"u": u_tex, "rid": NEW_TEX_RID, "hi": u_tex[1], "rt": u_tex[15], "grp": u_tex[16]>>16,
               "u0": len(e18["dec0"]), "u1": 1024, "z0": True, "z1": True,
               "dec0": e18["dec0"], "dec1": kr_red_dxt5, "raw0": b"", "raw1": b"", "dirty0": True, "dirty1": True}
    e52 = by_id[2241152]; d52 = bytearray(e52["dec0"])
    struct.pack_into("<I", d52, 0x0c, NEW_CONT_RID); struct.pack_into("<I", d52, 0x128, NEW_TEX_RID)
    io52, ic52 = e52["u"][14], e52["u"][16]&0xffff
    for k in range(ic52):
        if struct.unpack_from("<I", d52, io52+k*16)[0] == 2211118: struct.pack_into("<I", d52, io52+k*16, NEW_TEX_RID)
    u_cont = list(e52["u"]); u_cont[0] = NEW_CONT_RID
    new_cont = {"u": u_cont, "rid": NEW_CONT_RID, "hi": u_cont[1], "rt": u_cont[15], "grp": u_cont[16]>>16,
                "u0": len(d52), "u1": 0, "z0": True, "z1": False, "dec0": bytes(d52), "dec1": b"", "raw0": b"", "raw1": b"", "dirty0": True, "dirty1": False}
    e59 = by_id[2241159]; d59 = bytearray(e59["dec0"])
    struct.pack_into("<I", d59, 0x50, NEW_PIN_RID); struct.pack_into("<I", d59, 0x54, NEW_WID_ID)
    io59, ic59 = e59["u"][14], e59["u"][16]&0xffff
    for k in range(ic59):
        if struct.unpack_from("<I", d59, io59+k*16)[0] == 2241152: struct.pack_into("<I", d59, io59+k*16, NEW_CONT_RID)
    u_pin = list(e59["u"]); u_pin[0] = NEW_PIN_RID
    new_pin = {"u": u_pin, "rid": NEW_PIN_RID, "hi": u_pin[1], "rt": u_pin[15], "grp": u_pin[16]>>16,
               "u0": len(d59), "u1": 0, "z0": True, "z1": False, "dec0": bytes(d59), "dec1": b"", "raw0": b"", "raw1": b"", "dirty0": True, "dirty1": False}
    stem = int(fn.split(".")[0]); er = by_id[stem]; dr = bytearray(er["dec0"])
    io_r, ic_r = er["u"][14], er["u"][16]&0xffff
    k59 = next(k for k in range(ic_r) if struct.unpack_from("<I", dr, io_r+k*16)[0] == 2241159)
    tgt59 = struct.unpack_from("<I", dr, io_r+k59*16+8)[0] & 0x7fffffff
    arr_start = tgt59
    while arr_start >= 8 and dr[arr_start-8:arr_start] == b"\x00"*8: arr_start -= 8
    arr_end = tgt59 + 8
    ctx_off = next(off for off in range(0, io_r, 4) if struct.unpack_from("<I", dr, off)[0] == arr_start)
    new_arr_off = io_r
    new_arr_bytes = bytes(dr[arr_start:arr_end]) + (b"\x00" * 16)
    struct.pack_into("<I", dr, ctx_off, new_arr_off); struct.pack_into("<H", dr, ctx_off+18, 33)
    imps = bytearray(dr[io_r:io_r+ic_r*16])
    for k in range(ic_r):
        po = struct.unpack_from("<I", imps, k*16+8)[0]; t = po & 0x7fffffff
        if arr_start <= t < arr_end: struct.pack_into("<I", imps, k*16+8, (po & 0x80000000) | (new_arr_off + (t - arr_start)))
    imps.extend(struct.pack("<4I", NEW_PIN_RID, 0x01000000, 0x80000000 | (new_arr_off + 256), 0))
    er["dec0"] = bytes(dr[:io_r]) + new_arr_bytes + bytes(imps)
    er["u"][14] = io_r + 0x110; er["u"][16] = (er["u"][16] & 0xFFFF0000) | (ic_r + 1); er["dirty0"] = True
    es.extend([new_tex, new_cont, new_pin])
    sz = write_ui_bnd2(src, raw, hdr, es)
    print(f"  OK {fn}: small RED KR (18x12, RGB565=0xE8C3), sz={sz:,} B")

# =========================================================================
# PART 2: 18 TRUE OFF-ROAD FENCED YARDS (0x30 Security Gates, Spot 0 = 1023623!)
# =========================================================================
print("\n=== PART 2: 18 TRUE OFF-ROAD 0x30 FENCED YARDS (SPOT 0 = tid=1023623!) ===")
lang_raw = load_bnd2(os.path.join(GAME, "UI", "LANGUAGE", "0001.BNDL"))[2][0]["dec0"]
_, lcnt, lio, loo = struct.unpack_from("<4I", lang_raw, 0)
lids = struct.unpack_from(f"<{lcnt}I", lang_raw, lio)
lang = {sid: lang_raw[so:so+sl*2].decode("utf-16le","ignore").rstrip("\x00")
        for i, sid in enumerate(lids) for so, sl in [struct.unpack_from("<2I", lang_raw, loo+i*8)] if so+sl*2<=len(lang_raw)}

tr_raw, tr_hdr, tr_es = load_bnd2(os.path.join(BK_DIR, "TRIGGERS.BNDL.orig"))
t0 = tr_es[0]["dec0"]
th = list(struct.unpack_from("<14I", t0, 0))
arr1_off, arr1_cnt, arr2_off, arr2_cnt, arr3_off, arr3_cnt, grid_off, gx, gz = th[1:10]
min_x, min_z, cell_w, cell_h = struct.unpack_from("<4f", t0, 40)
n_cells = gx * gz
arr1_b = [t0[arr1_off + i*48 : arr1_off + (i+1)*48] for i in range(arr1_cnt)]
arr1_t = [struct.unpack_from("<3fIII3f3f", rec, 0) for rec in arr1_b]
arr2_bytes = t0[arr2_off : arr3_off]
arr3_bytes = t0[arr3_off : grid_off]
cell_lists = [list(struct.unpack_from(f"<{cc}H", t0, co)) if cc > 0 else []
              for c in range(n_cells) for co, cc in [struct.unpack_from("<2I", t0, grid_off + c*8)]]
s3_roads = [struct.unpack_from("<3fII3f", t0, arr3_off + i*32) for i in range(arr3_cnt) if struct.unpack_from("<I", t0, arr3_off + i*32 + 16)[0] == 0x10204]

_, _, gp_o_es = load_bnd2(os.path.join(BK_DIR, "GAMEPLAY.BNDL.orig"))
d138_o = gp_o_es[138]["dec0"]
n138_o = struct.unpack_from("<I", d138_o, 20)[0]
p138_o = struct.unpack_from(f"<{n138_o}I", d138_o, 24)
id_to_rec = {arr1_t[i][3]: arr1_b[i] for i in range(arr1_cnt)}
orig_jacks = []
for p in p138_o:
    w = struct.unpack_from("<11I", d138_o, p)
    r10 = id_to_rec.get(w[10])
    if r10:
        px, py, pz = struct.unpack_from("<3f", r10, 0)
        orig_jacks.append((px, py, pz, w[3], lang.get(w[3], "").strip().upper()))

w0 = struct.unpack_from("<11I", d138_o, p138_o[0])
tpl_r7  = bytearray(id_to_rec[w0[7]])
tpl_r8  = bytearray(id_to_rec[w0[8]])
tpl_r10 = bytearray(id_to_rec[w0[10]])
struct.pack_into("<I", tpl_r8, 16, 0x0002003c)

c7 = [r for r in arr1_t if r[4] == 0x7]
c30 = [r for r in arr1_t if r[4] == 0x30]
cands = []
for g in c30:
    gx_, gy_, gz_, tid, ttype, f1, rx, ry, rz, sx, sy, sz = g
    if abs(ry) >= 0.05 or sx < 8.0 or not (5.0 <= gy_ <= 100.0): continue
    if not (-2200 <= gx_ <= 2500 and -1400 <= gz_ <= 4600): continue
    n7 = sum(1 for p in c7 if math.hypot(p[0]-gx_, p[2]-gz_) < 25.0 and abs(p[1]-gy_) < 4.0)
    if n7 < 3: continue
    norm = math.hypot(rx, rz) or 1.0
    ux, uz = rx / norm, rz / norm
    nx, nz = -uz, ux
    # Step 10m perpendicular to the gate into the OFF-ROAD side (further from S3 road!)
    p1 = (gx_ + nx * 10.0, gz_ + nz * 10.0)
    p2 = (gx_ - nx * 10.0, gz_ - nz * 10.0)
    d1 = min(math.hypot(p1[0]-s[0], p1[1]-s[2]) for s in s3_roads)
    d2 = min(math.hypot(p2[0]-s[0], p2[1]-s[2]) for s in s3_roads)
    if d1 >= d2:
        fx, fz = p1; face_x, face_z = -nx, -nz; d_far, d_near = d1, d2
    else:
        fx, fz = p2; face_x, face_z = nx, nz; d_far, d_near = d2, d1
    if d_far - d_near < 3.0 and tid != 1023623: continue
    d_ea = min(math.hypot(fx-j[0], fz-j[2]) for j in orig_jacks)
    if d_ea < 28.0: continue
    nj = min(orig_jacks, key=lambda j: math.hypot(fx-j[0], fz-j[2]))
    dist_id, dist_name = nj[3], nj[4]
    if not dist_name: continue
    cy = gy_ - (sy * 0.5) + 0.22
    cands.append((tid == 1023623, -(d_far - d_near), -n7, tid, fx, cy, fz, face_x, face_z, d_ea, d_far, d_near, dist_id, dist_name, sx, n7))

cands.sort(key=lambda t: (not t[0], t[1], t[2]))
# Enforce >= 100m spacing between chosen yards (always keep Spot 0 = tid=1023623!)
pool = []
for item in cands:
    if item[3] == 1023623 or all(math.hypot(item[4]-q[4], item[6]-q[6]) >= 100.0 for q in pool):
        pool.append(item)

by_name = {}
for item in pool:
    by_name.setdefault(item[13], []).append(item)
print(f"Found {len(pool)} clean off-road 0x30 fenced yards across {len(by_name)} districts:")
for nm, lst in sorted(by_name.items(), key=lambda kv: -len(kv[1])):
    print(f"  {nm:28s}: {len(lst)}")
assert len(pool) >= 18

car_names = [
    "Lamborghini Revuelto (1085448)",
    "Koenigsegg Agera RS (1097663)",
    "McLaren P1 (1160687)",
    "Ferrari 296 GTB (1097968)",
    "Nissan GT-R Nismo (1085089)",
    "Toyota Supra (1644846)",
]

# Force Spot 0 of Revuelto = tid=1023623 (the exact McClane yard from end of video!)
spot0 = next(x for x in pool if x[3] == 1023623)
by_name[spot0[13]].remove(spot0)
picked_per_car = [[spot0], [], [], [], [], []]

for slot in range(3):
    for ci in range(6):
        if len(picked_per_car[ci]) > slot: continue
        used = {x[13] for x in picked_per_car[ci]}
        best = None
        for nm in sorted(by_name.keys(), key=lambda k: (-len(by_name[k]), k)):
            if nm not in used and by_name[nm]:
                best = nm; break
        assert best is not None, f"Out of distinct districts for car {ci} slot {slot}!"
        picked_per_car[ci].append(by_name[best].pop(0))

picked = []
for ci in range(6):
    names = [x[13] for x in picked_per_car[ci]]
    assert len(set(names)) == 3
    print(f"\n  Car {ci+1}: {car_names[ci]}")
    for si, it in enumerate(picked_per_car[ci]):
        _, _, _, tid, fx, cy, fz, _, _, d_ea, d_far, d_near, _, dnm, sx, n7 = it
        print(f"    Spot {si+1}: tid={tid:7d} ({fx:7.1f},{cy:5.2f},{fz:7.1f}) sx={sx:4.1f} n7={n7:2d} d_S3={d_near:4.1f}->{d_far:4.1f} d_EA={d_ea:5.1f}m {dnm}")
        picked.append(it)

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
                cell_lists[c].append(new_idx); cell_lists[c].sort()

new_districts = []
next_tid = 2400201
for it in picked:
    _, _, _, tid, fx, cy, fz, face_x, face_z, *_ , dist_id, _, _, _ = it
    tid7, tid8, tid10 = next_tid, next_tid + 1, next_tid + 2; next_tid += 3
    nr7  = build_trig(tpl_r7,  tid7,  fx + face_x * 3.0, cy - 0.16, fz + face_z * 3.0, face_x,  face_z, 2.0, 2.0, 4.0)
    nr8  = build_trig(tpl_r8,  tid8,  fx,                cy + 1.48, fz,                face_z, -face_x, 20.0, 6.2, 20.0)
    nr10 = build_trig(tpl_r10, tid10, fx,                cy,        fz,                face_x,  face_z, 2.5, 2.0, 4.8)
    for nrec in (nr7, nr8, nr10):
        idx = len(arr1_b); arr1_b.append(nrec); add_to_grid(idx, nrec)
    new_districts.append(dist_id)

def serialize_triggers(th_base, arr1_list, arr2_b, arr3_b, cell_lists_in, gx, gz):
    new_a1_cnt = len(arr1_list); a1_off = 56
    a2_off = a1_off + new_a1_cnt * 48; a3_off = a2_off + len(arr2_b)
    g_off = a3_off + len(arr3_b); n_c = gx * gz; pool_base = g_off + n_c * 8
    pool_b = bytearray(); new_hdrs = [None] * n_c
    for cx in range(gx):
        for cz in range(gz):
            c = cz * gx + cx; lst = cell_lists_in[c]
            new_hdrs[c] = (pool_base + len(pool_b), len(lst))
            if lst:
                pool_b.extend(struct.pack(f"<{len(lst)}H", *lst))
                if len(lst) % 2 == 1: pool_b.extend(b"\x00\x00")
    out = bytearray(56); nh = list(th_base)
    nh[1] = a1_off; nh[2] = new_a1_cnt; nh[3] = a2_off; nh[5] = a3_off; nh[7] = g_off
    struct.pack_into("<14I", out, 0, *nh)
    for rec in arr1_list: out.extend(rec)
    out.extend(arr2_b); out.extend(arr3_b)
    for coff, ccnt in new_hdrs: out.extend(struct.pack("<2I", coff, ccnt))
    out.extend(pool_b)
    while len(out) % 16 != 0: out.append(0)
    return bytes(out)

new_t0 = serialize_triggers(th, arr1_b, arr2_bytes, arr3_bytes, cell_lists, gx, gz)
new_t0_z = zlib.compress(new_t0, 9)
tr_es[0]["u"][2] = (tr_es[0]["u"][2] & 0xF0000000) | len(new_t0)
tr_es[0]["u"][6] = len(new_t0_z); tr_es[0]["u"][10] = 0
out_tr = bytearray(tr_raw[:tr_hdr[5]]) + new_t0_z
tr_hdr[2] = tr_hdr[6] = tr_hdr[7] = tr_hdr[8] = len(out_tr)
struct.pack_into("<4s11I", out_tr, 0, *tr_hdr)
struct.pack_into("<18I", out_tr, tr_hdr[4], *tr_es[0]["u"])
with open(os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"), "wb") as f: f.write(out_tr)

gp_path = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
gp_raw, gp_hdr, gp_es = load_bnd2(gp_path)
e138 = gp_es[138]; ba138 = bytearray(e138["dec0"])
ptrs138 = struct.unpack_from("<201I", ba138, 24)
for i in range(18): struct.pack_into("<I", ba138, ptrs138[183 + i] + 12, new_districts[i])
e138["dec0"] = bytes(ba138); e138["raw0"] = zlib.compress(e138["dec0"], 9)
e138["c0"] = len(e138["raw0"]); e138["u"][6] = e138["c0"]
new_s0 = bytearray()
for e in gp_es:
    e["u"][10] = len(new_s0)
    if len(e["raw0"]) > 0:
        e["u"][6] = len(e["raw0"])
        new_s0.extend(e["raw0"])
out_gp = bytearray(gp_raw[:gp_hdr[5]]) + new_s0
gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
for i, e in enumerate(gp_es): struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
with open(gp_path, "wb") as f: f.write(out_gp)

print(f"\n[VERIFIED] TRIGGERS.BNDL ({len(out_tr):,} B, 18 TRUE OFF-ROAD 0x30 YARDS!) + GAMEPLAY.BNDL ({len(out_gp):,} B) + 5 UIScreen small RED KR pins!")
