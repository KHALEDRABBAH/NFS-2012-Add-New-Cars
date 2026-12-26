import os, struct, zlib, re
from PIL import Image

GAME = r"<GAME_DIR>"
OUT = r"<SCRIPTS_DIR>\badges"
os.makedirs(OUT, exist_ok=True)

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = struct.unpack_from("<4s11I", data, 0)
    ec, eo, s0, s1 = hdr[3], hdr[4], hdr[5], hdr[6]
    entries = []; schemas = {}
    for i in range(ec):
        u = struct.unpack_from("<18I", data, eo + i * 72)
        c0, c1 = u[6], u[7]; o0, o1 = u[10], u[11]
        u0, u1 = u[2] & 0x0FFFFFFF, u[3] & 0x0FFFFFFF
        raw0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        dec0 = zlib.decompress(raw0) if (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78") else raw0
        raw1 = data[s1+o1 : s1+o1+c1] if c1 > 0 else b""
        dec1 = zlib.decompress(raw1) if (c1 > 0 and c1 != u1 and raw1[:1] == b"\x78") else raw1
        imp_off = u[14]; imp_cnt = u[16] & 0xFFFF
        imports = []
        if imp_cnt > 0 and imp_off < len(dec0):
            for k in range(imp_cnt):
                ir_lo, ir_hi, po, pad = struct.unpack_from("<4I", dec0, imp_off + k * 16)
                imports.append(((ir_lo, ir_hi), po, pad))
        entries.append({"idx": i, "rid": (u[0], u[1]), "rtype": u[15], "u0": u0, "u1": u1, "imp_off": imp_off, "imp_cnt": imp_cnt, "imports": imports, "dec0": dec0, "dec1": dec1})
        if u[15] == 0x14:
            p = dec0.find(b"Genesys.")
            if p != -1:
                end = dec0.find(b"\x00", p)
                schemas[(u[0], u[1])] = dec0[p:end].decode("ascii", errors="ignore")
                schemas[u[0]] = schemas[(u[0], u[1])]
    return entries, schemas

# 1. Extract the 4 Pack Badge textures (2092088..2092091) to PNGs!
print("=== 1. EXTRACTING EA PACK BADGE TEXTURES (2092088..2092091) ===")
for tid in [2092088, 2092089, 2092090, 2092091]:
    p = os.path.join(GAME, "UI", "IMAGES", "STREAMED", f"{tid}.BNDL")
    es, _ = load_bnd2(p)
    te = [e for e in es if e["rtype"] == 0x1][0]
    w, h = struct.unpack_from("<2H", te["dec0"], 36)
    fmt = struct.unpack_from("<I", te["dec0"], 28)[0]
    print(f"  {tid}.BNDL: fmt={fmt} size={w}x{h} dec1={len(te['dec1'])} B")
    img = Image.frombytes("RGBA", (w, h), te["dec1"])
    img.save(os.path.join(OUT, f"badge_{tid}.png"))

# 2. Check how UI\SCREENS2\371621.BNDL (and others) bind "DLC1".."DLC4" and 0x209bb0!
print("\n=== 2. INSPECTING HOW EASYDRIVE UI REFERENCES DLC1..DLC4 & 0x209bb0 ===")
for fn in ["371621.BNDL", "899991.BNDL", "604153.BNDL", "995227.BNDL"]:
    p = os.path.join(GAME, "UI", "SCREENS2", fn)
    es, sc = load_bnd2(p)
    hits = []
    for e in es:
        for kw in [b"DLC1", b"DLC4", b"EasyDrive", b"ChangeCar", b"Pack"]:
            if kw in e["dec0"]:
                hits.append((e["idx"], hex(e["rtype"]), hex(e["rid"][0]), kw.decode()))
    print(f"  {fn} ({len(es)} entries): keyword hits={hits[:12]}")

# 3. Check GP[138] vs GP[279] car sets (do ALL 61 cars in GP[279] appear in GP[138], or do some NOT?)
gp_es, gp_sc = load_bnd2(os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL"))
e279 = gp_es[279]; d279 = e279["dec0"]
cnt279 = struct.unpack_from("<I", d279, 20)[0]
ptrs279 = struct.unpack_from(f"<{cnt279}I", d279, 24)
e138 = gp_es[138]; d138 = e138["dec0"]
cnt138 = struct.unpack_from("<I", d138, 20)[0]
ptrs138 = struct.unpack_from(f"<{cnt138}I", d138, 24)
vids_138 = {struct.unpack_from("<I", d138, p + 36)[0] for p in ptrs138}
vl_es, _ = load_bnd2(os.path.join(GAME, "VEHICLES", "VEHICLELIST.BNDL"))
vl_dec = [e for e in vl_es if e["rtype"] == 0x105][0]["dec0"]
vl_vids = {struct.unpack_from("<I", vl_dec, 0x20 + s*112)[0] for s in range(110)}
vids_279 = {struct.unpack_from("<I", d279, p + 20)[0] for p in ptrs279} & vl_vids
print(f"\n=== 3. GP[279] vs GP[138] CAR SET OVERLAP ===")
print(f"  Cars in GP[279]: {len(vids_279)} | Cars in GP[138]: {len(vids_138)}")
print(f"  In GP[279] ONLY (no Jackspots): {sorted(vids_279 - vids_138)}")
print(f"  In GP[138] ONLY (no GameUnlock): {sorted(vids_138 - vids_279)}")

# 4. Decode Genesys.Gen.HandlingBehaviour floats across 6 diverse vanilla cars!
print("\n=== 4. COMPARING Genesys.Gen.HandlingBehaviour ACROSS 6 DIVERSE VANILLA CARS ===")
cars_cmp = [
    (392074,  "Aventador"),
    (589261,  "AgeraR"),
    (122692,  "Veyron"),
    (122765,  "MP4-12C"),
    (435169,  "GT-R"),
    (1085511, "LFA"),
]
hb_data = {}
hb_schema = None
for vid, nm in cars_cmp:
    es, sc = load_bnd2(os.path.join(GAME, "VEHICLES", f"VEH_{vid}_HI.BNDL"))
    hb = [e for e in es if e["rtype"] == 0x15 and e["imports"] and sc.get(e["imports"][0][0], "") == "Genesys.Gen.HandlingBehaviour"][0]
    hb_data[nm] = hb["dec0"][:hb["imp_off"]]
    if hb_schema is None:
        hb_schema = [e for e in es if e["rtype"] == 0x14 and sc.get(e["rid"], "") == "Genesys.Gen.HandlingBehaviour"][0]

# Print offsets where floats meaningfully differ across the 6 cars (first 400 bytes of HandlingBehaviour!)
print(f"  HandlingBehaviour body sizes: { {k: len(v) for k,v in hb_data.items()} }")
# Look for top speed (217, 269, 253, 202, 190, 202), acceleration, torque, grip, mass!
print("  Offset | Aventador | AgeraR    | Veyron    | MP4-12C   | GT-R      | LFA")
shown = 0
for off in range(12, 600, 4):
    vals = [struct.unpack_from("<f", hb_data[nm], off)[0] for _, nm in cars_cmp]
    # Filter to valid non-tiny floats that vary across cars
    if all(v == v and (abs(v) == 0 or 0.001 < abs(v) < 50000) for v in vals) and len(set(round(v, 3) for v in vals)) >= 3:
        print(f"  +0x{off:03x} | " + " | ".join(f"{v:9.3f}" for v in vals))
        shown += 1
        if shown >= 45: break
