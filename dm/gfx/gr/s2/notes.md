# Scarlet Switch 2 program: S1 -> S2 map for the Paldea gr path

The Switch 1 program is Scarlet 4.0.0 main (`scarlet_main.elf`). The Switch 2 program is main build `e91d29b57c7d7cb6407ff46bdf44957f` (SDK 19.3.9, nn::gfx 19.3.9, NVN2). The map is `s2_map.tsv`, one row per Switch 1 address or offset. Its columns are kind, switch1, switch2, confidence (high/medium/low/none), basis (byte-verified / call-graph / guessed / -), method, used_at and note.

## Images

- **S1 ELF.** Its text PT_LOAD has the wrong file offset: it says 0x40, but `.text` is at file offset 0x2000. Every earlier byte match, `tools/fmatch.py` included, read text that was off by 0x1fc0. Load the ELF by its section headers and apply `.rela.dyn` (RELATIVE). `re/py/img.py` does both.
- **S2 main.bin.**
  - text is at 0..0x2ec6180.
  - rodata is at 0x2ec7000..0x36ea000.
  - data is at 0x36ea000..0x3a57980, followed by 0xc8680 bytes of bss (0x3a57980..0x3b20000).
  - Apply the RELATIVE relocations from MOD0 -> dynamic.
  - The PLT is at 0x2ec2xxx; S1's is at 0x343cxxx. Map PLT stubs by import name (`re/plt.json`).
- **Codegen.** S2 is rebuilt with a newer clang.
  - Non-leaf functions open with PACIBSP and return with RETAB, or AUTIBSP + BR for tail calls.
  - Register allocation and scheduling differ.
  - Hot functions are moved to the start of text: nn::gfx `SetConstantBuffer` is at 0x1e38 and `SetTexture` at 0x19a4. Cold ones are moved to 0x2ad0000.. or 0x2ade000.., for example the indirect-draw helpers.
  - Some functions are shrink-wrapped: an early-out test sits before the PACIBSP. Examples are pale_bind_image at 0x167b98 and copy_tex_buf at 0x168224. The real entry is the first instruction, not the PACIBSP.

## NVN function tables and their fillers (covers every PV_ / PS_ / NVNCALL slot)

Both builds have two tables of NVN procs. Each proc's address is stored by a filler that calls getProcAddress(device, "nvnXxx"); the extractor is `re/py/nvnslots2.py`, which tracks registers. The S2 filler loads the next name before it stores the previous result, which is why a naive pairing was off by one slot.

| | S1 | S2 |
|---|---|---|
| table A (nn::gfx backend, the PV_ slots) | 0x46ff600..0x4700698, 532 procs, filler 0xbe3xxx..0xbe5xxx | 0x3a962e8..0x3a978b8, 697 procs, fillers 0x537xxx / 0x53axxx |
| table B (GF engine "direct" table, the PS_ / NVNCALL slots) | 0x475ca10..0x475dab8, filler 0xbdfxxx..0xbe2xxx | 0x3b09270..0x3b0a848, filler 0x52dxxx / 0x530xxx |
| bootstrap nvnDeviceInitialize / GetProcAddress | 0x475dab8 / 0x475dab0 (stored at 0x14c0068) | 0x3b0a848 / 0x3b0a840 (stored at 0x4d9bac) |

All 405 slots the hooks use are mapped by proc name, including the ones in the gr_api_pal*.c enums. The tsv note on each slot gives the number of call sites in S1 and in S2.

S2 calls some procs through a GOT entry, as S1 did, and others by a direct ADRP to the table variable. For example, nvnBufferMap has 9 GOT uses (GOT 0x39be8e8) and 11 direct uses. gr_hooks.c's S1 trick redirects GOT 0x46d8da8 to gr_bufmap_slot. On S2 that misses the direct uses, so overwrite the variable 0x3b097b8 after the filler runs instead.

NVN2 has 171 procs that S1 lacked. These include DLSS (`nvnDlss*`, `nvnCommandBufferEvaluateDlss`), mesh tasks, ray tracing, device commands, push constants, HDR window metadata and `nvnDeviceGetUniformBufferHandle`. Five S1 debug-marker procs are gone.

The GF engine also calls the plural binds: `BindTextures` has 24 uses, and `BindUniformBuffers` and `BindImages` have 4 each. Those paths have no S1 equivalent and need host functions of their own.

Both tables are only proc-pointer storage. The NVN2 ABI of each proc is assumed to match NVN1 for the procs that keep their name, and this has not been checked.

## nn::gfx 13.3 -> 19.3 layouts the hooks read

These were verified instruction by instruction in the matched functions (`struct_A.tsv`, `struct_C.tsv`).

- **CommandBufferImpl.** The NVNcommandBuffer* moves from +0xb0 to **+0xd0**, in every method. That breaks PAL_CB and PALG_CB. +0x8 (the device) is unchanged. The +0x1 flags byte is no longer read: S2 calls SetConservativeRasterEnable unconditionally.
- **DepthStencilStateImpl.** The flags at +0x1a are now read as a u16. Bit 3 means the same.
- **Unchanged:**
  - Rasterizer state (+0x1c, +0x20/24/28, +0x2d).
  - Blend state (+0, +8, +0xc, +0x10, +0x25).
  - Vertex state (+4/+8/+0x10/+0x18).
  - Shader (+1, +4, +8).
  - ViewportScissorState.
  - Scissor (0x20 stride) and viewport (0x30 stride) arrays.
  - Color/DepthStencil target view (+8 texture, +0x10 view).
  - TextureImpl +8.
  - TextureCopyRegion (+0x18/+0x1c/+0x20).
  - NVNtextureView: 16 bytes.
- **Conversion helpers.** The logic is the same, but the tables moved:
  - prim 0x15bb20c (table 0x3080f54).
  - index type 0x15bb278 (0x3080fb4).
  - GpuAddress 0x15bb298 (still a bare RET).
  - The stage helper 0x15bb21c (0x3080f90) has **9** stages instead of 6, and the stage-bits helper 0x15bb22c has new bits 6..8 (mesh/task). The old values are unchanged.
- **GF render context and draw record.** pale_draw (0x165500) reads the same offsets (ctx+0x28/0x2d8..0x2f8/0x310/0x378, d+0x58..0xd0).
- **GF resource resolver.** main+0xbcbbb0 becomes **0x1596c0**, and its signature changes. S1 was `res(*(*(r+0x70)+0x110), r+0x30)`. S2 is `res(r, frame_delta)`, which reads `*(*(r+0x70)+0x130)` itself: the owner field moves from +0x110 to +0x130. pale_res() must call `GR_FN(0x1596c0)(r, 0)` on S2.
- **UnexpectedDefaultImpl.** nn::gfx now calls the no-argument variant (PLT 0x2ec28e0). The (file, func, line) variant still exists at 0x2ec4340.

Other nn::gfx 19 objects (Texture/Buffer/Sampler/MemoryPool/DescriptorPool InfoData, Queue) have not been compared field by field yet. Fork C's work stopped before them. The resource-creation hooks (palh_/pali_/palj_) therefore need that comparison before they are enabled.

## The S2 hook table (`dm/gfx/gr/gr_table_s2.py` -> game 5 in `gr_hooks.inc`)

- **What is in it.** 90 host functions are mapped at high confidence: 36 byte-verified and 54 call-graph-verified with mnemonic 3-gram similarity of at least 0.3. Each appears twice (DM_GR 1 and 2), giving 180 entries.
- **The guard.** Every entry keeps gr_words_check over the S2 words, and each S2 offset was checked as a real entry: it is referenced by a BL, B or data pointer, it follows a terminator (RET/RETAA/RETAB/B/BR/BRAA/BRAB/UDF), and it starts with PACIBSP or a prologue, or is in PAL_S2_LEAVES.
- **Regenerating.** `gr_table.py` now takes the S2 main.bin as an optional fifth argument to regenerate these entries.
- **Do not enable the hooks as they stand.** The host functions still read S1 layouts and call S1 addresses through GR_FN/GR_GFN: CB +0xb0, pale_res, the 0x7f13xx conversions, and every table slot. They need g_gr_game == 5 paths before loader.c applies game 5.
- **Address translation data.** `dm/gfx/gr/gr_s2_addr.inc` holds 537 sorted `{S1, S2}` pairs (fn / table slot / patch / global, high or medium only) for that translation.

## Builtin patches for Scarlet (loader.c, paldea_fps.h, builtin_mods)

| site | S1 | S2 | state |
|---|---|---|---|
| present interval ADD W1,Wn,#1 | 0x2b7a874 (0x11000681) | **0x18060 (0x110006a1, W21)** | byte-verified; orig word differs, replacement MOV W1,#1 same |
| frame-time divisor LDR | 0xd9643c | 0x3f82c (same word) | byte-verified |
| frame-time divisor SUB | 0xd96440 | **0x3f834** (not adjacent: SCVTF between, harmless) | byte-verified |
| PFPS_STEP (table entry [1]) | 0x3c2fbb0 | 0x308bb90 (table 0x308bb88, GOT 0x39b4ce0) | byte-verified, unique |
| present-interval GOT | 0x46e0bd8 | 0x39bf050 | byte-verified |
| shadow map size MOV W8,#0x400 | 0x146e80c | 0x94bb44 (same word) | byte-verified; the .pchtxt needs the S2 nsobid |
| cascades MOV W8,#2 | 0x146e860 | 0x94bb98 (same word) | byte-verified |
| dynres 33.33 ms MOVK | 0x293dcc0 | **none**: the double is built nowhere in S2 | changed |
| dynres preset depth MOVK | 0x176c6e8 / table 0x3c5f120 | **none** | changed |
| OodleLZ_Decompress (pal_lua60) | found at run time | untested on S2 | - |
| gr_hooks.c BufferMap GOT | 0x46d8da8 | 0x39be8e8 (but see the direct uses above) | byte-verified |

## Not mapped, and why

- **gr_api_pal_gfx5.c (palk_: frame job 0xccfe14, main loop 0x2b79f60, its PK_CALL targets and ADRP pages).** This file is S1 code translated instruction by instruction. The S2 main loop is 0x179a0 (similarity 0.56) and the frame timing is inside it at 0x17f60..0x18100. The control flow changed: there are new atomics, and the vtable-compare fast paths are inlined. The file must be retranslated from S2, not address-patched. palk_ is therefore left out of the S2 table.
- **palf_upload_* (21 sites at 0x261xxxx..0x263xxxx).** These are the GF constant-upload helpers. Several S1 "starts" lie inside larger functions in my S1 start table. No S2 counterpart was found by strings or NVN slots: they use no NVN and no strings. Fork B, which was assigned them, was cut off by the rate limit.
- **GF engine renderer functions with no NVN or string anchor.** These are paleg_bake/state/blend_color, counter_begin/end/reset, frame_begin, call_material, bind_tex_list, material_pass, cb_create, pale_bind_ubos/ssbo/textures, and 0xb53224/0xb533c4. The S2 engine binds by the plural BindTextures/BindUniformBuffers, so the S1 per-binding functions were restructured, inlined or merged. Find them through the plural-bind call sites, for example around 0x14ac5c..0x14b728 and 0x1541f8..0x1545a8.
- **Queue submit/present/create (0xcd1a74, 0xcd268c, 0xbcd35c), device caps 0x7f1400, scratch size 0xda1c84, timer reads, pali_copy_*/fill/flush/upload, register_*_opt.** No confident candidate was found.
- **Globals.**
  - bss guards and mutexes 0x4765a30/38 and 0x47006f0, the 0x4759418.. block and 0x475a000/0x4763000/0x4765000: none.
  - GOT 0x46d3900, 0x46cc198, 0x46d1f00, 0x46d66f8, 0x46db018, 0x46e0e08..: none.
  - vtables 0x44dacb0 and 0x44dae00: only weak 3-entry votes at 0x38e42d8, so none.
  - Most rodata strings and tables: the strings exist in S2, but only the alpha-compare table (0x3bbf000 -> 0x2fe3000, medium) is pinned.
- **Struct offsets other than the ones listed above** have not been compared.

## Method

1. The NVN filler pairs name -> slot.
2. Unique anchors are found by strings, NVN slot multiset and immediates. 9.5k anchors propagate through the call graph and vtables to 25.7k matched functions.
3. Every match the hooks use is scored by mnemonic 3-gram similarity: about 0.5..0.9 for true pairs, under 0.1 at random.
4. Hook functions and patch sites were compared instruction by instruction (rows with basis byte-verified).

Tools are in `s2-work/re/py`: img/x/scan/funcs/match/q/cand/site/vt/build_tsv/gen_s2/gen_inc/gen_addr.
