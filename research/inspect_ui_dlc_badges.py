import os, struct, zlib, re

GAME = r"<GAME_DIR>"

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = struct.unpack_from("<4s11I", data, 0)
    ec, eo, s0 = hdr[3], hdr[4], hdr[5]
    out = []
    for i in range(ec):
        u = struct.unpack_from("<18I", data, eo + i * 72)
        c0, o0, u0 = u[6], u[10], u[2] & 0x0FFFFFFF
        raw0 = data[s0+o0 : s0+o0+c0] if c0 > 0 else b""
        dec0 = zlib.decompress(raw0) if (c0 > 0 and c0 != u0 and raw0[:1] == b"\x78") else raw0
        out.append((i, (u[0], u[1]), u[15], dec0))
    return out

# Check strings around DLC1 / DLC4 in 371621.BNDL (EasyDrive!) & 899991.BNDL!
for fn, idxs in [("371621.BNDL", [13, 72]), ("899991.BNDL", [41, 101, 542, 793])]:
    es = load_bnd2(os.path.join(GAME, "UI", "SCREENS2", fn))
    print(f"\n=== {fn} ===")
    for idx in idxs:
        i, rid, rt, dec = es[idx]
        strs = [m.decode("ascii") for m in re.findall(rb"[ -~]{3,}", dec)]
        dlc_strs = [s for s in strs if any(k in s for k in ["DLC", "Pack", "Ribbon", "Badge", "Icon", "Hero", "Speed", "Movie", "Term", "Easy", "Car"])]
        print(f"  idx={i} type=0x{rt:x} rid=0x{rid[0]:x} len={len(dec)}: {dlc_strs[:25]}")

# Also check if there is ANY reference to "DLC5" or pack index in 899991.BNDL entry 793 (0xdbb97)
es8 = load_bnd2(os.path.join(GAME, "UI", "SCREENS2", "899991.BNDL"))
d793 = es8[793][3]
print("\n=== ALL STRINGS IN 899991.BNDL Entry[793] (0xdbb97) ===")
print([m.decode("ascii") for m in re.findall(rb"[ -~]{3,}", d793)])
