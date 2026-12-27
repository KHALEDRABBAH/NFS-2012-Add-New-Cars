/*
 * KR_JackspotLimitFix.asi — Open-Source Runtime Expansion for NFS: Most Wanted (2012) v1.5.0.0
 *
 * Root Cause (reverse-engineered from HSMBehaviourCarSwapLogic, vtable 0x00fdb4c8):
 *   EA hardcoded an inline array SpotEntry m_spots[185] (stride 0xA0 = 160 bytes)
 *   at +0x50..+0x73EF inside HSMBehaviourCarSwapLogic (sizeof = 0x74D0 bytes).
 *   Vanilla + all 4 official EA DLCs use 183 real Jackspots + 1 zero-initialized
 *   sentinel at [m_count] = 184 slots, leaving literally 1 free slot ([183]).
 *   - 184 spots: fits with 0 bytes spare (works cleanly!)
 *   - 185 spots: sentinel overwrites m_spotCount (+0x73F0) & trailing fields (+0x73F0..+0x748F)
 *   - 186 spots: overflows 0x74D0 -> corrupts "Gameplay" heap (crash 0x00cbd2c2)
 *   - 189+ spots: smashes adjacent HSM/heap objects (crash 0x00775ce3 / 0x00cbd2c2)
 *
 * Fix (100% in-memory, zero edits to NFS13.exe on disk, zero DRM interaction):
 *   Waits until NFS13.exe finishes unpacking in memory, verifies ALL 226 exact
 *   instruction immediates/displacements before writing a single byte (all-or-nothing),
 *   expands sizeof(HSMBehaviourCarSwapLogic) from 0x74D0 -> 0xB4D0 (+0x4000,
 *   supporting up to 286 real Jackspots + 1 sentinel), and shifts
 *   every verified trailing member offset (0x73A0, 0x73F0..0x74CC) by +0x4000.
 */

#define WIN32_LEAN_AND_MEAN
#include <windows.h>

#define DELTA 0x4000u
#define NUM_PATCHES 226

typedef struct {
    unsigned int addr;
    unsigned int expected;
} PatchSite;

static const PatchSite g_patches[NUM_PATCHES] = {
    { 0x0073B6ABu, 0x74A0u },
    { 0x0073B952u, 0x74A0u },
    { 0x0073B95Bu, 0x74C8u },
    { 0x007425D5u, 0x7428u },
    { 0x007425DFu, 0x7450u },
    { 0x007425E7u, 0x7424u },
    { 0x0074260Bu, 0x7428u },
    { 0x0074261Bu, 0x7450u },
    { 0x00742626u, 0x7424u },
    { 0x00742646u, 0x7428u },
    { 0x00742651u, 0x7450u },
    { 0x0074265Cu, 0x7424u },
    { 0x007426A8u, 0x73F0u },
    { 0x007426CCu, 0x73F0u },
    { 0x007426E4u, 0x73F0u },
    { 0x007426FCu, 0x73F0u },
    { 0x00747AB5u, 0x73F0u },
    { 0x00747ABBu, 0x7408u },
    { 0x00747AC1u, 0x74A0u },
    { 0x00747ACDu, 0x7420u },
    { 0x00747AD3u, 0x7424u },
    { 0x00747ADCu, 0x7428u },
    { 0x00747AE2u, 0x742Cu },
    { 0x00747AECu, 0x7430u },
    { 0x00747AF3u, 0x7440u },
    { 0x00747AF9u, 0x7450u },
    { 0x00747AFFu, 0x7454u },
    { 0x00747B05u, 0x7458u },
    { 0x00747B0Bu, 0x745Cu },
    { 0x00747B18u, 0x74C4u },
    { 0x00747B1Fu, 0x74C6u },
    { 0x00747B26u, 0x74B0u },
    { 0x00747B2Cu, 0x74BCu },
    { 0x00747B63u, 0x74ACu },
    { 0x00747C63u, 0x73A0u },
    { 0x00747C72u, 0x73A0u },
    { 0x00747D73u, 0x73F0u },
    { 0x00747D79u, 0x74B4u },
    { 0x00747D7Fu, 0x73F0u },
    { 0x00747D93u, 0x73A0u },
    { 0x00747DF3u, 0x73F0u },
    { 0x00747E53u, 0x73F0u },
    { 0x00753C36u, 0x73F0u },
    { 0x00758BA9u, 0x74C5u },
    { 0x00758BAFu, 0x74A4u },
    { 0x00758BB5u, 0x73F0u },
    { 0x00758BBBu, 0x74B8u },
    { 0x00758BC5u, 0x74C9u },
    { 0x00758BCBu, 0x7408u },
    { 0x00758BD1u, 0x7414u },
    { 0x00758BD8u, 0x74C7u },
    { 0x00758C33u, 0x74D0u },
    { 0x00758C5Bu, 0x74C6u },
    { 0x00758C89u, 0x74C7u },
    { 0x00758F5Cu, 0x74A8u },
    { 0x00758F62u, 0x74A4u },
    { 0x00758F74u, 0x7428u },
    { 0x00758F84u, 0x7450u },
    { 0x00758F8Fu, 0x7424u },
    { 0x0075901Fu, 0x7428u },
    { 0x00759029u, 0x7454u },
    { 0x00759031u, 0x7424u },
    { 0x00759045u, 0x7450u },
    { 0x00759050u, 0x7424u },
    { 0x007590A8u, 0x7428u },
    { 0x007590B2u, 0x7450u },
    { 0x007590BAu, 0x7424u },
    { 0x007590EEu, 0x74A4u },
    { 0x0075910Du, 0x742Cu },
    { 0x00759117u, 0x7460u },
    { 0x00759130u, 0x7428u },
    { 0x0075915Du, 0x745Cu },
    { 0x0075919Du, 0x745Cu },
    { 0x007591C9u, 0x745Cu },
    { 0x007591F0u, 0x745Cu },
    { 0x00759246u, 0x745Cu },
    { 0x007592A8u, 0x73F0u },
    { 0x007592DCu, 0x73F0u },
    { 0x00759361u, 0x74C4u },
    { 0x00759456u, 0x73F0u },
    { 0x0075D566u, 0x74CAu },
    { 0x0075D59Au, 0x74C4u },
    { 0x0075D61Au, 0x74C6u },
    { 0x0075D687u, 0x7428u },
    { 0x0075D6ADu, 0x74C6u },
    { 0x0075D6B3u, 0x74B0u },
    { 0x0075D6BFu, 0x74B0u },
    { 0x0075D6CFu, 0x74B0u },
    { 0x0075D6D8u, 0x74B0u },
    { 0x0075D7D8u, 0x74A0u },
    { 0x0075D7E5u, 0x74B0u },
    { 0x0075D7ECu, 0x74A0u },
    { 0x0075D80Eu, 0x74B8u },
    { 0x0075D8ABu, 0x74B8u },
    { 0x0075D8B9u, 0x74B8u },
    { 0x0075F3C1u, 0x74B4u },
    { 0x0075F3F1u, 0x74B4u },
    { 0x0075F3F7u, 0x7420u },
    { 0x0075F400u, 0x7424u },
    { 0x0075F40Au, 0x7430u },
    { 0x0075F411u, 0x7440u },
    { 0x0075F41Cu, 0x7428u },
    { 0x0075F426u, 0x7450u },
    { 0x0075F42Cu, 0x7454u },
    { 0x0075F432u, 0x7458u },
    { 0x0075F438u, 0x745Cu },
    { 0x0075F440u, 0x742Cu },
    { 0x0075F47Cu, 0x7428u },
    { 0x0075F482u, 0x7420u },
    { 0x0075F4A5u, 0x74A4u },
    { 0x0075F4B8u, 0x742Cu },
    { 0x007616E0u, 0x74CCu },
    { 0x00761740u, 0x73F0u },
    { 0x00761779u, 0x7408u },
    { 0x0076177Fu, 0x7414u },
    { 0x007617FAu, 0x7408u },
    { 0x00761801u, 0x7400u },
    { 0x0076180Cu, 0x7408u },
    { 0x00761859u, 0x7414u },
    { 0x00761860u, 0x740Cu },
    { 0x00761866u, 0x7414u },
    { 0x0076198Du, 0x74C9u },
    { 0x00761A42u, 0x7420u },
    { 0x00761A4Fu, 0x742Cu },
    { 0x00761A58u, 0x7424u },
    { 0x00761A64u, 0x7430u },
    { 0x00761A6Bu, 0x7440u },
    { 0x00761A71u, 0x7450u },
    { 0x00761A77u, 0x7454u },
    { 0x00761A7Du, 0x7458u },
    { 0x00761A83u, 0x745Cu },
    { 0x00761A89u, 0x7428u },
    { 0x00761A92u, 0x7458u },
    { 0x00761AA8u, 0x74B8u },
    { 0x00761AC5u, 0x74B8u },
    { 0x00761B60u, 0x74C9u },
    { 0x00761B70u, 0x74C9u },
    { 0x00761B82u, 0x73F0u },
    { 0x00761BB7u, 0x73F0u },
    { 0x00761C59u, 0x7420u },
    { 0x00761C62u, 0x7424u },
    { 0x00761C6Bu, 0x742Cu },
    { 0x00761C77u, 0x7430u },
    { 0x00761C7Eu, 0x7440u },
    { 0x00761C84u, 0x7450u },
    { 0x00761C8Au, 0x7454u },
    { 0x00761C94u, 0x7458u },
    { 0x00761C9Au, 0x745Cu },
    { 0x00761CA0u, 0x7428u },
    { 0x00761CA9u, 0x7458u },
    { 0x00761CC0u, 0x73F0u },
    { 0x00761CEAu, 0x73F0u },
    { 0x00761D1Du, 0x74BCu },
    { 0x00761D24u, 0x73F0u },
    { 0x00761D45u, 0x74BCu },
    { 0x00761D4Eu, 0x73F0u },
    { 0x00761D54u, 0x74BCu },
    { 0x00761D82u, 0x74C8u },
    { 0x00761DC4u, 0x74CBu },
    { 0x00761DD1u, 0x74CCu },
    { 0x00761DD8u, 0x74CBu },
    { 0x00761DDEu, 0x74A0u },
    { 0x00761DE8u, 0x74C8u },
    { 0x00761DFAu, 0x74CAu },
    { 0x00761E06u, 0x74C8u },
    { 0x00761E1Au, 0x74CAu },
    { 0x00761E75u, 0x74C5u },
    { 0x00761E95u, 0x74ACu },
    { 0x00761EAFu, 0x74C6u },
    { 0x00761EC6u, 0x74A0u },
    { 0x00761EE8u, 0x74C4u },
    { 0x00761EF5u, 0x742Cu },
    { 0x00761F15u, 0x742Cu },
    { 0x00761F46u, 0x74A0u },
    { 0x00761F55u, 0x7428u },
    { 0x00761F83u, 0x745Cu },
    { 0x00761FA1u, 0x74A0u },
    { 0x00761FD2u, 0x7428u },
    { 0x00761FF9u, 0x7428u },
    { 0x0076205Bu, 0x7428u },
    { 0x007620AAu, 0x7428u },
    { 0x007620E2u, 0x7460u },
    { 0x007620EDu, 0x7470u },
    { 0x007620F8u, 0x7480u },
    { 0x00762103u, 0x7490u },
    { 0x0076212Cu, 0x7420u },
    { 0x00762144u, 0x7420u },
    { 0x00762164u, 0x745Cu },
    { 0x007621BDu, 0x74A0u },
    { 0x007621F6u, 0x7420u },
    { 0x00762211u, 0x74A0u },
    { 0x00762226u, 0x7458u },
    { 0x00762250u, 0x74C7u },
    { 0x007622EFu, 0x74A0u },
    { 0x0076230Du, 0x7428u },
    { 0x0076231Au, 0x7458u },
    { 0x00762355u, 0x7428u },
    { 0x00762394u, 0x7428u },
    { 0x0076245Fu, 0x74A0u },
    { 0x007624A0u, 0x7420u },
    { 0x007624E6u, 0x745Cu },
    { 0x00762527u, 0x7420u },
    { 0x00762547u, 0x745Cu },
    { 0x00762552u, 0x74A8u },
    { 0x0076256Eu, 0x7428u },
    { 0x00762574u, 0x74A8u },
    { 0x007625B0u, 0x74C9u },
    { 0x007625B7u, 0x74A0u },
    { 0x007625C1u, 0x74A0u },
    { 0x007625CAu, 0x74C8u },
    { 0x0076260Eu, 0x74ACu },
    { 0x00762619u, 0x74C5u },
    { 0x00764D92u, 0x74B0u },
    { 0x00766322u, 0x73A0u },
    { 0x00766332u, 0x73A0u },
    { 0x00766341u, 0x73A0u },
    { 0x00766352u, 0x73A0u },
    { 0x00768572u, 0x7408u },
    { 0x00768586u, 0x7408u },
    { 0x007685A2u, 0x7414u },
    { 0x007685B6u, 0x7414u },
    { 0x00769FF7u, 0x7400u },
    { 0x0076A00Bu, 0x7400u },
    { 0x0076A027u, 0x740Cu },
    { 0x0076A03Bu, 0x740Cu },
    { 0x0077F79Du, 0x74D0u }
};

static void write_log(const char *msg) {
    HANDLE h = CreateFileA("scripts\\KR_JackspotLimitFix.log",
                           FILE_APPEND_DATA, FILE_SHARE_READ, NULL,
                           OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h != INVALID_HANDLE_VALUE) {
        DWORD written = 0;
        DWORD len = 0;
        while (msg[len]) len++;
        WriteFile(h, msg, len, &written, NULL);
        CloseHandle(h);
    }
}

static void format_hex(char *dst, unsigned int v) {
    static const char hex[] = "0123456789ABCDEF";
    int i;
    for (i = 7; i >= 0; i--) {
        dst[i] = hex[v & 0xF];
        v >>= 4;
    }
}

static volatile unsigned char g_curIsKR = 0;
static unsigned char g_krMarkerInit[2] = { 0, 0 };
static unsigned int g_krMarkerBuf[2][32]; /* 128 bytes each for ebx=0x0e and ebx=0x07 */

static unsigned int __cdecl kr_get_marker(unsigned int orig, unsigned int ebx) {
    unsigned int slot, i;
    const unsigned int *src;
    char msg[192];
    if (!g_curIsKR) return orig;
    g_curIsKR = 0;
    if (!orig) return orig;
    slot = (ebx == 0x07u) ? 1u : 0u;
    if (!g_krMarkerInit[slot]) {
        src = (const unsigned int *)orig;
        for (i = 0; i < 32; i++) g_krMarkerBuf[slot][i] = src[i];
        /* Log exact original +0x20/+0x24 once so we verify the struct layout live */
        lstrcpyA(msg, "[KR_JackspotLimitFix] FullMapDef ebx=0x00000000 +20=0x00000000 +24=0x00000000\r\n");
        format_hex(msg + 39, ebx);
        format_hex(msg + 54, src[8]);
        format_hex(msg + 69, src[9]);
        write_log(msg);
        /* Only override if +0x20 or +0x24 holds a known Jackspot Widget ID */
        if (src[8] == 0x000E952Eu || src[9] == 0x000E952Eu ||
            src[8] == 0x0022328Du || src[9] == 0x0022328Du) {
            if (src[8] == 0x000E952Eu || src[8] == 0x0022328Du) g_krMarkerBuf[slot][8] = 0x002232B5u;
            if (src[9] == 0x000E952Eu || src[9] == 0x0022328Du) g_krMarkerBuf[slot][9] = 0x002232B5u;
            g_krMarkerInit[slot] = 1;
            write_log("[KR_JackspotLimitFix] OK: Full Map small RED KR marker (0x002232B5) active!\r\n");
        } else {
            /* Safe fallback: dump +0x00..+0x3C so we can inspect without crashing */
            g_krMarkerInit[slot] = 2;
            lstrcpyA(msg, "[KR_JackspotLimitFix] WARN: dump +00=00000000 +0c=00000000 +18=00000000 +28=00000000\r\n");
            format_hex(msg + 37, src[0]);
            format_hex(msg + 50, src[3]);
            format_hex(msg + 63, src[6]);
            format_hex(msg + 76, src[10]);
            write_log(msg);
            return orig;
        }
    }
    return (g_krMarkerInit[slot] == 1) ? (unsigned int)g_krMarkerBuf[slot] : orig;
}

static DWORD WINAPI PatchThread(LPVOID param) {
    int tries;
    int i;
    int ok = 1;
    DWORD oldProt = 0;
    char buf[160];
    (void)param;

    /* Wait until EA executable unpacks (poll core signature sites up to 30s) */
    for (tries = 0; tries < 1500; tries++) {
        if (*(volatile unsigned int *)0x0077F79Du == 0x74D0u &&
            *(volatile unsigned int *)0x00758C33u == 0x74D0u &&
            *(volatile unsigned int *)0x00747D93u == 0x73A0u &&
            *(volatile unsigned int *)0x00747AB5u == 0x73F0u) {
            break;
        }
        Sleep(20);
    }

    if (tries >= 1500) {
        write_log("[KR_JackspotLimitFix] TIMEOUT waiting for unpacked NFS13.exe v1.5.0.0\r\n");
        return 1;
    }

    /* Brief settle to ensure entire .text section is decrypted & readable */
    Sleep(50);

    /* Phase 1: Strictly verify ALL 226/226 sites BEFORE modifying a single byte! */
    for (i = 0; i < NUM_PATCHES; i++) {
        unsigned int cur = *(volatile unsigned int *)g_patches[i].addr;
        if (cur != g_patches[i].expected) {
            ok = 0;
            lstrcpyA(buf, "[KR_JackspotLimitFix] MISMATCH at 0x00000000 got 0x00000000 exp 0x00000000\r\n");
            format_hex(buf + 36, g_patches[i].addr);
            format_hex(buf + 51, cur);
            format_hex(buf + 66, g_patches[i].expected);
            write_log(buf);
        }
    }

    if (!ok) {
        write_log("[KR_JackspotLimitFix] ABORTED: zero bytes patched due to mismatch.\r\n");
        return 2;
    }

    /* Phase 2: Atomic per-site +0x4000 relocation (0x74D0 -> 0xB4D0) */
    for (i = 0; i < NUM_PATCHES; i++) {
        void *page = (void *)g_patches[i].addr;
        if (!VirtualProtect(page, 4, PAGE_EXECUTE_READWRITE, &oldProt)) {
            write_log("[KR_JackspotLimitFix] VirtualProtect failed!\r\n");
            return 3;
        }
        *(unsigned int *)page = g_patches[i].expected + DELTA;
        VirtualProtect(page, 4, oldProt, &oldProt);
    }

    FlushInstructionCache(GetCurrentProcess(), NULL, 0);
    write_log("[KR_JackspotLimitFix] OK: 226/226 verified & patched (+0x4000 -> sizeof=0xB4D0, max 286 Jackspots!)\r\n");

    /* Phase 3: Show white KR badge (2092095.BNDL -> "DLC5" in UIImagePalette 2137008)
     * ONLY for KR ADD-ON PACK (PackID == 2199999 / 0x002191BF) while keeping
     * Pack[5].Release == 4 on disk (ZERO 5-slot array overflows like 0x006F32E1!).
     * EA vanilla + DLC1-4 cars keep their exact official EA badges untouched. */
    {
        typedef struct {
            unsigned int addr;
            unsigned char exp[5];
            unsigned char is_edx_esi; /* 1: [edx+esi+0x28]->edx; 0: [ecx+eax+0x28]->ecx */
        } BadgeSite;
        static const BadgeSite sites[5] = {
            { 0x007037C8u, { 0x0F, 0xBF, 0x54, 0x32, 0x28 }, 1 },
            { 0x007EFC62u, { 0x0F, 0xBF, 0x4C, 0x01, 0x28 }, 0 },
            { 0x007EFF82u, { 0x0F, 0xBF, 0x4C, 0x01, 0x28 }, 0 },
            { 0x007F017Eu, { 0x0F, 0xBF, 0x4C, 0x01, 0x28 }, 0 },
            { 0x007F0469u, { 0x0F, 0xBF, 0x4C, 0x01, 0x28 }, 0 }
        };
        int all_ok = 1, k, j;
        for (k = 0; k < 5; k++) {
            for (j = 0; j < 5; j++) {
                if (((volatile unsigned char *)sites[k].addr)[j] != sites[k].exp[j]) all_ok = 0;
            }
        }
        if (all_ok) {
            unsigned char *cave = (unsigned char *)VirtualAlloc(NULL, 256, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
            if (cave) {
                DWORD op = 0;
                for (k = 0; k < 5; k++) {
                    unsigned char *c = cave + k * 0x20;
                    unsigned char *p = (unsigned char *)sites[k].addr;
                    /* cmp dword ptr [base+idx+0x1C], 0x002191BF (2199999) */
                    c[0] = 0x81; c[1] = 0x7C; c[2] = sites[k].is_edx_esi ? 0x32 : 0x01; c[3] = 0x1C;
                    *(unsigned int *)(c + 4) = 0x002191BFu;
                    /* jne +7 (skip mov reg, 5; jmp +5) */
                    c[8] = 0x75; c[9] = 0x07;
                    /* mov edx/ecx, 5 */
                    c[10] = sites[k].is_edx_esi ? 0xBA : 0xB9;
                    *(unsigned int *)(c + 11) = 5u;
                    /* jmp +5 (skip original movsx) */
                    c[15] = 0xEB; c[16] = 0x05;
                    /* original 5-byte movsx */
                    for (j = 0; j < 5; j++) c[17 + j] = sites[k].exp[j];
                    /* jmp back to site + 5 */
                    c[22] = 0xE9;
                    *(unsigned int *)(c + 23) = (unsigned int)((sites[k].addr + 5u) - (unsigned int)(c + 27));

                    if (VirtualProtect(p, 5, PAGE_EXECUTE_READWRITE, &op)) {
                        p[0] = 0xE9;
                        *(unsigned int *)(p + 1) = (unsigned int)((unsigned int)c - (sites[k].addr + 5u));
                        VirtualProtect(p, 5, op, &op);
                    }
                }
                FlushInstructionCache(GetCurrentProcess(), NULL, 0);
                write_log("[KR_JackspotLimitFix] OK: 5/5 KR DLC5 EasyDrive/HUD badge hooks installed!\r\n");
            }
        } else {
            write_log("[KR_JackspotLimitFix] WARN: KR badge hook signature mismatch; skipped.\r\n");
        }
    }

    /* Phase 4: Keep all 18 KR Jackspots at EA's exact w[8] = 0x2003c (so ALL 18 3D parked cars spawn!),
     * while hooking LiveMapManager's IsDLC(PackID) filter at 0x008176CF so PackID == 2199999 (0x002191BF)
     * sets g_curIsKR = 1 and returns al = 0 (draws on Full Map + Minimap), AND hooking 0x008177E7 so
     * Full Map swaps ONLY KR markers to our small RED KR icon (0x002232B5). All 93 EA cars untouched! */
    {
        static const unsigned char expM[6] = { 0x50, 0xE8, 0x3B, 0xC5, 0xE2, 0xFF };
        static const unsigned char expF[7] = { 0x8B, 0xBC, 0x9E, 0x98, 0x22, 0x00, 0x00 };
        int matchM = 1, matchF = 1, k;
        for (k = 0; k < 6; k++) {
            if (((volatile unsigned char *)0x008176CFu)[k] != expM[k]) matchM = 0;
        }
        for (k = 0; k < 7; k++) {
            if (((volatile unsigned char *)0x008177E7u)[k] != expF[k]) matchF = 0;
        }
        if (matchM) {
            unsigned char *cM = (unsigned char *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
            if (cM) {
                DWORD op = 0;
                unsigned char *p = (unsigned char *)0x008176CFu;
                /* [0..4]   cmp eax, 0x002191BF (KR ADD-ON PACK 2199999) */
                cM[0] = 0x3D; *(unsigned int *)(cM + 1) = 0x002191BFu;
                /* [5..6]   jne +0x0E (to [21]) */
                cM[5] = 0x75; cM[6] = 0x0E;
                /* [7..13]  mov byte ptr [g_curIsKR], 1 */
                cM[7] = 0xC6; cM[8] = 0x05; *(unsigned int *)(cM + 9) = (unsigned int)&g_curIsKR; cM[13] = 1;
                /* [14..15] xor al, al */
                cM[14] = 0x30; cM[15] = 0xC0;
                /* [16..20] jmp 0x008176D5 */
                cM[16] = 0xE9; *(unsigned int *)(cM + 17) = (unsigned int)(0x008176D5u - (unsigned int)(cM + 21));
                /* [21..27] mov byte ptr [g_curIsKR], 0 */
                cM[21] = 0xC6; cM[22] = 0x05; *(unsigned int *)(cM + 23) = (unsigned int)&g_curIsKR; cM[27] = 0;
                /* [28..35] orig: push eax; mov eax, 0x00643C10; call eax */
                cM[28] = 0x50;
                cM[29] = 0xB8; *(unsigned int *)(cM + 30) = 0x00643C10u;
                cM[34] = 0xFF; cM[35] = 0xD0;
                /* [36..40] jmp 0x008176D5 */
                cM[36] = 0xE9; *(unsigned int *)(cM + 37) = (unsigned int)(0x008176D5u - (unsigned int)(cM + 41));

                if (VirtualProtect(p, 6, PAGE_EXECUTE_READWRITE, &op)) {
                    p[0] = 0xE9;
                    *(unsigned int *)(p + 1) = (unsigned int)((unsigned int)cM - (0x008176CFu + 5u));
                    p[5] = 0x90;
                    VirtualProtect(p, 6, op, &op);
                }
                FlushInstructionCache(GetCurrentProcess(), NULL, 0);
                write_log("[KR_JackspotLimitFix] OK: LiveMapManager 0x3c KR Full Map hook installed!\r\n");
            }
        } else {
            write_log("[KR_JackspotLimitFix] WARN: LiveMapManager 0x8176CF mismatch; skipped.\r\n");
        }
        if (matchF) {
            unsigned char *cF = (unsigned char *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
            if (cF) {
                DWORD op = 0;
                unsigned char *p = (unsigned char *)0x008177E7u;
                /* [0..6]   orig: mov edi, dword ptr [esi+ebx*4+0x2298] */
                for (k = 0; k < 7; k++) cF[k] = expF[k];
                /* [7..8]   pushfd; pushad (EDI is at [esp+0]) */
                cF[7] = 0x9C; cF[8] = 0x60;
                /* [9..10]  push ebx; push edi */
                cF[9] = 0x53; cF[10] = 0x57;
                /* [11..17] mov eax, &kr_get_marker; call eax */
                cF[11] = 0xB8; *(unsigned int *)(cF + 12) = (unsigned int)&kr_get_marker;
                cF[16] = 0xFF; cF[17] = 0xD0;
                /* [18..20] add esp, 8 */
                cF[18] = 0x83; cF[19] = 0xC4; cF[20] = 0x08;
                /* [21..23] mov dword ptr [esp], eax (replace saved EDI!) */
                cF[21] = 0x89; cF[22] = 0x04; cF[23] = 0x24;
                /* [24..25] popad; popfd */
                cF[24] = 0x61; cF[25] = 0x9D;
                /* [26..30] jmp 0x008177EE */
                cF[26] = 0xE9; *(unsigned int *)(cF + 27) = (unsigned int)(0x008177EEu - (unsigned int)(cF + 31));

                if (VirtualProtect(p, 7, PAGE_EXECUTE_READWRITE, &op)) {
                    p[0] = 0xE9;
                    *(unsigned int *)(p + 1) = (unsigned int)((unsigned int)cF - (0x008177E7u + 5u));
                    p[5] = 0x90; p[6] = 0x90;
                    VirtualProtect(p, 7, op, &op);
                }
                FlushInstructionCache(GetCurrentProcess(), NULL, 0);
                write_log("[KR_JackspotLimitFix] OK: Full Map KR marker override hook (0x008177E7) installed!\r\n");
            }
        } else {
            write_log("[KR_JackspotLimitFix] WARN: Full Map 0x8177E7 mismatch; skipped.\r\n");
        }
    }

    /* Phase 5: Custom white KR Map Pin icon (WidgetID 2241205 / 0x002232B5 -> 2241199 -> 2241192 -> 2211199 DXT5)
     * in all 5 UIScreen bundles (371621, 2173025, 371670, 371678, 604153).
     * Hooks 0x006FFCAD (5 bytes: movsx eax, word ptr [eax+ecx+0x28]) ONLY when PackID == 2199999 (0x002191BF),
     * writing 0x002232B5 directly to out_ptr ([esp+0x1C]) and returning cleanly.
     * Official EA DLC1-4 Map Pins (including 2241165 / 2211118) remain 100% untouched! */
    {
        static const unsigned char expP[5] = { 0x0F, 0xBF, 0x44, 0x08, 0x28 };
        int matchP = 1, k;
        for (k = 0; k < 5; k++) {
            if (((volatile unsigned char *)0x006FFCADu)[k] != expP[k]) matchP = 0;
        }
        if (matchP) {
            unsigned char *cP = (unsigned char *)VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE);
            if (cP) {
                DWORD op = 0;
                unsigned char *p = (unsigned char *)0x006FFCADu;
                /* [0..7]   cmp dword ptr [eax+ecx+0x1C], 0x002191BF (KR ADD-ON PACK 2199999) */
                cP[0] = 0x81; cP[1] = 0x7C; cP[2] = 0x08; cP[3] = 0x1C;
                *(unsigned int *)(cP + 4) = 0x002191BFu;
                /* [8..9]   jne +0x14 (to [30]) */
                cP[8] = 0x75; cP[9] = 0x14;
                /* [10..13] mov eax, dword ptr [esp+0x1C] (out_ptr) */
                cP[10] = 0x8B; cP[11] = 0x44; cP[12] = 0x24; cP[13] = 0x1C;
                /* [14..19] mov dword ptr [eax], 0x002232B5 (KR Map Pin WidgetID 2241205) */
                cP[14] = 0xC7; cP[15] = 0x00;
                *(unsigned int *)(cP + 16) = 0x002232B5u;
                /* [20..23] pop edi; pop esi; pop ebp; pop ebx */
                cP[20] = 0x5F; cP[21] = 0x5E; cP[22] = 0x5D; cP[23] = 0x5B;
                /* [24..26] add esp, 8 */
                cP[24] = 0x83; cP[25] = 0xC4; cP[26] = 0x08;
                /* [27..29] ret 0x10 */
                cP[27] = 0xC2; cP[28] = 0x10; cP[29] = 0x00;
                /* [30..34] orig: movsx eax, word ptr [eax+ecx+0x28] */
                cP[30] = 0x0F; cP[31] = 0xBF; cP[32] = 0x44; cP[33] = 0x08; cP[34] = 0x28;
                /* [35..39] jmp 0x006FFCB2 */
                cP[35] = 0xE9;
                *(unsigned int *)(cP + 36) = (unsigned int)(0x006FFCB2u - (unsigned int)(cP + 40));

                if (VirtualProtect(p, 5, PAGE_EXECUTE_READWRITE, &op)) {
                    p[0] = 0xE9;
                    *(unsigned int *)(p + 1) = (unsigned int)((unsigned int)cP - (0x006FFCADu + 5u));
                    VirtualProtect(p, 5, op, &op);
                }
                FlushInstructionCache(GetCurrentProcess(), NULL, 0);
                write_log("[KR_JackspotLimitFix] OK: KR white Map Pin hook (0x006FFCAD -> 2241205) installed!\r\n");
            }
        } else {
            write_log("[KR_JackspotLimitFix] WARN: Map Pin 0x006FFCAD mismatch; skipped.\r\n");
        }
    }
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE hinst, DWORD reason, LPVOID reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        HANDLE h0;
        DisableThreadLibraryCalls(hinst);
        h0 = CreateFileA("scripts\\KR_JackspotLimitFix.log",
                         GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL,
                         CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (h0 != INVALID_HANDLE_VALUE) CloseHandle(h0);
        write_log("[KR_JackspotLimitFix] Loaded into NFS13.exe!\r\n");
        CreateThread(NULL, 0, PatchThread, NULL, 0, NULL);
    }
    return TRUE;
}
