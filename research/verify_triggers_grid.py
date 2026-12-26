import os, struct, zlib

GAME = r"<GAME_DIR>"
tr_path = os.path.join(GAME, "HAWAII", "TRIGGERS.BNDL")
with open(tr_path, "rb") as f: tr_raw = f.read()
hdr = struct.unpack_from("<4s11I", tr_raw, 0)
u = struct.unpack_from("<18I", tr_raw, hdr[4])
t0 = zlib.decompress(tr_raw[hdr[5]+u[10] : hdr[5]+u[10]+u[6]])
th = list(struct.unpack_from("<14I", t0, 0))
arr1_off, arr1_cnt, arr2_off, arr2_cnt, arr3_off, arr3_cnt, grid_off, gx, gz = th[1:10]
n_cells = gx * gz

# Inspect ALL 1755 cell headers: (off, cnt)
cell_hdrs = [struct.unpack_from("<2I", t0, grid_off + c*8) for c in range(n_cells)]
print(f"n_cells={n_cells}, data_start={grid_off + n_cells*8}, len(t0)={len(t0)}")
print("First 20 cell_hdrs:", cell_hdrs[:20])

# Wait: look at cell_hdrs[0]=(405480, 1), cell_hdrs[1]=(405544, 1) -> why 64 bytes apart?!
# Let's dump bytes at 405480..405620 and check which cells point into [405480..405544]!
ptrs_in_range = [(c, off, cnt) for c, (off, cnt) in enumerate(cell_hdrs) if 405480 <= off < 405550]
print("ALL cells pointing into 405480..405550:", ptrs_in_range)
# AHA! Maybe cell_hdrs are ordered by (cx * gz + cz) or cells in the same row share data?! Let's sort ALL (off, cnt, c) by off!
sorted_cells = sorted([(off, cnt, c) for c, (off, cnt) in enumerate(cell_hdrs) if cnt > 0 or off > 0])
print("First 25 cells sorted by offset:", sorted_cells[:25])
print("Last 15 cells sorted by offset:", sorted_cells[-15:])

# Verify exact sum of cnt*2 vs (len(t0) - 405480)!
tot_bytes = sum(cnt * 2 for off, cnt in cell_hdrs)
# Check gaps between consecutive cells sorted by off!
gaps = []
for i in range(len(sorted_cells) - 1):
    off0, cnt0, c0 = sorted_cells[i]
    off1, cnt1, c1 = sorted_cells[i+1]
    exp_end = off0 + cnt0 * 2
    if off1 != exp_end:
        gaps.append((c0, off0, cnt0, exp_end, off1, off1 - exp_end))
print(f"Sum(cnt*2) = {tot_bytes}, actual pool size = {len(t0) - 405480}, num gaps = {len(gaps)}")
print("First 10 gaps:", gaps[:10])
# Check alignment of every cell offset!
mods = {m: sum(1 for o, cnt, _ in sorted_cells if o % m != 0) for m in (2, 4, 8)}
print("Alignment check (non-multiples):", mods)
# Check max u16 value in entire grid pool!
pool_u16 = struct.unpack_from(f"<{(len(t0)-405480)//2}H", t0, 405480)
print(f"Grid pool u16 stats: min={min(pool_u16)} max={max(pool_u16)} (arr1={arr1_cnt}, arr1+arr2={arr1_cnt+arr2_cnt}, arr1+arr2+arr3={arr1_cnt+arr2_cnt+arr3_cnt})")
