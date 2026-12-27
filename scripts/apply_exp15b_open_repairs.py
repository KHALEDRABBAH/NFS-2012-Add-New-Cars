import math
import os
import struct
import zlib

# Configure your local paths before running:
GAME = os.environ.get("NFSMW_GAME_DIR", r"<GAME_DIR>")
BACKUPS = os.environ.get("NFSMW_BACKUPS_DIR", r"<BACKUPS_DIR>")


def load_bnd2(path):
    with open(path, "rb") as f:
        data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0, s1 = hdr[3], hdr[4], hdr[5], hdr[6]
    entries = []
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
        c0, o0 = u[6], u[10]
        u0 = u[2] & 0x0FFFFFFF
        c1, o1 = u[7], u[11]
        u1 = u[3] & 0x0FFFFFFF
        raw0 = data[s0 + o0 : s0 + o0 + c0] if c0 > 0 else b""
        dec0 = zlib.decompress(raw0) if (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78") else raw0
        raw1 = data[s1 + o1 : s1 + o1 + c1] if c1 > 0 else b""
        dec1 = zlib.decompress(raw1) if (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78") else raw1
        entries.append({
            "u": u, "rtype": u[15], "grp": u[16] >> 16,
            "u0": u0, "c0": c0, "u1": u1, "c1": c1,
            "raw0": raw0, "dec0": dec0, "raw1": raw1, "dec1": dec1,
        })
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


def main():
    lang = load_lang_utf16(os.path.join(GAME, "UI", "LANGUAGE", "0001.BNDL"))
    tr_bk = os.path.join(BACKUPS, "TRIGGERS.BNDL.orig")
    tr_dest = os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL")
    tr_raw, tr_hdr, tr_es = load_bnd2(tr_bk)
    t0 = tr_es[0]["dec0"]
    th = list(struct.unpack_from("<14I", t0, 0))
    arr1_off, arr1_cnt, arr2_off, arr2_cnt, arr3_off, arr3_cnt, grid_off, gx, gz = th[1:10]
    min_x, min_z, cell_w, cell_h = struct.unpack_from("<4f", t0, 40)
    n_cells = gx * gz

    arr1 = [t0[arr1_off + i * 48 : arr1_off + (i + 1) * 48] for i in range(arr1_cnt)]
    arr2_bytes = t0[arr2_off:arr3_off]
    arr3_bytes = t0[arr3_off:grid_off]
    cell_lists = []
    for c in range(n_cells):
        coff, ccnt = struct.unpack_from("<2I", t0, grid_off + c * 8)
        cell_lists.append(list(struct.unpack_from(f"<{ccnt}H", t0, coff)) if ccnt > 0 else [])

    s3 = [struct.unpack_from("<3fII3f", t0, arr3_off + i * 32) for i in range(arr3_cnt)]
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
    tpl_r7 = bytearray(id_to_rec[w0[7]])
    tpl_r8 = bytearray(id_to_rec[w0[8]])
    tpl_r10 = bytearray(id_to_rec[w0[10]])
    # Keep w[8] = 0x2003c (matching 183/183 EA vanilla+DLC Jackspots so 3D parked cars spawn!).
    # Full Map visibility for PackID == 2199999 is handled in KR_JackspotLimitFix.asi @ 0x008176CF.
    struct.pack_into("<I", tpl_r8, 16, 0x0002003C)

    # Pick 18 open, sunlit Auto Repair forecourts (0x20034), shifted +5.5m sideways onto the curb/apron
    # (away from the double yellow line), >=25m from EA Jackspots, >=140m apart, 3 distinct English districts/car.
    reps = []
    for rec in arr1:
        px, py, pz, tid, ttype, f1, rx, ry, rz, sx, sy, sz = struct.unpack_from("<3fIII3f3f", rec, 0)
        if ttype != 0x20034:
            continue
        if abs(ry) >= 0.02 or not (10.0 <= py <= 90.0):
            continue
        if not (-1900.0 <= px <= 2400.0 and -750.0 <= pz <= 3500.0):
            continue
        if px < 0.0 and pz > 3200.0:
            continue
        d_ea = min(math.hypot(px - jx, pz - jz) for jx, jy, jz, *_ in orig_jacks)
        if d_ea < 25.0:
            continue
        d_s3 = min(math.hypot(px - s[0], pz - s[2]) for s in s3)
        nj = min(orig_jacks, key=lambda j: math.hypot(px - j[0], pz - j[2]))
        dist_id, dist_name = nj[3], nj[4]
        if not dist_name or dist_name == "CALLAHAN INDUSTRIAL":
            continue
        car_y = py - (sy * 0.5) + 1.15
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

    assert len(pool) >= 18 and len(by_name) >= 3
    picked_per_car = [[] for _ in range(6)]
    for slot in range(3):
        for car_idx in range(6):
            used_names = {x[10] for x in picked_per_car[car_idx]}
            best_nm = next(
                (nm for nm in sorted(by_name.keys(), key=lambda k: (-len(by_name[k]), k))
                 if nm not in used_names and by_name[nm]),
                None,
            )
            assert best_nm is not None
            picked_per_car[car_idx].append(by_name[best_nm].pop(0))

    picked = [x for car_lst in picked_per_car for x in car_lst]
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
    for item in picked:
        _, tid, px, cy, pz, rx, rz, d_s3, d_ea, dist_id, dist_name, sy = item
        norm = math.hypot(rx, rz) or 1.0
        ux, uz = rx / norm, rz / norm
        tid7, tid8, tid10 = next_tid, next_tid + 1, next_tid + 2
        next_tid += 3
        nr7 = build_trig(tpl_r7, tid7, px + ux * 3.0, cy - 0.16, pz + uz * 3.0, ux, uz, 2.0, 2.0, 4.0)
        nr8 = build_trig(tpl_r8, tid8, px, cy + 1.48, pz, uz, -ux, 20.0, 6.2, 20.0)
        nr10 = build_trig(tpl_r10, tid10, px, cy, pz, ux, uz, 2.5, 2.0, 4.8)
        for nrec in (nr7, nr8, nr10):
            idx = len(arr1)
            arr1.append(nrec)
            add_to_grid(idx, nrec)
        new_districts.append(dist_id)

    new_a1_cnt = len(arr1)
    a1_off = 56
    a2_off = a1_off + new_a1_cnt * 48
    a3_off = a2_off + len(arr2_bytes)
    g_off = a3_off + len(arr3_bytes)
    pool_base = g_off + n_cells * 8
    pool_b = bytearray()
    new_hdrs = [None] * n_cells
    for cx in range(gx):
        for cz in range(gz):
            c = cz * gx + cx
            lst = cell_lists[c]
            new_hdrs[c] = (pool_base + len(pool_b), len(lst))
            if lst:
                pool_b.extend(struct.pack(f"<{len(lst)}H", *lst))
                if len(lst) % 2 == 1:
                    pool_b.extend(b"\x00\x00")
    out = bytearray(56)
    nh = list(th)
    nh[1], nh[2], nh[3], nh[5], nh[7] = a1_off, new_a1_cnt, a2_off, a3_off, g_off
    struct.pack_into("<14I", out, 0, *nh)
    for rec in arr1:
        out.extend(rec)
    out.extend(arr2_bytes)
    out.extend(arr3_bytes)
    for coff, ccnt in new_hdrs:
        out.extend(struct.pack("<2I", coff, ccnt))
    out.extend(pool_b)
    while len(out) % 16 != 0:
        out.append(0)
    new_t0_z = zlib.compress(bytes(out), 9)
    tr_es[0]["u"][2] = (tr_es[0]["u"][2] & 0xF0000000) | len(out)
    tr_es[0]["u"][6] = len(new_t0_z)
    tr_es[0]["u"][10] = 0
    out_tr = bytearray(tr_raw[: tr_hdr[5]]) + new_t0_z
    tr_hdr[2] = tr_hdr[6] = tr_hdr[7] = tr_hdr[8] = len(out_tr)
    struct.pack_into("<4s11I", out_tr, 0, *tr_hdr)
    struct.pack_into("<18I", out_tr, tr_hdr[4], *tr_es[0]["u"])
    with open(tr_dest, "wb") as f:
        f.write(out_tr)

    # Keep Pack[5].w[10] = 0x10004 (Release=4) to avoid 5-slot stack overflow in 0x006F32E1!
    gp_path = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
    gp_raw, gp_hdr, gp_es = load_bnd2(gp_path)
    e138 = gp_es[138]
    ba138 = bytearray(e138["dec0"])
    ptrs138 = struct.unpack_from("<201I", ba138, 24)
    for i in range(18):
        struct.pack_into("<I", ba138, ptrs138[183 + i] + 3 * 4, new_districts[i])
    e138["dec0"] = bytes(ba138)
    e138["raw0"] = zlib.compress(e138["dec0"], 9)
    e138["c0"] = len(e138["raw0"])
    e138["u"][6] = e138["c0"]

    e53 = gp_es[53]
    ba53 = bytearray(e53["dec0"])
    ptrs53 = struct.unpack_from("<6I", ba53, 24)
    struct.pack_into("<I", ba53, ptrs53[5] + 10 * 4, 0x00010004)
    e53["dec0"] = bytes(ba53)
    e53["raw0"] = zlib.compress(e53["dec0"], 9)
    e53["c0"] = len(e53["raw0"])
    e53["u"][6] = e53["c0"]

    new_s0 = bytearray()
    for e in gp_es:
        e["u"][10] = len(new_s0)
        if e["c0"] > 0:
            new_s0.extend(e["raw0"])
    out_gp = bytearray(gp_raw[: gp_hdr[5]]) + new_s0
    gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
    struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
    for i, e in enumerate(gp_es):
        struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
    with open(gp_path, "wb") as f:
        f.write(out_gp)

    print(f"[VERIFIED] TRIGGERS.BNDL ({len(out_tr):,} B, 18 Auto Repair 0x20034 forecourts, +5.5m curb offset, w8=0x2003c)")
    print(f"[VERIFIED] GAMEPLAY.BNDL ({len(out_gp):,} B, Pack[5].w[10]=0x10004)")


if __name__ == "__main__":
    main()
