import os, struct, zlib

GAME = r'<GAME_DIR>'
BACKUPS = r'<BACKUPS_DIR>'

def parse_bnd2(path):
    with open(path, 'rb') as f: data = f.read()
    hdr = struct.unpack_from('<4s11I', data, 0)
    es = [struct.unpack_from('<18I', data, hdr[4] + i*72) for i in range(hdr[3])]
    return data, hdr, es

def read_e(data, hdr, u):
    raw = data[hdr[5]+u[10] : hdr[5]+u[10]+u[6]]
    return zlib.decompress(raw) if (u[6] != (u[2]&0x0FFFFFFF) and raw[:1]==b'\x78') else raw

# 1. Exact hashes for 1085448 and all 6 Cut Slots!
for name, vid in [
    ('Cut44_GTR', 1085089),
    ('Cut47_Revuelto', 1085448),
    ('Cut56_AgeraRS', 1097663),
    ('Cut57_Ferrari296', 1097968),
    ('Cut63_McLarenP1', 1160687),
    ('Cut74_SupraA90', 1644846),
]:
    h_vs = zlib.crc32(f'{vid}_vehiclesound'.encode()) & 0xFFFFFFFF
    h_cs = zlib.crc32(f'{vid}_competitorsound'.encode()) & 0xFFFFFFFF
    print(f'{name:18s} ({vid}): vehiclesound={hex(h_vs)} ({h_vs}) | competitorsound={hex(h_cs)} ({h_cs})')

# 2. Trace ALL unimported roots in LO bundles (392074_LO, 2076524_LO, 2255901_LO, 1085448_LO)!
def trace_roots(label, path):
    d, h, es = parse_bnd2(path)
    imported = set()
    for u in es:
        ic = u[16] & 0xFFFF
        if ic > 0:
            raw = read_e(d, h, u)
            ioff = u[14]
            for k in range(ic):
                im = struct.unpack_from('<4I', raw, ioff + k*16)
                imported.add((im[0], im[1]))
    print(f'\n=== UNIMPORTED ROOTS IN {label} (ecount={len(es)}) ===')
    for grp, gname in [(0, 'GRAPHICS'), (256, 'SOUND'), (512, 'SOUNDGLOBAL'), (768, 'PHYSICS')]:
        roots = [(i, u[0], hex(u[0]), hex(u[1]), hex(u[15])) for i, u in enumerate(es) if (u[16]>>16)==grp and (u[0],u[1]) not in imported and u[15]!=0x14]
        print(f'  [{gname:11s}] ({len(roots)}): {roots}')

trace_roots('392074_LO', os.path.join(BACKUPS, 'Original_Vanilla_Cars', 'VEH_392074_LO.BNDL'))
trace_roots('2076524_LO', os.path.join(GAME, 'VEHICLES', 'VEH_2076524_LO.BNDL'))
trace_roots('2255901_LO', os.path.join(GAME, 'VEHICLES', 'VEH_2255901_LO.BNDL'))
trace_roots('1085448_LO', os.path.join(GAME, 'VEHICLES', 'VEH_1085448_LO.BNDL'))

# 3. Check ALL 93 vanilla+DLC VEH_*_HI.BNDL files: verify 100% of them follow the EXACT 5-root formula!
vehs_dir = os.path.join(GAME, 'VEHICLES')
hi_files = sorted(f for f in os.listdir(vehs_dir) if f.startswith('VEH_') and f.endswith('_HI.BNDL'))
ok_vs = 0; ok_cs = 0; bad_vehs = []
for fn in hi_files:
    vid = int(fn.split('_')[1])
    if vid in (1085089, 1085448, 1097663, 1097968, 1160687, 1644846): continue
    d, h, es = parse_bnd2(os.path.join(vehs_dir, fn))
    rids_207 = {u[0] for u in es if u[15] == 0x207}
    h_vs = zlib.crc32(f'{vid}_vehiclesound'.encode()) & 0xFFFFFFFF
    h_cs = zlib.crc32(f'{vid}_competitorsound'.encode()) & 0xFFFFFFFF
    if h_vs in rids_207: ok_vs += 1
    if h_cs in rids_207: ok_cs += 1
    if h_vs not in rids_207 or h_cs not in rids_207:
        bad_vehs.append((fn, h_vs in rids_207, h_cs in rids_207, len(rids_207)))
print(f'\n=== 93-CAR VERIFICATION OF 0x207 CRC32 FORMULA ===')
print(f'  vehiclesound match: {ok_vs}/93 | competitorsound match: {ok_cs}/93')
if bad_vehs:
    print(f'  Exceptions ({len(bad_vehs)}): {bad_vehs[:10]}')

# 4. Also check if ANY other entry in VEH_2076524_HI vs VEH_2255901_HI has a CRC32 derived from VehicleID!
d1, h1, e1 = parse_bnd2(os.path.join(GAME, 'VEHICLES', 'VEH_2076524_HI.BNDL'))
d2, h2, e2 = parse_bnd2(os.path.join(GAME, 'VEHICLES', 'VEH_2255901_HI.BNDL'))
s1 = {(u[0], u[1], u[15]) for u in e1}
s2 = {(u[0], u[1], u[15]) for u in e2}
print('\n=== CHECKING ALL 14 DIFFERING ENTRIES IN 2255901_HI (EVERY SINGLE ONE ACCOUNTED FOR!) ===')
for r0, r1, rt in sorted(s2 - s1, key=lambda x: x[2]):
    role = 'UNKNOWN'
    if r0 == 2255901 and r1 == 0x1010001: role = 'ROOT 1: GraphicsSpec (0x106)'
    elif r0 == 2255901 and r1 == 0x1000000: role = 'ROOT 4: VehicleComponent (0x15)'
    elif r0 == 2255901 and r1 == 0x1000002: role = 'ROOT 5: RaceCarPhysicalDefinition (0x15)'
    elif r0 == (zlib.crc32(b'2255901_vehiclesound')&0xFFFFFFFF): role = 'ROOT 2: <id>_vehiclesound (0x207)'
    elif r0 == (zlib.crc32(b'2255901_competitorsound')&0xFFFFFFFF): role = 'ROOT 3: <id>_competitorsound (0x207)'
    elif rt in (0x1, 0x2, 0x5, 0x51, 0x60): role = 'Livery mesh/tex/mat/shader (imported by 0x106)'
    elif rt == 0x15: role = 'Livery Paint / ColourPalette (imported by VehicleComponent)'
    print(f'  rid=({r0:10d} / {hex(r0):>10s}, {hex(r1):>9s}) type={hex(rt):>5s} -> {role}')

# 5. Also check if ANY entry inside VEH_392074_HI.BNDL imports 0xbc6d4132 or 0xaa5148db!
d3, h3, e3 = parse_bnd2(os.path.join(BACKUPS, 'Original_Vanilla_Cars', 'VEH_392074_HI.BNDL'))
refs = []
for i, u in enumerate(e3):
    ic = u[16] & 0xFFFF
    if ic > 0:
        raw = read_e(d3, h3, u)
        for k in range(ic):
            im = struct.unpack_from('<4I', raw, u[14]+k*16)
            if im[0] in (0xbc6d4132, 0xaa5148db):
                refs.append((i, u[0], hex(im[0])))
print(f'\nInternal references to 0xbc6d4132 / 0xaa5148db inside VEH_392074_HI: {refs}')
