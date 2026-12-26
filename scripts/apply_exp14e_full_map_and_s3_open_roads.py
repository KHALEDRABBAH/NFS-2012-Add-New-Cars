import math, os, struct, zlib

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
        is_z0 = (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78")
        dec0 = zlib.decompress(raw0) if is_z0 else raw0
        raw1 = data[s1+o1 : s1+o1+c1] if c1 > 0 else b""
        is_z1 = (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78")
        dec1 = zlib.decompress(raw1) if is_z1 else raw1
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

print("=== EXP #14e: 18 OPEN-ROAD S3 RESPAWN SPOTS + 3 DISTINCT DISTRICT NAMES PER CAR + FULL MAP 0x2004e ===")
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
        dname = lang.get(w[3], "").strip().upper()
        orig_jacks.append((px, py, pz, w[3], dname))

# Verify district names decoded properly!
unique_names = sorted(set(x[4] for x in orig_jacks if x[4]))
print(f"Decoded {len(unique_names)} unique English district names: {unique_names}")
assert len(unique_names) >= 10, "District names did not decode!"

w0 = struct.unpack_from("<11I", d138_o, p138_o[0])
tpl_r7  = bytearray(id_to_rec[w0[7]])
tpl_r8  = bytearray(id_to_rec[w0[8]])
tpl_r10 = bytearray(id_to_rec[w0[10]])
# Full Map 0x2004e fix (matches Pack[5].w[10] = 0x10004 & LiveMapManager 0x00817ea0)
struct.pack_into("<I", tpl_r8, 16, 0x0002004e)

# Use ONLY S3 (arr3) type=0x10204 (Criterion Car Respawn Points — 100% open wide paved public roads!)
# Strict filters:
# - flat road: abs(fy) < 0.008
# - normal city street elevation: 14.0 <= py <= 90.0 (avoids high overpasses/tunnels)
# - central accessible Fairhaven: -1800 <= px <= 2300, -700 <= pz <= 3400
# - far from EVERY EA Jackspot: min_EA >= 95m
# - district name must be non-empty!
cand = []
for i in range(arr3_cnt):
    o = arr3_off + i * 32
    px, py, pz, tid, ttype, fx, fy, fz = struct.unpack_from("<3fII3f", t0, o)
    if ttype != 0x10204: continue
    if abs(fy) >= 0.008: continue
    if not (14.0 <= py <= 90.0): continue
    if not (-1800.0 <= px <= 2300.0 and -700.0 <= pz <= 3400.0): continue
    min_ea = min(math.hypot(px - jx, pz - jz) for jx, jy, jz, _, _ in orig_jacks)
    if min_ea < 95.0: continue
    nearest_j = min(orig_jacks, key=lambda j: math.hypot(px - j[0], pz - j[2]))
    dist_id, dist_name = nearest_j[3], nearest_j[4]
    if not dist_name: continue
    # Avoid Callahan Industrial restricted area underpass near (-217, 3630) / (270, 3498)
    dist_center = math.hypot(px - 800.0, pz - 1100.0)
    cand.append((dist_center, tid, px, py, pz, fx, fy, fz, min_ea, dist_id, dist_name))

cand.sort(key=lambda t: t[0])

# Space out candidates >= 320m apart so every single spot is in a totally separate neighborhood!
pool = []
for item in cand:
    _, tid, px, py, pz, fx, fy, fz, min_ea, dist_id, dist_name = item
    if all(math.hypot(px - q[2], pz - q[4]) >= 320.0 for q in pool):
        pool.append(item)

by_name = {}
for item in pool:
    by_name.setdefault(item[10], []).append(item)

print(f"Found {len(pool)} wide open-road S3 respawn points across {len(by_name)} unique district NAMES:")
for nm, lst in sorted(by_name.items(), key=lambda kv: -len(kv[1])):
    print(f"  {nm:28s}: {len(lst)} spots")

assert len(pool) >= 18 and len(by_name) >= 3, "Not enough open-road spots!"

car_names = [
    "Lamborghini Revuelto (1085448)",
    "Koenigsegg Agera RS (1097663)",
    "McLaren P1 (1160687)",
    "Ferrari 296 GTB (1097968)",
    "Nissan GT-R Nismo (1085089)",
    "Toyota Supra (1644846)",
]

# Assign 3 spots per car, STRICTLY enforcing 3 DIFFERENT ENGLISH DISTRICT NAMES per car!
picked_per_car = [[] for _ in range(6)]
for slot in range(3):
    for car_idx in range(6):
        used_names = {x[10] for x in picked_per_car[car_idx]}
        best_nm = None
        for nm in sorted(by_name.keys(), key=lambda k: (-len(by_name[k]), k)):
            if nm not in used_names and by_name[nm]:
                best_nm = nm
                break
        assert best_nm is not None, f"Could not find distinct district NAME for car {car_idx} slot {slot}!"
        picked_per_car[car_idx].append(by_name[best_nm].pop(0))

picked = []
for car_idx in range(6):
    names = [x[10] for x in picked_per_car[car_idx]]
    assert len(set(names)) == 3, f"Duplicate district NAME for car {car_idx}: {names}"
    print(f"\n  Car {car_idx+1}: {car_names[car_idx]}")
    for s_idx, item in enumerate(picked_per_car[car_idx]):
        _, tid, px, py, pz, fx, fy, fz, min_ea, dist_id, dist_name = item
        print(f"    Spot {s_idx+1}: ({px:7.1f}, {py:5.1f}, {pz:7.1f})  min_EA={min_ea:5.1f}m  district={dist_name} (id={dist_id})")
        picked.append(item)

# Shift spatial grid indices >= arr1_cnt by +54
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
    _, tid, px, py, pz, fx, fy, fz, min_ea, dist_id, dist_name = item
    norm = math.hypot(fx, fz) or 1.0
    ux, uz = fx / norm, fz / norm
    tid7, tid8, tid10 = next_tid, next_tid + 1, next_tid + 2
    next_tid += 3
    nr7  = build_trig(tpl_r7,  tid7,  px + ux * 2.5, py + 0.15, pz + uz * 2.5, ux, uz, 2.0, 2.0, 4.0)
    nr8  = build_trig(tpl_r8,  tid8,  px,            py + 1.80, pz,            ux, uz, 12.0, 6.0, 12.0)
    nr10 = build_trig(tpl_r10, tid10, px,            py + 0.15, pz,            ux, uz, 3.0, 3.5, 5.5)
    for nrec in (nr7, nr8, nr10):
        idx = len(arr1); arr1.append(nrec); add_to_grid(idx, nrec)
    new_districts.append(dist_id)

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

_, _, vtr = load_bnd2(tr_dest)
_, _, vgp = load_bnd2(gp_path)
assert sum(1 for e in vtr if len(e["dec0"]) != e["u0"]) == 0
assert sum(1 for e in vgp if len(e["dec0"]) != e["u0"]) == 0
print(f"\n[VERIFIED] TRIGGERS.BNDL ({len(out_tr):,} B, 18 x 0x2004e S3 open-road) + GAMEPLAY.BNDL ({len(out_gp):,} B) -> bad_z=0!")
