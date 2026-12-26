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
        entries.append({"idx": i, "u": u, "rtype": u[15], "u0": u0, "c0": c0, "is_z0": is_z0, "raw0": raw0, "dec0": dec0})
    return data, hdr, entries

# TEST C: Keep HAWAII\TRIGGERS.BNDL = 6458 (NEW!), ONLY revert GP[138] -> 183 (ORIG)!
# Everything else identical to Test B (GP[53]=5, GP[95]=120, GP[158]=+48, GP[279]=207, VL=unique/2196661, unique HB)!
shutil.copy2(os.path.join(EXP12_BK, "TRIGGERS.BNDL"), os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))

gp_o_raw, gp_o_hdr, gp_o_es = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
gp_raw, gp_hdr, gp_es = load_bnd2(os.path.join(EXP12_BK, "GAMEPLAY.BNDL"))

gp_es[53]  = gp_o_es[53]   # 5 packs (orig)
gp_es[138] = gp_o_es[138]  # 183 CarSwapSpots (orig)  <-- ONLY diff from Test B!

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

# Verify!
_, vh, ves = load_bnd2(gp_dest)
assert vh[2] == vh[6] == vh[7] == vh[8] == len(out_gp)
assert struct.unpack_from("<I", ves[53]["dec0"], 20)[0] == 5
assert struct.unpack_from("<I", ves[95]["dec0"], 20)[0] == 120
assert struct.unpack_from("<I", ves[138]["dec0"], 20)[0] == 183
assert struct.unpack_from("<I", ves[279]["dec0"], 20)[0] == 207
print(f"[TEST C READY] TRIGGERS=6458 (NEW), GP[138]=183 (ORIG), GP[53]=5 (ORIG), GP[95]=120, GP[279]=207 | size={len(out_gp):,}")
