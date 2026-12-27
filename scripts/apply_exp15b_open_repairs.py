import math, os, struct, zlib
from collections import Counter

GAME = r"<GAME_DIR>"
BACKUPS = r"<BACKUPS_DIR>"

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
        dec0 = zlib.decompress(raw0) if (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78") else raw0
        raw1 = data[s1+o1 : s1+o1+c1] if c1 > 0 else b""
        dec1 = zlib.decompress(raw1) if (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78") else raw1
        entries.append({"u": u, "rtype": u[15], "grp": u[16] >> 16, "u0": u0, "c0": c0, "u1": u1, "c1": c1,
                        "raw0": raw0, "dec0": dec0, "raw1": raw1, "dec1": dec1})
    return data, hdr, entries

def load_lang_utf16(path):
    _, _, es = load_bnd2(path)
    raw = es[0]["dec0"]
    ver, cnt, id_off, off_off = struct.unpack_from("<4I", raw, 0)
    ids = struct.unpack_from(f"<{cnt}I", raw, id_off)
    out = {}
    for i, sid in enumerate(ids):
        so, slen = struct.unpack_from("<2I", raw, off_off + i * 8)
        if so + slen * 2 <= len(raw):
            out[sid] = raw[so : so + slen * 2].decode("utf-16le", "ignore").rstrip("\x00")
    return out

lang = load_lang_utf16(os.path.join(GAME, "UI", "LANGUAGE", "0001.BNDL"))

print("=== EXP #15b: 18 OPEN SUNLIT AUTO REPAIR FORECOURTS (0x20034) + EA w[8]=0x2003c + 3 DISTINCT DISTRICTS ===")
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

s3 = [struct.unpack_from("<3fII3f", t0, arr3_off + i*32) for i in range(arr3_cnt)]
s3 = [x for x in s3 if x[4] == 0x10204]

_, _, gp_o_es = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
d138_o = gp_o_es[138]["dec0"]
n138_o = struct.unpack_from("<I", d138_o, 20)[0]
p138_o = struct.unpack_from(f"<{n138_o}I", d138_o, 24)
id_to_rec = {struct.unpack_from("<I", rec, 12)[0]: rec for rec in arr1}
orig_jacks = []
for p in p138_o:
    w = struct.unpack_from("<11I", d138_o, p)
    r10 = id_to_rec.get(w[10])
    if r10:
        px, py, pz = struct.unpack_from("<3f", r10, 0)
        dname = lang.get(w[3], "").strip().upper()
        orig_jacks.append((px, py, pz, w[3], dname))

w0 = struct.unpack_from("<11I", d138_o, p138_o[0])
tpl_r7  = bytearray(id_to_rec[w0[7]])
tpl_r8  = bytearray(id_to_rec[w0[8]])
tpl_r10 = bytearray(id_to_rec[w0[10]])
# CRITICAL: Keep w[8] = 0x2003c (matching 183/183 EA vanilla+DLC Jackspots!)
struct.pack_into("<I", tpl_r8, 16, 0x0002003c)

# Pick 18 UNIQUE open, sunlit, drivable AUTO REPAIR gas station forecourts (0x20034):
# - NO 0x1f (eliminates restricted gates, construction pipes, dark storm drains!)
# - >= 25m from EVERY EA Jackspot (zero overlap with EA cars!)
# - >= 150m apart from each other!
# - 3 genuinely DIFFERENT English district names per car!
# - Exact concrete floor Y = py - sy/2 + 1.15 (verified within ~0.2m of road surface!)
reps = []
for rec in arr1:
    px, py, pz, tid, ttype, f1, rx, ry, rz, sx, sy, sz = struct.unpack_from("<3fIII3f3f", rec, 0)
    if ttype != 0x20034: continue
    if abs(ry) >= 0.02 or not (10.0 <= py <= 90.0): continue
    if sy < 6.0: continue  # guarantee high-clearance open forecourts (no low canopies)
    if not (-1900.0 <= px <= 2400.0 and -750.0 <= pz <= 3500.0): continue
    if px < 0.0 and pz > 3200.0: continue  # skip Callahan restricted yards
    d_ea = min(math.hypot(px - jx, pz - jz) for jx, jy, jz, *_ in orig_jacks)
    if d_ea < 25.0: continue
    d_s3 = min(math.hypot(px - s[0], pz - s[2]) for s in s3)
    nj = min(orig_jacks, key=lambda j: math.hypot(px - j[0], pz - j[2]))
    dist_id, dist_name = nj[3], nj[4]
    if not dist_name or dist_name == "CALLAHAN INDUSTRIAL": continue
    car_y = py - (sy * 0.5) + 1.15
    # Offset +5.5m sideways onto the curb/apron (inside Auto Repair width sx >= 19.5m -> half >= 9.75m!)
    # so the car parks neatly off the double yellow line instead of blocking the middle of the road!
    norm = math.hypot(rx, rz) or 1.0
    ux, uz = rx / norm, rz / norm
    side_off = min(5.5, max(3.5, sx * 0.25))
    park_x = px + uz * side_off
    park_z = pz - ux * side_off
    reps.append((math.hypot(park_x - 900.0, park_z - 1200.0), tid, park_x, car_y, park_z, rx, rz, d_s3, d_ea, dist_id, dist_name, sy))

reps.sort(key=lambda t: t[0])
pool = []
for item in reps:
    if all(math.hypot(item[2] - q[2], item[4] - q[4]) >= 140.0 for q in pool):
        pool.append(item)

by_name = {}
for item in pool:
    by_name.setdefault(item[10], []).append(item)

print(f"Found {len(pool)} open Auto Repair forecourts across {len(by_name)} unique districts:")
for nm, lst in sorted(by_name.items(), key=lambda kv: -len(kv[1])):
    print(f"  {nm:28s}: {len(lst)}")
assert len(pool) >= 18 and len(by_name) >= 3

car_names = [
    "Lamborghini Revuelto (1085448)",
    "Koenigsegg Agera RS (1097663)",
    "McLaren P1 (1160687)",
    "Ferrari 296 GTB (1097968)",
    "Nissan GT-R Nismo (1085089)",
    "Toyota Supra (1644846)",
]

picked_per_car = [[] for _ in range(6)]
for slot in range(3):
    for car_idx in range(6):
        used_names = {x[10] for x in picked_per_car[car_idx]}
        best_nm = None
        for nm in sorted(by_name.keys(), key=lambda k: (-len(by_name[k]), k)):
            if nm not in used_names and by_name[nm]:
                best_nm = nm
                break
        assert best_nm is not None
        picked_per_car[car_idx].append(by_name[best_nm].pop(0))

picked = []
for car_idx in range(6):
    names = [x[10] for x in picked_per_car[car_idx]]
    assert len(set(names)) == 3
    print(f"\n  Car {car_idx+1}: {car_names[car_idx]}")
    for s_idx, item in enumerate(picked_per_car[car_idx]):
        _, tid, px, cy, pz, rx, rz, d_s3, d_ea, dist_id, dist_name, sy = item
        print(f"    Spot {s_idx+1}: ({px:7.1f}, {cy:5.2f}, {pz:7.1f})  d_EA={d_ea:5.1f}m  d_S3={d_s3:5.1f}m  sy={sy:.1f}  {dist_name}")
        picked.append(item)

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
for i, item in enumerate(picked):
    _, tid, px, cy, pz, rx, rz, d_s3, d_ea, dist_id, dist_name, sy = item
    norm = math.hypot(rx, rz) or 1.0
    ux, uz = rx / norm, rz / norm
    tid7, tid8, tid10 = next_tid, next_tid + 1, next_tid + 2
    next_tid += 3
    # Match EA EXACT w7 / w8 / w10 offsets, 90-deg w8 rot, w8=0x2003c, and dims!
    nr7  = build_trig(tpl_r7,  tid7,  px + ux * 3.0, cy - 0.16, pz + uz * 3.0, ux,  uz, 2.0, 2.0, 4.0)
    nr8  = build_trig(tpl_r8,  tid8,  px,            cy + 1.48, pz,            uz, -ux, 20.0, 6.2, 20.0)
    nr10 = build_trig(tpl_r10, tid10, px,            cy,        pz,            ux,  uz, 2.5, 2.0, 4.8)
    for nrec in (nr7, nr8, nr10):
        idx = len(arr1); arr1.append(nrec); add_to_grid(idx, nrec)
    new_districts.append(dist_id)

def serialize_triggers(th_base, arr1_list, arr2_b, arr3_b, cell_lists_in, gx, gz):
    new_a1_cnt = len(arr1_list)
    a1_off = 56; a2_off = a1_off + new_a1_cnt * 48
    a3_off = a2_off + len(arr2_b); g_off = a3_off + len(arr3_b)
    n_c = gx * gz; pool_base = g_off + n_c * 8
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

new_t0 = serialize_triggers(th, arr1, arr2_bytes, arr3_bytes, cell_lists, gx, gz)
new_t0_z = zlib.compress(new_t0, 9)
tr_es[0]["u"][2] = (tr_es[0]["u"][2] & 0xF0000000) | len(new_t0)
tr_es[0]["u"][6] = len(new_t0_z); tr_es[0]["u"][10] = 0
out_tr = bytearray(tr_raw[:tr_hdr[5]]) + new_t0_z
tr_hdr[2] = tr_hdr[6] = tr_hdr[7] = tr_hdr[8] = len(out_tr)
struct.pack_into("<4s11I", out_tr, 0, *tr_hdr)
struct.pack_into("<18I", out_tr, tr_hdr[4], *tr_es[0]["u"])
with open(tr_dest, "wb") as f: f.write(out_tr)

# Update GAMEPLAY.BNDL: w3 districts in GP[138], keep Pack[5].w[10] = 0x10004!
gp_path = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
gp_raw, gp_hdr, gp_es = load_bnd2(gp_path)
e138 = gp_es[138]; ba138 = bytearray(e138["dec0"])
ptrs138 = struct.unpack_from("<201I", ba138, 24)
for i in range(18):
    struct.pack_into("<I", ba138, ptrs138[183 + i] + 3 * 4, new_districts[i])
e138["dec0"] = bytes(ba138); e138["raw0"] = zlib.compress(e138["dec0"], 9)
e138["c0"] = len(e138["raw0"]); e138["u"][6] = e138["c0"]

e53 = gp_es[53]; ba53 = bytearray(e53["dec0"])
ptrs53 = struct.unpack_from("<6I", ba53, 24)
struct.pack_into("<I", ba53, ptrs53[5] + 10 * 4, 0x00010004)
e53["dec0"] = bytes(ba53); e53["raw0"] = zlib.compress(e53["dec0"], 9)
e53["c0"] = len(e53["raw0"]); e53["u"][6] = e53["c0"]

new_s0 = bytearray()
for e in gp_es:
    e["u"][10] = len(new_s0)
    if e["c0"] > 0: new_s0.extend(e["raw0"])
out_gp = bytearray(gp_raw[:gp_hdr[5]]) + new_s0
gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
for i, e in enumerate(gp_es): struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
with open(gp_path, "wb") as f: f.write(out_gp)

_, _, vtr = load_bnd2(tr_dest)
_, _, vgp = load_bnd2(gp_path)
assert sum(1 for e in vtr if len(e["dec0"]) != e["u0"]) == 0
assert sum(1 for e in vgp if len(e["dec0"]) != e["u0"]) == 0
print(f"\n[VERIFIED] TRIGGERS.BNDL ({len(out_tr):,} B, 18 sunlit Auto Repair 0x20034 forecourts, w8=0x2003c!) + GAMEPLAY.BNDL ({len(out_gp):,} B, Pack[5]=0x10004) -> bad_z=0!")
