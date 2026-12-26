import struct, zlib, os

BK = r"<BACKUPS_DIR>"
GAME = r"<GAME_DIR>"

def load_bnd2(p):
    d = open(p, "rb").read()
    h = struct.unpack_from("<4s11I", d, 0)
    ec, eo, s0 = h[3], h[4], h[5]
    es = []; sc = {}
    for i in range(ec):
        u = struct.unpack_from("<18I", d, eo + i * 72)
        r0 = d[s0 + u[10] : s0 + u[10] + u[6]]
        u0 = u[2] & 0x0FFFFFFF
        dec0 = zlib.decompress(r0) if (u[6] and u[6] != u0 and r0[:1] == b"\x78") else r0
        ioff, icnt = u[14], u[16] & 0xFFFF
        imps = [struct.unpack_from("<4I", dec0, ioff + k * 16) for k in range(icnt)] if icnt and ioff < len(dec0) else []
        es.append((u, dec0, ioff, imps))
        if u[15] == 0x14:
            pos = dec0.find(b"Genesys.")
            if pos != -1:
                sc[(u[0], u[1])] = dec0[pos : dec0.find(b"\x00", pos)].decode("ascii", errors="ignore")
    return es, sc

es, sc = load_bnd2(os.path.join(BK, "GAMEPLAY.BNDL.orig"))
for idx in (53, 88, 138, 153, 179, 188, 279):
    u, dec, ioff, imps = es[idx]
    sns = sorted(set(sc.get((a, b), "") for a, b, _, _ in imps if sc.get((a, b), "")))
    cnt = struct.unpack_from("<I", dec, 20)[0]
    print(f"GP[{idx:3d}] rid=0x{u[0]:x} len={len(dec)} cnt={cnt} schemas={sns[:4]}")
    if idx in (153, 179, 188):
        all_p = struct.unpack_from(f"<{cnt}I", dec, 24)
        hits = [k for k, p in enumerate(all_p) if struct.pack("<I", 2196661) in dec[p : (all_p[k+1] if k+1 < cnt else ioff)]]
        print(f"   contains 2196661 at: {hits[:10]} (total {len(hits)})")
        if hits:
            k = hits[0]; p = all_p[k]; end = all_p[k+1] if k+1 < cnt else ioff
            ws = struct.unpack_from(f"<{(end-p)//4}I", dec, p)
            print(f"   sample[{k}] len={end-p}: {ws[:16]}")

# Check ALL 18 donor bays -> what are the positions of w7, w8, w10? AND check if ANY of our 18 bays is near (-474, 3727) or where BioWare billboard is!
# Also check exact f6..f8 (rot) vs f0..f2 (pos) in TRIGGERS.BNDL for ALL flg=12/61/131132!
d_new = open(os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL"), "rb").read()
hn = struct.unpack_from("<4s11I", d_new, 0); un = struct.unpack_from("<18I", d_new, hn[4])
t1 = zlib.decompress(d_new[hn[5] + un[10] : hn[5] + un[10] + un[6]])
th1 = struct.unpack_from("<14I", t1, 0)
a1_off, a1_cnt = th1[1], th1[2]

# Check 1085511's ORIGINAL Jackspots!
d138 = es[138][1]; n138 = struct.unpack_from("<I", d138, 20)[0]
p138 = struct.unpack_from(f"<{n138}I", d138, 24)
tmap = {}
for i in range(6404):
    o = a1_off + i * 48
    tmap[struct.unpack_from("<I", t1, o + 12)[0]] = (struct.unpack_from("<3f", t1, o), struct.unpack_from("<I", t1, o+16)[0], struct.unpack_from("<3f", t1, o+36))
print("\nDonor 1085511 Jackspots:")
for p in p138:
    w = struct.unpack_from("<11I", d138, p)
    if w[9] == 1085511:
        print(f"  pk={w[5]} w7={tmap.get(w[7])} w8={tmap.get(w[8])} w10={tmap.get(w[10])}")

# Check ALL references to 2196661 and 2092089 in UI/SCREENS2 and GAMELOGIC!
print("\nCheck GP[53] Pack[4] vs Pack[5] in NEW GAMEPLAY.BNDL:")
es_n, _ = load_bnd2(os.path.join(GAME, "GAMELOGIC", "GAMEPLAY.BNDL"))
u53, d53, io53, im53 = es_n[53]
n53 = struct.unpack_from("<I", d53, 20)[0]
p53 = struct.unpack_from(f"<{n53}I", d53, 24)
for k in range(n53):
    end = p53[k+1] if k+1 < n53 else io53
    ws = struct.unpack_from(f"<{(end-p53[k])//4}I", d53, p53[k])
    print(f"  Pack[{k}]: {[hex(x) if i in (2,10) else x for i,x in enumerate(ws)]}")

# Check MUD.29.NFS13Save around 0x1aa00..0x1ac00 and first 256 bytes, and check all floats matching Jackspot positions!
sv = open(r"<USER_SAVE_DIR>\MUD.29.NFS13Save", "rb").read()
print("\nSave header words[:16]:", [hex(x) for x in struct.unpack_from("<16I", sv, 0)])
# Check for any CarSwapSpot PKs (w5) in save file!
pks_orig = [struct.unpack_from("<I", d138, p + 20)[0] for p in p138]
found_pks = [pk for pk in pks_orig if struct.pack("<I", pk) in sv]
print(f"Original CarSwapSpot PKs found in save: {len(found_pks)} / {len(pks_orig)}")
found_new_pks = [pk for pk in range(2400101, 2400119) if struct.pack("<I", pk) in sv]
print(f"NEW CarSwapSpot PKs found in save: {found_new_pks}")
# Check if 1097663/1085448/1644846 appear in save right next to any w5!
for off in (0x1aa44, 0x1aa74, 0x194bc, 0x1ab14):
    print(f"  save@0x{off:x}: {struct.unpack_from('<8I', sv, off-16)}")
# Check the 1085089 & 1644846 entries in NEW GP[138] vs donor!
es_orig_d138 = es[138][1]
print("\nCompare ALL 6 addons in GP[279] NEW vs Diablo SV:")
d279 = es_n[279][1]; io279 = es_n[279][2]; n279 = struct.unpack_from("<I", d279, 20)[0]
p279 = struct.unpack_from(f"<{n279}I", d279, 24)
for k in [85] + list(range(201, n279)):
    p = p279[k]; end = p279[k+1] if k+1 < n279 else io279
    ws = struct.unpack_from(f"<{(end-p)//4}I", d279, p)
    print(f"  GU[{k:3d}] vid={ws[5]} w8={ws[8]} w16=0x{ws[16]:08x} w17=0x{ws[17]:08x}")
