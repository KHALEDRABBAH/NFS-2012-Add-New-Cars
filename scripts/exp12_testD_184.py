import os, struct, zlib, shutil

GAME = r"<GAME_DIR>"
BACKUPS = r"<BACKUPS_DIR>"
EXP12_BK = os.path.join(BACKUPS, "Exp12_Full")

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

# TEST D: Identical to Test C (TRIGGERS=6458, GP[53]=5, GP[95]=120, GP[158]=+48, GP[279]=207, VL=unique/2196661),
#         ONLY add 1 single CarSwapSpot to GP[138]: 183 -> 184 (Lamborghini Revuelto 1085448, w[6]=2196661)!
#   WAIT: Why 184 instead of 201?
#   - If 184 CRASHES at 0x00cbd2c2 -> 183 is a HARDCODED engine array cap in NFS13.exe!
#   - If 184 WORKS & Revuelto appears in EASYDRIVE -> 183 is NOT capped! Something among spots [184..200] triggered the crash (e.g. a bad spot, 3-per-car, or count cap > 184)!
shutil.copy2(os.path.join(EXP12_BK, "TRIGGERS.BNDL"), os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))

gp_o_raw, gp_o_hdr, gp_o_es = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
gp_raw, gp_hdr, gp_es = load_bnd2(os.path.join(EXP12_BK, "GAMEPLAY.BNDL"))
gp_es[53] = gp_o_es[53]

# Build GP[138] = 183 orig + ONLY Revuelto spot #1 (184 total, w[6]=2196661)!
e138_o = gp_o_es[138]
d138 = e138_o["dec0"]; be138 = e138_o["imp_off"]
hdr138 = list(struct.unpack_from("<6I", d138, 0))
n138 = hdr138[5]
ptrs138 = list(struct.unpack_from(f"<{n138}I", d138, 24))
root138 = e138_o["imports"][0]
cs_ir = (e138_o["imports"][1][0], e138_o["imports"][1][1])
spots = [d138[ptrs138[k] : (ptrs138[k+1] if k+1 < n138 else be138)] for k in range(n138)]
spots[-1] = spots[-1][:44]
# Revuelto spot #1: exact same as Exp12[183], only w[6]=2196661
spots.append(struct.pack("<11I", 0, 0, 0x245f0c60, 1212375, 1454330, 2400101, 2196661, 2400201, 2400202, 1085448, 2400203))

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
assert struct.unpack_from("<I", ves[138]["dec0"], 20)[0] == 184
assert sum(1 for e in ves if len(e["dec0"]) != e["u0"]) == 0
print(f"[TEST D READY] TRIGGERS=6458, GP[138]=184 (183 orig + 1 Revuelto!), GP[53]=5, GP[95]=120, GP[279]=207 | size={len(out_gp):,}")
