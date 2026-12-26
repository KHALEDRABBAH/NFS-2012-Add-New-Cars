import os, struct, zlib

GAME = r"<GAME_DIR>"

def load_bnd2(path):
    with open(path, "rb") as f: data = f.read()
    hdr = list(struct.unpack_from("<4s11I", data, 0))
    ec, eo, s0, s1, s2 = hdr[3], hdr[4], hdr[5], hdr[6], hdr[7]
    entries = []; schemas = {}
    for i in range(ec):
        u = list(struct.unpack_from("<18I", data, eo + i * 72))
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
        entries.append({"idx": i, "u": u, "rid": (u[0], u[1]), "rtype": u[15], "u0": u0, "u1": u1, "imp_off": imp_off, "imp_cnt": imp_cnt, "imports": imports, "dec0": dec0, "dec1": dec1})
    return data, hdr, entries

# 1. Inspect UI\IMAGES\STREAMED\2092089.BNDL complete BND2 structure!
print("=== 1. UI\\IMAGES\\STREAMED\\2092089.BNDL STRUCTURE ===")
b_raw, b_hdr, b_es = load_bnd2(os.path.join(GAME, "UI", "IMAGES", "STREAMED", "2092089.BNDL"))
print(f"  file_size={len(b_raw)} hdr={b_hdr}")
for e in b_es:
    print(f"  idx={e['idx']} rid=({e['rid'][0]},0x{e['rid'][1]:x}) rtype=0x{e['rtype']:x} u0={e['u0']} u1={e['u1']} c0={e['u'][6]} c1={e['u'][7]}")

# 2. Decode HAWAII\TRIGGERS.BNDL completely!
print("\n=== 2. HAWAII\\TRIGGERS.BNDL COMPLETE BINARY STRUCTURE ===")
tr_raw, tr_hdr, tr_es = load_bnd2(os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"))
print(f"  file_size={len(tr_raw):,} hdr={tr_hdr} num_entries={len(tr_es)}")
t0 = tr_es[0]["dec0"]
th = struct.unpack_from("<14I", t0, 0)
print(f"  t0 len={len(t0):,} header[0..13]={th}")
# Verify each array section:
#   arr1: offset=56, count=6404, end=307448 -> (307448-56)/6404 = 48.0 bytes! (Landmark/TriggerBox?)
#   arr2: offset=307448, count=53, end=308720 -> (308720-307448)/53 = 24.0 bytes!
#   arr3: offset=308720, count=2585, end=391440 -> (391440-308720)/2585 = 32.0 bytes!
#   arr4: offset=391440, count=45?, end=437680 -> (437680-391440) = 46240 bytes!
print(f"  arr1: off={th[1]} cnt={th[2]} stride={(th[3]-th[1])/th[2]}")
print(f"  arr2: off={th[3]} cnt={th[4]} stride={(th[5]-th[3])/th[4]}")
print(f"  arr3: off={th[5]} cnt={th[6]} stride={(th[7]-th[5])/th[6]}")
print(f"  tail: off={th[7]} rem={len(t0)-th[7]} th[8]={th[8]} th[9]={th[9]}")

# Check if arr1 (6404 x 48B) is sorted by trigger ID (ti[3])!
ids1 = [struct.unpack_from("<I", t0, 56 + i*48 + 12)[0] for i in range(th[2])]
viols_id = sum(1 for i in range(1, len(ids1)) if ids1[i] < ids1[i-1])
print(f"  arr1 sorted by ID (ti[3])? viols={viols_id} min_id={min(ids1)} max_id={max(ids1)}")

# Inspect sample records of arr1, arr2, arr3, and tail (arr4)!
print("  arr2[0..3] (24 B each):")
for i in range(4):
    vals = struct.unpack_from("<6I", t0, th[3] + i*24)
    flts = struct.unpack_from("<6f", t0, th[3] + i*24)
    print(f"    [{i}] ints={vals} flts={[round(x,2) if abs(x)<1e5 else '...' for x in flts]}")
print("  arr3[0..3] (32 B each):")
for i in range(4):
    vals = struct.unpack_from("<8I", t0, th[5] + i*32)
    flts = struct.unpack_from("<8f", t0, th[5] + i*32)
    print(f"    [{i}] ints={vals} flts={[round(x,2) if abs(x)<1e5 else '...' for x in flts]}")
print("  tail @th[7] first 32 uint32s:")
print("   ", struct.unpack_from("<32I", t0, th[7]))

# Check if ANY Jackspot arr1 index (like Aventador's w7=1989083, w8=1129463, w10=1129464) appears in arr2, arr3, or tail!
for name, tid in [("w7=1989083", 1989083), ("w8=1129463", 1129463), ("w10=1129464", 1129464)]:
    idx = ids1.index(tid)
    # Search for uint16(idx), uint32(idx), and uint32(tid) in arr2/arr3/tail!
    rest = t0[th[3]:]
    c_tid = rest.count(struct.pack("<I", tid))
    c_idx32 = rest.count(struct.pack("<I", idx))
    c_idx16 = rest.count(struct.pack("<H", idx))
    # Print full 48B record for this trigger!
    rec_i = struct.unpack_from("<12I", t0, 56 + idx*48)
    rec_f = struct.unpack_from("<12f", t0, 56 + idx*48)
    print(f"  {name} arr1_idx={idx}: in_rest(tid={c_tid}, idx32={c_idx32}, idx16={c_idx16})")
    print(f"    rec_i={rec_i}")
    print(f"    rec_f={[round(x,3) if abs(x)<1e5 else '...' for x in rec_f]}")

# 3. Check ALL unused Jackspot triggers OR check how many triggers in arr1 have flag=12, 61, 131132 and where they sit in arr1!
print("\n=== 3. CHECKING ORDERING & STRUCTURE OF arr1 JACKSPOT TRIGGERS ===")
# Check Diablo SV (2076399) Jackspot #1: w7=2092382, w8=2092381, w10=2092383!
for name, tid in [("Diablo_w7=2092382", 2092382), ("Diablo_w8=2092381", 2092381), ("Diablo_w10=2092383", 2092383)]:
    idx = ids1.index(tid)
    rec_f = struct.unpack_from("<12f", t0, 56 + idx*48)
    rec_i = struct.unpack_from("<12I", t0, 56 + idx*48)
    print(f"  {name} arr1_idx={idx}: pos=({rec_f[0]:.2f},{rec_f[1]:.2f},{rec_f[2]:.2f}) id={rec_i[3]} flag={rec_i[4]} w5={rec_i[5]} rot=({rec_f[6]:.3f},{rec_f[7]:.3f},{rec_f[8]:.3f}) sz=({rec_f[9]:.2f},{rec_f[10]:.2f},{rec_f[11]:.2f})")

# 4. Also check if GP[53] (GamePack) & GP[138] (CarSwapSpot) round-trip 100% byte-for-byte!
gp_raw, gp_hdr, gp_es = load_bnd2(os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL"))
e53 = gp_es[53]
print(f"\n=== 4. GP[53] (GamePack) DETAILS ===")
print(f"  len={len(e53['dec0'])} imp_off={e53['imp_off']} imp_cnt={e53['imp_cnt']}")
print("  imports:", [(hex(ir[0]), hex(po)) for ir, po, _ in e53["imports"]])
print("  hdr[0..12]:", struct.unpack_from("<12I", e53["dec0"], 0))
e138 = gp_es[138]
print(f"\n=== 5. GP[138] (CarSwapSpot) DETAILS ===")
print(f"  len={len(e138['dec0'])} imp_off={e138['imp_off']} imp_cnt={e138['imp_cnt']}")
print("  imports[:4]:", [(hex(ir[0]), hex(po)) for ir, po, _ in e138["imports"][:4]])
print("  hdr[0..10]:", struct.unpack_from("<10I", e138["dec0"], 0))
