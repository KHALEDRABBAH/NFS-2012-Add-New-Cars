import os, struct, zlib, shutil

GAME = r"<GAME_DIR>"
GAME_VEH = os.path.join(GAME, "VEHICLES")
BACKUPS = r"<BACKUPS_DIR>"
EXP12_BK = os.path.join(BACKUPS, "Exp12_Full")
os.makedirs(EXP12_BK, exist_ok=True)

# 1. Backup full Exp #12 state (so we can switch back instantaneously!)
for rel in [
    r"VEHICLES\VEHICLELIST.BNDL",
    r"GAMELOGIC\GAMEPLAY.BNDL",
    r"HAWAII\TRIGGERS.BNDL",
    r"UI\LANGUAGE\0001.BNDL",
]:
    dst = os.path.join(EXP12_BK, os.path.basename(rel))
    if not os.path.exists(dst):
        shutil.copy2(os.path.join(GAME, rel), dst)
        print(f"Backed up Exp12_Full -> {dst}")

# Check save bytes around 1644846
sv = open(r"<USER_SAVE_DIR>\MUD.29.NFS13Save", "rb").read()
for off in (0x1ab4c, 0x1ac5c):
    print(f"Save@0x{off:x}: u={struct.unpack_from('<8I', sv, off-16)}")

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0 = hdr[3], hdr[4], hdr[5]
    entries = []; schemas = {}
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
        c0, o0 = u[6], u[10]
        u0 = u[2] & 0x0FFFFFFF
        raw0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        is_z0 = (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78")
        dec0 = zlib.decompress(raw0) if is_z0 else raw0
        imp_off = u[14]; imp_cnt = u[16] & 0xFFFF
        imports = [((ir_lo, ir_hi), po, pad) for k in range(imp_cnt) for ir_lo, ir_hi, po, pad in [struct.unpack_from("<4I", dec0, imp_off + k * 16)]] if (imp_cnt > 0 and imp_off < len(dec0)) else []
        entries.append({"idx": i, "u": u, "rid": (u[0], u[1]), "rtype": u[15], "grp": u[16] >> 16,
                        "u0": u0, "c0": c0, "is_z0": is_z0, "raw0": raw0, "dec0": dec0,
                        "imp_off": imp_off, "imp_cnt": imp_cnt, "imports": imports})
        if u[15] == 0x14:
            p = dec0.find(b"Genesys.")
            if p != -1:
                schemas[(u[0], u[1])] = dec0[p:dec0.find(b"\x00", p)].decode("ascii", errors="ignore")
    return data, hdr, entries, schemas

# 2. TEST A: Restore HAWAII\TRIGGERS.BNDL to .orig!
shutil.copy2(os.path.join(BACKUPS, "TRIGGERS.BNDL.orig"), os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))
print("\n[TEST A] Restored HAWAII\\TRIGGERS.BNDL -> .orig (6404 triggers)")

# 3. TEST A: Patch VEHICLELIST.BNDL from Exp12_Full -> only swap u[11] 2199999 -> 2196661 (NFSHeroesPack) temporarily!
MOD_SPECS = [
    (1085448, 392074,  1950001),
    (1097663, 589261,  1950002),
    (1160687, 122765,  1950003),
    (1097968, 1551590, 1950004),
    (1085089, 435169,  1950005),
    (1644846, 1085511, 1950006),
]
CUT_VIDS = {m[0] for m in MOD_SPECS}
OWNED_PACK_ID = 2196661
OWNED_ENT_RID = 0x2195ae

vl_raw, vl_hdr, vl_es, _ = load_bnd2(os.path.join(EXP12_BK, "VEHICLELIST.BNDL"))
vl_e = [e for e in vl_es if e["rtype"] == 0x105][0]
ba_vl = bytearray(vl_e["dec0"])
for s in range(110):
    roff = 0x20 + s * 112
    vid = struct.unpack_from("<I", ba_vl, roff)[0]
    if vid in CUT_VIDS:
        struct.pack_into("<I", ba_vl, roff + 11 * 4, OWNED_PACK_ID)
vl_e["dec0"] = bytes(ba_vl)
vl_e["raw0"] = zlib.compress(vl_e["dec0"], 9)
vl_e["c0"] = len(vl_e["raw0"]); vl_e["u"][6] = vl_e["c0"]
new_s0 = bytearray()
for e in vl_es:
    e["u"][10] = len(new_s0)
    if e["c0"] > 0: new_s0.extend(e["raw0"])
out_vl = bytearray(vl_raw[:vl_hdr[5]]) + new_s0
vl_hdr[2] = vl_hdr[6] = vl_hdr[7] = vl_hdr[8] = len(out_vl)
struct.pack_into("<4s11I", out_vl, 0, *vl_hdr)
for i, e in enumerate(vl_es):
    struct.pack_into("<18I", out_vl, vl_hdr[4] + i * 72, *e["u"])
with open(os.path.join(GAME_VEH, "VEHICLELIST.BNDL"), "wb") as f: f.write(out_vl)
print(f"[TEST A] VEHICLELIST.BNDL updated (unique stats/bars/yr KEPT, u[11]=2196661 temp) size={len(out_vl):,}")

# 4. TEST A: Rebuild GAMEPLAY.BNDL from .orig keeping:
#    GP[53]  = ORIG (5 packs)
#    GP[138] = ORIG (183 CarSwapSpots)
#    GP[95]  = 120 Rollouts (+GTR, +Supra)
#    GP[158] = +48 Races (Exp #11 proven!)
#    GP[279] = 207 unlocks (w16=0x00040000, w17=0x00010000, +0x0C=0x2195ae)
gp_orig = os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig")
gp_dest = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
gp_raw, gp_hdr, gp_es, gp_sc = load_bnd2(gp_orig)

# GP[95]
e95 = gp_es[95]; d95 = e95["dec0"]; be95 = e95["imp_off"]
hdr95 = list(struct.unpack_from("<6I", d95, 0)); n95 = hdr95[5]
ptrs95 = list(struct.unpack_from(f"<{n95}I", d95, 24))
root95 = e95["imports"][0]; roll_ir = e95["imports"][1][0]; weap_ir = e95["imports"][2][0]
roll_items = []
for k in range(n95):
    p = ptrs95[k]; nxt_p = ptrs95[k+1] if k + 1 < n95 else be95
    raw_r = d95[p:nxt_p]
    ws = struct.unpack_from(f"<{len(raw_r)//4}I", raw_r, 0)
    ptr_rels = {wi: (ws[wi] - p) for wi in (10, 15, 18) if p <= ws[wi] < nxt_p}
    roll_items.append({"raw": raw_r, "ptr_rels": ptr_rels})
existing_r = {struct.unpack_from("<I", it["raw"], 22 * 4)[0] for it in roll_items}
next_pk = 2400301
for dst_vid, src_vid, _ in MOD_SPECS:
    if dst_vid not in existing_r:
        donor = next(it for it in roll_items if struct.unpack_from("<I", it["raw"], 22*4)[0] == src_vid and struct.unpack_from("<I", it["raw"], 13*4)[0] == 1059016)
        ba = bytearray(donor["raw"][:116])
        struct.pack_into("<I", ba, 14*4, next_pk); next_pk += 1
        struct.pack_into("<I", ba, 22*4, dst_vid)
        roll_items.append({"raw": bytes(ba), "ptr_rels": dict(donor["ptr_rels"])})
body = bytearray(24 + len(roll_items) * 4); nptrs = []; nimps = [root95]
for it in roll_items:
    p = len(body); nptrs.append(p)
    ba = bytearray(it["raw"])
    for wi, rel in it["ptr_rels"].items(): struct.pack_into("<I", ba, wi * 4, p + rel)
    body.extend(ba)
    nimps.append((roll_ir, 0x80000000 | p, 0))
    nimps.append((weap_ir, 0x80000000 | (p + 12), 0))
h = list(hdr95); h[4] = 24; h[5] = len(roll_items)
struct.pack_into("<6I", body, 0, *h); struct.pack_into(f"<{len(roll_items)}I", body, 24, *nptrs)
while len(body) % 16 != 0: body.append(0)
io95 = len(body)
for (lo, hi), po, pad in nimps: body.extend(struct.pack("<4I", lo, hi, po, pad))
e95["dec0"] = bytes(body); e95["u"][2] = (e95["u"][2] & 0xF0000000) | len(body)
e95["u"][14] = io95; e95["u"][16] = (e95["grp"] << 16) | len(nimps)
e95["raw0"] = zlib.compress(e95["dec0"], 9); e95["c0"] = len(e95["raw0"]); e95["u"][6] = e95["c0"]

# GP[158]
e158 = gp_es[158]; d158 = e158["dec0"]; be158 = e158["imp_off"]
hdr158 = list(struct.unpack_from("<6I", d158, 0)); n_avls = hdr158[5]
avl_ptrs = list(struct.unpack_from(f"<{n_avls}I", d158, 24))
avls = []
for k in range(n_avls):
    p = avl_ptrs[k]; nxt_p = avl_ptrs[k+1] if k + 1 < n_avls else be158
    ah = list(struct.unpack_from("<6I", d158, p)); arr_off, n_cars = ah[4], ah[5]
    car_raws = [list(struct.unpack_from("<11I", d158, arr_off + c*44)) for c in range(n_cars)]
    nz = sorted(set(ci[5] for ci in car_raws if ci[5] != 0))
    tail_start = arr_off + n_cars * 44
    mp_slices = {mp: d158[mp : (nz[im+1] if im+1 < len(nz) else nxt_p)] for im, mp in enumerate(nz)}
    prefix_tail = d158[tail_start:nz[0]] if nz else d158[tail_start:nxt_p]
    cars = [{"ints": ci, "tail": mp_slices.get(ci[5], b"") if ci[5] else b"", "has_mp": ci[5] != 0} for ci in car_raws]
    avls.append({"hdr": ah, "cars": cars, "prefix_tail": prefix_tail})
for dst_vid, src_vid, _ in MOD_SPECS:
    for a in avls:
        sc = next((c for c in a["cars"] if c["ints"][3] == src_vid), None)
        if sc is not None and not any(c["ints"][3] == dst_vid for c in a["cars"]):
            ni = list(sc["ints"]); ni[3] = dst_vid
            a["cars"].append({"ints": ni, "tail": sc["tail"], "has_mp": sc["has_mp"]})
root_ir = e158["imports"][0][0]
avl_ir = next(ir for ir, _, _ in e158["imports"][1:] if gp_sc.get(ir, "") == "Genesys.Gen.Gameplay.AllowedVehicleList")
vam_ir = next(ir for ir, _, _ in e158["imports"][1:] if gp_sc.get(ir, "") == "Genesys.Gen.Gameplay.AllowedVehicleList.VehicleAndMods")
body = bytearray(24 + len(avls) * 4); nptrs = []; nimps = [(root_ir, 0x80000000, 0)]
for a in avls:
    p = len(body); nptrs.append(p); nimps.append((avl_ir, 0x80000000 | p, 0))
    ah = list(a["hdr"]); ah[4] = p + 24; ah[5] = len(a["cars"])
    body.extend(struct.pack("<6I", *ah))
    cstart = len(body); body.extend(b"\x00" * (len(a["cars"]) * 44)); body.extend(a["prefix_tail"])
    for c, car in enumerate(a["cars"]):
        co = cstart + c * 44; nimps.append((vam_ir, 0x80000000 | co, 0))
        ci = list(car["ints"])
        if car["has_mp"]: ci[5] = len(body); body.extend(car["tail"])
        else: ci[5] = 0
        struct.pack_into("<11I", body, co, *ci)
h = list(hdr158); h[4] = 24; h[5] = len(avls)
struct.pack_into("<6I", body, 0, *h); struct.pack_into(f"<{len(avls)}I", body, 24, *nptrs)
while len(body) % 16 != 0: body.append(0)
io158 = len(body)
for (lo, hi), po, pad in nimps: body.extend(struct.pack("<4I", lo, hi, po, pad))
e158["dec0"] = bytes(body); e158["u"][2] = (e158["u"][2] & 0xF0000000) | len(body)
e158["u"][14] = io158; e158["u"][16] = (e158["grp"] << 16) | len(nimps)
e158["raw0"] = zlib.compress(e158["dec0"], 9); e158["c0"] = len(e158["raw0"]); e158["u"][6] = e158["c0"]

# GP[279]
e279 = gp_es[279]; d279 = e279["dec0"]; be279 = e279["imp_off"]
hdr279 = list(struct.unpack_from("<6I", d279, 0)); n_gu = hdr279[5]
gu_ptrs = list(struct.unpack_from(f"<{n_gu}I", d279, 24))
root_imp279 = e279["imports"][0]
gu_schema_ir = next(ir for ir, _, _ in e279["imports"][1:] if gp_sc.get(ir, "") == "Genesys.Gen.GameUnlock")
gu_items = []
for k in range(n_gu):
    p = gu_ptrs[k]; nxt_p = gu_ptrs[k+1] if k + 1 < n_gu else be279
    raw_it = d279[p:nxt_p]
    rel_imps = [(ir, (po & 0x7FFFFFFF) - p, (po & 0x80000000), pad) for ir, po, pad in e279["imports"] if p <= (po & 0x7FFFFFFF) < nxt_p]
    w9 = struct.unpack_from("<I", raw_it, 36)[0]
    gu_items.append({"raw": raw_it, "rel_imps": rel_imps, "w9_rel": (w9 - p) if (p <= w9 < nxt_p) else None})
for dst_vid, _, uid in MOD_SPECS:
    w = [0]*19; w[2] = 0x1f8695d5; w[5] = dst_vid; w[8] = uid; w[16] = 0x00040000; w[17] = 0x00010000
    gu_items.append({"raw": struct.pack("<19I", *w), "rel_imps": [(gu_schema_ir, 0, 0x80000000, 0), ((OWNED_ENT_RID, 0x01000000), 0xc, 0x80000000, 0)], "w9_rel": None})
body = bytearray(24 + len(gu_items) * 4); nptrs = []; nimps = [root_imp279]
for it in gu_items:
    p = len(body); nptrs.append(p)
    ba = bytearray(it["raw"])
    if it["w9_rel"] is not None: struct.pack_into("<I", ba, 36, p + it["w9_rel"])
    body.extend(ba)
    for ir, rpo, hb, pad in it["rel_imps"]: nimps.append((ir, hb | (p + rpo), pad))
h = list(hdr279); h[4] = 24; h[5] = len(gu_items)
struct.pack_into("<6I", body, 0, *h); struct.pack_into(f"<{len(gu_items)}I", body, 24, *nptrs)
while len(body) % 16 != 0: body.append(0)
io279 = len(body)
for (lo, hi), po, pad in nimps: body.extend(struct.pack("<4I", lo, hi, po, pad))
e279["dec0"] = bytes(body); e279["u"][2] = (e279["u"][2] & 0xF0000000) | len(body)
e279["u"][14] = io279; e279["u"][16] = (e279["grp"] << 16) | len(nimps)
e279["raw0"] = zlib.compress(e279["dec0"], 9); e279["c0"] = len(e279["raw0"]); e279["u"][6] = e279["c0"]

new_s0 = bytearray()
for e in gp_es:
    e["u"][10] = len(new_s0)
    if e["c0"] > 0: new_s0.extend(e["raw0"])
out_gp = bytearray(gp_raw[:gp_hdr[5]]) + new_s0
gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
for i, e in enumerate(gp_es):
    struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
with open(gp_dest, "wb") as f: f.write(out_gp)
print(f"[TEST A] GAMEPLAY.BNDL written: GP[53]=5(orig), GP[138]=183(orig), GP[95]=120, GP[158]=+48, GP[279]=207 | size={len(out_gp):,}")
print("\nTEST A READY! Full Exp #12 safely backed up at:", EXP12_BK)
