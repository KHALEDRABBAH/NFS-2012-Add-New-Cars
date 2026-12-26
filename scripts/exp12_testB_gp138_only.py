import os, struct, zlib, shutil

GAME = r"<GAME_DIR>"
BACKUPS = r"<BACKUPS_DIR>"
EXP12_BK = os.path.join(BACKUPS, "Exp12_Full")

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

# Restore HAWAII\TRIGGERS.BNDL (6458 triggers, verified 100% sorted!)
shutil.copy2(os.path.join(EXP12_BK, "TRIGGERS.BNDL"), os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))
print("[TEST B] Restored HAWAII\\TRIGGERS.BNDL (6458 triggers, 18 new Jackspots)")

# Keep Test A's VEHICLELIST.BNDL (unique stats/bars/yr, u[11]=2196661 temp) — verify!
vl_raw, vl_hdr, vl_es, _ = load_bnd2(os.path.join(GAME, "VEHICLES", "VEHICLELIST.BNDL"))
vl_d = [e["dec0"] for e in vl_es if e["rtype"] == 0x105][0]
addons = {1085448, 1097663, 1160687, 1097968, 1085089, 1644846}
for s in range(110):
    u = struct.unpack_from("<28I", vl_d, 0x20 + s * 112)
    if u[0] in addons:
        assert u[11] == 2196661, f"Unexpected u[11]={u[11]} on {u[0]}"
print("[TEST B] Verified VEHICLELIST.BNDL (unique stats/bars/yr, u[11]=2196661 temp)")

# Build TEST B GAMEPLAY.BNDL from Exp12_Full:
#   GP[53]  = ORIG (5 packs — ONLY change vs Exp12_Full!)
#   GP[95]  = 120 Rollouts (Exp12_Full)
#   GP[138] = 201 CarSwapSpots (Exp12_Full, ONLY swap w[6] 2199999 -> 2196661 so it matches GP[53]!)
#   GP[158] = +48 races (Exp12_Full)
#   GP[279] = 207 unlocks (Exp12_Full, w16=0x00040000)
gp_o_raw, gp_o_hdr, gp_o_es, _ = load_bnd2(os.path.join(BACKUPS, "GAMEPLAY.BNDL.orig"))
gp_raw, gp_hdr, gp_es, _ = load_bnd2(os.path.join(EXP12_BK, "GAMEPLAY.BNDL"))

# Replace GP[53] with original 5-pack GP[53]!
gp_es[53] = gp_o_es[53]
print("[TEST B] Reverted ONLY GP[53] -> 5 packs (orig)")

# In GP[138], swap w[6] 2199999 -> 2196661 on the 18 new spots [183..200]!
e138 = gp_es[138]
ba138 = bytearray(e138["dec0"])
n138 = struct.unpack_from("<I", ba138, 20)[0]
ptrs138 = struct.unpack_from(f"<{n138}I", ba138, 24)
swapped = 0
for k in range(n138):
    p = ptrs138[k]
    w6 = struct.unpack_from("<I", ba138, p + 6 * 4)[0]
    if w6 == 2199999:
        struct.pack_into("<I", ba138, p + 6 * 4, 2196661)
        swapped += 1
assert swapped == 18, f"Expected 18 swaps, got {swapped}"
e138["dec0"] = bytes(ba138)
e138["raw0"] = zlib.compress(e138["dec0"], 9)
e138["c0"] = len(e138["raw0"]); e138["u"][6] = e138["c0"]
print(f"[TEST B] GP[138] kept at {n138} CarSwapSpots (18 new spots -> w[6]=2196661 temp)")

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
_, vh, ves, _ = load_bnd2(gp_dest)
assert vh[2] == vh[6] == vh[7] == vh[8] == len(out_gp)
assert struct.unpack_from("<I", ves[53]["dec0"], 20)[0] == 5
assert struct.unpack_from("<I", ves[95]["dec0"], 20)[0] == 120
assert struct.unpack_from("<I", ves[138]["dec0"], 20)[0] == 201
assert struct.unpack_from("<I", ves[279]["dec0"], 20)[0] == 207
assert sum(1 for e in ves if len(e["dec0"]) != e["u0"]) == 0
print(f"[TEST B VERIFIED] GAMEPLAY.BNDL size={len(out_gp):,} | GP53=5 GP95=120 GP138=201 GP279=207 | ZERO errors!")
