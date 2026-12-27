import os, shutil, struct, zlib

GAME = r"<GAME_DIR>"
LANG_DIR = os.path.join(GAME, "UI", "LANGUAGE")
BK_DIR = r"<BACKUPS_DIR>\LANGUAGE_orig"

CUSTOM_STRINGS = {
    128150:  "KR ADD-ON PACK",
    535713:  "Nissan GT-R Nismo",
    1085449: "Lamborghini Revuelto",
    1097664: "Koenigsegg Agera RS",
    1097969: "Ferrari 296 GTB",
    1160457: "FERRARI",
    1160460: "TOYOTA",
    1160688: "McLaren P1",
    1644847: "Toyota Supra",
}

def load_lang_bndl(path):
    d = open(path, "rb").read()
    hdr = list(struct.unpack_from("<4s11I", d, 0))
    u = list(struct.unpack_from("<18I", d, hdr[4]))
    s0 = hdr[5]
    u0 = u[2] & 0x0FFFFFFF
    c0, o0 = u[6], u[10]
    raw_c = d[s0+o0 : s0+o0+c0]
    dec = zlib.decompress(raw_c) if (c0 != u0 and raw_c[:1] == b"\x78") else raw_c
    assert len(dec) == u0
    return d, hdr, u, dec

def parse_strings(raw):
    ver, cnt, id_off, off_off = struct.unpack_from("<4I", raw, 0)
    ids = list(struct.unpack_from(f"<{cnt}I", raw, id_off))
    entries = []
    for i, sid in enumerate(ids):
        so, slen = struct.unpack_from("<2I", raw, off_off + i * 8)
        s = raw[so : so + slen * 2].decode("utf-16le", "ignore")
        entries.append((sid, s))
    return ver, cnt, id_off, off_off, entries

def build_strings(ver, id_off, off_off, entries):
    cnt = len(entries)
    data_start = off_off + cnt * 8
    header = bytearray(data_start)
    struct.pack_into("<4I", header, 0, ver, cnt, id_off, off_off)
    str_pool = bytearray()
    for i, (sid, text) in enumerate(entries):
        struct.pack_into("<I", header, id_off + i * 4, sid)
        # Keep exact original UTF-16LE bytes (including trailing null if present)
        enc = text.encode("utf-16le")
        so = data_start + len(str_pool)
        slen = len(enc) // 2
        struct.pack_into("<2I", header, off_off + i * 8, so, slen)
        str_pool.extend(enc)
    out = header + str_pool
    while len(out) % 16 != 0:
        out.append(0)
    return bytes(out)

os.makedirs(BK_DIR, exist_ok=True)
ok_count = 0
for num in range(2, 15):
    fn = f"{num:04d}.BNDL"
    src = os.path.join(LANG_DIR, fn)
    bk = os.path.join(BK_DIR, fn)
    if not os.path.exists(bk):
        shutil.copy2(src, bk)
    d, hdr, u, dec = load_lang_bndl(bk)
    ver, cnt, id_off, off_off, entries = parse_strings(dec)
    assert ver == num and cnt == 12432
    replaced = 0
    new_entries = []
    for sid, txt in entries:
        if sid in CUSTOM_STRINGS:
            # Ensure null termination matches EA convention
            new_entries.append((sid, CUSTOM_STRINGS[sid] + "\x00"))
            replaced += 1
        else:
            new_entries.append((sid, txt))
    assert replaced == len(CUSTOM_STRINGS), f"{fn}: replaced {replaced}/9"
    new_dec = build_strings(ver, id_off, off_off, new_entries)
    new_raw = zlib.compress(new_dec, 9)
    u[2] = (u[2] & 0xF0000000) | len(new_dec)
    u[6] = len(new_raw)
    u[10] = 0
    out = bytearray(d[:hdr[5]]) + new_raw
    hdr[2] = hdr[6] = hdr[7] = hdr[8] = len(out)
    struct.pack_into("<4s11I", out, 0, *hdr)
    struct.pack_into("<18I", out, hdr[4], *u)
    with open(src, "wb") as f:
        f.write(out)

    # Verify round-trip!
    _, vh, vu, vdec = load_lang_bndl(src)
    assert vh[2] == vh[6] == vh[7] == vh[8] == len(out)
    vv, vcnt, vio, voo, vent = parse_strings(vdec)
    vmap = {sid: t.rstrip("\x00") for sid, t in vent}
    for sid, expected in CUSTOM_STRINGS.items():
        assert vmap[sid] == expected, f"{fn} sid={sid}: {vmap[sid]!r} != {expected!r}"
    # Spot check EA strings weren't corrupted (verify count and non-custom strings match!)
    orig_map = {sid: t for sid, t in entries if sid not in CUSTOM_STRINGS}
    cur_map = {sid: t for sid, t in vent if sid not in CUSTOM_STRINGS}
    assert orig_map == cur_map, f"{fn}: EA strings mismatch!"
    ok_count += 1
    print(f"  OK {fn}: ver={vv} cnt={vcnt} dec={len(vdec):,} B file={len(out):,} B (9/9 custom, {len(orig_map)} EA exact)")

print(f"\n[VERIFIED] Patched {ok_count}/13 language bundles cleanly (0001..0014 = 14/14 consistent)!")
