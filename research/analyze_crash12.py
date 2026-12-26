import struct, os

exe = open(r"<GAME_DIR>\NFS13.exe", "rb").read()
pe_off = struct.unpack_from("<I", exe, 0x3c)[0]
n_sec = struct.unpack_from("<H", exe, pe_off + 6)[0]
opt_sz = struct.unpack_from("<H", exe, pe_off + 20)[0]
sec_off = pe_off + 24 + opt_sz

def rva_to_off(rva):
    for i in range(n_sec):
        so = sec_off + i * 40
        vsz, va, rsz, ra = struct.unpack_from("<4I", exe, so + 8)
        if va <= rva < va + max(vsz, rsz):
            return ra + (rva - va)
    return None

rva = 0x008bd2c2
foff = rva_to_off(rva)
print(f"NFS13.exe RVA=0x{rva:08x} (VA=0x{0x00400000+rva:08x}) -> file_off=0x{foff:08x}")
print("bytes[-32:+32]:", exe[foff-32:foff+32].hex())

try:
    from capstone import Cs, CS_ARCH_X86, CS_MODE_32
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    print("\n--- Disassembly around 0x00cbd2c2 ---")
    for ins in md.disasm(exe[foff-96:foff+80], 0x00400000 + rva - 96):
        mark = " <<< CRASH" if ins.address == 0x00400000 + rva else ""
        print(f"  0x{ins.address:08x}: {ins.mnemonic:8s} {ins.op_str}{mark}")
except Exception as e:
    print("capstone err:", e)

# Parse minidump
dmp = open(r"<CRASH_DUMPS_DIR>\NFS13.exe.25712.dmp", "rb").read()
sig, ver, n_str, dir_rva = struct.unpack_from("<4sIII", dmp, 0)
print(f"\nMinidump streams={n_str}")
mem_ranges = []
ctx_rva = None
for i in range(n_str):
    stype, dsz, drva = struct.unpack_from("<3I", dmp, dir_rva + i * 12)
    if stype == 6:
        exc_tid = struct.unpack_from("<I", dmp, drva)[0]
        ecode, eflags, erec, eaddr, nparams = struct.unpack_from("<IIQQI", dmp, drva + 8)
        p0, p1 = struct.unpack_from("<2Q", dmp, drva + 40)
        ctx_sz, ctx_rva = struct.unpack_from("<2I", dmp, drva + 160)
        print(f"EXCEPTION tid={exc_tid} code=0x{ecode:08x} addr=0x{eaddr:08x} access={p0} target_va=0x{p1:08x}")
    elif stype == 5:
        cnt = struct.unpack_from("<I", dmp, drva)[0]
        for k in range(cnt):
            saddr, dsz2, drva2 = struct.unpack_from("<QII", dmp, drva + 4 + k * 16)
            mem_ranges.append((saddr, dsz2, drva2))
    elif stype == 9:
        cnt, base_rva = struct.unpack_from("<QQ", dmp, drva)
        cur = base_rva
        for k in range(cnt):
            saddr, dsz2 = struct.unpack_from("<QQ", dmp, drva + 16 + k * 16)
            mem_ranges.append((saddr, dsz2, cur))
            cur += dsz2

def read_va(va, n):
    for sa, sz, ro in mem_ranges:
        if sa <= va and va + n <= sa + sz:
            return dmp[ro + (va - sa) : ro + (va - sa) + n]
    return None

if ctx_rva:
    edi, esi, ebx, edx, ecx, eax, ebp, eip = struct.unpack_from("<8I", dmp, ctx_rva + 0x9c)
    esp = struct.unpack_from("<I", dmp, ctx_rva + 0xc4)[0]
    print(f"REGS: EAX=0x{eax:08x} EBX=0x{ebx:08x} ECX=0x{ecx:08x} EDX=0x{edx:08x}")
    print(f"      ESI=0x{esi:08x} EDI=0x{edi:08x} EBP=0x{ebp:08x} ESP=0x{esp:08x} EIP=0x{eip:08x}")
    stk = read_va(esp, 512)
    if stk:
        words = struct.unpack_from("<128I", stk, 0)
        ret_addrs = [(i * 4, hex(w)) for i, w in enumerate(words) if 0x00401000 <= w <= 0x01100000]
        print("Stack code ptrs (off, VA):", ret_addrs[:25])
        print("Stack raw[:16]:", [hex(w) for w in words[:16]])
    for rname, rval in [("EAX", eax), ("EBX", ebx), ("ECX", ecx), ("EDX", edx), ("ESI", esi), ("EDI", edi), ("EBP", ebp)]:
        b = read_va(rval, 64)
        if b:
            u8 = [hex(x) for x in struct.unpack_from("<8I", b, 0)]
            print(f"  [{rname}=0x{rval:08x}]: u32={u8} ascii={b[:40]!r}")
