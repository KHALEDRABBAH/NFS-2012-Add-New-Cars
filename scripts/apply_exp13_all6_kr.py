import os, struct, zlib, shutil

GAME = r"<GAME_DIR>"
GAME_VEH = os.path.join(GAME, "VEHICLES")
BACKUPS = r"<BACKUPS_DIR>"
EXP12_BK = os.path.join(BACKUPS, "Exp12_Full")

KR_PACK_ID = 2199999
ADDONS = [1085448, 1097663, 1160687, 1097968, 1085089, 1644846]

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0 = hdr[3], hdr[4], hdr[5]
    entries = []
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
        c0, o0 = u[6], u[10]; u0 = u[2] & 0x0FFFFFFF
        raw0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        is_z0 = (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78")
        dec0 = zlib.decompress(raw0) if is_z0 else raw0
        imp_off = u[14]; imp_cnt = u[16] & 0xFFFF
        imports = [struct.unpack_from("<4I", dec0, imp_off + k * 16) for k in range(imp_cnt)] if (imp_cnt > 0 and imp_off < len(dec0)) else []
        entries.append({"idx": i, "u": u, "rtype": u[15], "grp": u[16] >> 16, "u0": u0, "c0": c0,
                        "is_z0": is_z0, "raw0": raw0, "dec0": dec0, "imp_off": imp_off, "imp_cnt": imp_cnt, "imports": imports})
    return data, hdr, entries

# EXP #13 (ALL 6 CARS IN EASYDRIVE + CUSTOM RED 'KR' BADGE!):
#   - HAWAII\TRIGGERS.BNDL = 6458 (PROVEN 100% safe in Test C & Test D!)
#   - VEHICLES\VEHICLELIST.BNDL = Exp12_Full (unique stats/bars/yr + u[11]=2199999 KR_PACK_ID!)
#   - UI\LANGUAGE\0001.BNDL = Exp12_Full (9 custom strings incl. 'KR ADD-ON PACK'!)
#   - UI\IMAGES\STREAMED\2092095.BNDL = 32x32 RGBA8888 white KR logo!
#   - GAMELOGIC\GAMEPLAY.BNDL:
#       GP[53]  = 6 packs (Pack[5] = KR ADD-ON PACK, icon=2092095, RED ribbon 0x10004!)
#       GP[95]  = 120 rollouts (all 6 cars!)
#       GP[138] = 189 CarSwapSpots (183 orig + 1 verified Jackspot per add-on car!)
#       GP[158] = +48 races (8 races/car!)
#       GP[279] = 207 unlocks (instant pack unlock w16=0x00040000!)
shutil.copy2(os.path.join(EXP12_BK, "TRIGGERS.BNDL"), os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))
shutil.copy2(os.path.join(EXP12_BK, "VEHICLELIST.BNDL"), os.path.join(GAME_VEH, "VEHICLELIST.BNDL"))
shutil.copy2(os.path.join(EXP12_BK, "0001.BNDL"), os.path.join(GAME, "UI", "LANGUAGE", "0001.BNDL"))
print("[EXP #13] Restored TRIGGERS(6458), VEHICLELIST(unique + KR_PACK=2199999), 0001.BNDL('KR ADD-ON PACK')")

gp_o_raw, gp_o_hdr, gp_o_es = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
gp_raw, gp_hdr, gp_es = load_bnd2(os.path.join(EXP12_BK, "GAMEPLAY.BNDL"))

# Build GP[138] = 183 orig + 6 first spots [183, 186, 189, 192, 195, 198] from Exp12_Full (= 189 total, all w[6]=KR_PACK_ID!)
e138_o = gp_o_es[138]
d138_o = e138_o["dec0"]; be138_o = e138_o["imp_off"]
hdr138 = list(struct.unpack_from("<6I", d138_o, 0))
n138_o = hdr138[5]
ptrs_o = list(struct.unpack_from(f"<{n138_o}I", d138_o, 24))
root138 = e138_o["imports"][0]
cs_ir = (e138_o["imports"][1][0], e138_o["imports"][1][1])
spots = [d138_o[ptrs_o[k] : (ptrs_o[k+1] if k+1 < n138_o else be138_o)] for k in range(n138_o)]
spots[-1] = spots[-1][:44]

# Pull the 6 first spots (1 per car) from Exp12_Full!
d138_12 = gp_es[138]["dec0"]
p12 = struct.unpack_from("<201I", d138_12, 24)
for k in (183, 186, 189, 192, 195, 198):
    rec = d138_12[p12[k] : p12[k] + 44]
    w = struct.unpack_from("<11I", rec, 0)
    assert w[9] in ADDONS and w[6] == KR_PACK_ID
    spots.append(rec)
    print(f"  + Added GP[138] Jackspot for vid={w[9]} w3={w[3]} w4={w[4]} w5={w[5]} pack={w[6]} tids=({w[7]},{w[8]},{w[10]})")

n = len(spots)
body = bytearray(24 + n * 4); new_ptrs = []; new_imps = [root138]
for raw_it in spots:
    p = len(body); new_ptrs.append(p)
    new_imps.append((cs_ir[0], cs_ir[1], 0x80000000 | p, 0))
    body.extend(raw_it)
h = list(hdr138); h[4] = 24; h[5] = n
struct.pack_into("<6I", body, 0, *h)
struct.pack_into(f"<{n}I", body, 24, *new_ptrs)
while len(body) % 16 != 0: body.append(0)
io138 = len(body)
for lo, hi, po, pad in new_imps: body.extend(struct.pack("<4I", lo, hi, po, pad))

e138 = gp_es[138]
e138["dec0"] = bytes(body); e138["u0"] = len(body)
e138["u"][2] = (e138["u"][2] & 0xF0000000) | len(body)
e138["u"][14] = io138; e138["u"][16] = (e138["grp"] << 16) | len(new_imps)
e138["raw0"] = zlib.compress(e138["dec0"], 9); e138["c0"] = len(e138["raw0"]); e138["u"][6] = e138["c0"]

new_s0 = bytearray()
for e in gp_es:
    e["u"][10] = len(new_s0)
    if e["c0"] > 0: new_s0.extend(e["raw0"])
out_gp = bytearray(gp_raw[:gp_hdr[5]]) + new_s0
gp_hdr[2] = gp_hdr[6] = gp_hdr[7] = gp_hdr[8] = len(out_gp)
struct.pack_into("<4s11I", out_gp, 0, *gp_hdr)
for i, e in enumerate(gp_es):
    struct.pack_into("<18I", out_gp, gp_hdr[4] + i * 72, *e["u"])
gp_dest = os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL")
with open(gp_dest, "wb") as f: f.write(out_gp)

_, vh, ves = load_bnd2(gp_dest)
assert vh[2] == vh[6] == vh[7] == vh[8] == len(out_gp)
assert struct.unpack_from("<I", ves[53]["dec0"], 20)[0] == 6
assert struct.unpack_from("<I", ves[95]["dec0"], 20)[0] == 120
assert struct.unpack_from("<I", ves[138]["dec0"], 20)[0] == 189
assert struct.unpack_from("<I", ves[279]["dec0"], 20)[0] == 207
assert sum(1 for e in ves if len(e["dec0"]) != e["u0"]) == 0
print(f"\n[EXP #13 READY!] GAMEPLAY.BNDL size={len(out_gp):,} | GP53=6(KR PACK!) GP95=120 GP138=189(6/6 CARS!) GP279=207 | ZERO ERRORS!")
