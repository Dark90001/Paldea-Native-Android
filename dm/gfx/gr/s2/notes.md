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

Correction (phase 2): S2 does **not** use the plural binds. An early run of the slot extractor was off by one slot, and its use counts were mistaken for BindTextures / BindUniformBuffers / BindImages. With the fixed extractor, every plural bind has 0 call sites in S2. The singular binds are used as on S1, at more sites: B-table BindTexture has 24 sites (S1: 6), BindUniformBuffer 4 (3) and BindImage 4 (4). The S1 per-binding helpers were inlined into their callers, which is why they have no single S2 counterpart.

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
- **GF engine renderer functions with no NVN or string anchor.** These are paleg_bake/state/blend_color, counter_begin/end/reset, frame_begin, call_material, bind_tex_list, material_pass, cb_create, pale_bind_ubos/ssbo/textures, and 0xb53224/0xb533c4. The S1 per-binding functions were inlined into their callers. The inlined bind loops are at 0x14ac5c..0x14b728 and 0x1541f8..0x1545a8, which are the BindTexture, BindUniformBuffer and GetTextureHandle call sites.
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

## Phase 2: the gr native path on the Switch 2 program (DM_GR_S2=1)

### The hook set

- **Tier 0, zero hooks** (`DM_GR=2 DM_RENDERER=native DM_GR_S2=1 DM_GR_S2_HOOKS=0`). The loader only calls `gr_set_main(base, 5)`. gr_rec.c `nvn_mode()` is on for every game >= 3, so every NVN command buffer the game records goes into a gr list:
  - `BeginRecording`/`EndRecording`/`CallCommands` become gr lists and GRC_CALL;
  - `QueueSubmitCommands` is executed by gr_exec on the native renderer;
  - nvn_frame.c drives the frame (window acquire, present).

  This covers frame begin/end, queue submit/present and command buffer recording with no game code changed. Everything inside a list is still the NVN record (GRC_NVN), the same as the NVN layer draws today.
- **Tier 1, the default with `DM_GR_S2=1`.** These are the 17 nn::gfx `CommandBufferImpl` methods in gr_api_pal.c. They make the draw/bind path gr's own commands (GRC_DRAW, GRC_PROGRAM, GRC_VIEWPORTS_XYWH, ...):
  - draws: pal_dispatch, pal_draw, pal_draw_instanced, pal_draw_indexed, pal_draw_indexed_instanced;
  - binds: pal_set_vertex_buffer, pal_set_constant_buffer, pal_set_storage_buffer, pal_set_texture, pal_set_shader, pal_set_vertex_state;
  - viewport and scissor: pal_set_scissors, pal_set_viewports, pal_set_viewport_scissor;
  - render state: pal_set_rasterizer, pal_set_blend, pal_set_depth_stencil.

  All 17 are byte-verified, and the S2 table holds 34 entries (DM_GR=1 and DM_GR=2).
- **"S2 batch binds": there are none.** The plural binds have 0 call sites (see the correction above). The engine's inlined singular-bind loops, at 0x14ac5c..0x14b728 and 0x1541f8..0x1545a8, call BindTexture/BindUniformBuffer/BindImage through table B. In tier 0 and tier 1 those calls reach the host NVN and are recorded as NVN records. No new host function is needed for them, and the gr_nvn.c `GR_NONE(nvnCommandBufferBindTextures)` stays.

### Layout comparison (every struct the ported functions touch)

offs.py compared the multiset of `[xN, #imm]` memory operands of each S1/S2 function pair. Only the command buffer pointer and the NVN slot loads differ. Every info-struct field offset is the same. dis2.py was used where the code generation differs.

| struct (who reads it) | S1 4.0.0 | S2 | evidence |
|---|---|---|---|
| CommandBufferImpl: NVNcommandBuffer* | +0xb0 | **+0xd0** | every one of the 17 (`ldr x0, [x0, #0xd0]`) |
| CommandBufferImpl: device (pal_set_texture, `**(o+8)`) | +8 | +8 | 0x19a4: `ldr x8,[x0,#8]; ldr x0,[x8]` |
| CommandBufferImpl +1 bit 1 (conservative raster gate) | read | **not read**; SetConservativeRasterEnable always called | 0x181310..0x181338 |
| ScissorStateInfo (array, stride 0x20; x,y,w,h at +0..+0xf) | same | same | 0x15bafc8..: `ldur w,[x9,#-8]`, `ldur x,[x9,#-4]`, `ldr w,[x9,#4]`, +0x20 |
| ViewportStateInfo (stride 0x30; xywh +0..+0xf, depth min/max +0x10/+0x14) | same | same | 0x15baec0.. (x9 = v+0xc): `ldur s0,[x9,#-0xc]` +0, `ldur x12,[x9,#-8]` +4..+0xb, `ldp s1,s2,[x9]` +0xc/+0x10, `ldr s0,[x9,#8]` +0x14; stride +0x30 |
| ViewportScissorState (+0 array, +8 count, +0x10 vp0, +0x20/+0x28 doubles, +0x30 sc0) | same | same | offs.py: no difference besides slots/CB |
| RasterizerState (+0 polygon, +4 multisample, +0x1c sample mask, +0x20/+0x24/+0x28 offset, +0x2d flags) | same | same | 0x181250.. |
| BlendState (+0 targets*, +8 color, +0xc channel mask, +0x10 blend color, +0x25 count) | same | same | offs.py |
| DepthStencilState (+8/+0xc masks, +0x10/+0x14 refs, +0x1a flags) | byte +0x1a bit 3 | u16 +0x1a bit 3 (same bit, little endian) | 0x1d28 `ldrh w8,[x20,#0x1a]; tbnz w8,#3` |
| VertexState (+4/+8 counts, +0x10/+0x18 arrays) | same | same | offs.py |
| GpuAddress {u64,u64} -> pal_addr | same | same | conversion 0x15bb298 |
| Shader (+8 program, stage bits -> 0x15bb22c) | same | same | offs.py |

NVN state objects (polygon/blend/... state) are written and read only by the host NVN on both programs, so their layout is the host's own and needs no comparison.

**Slots.** S2 reaches table A through the GOT at 0x39c9xxx, or directly with ADRP/ADD. Each GOT entry the 17 functions load was read from main.bin. It points at the slot that gr_s2_addr.inc maps the S1 slot to, for all 27 slots: 0x39c9238->0x3a970d0 DRAW_ARRAYS, ... 0x39c92b0->0x3a97268 CONSERVATIVE, 0x39c9468->0x3a97058 BIND_TEX. The direct ADRP slots match as well: dispatch 0x3a97180, depth clamp 0x3a97260, tex handle 0x3a96338.

**Conversions.** prim 0x15bb20c, itype 0x15bb278, addr 0x15bb298, stage 0x15bb21c, stage bits 0x15bb22c. Each is called from the S2 function itself (for example 0x19f0 `bl 0x15bb21c`).

### What changed in the host code

- gr.h: when `g_gr_game == 5`, `GR_FN`/`GR_GFN` translate the S1 offset through `gr_s2_off` (gr_hooks.c, a bsearch of gr_s2_addr.inc). A missing offset is fatal and never guessed. Games 1-4 compute exactly what they did before. The PC player has a stub in dm/pc/gr_shim.c.
- gr_api_pal.c: `PAL_CB` reads +0xd0 on game 5. The conservative raster call is unconditional on game 5.
- gr_table_s2.py `PAL_S2_PORTED` lists the 17. gr_table.py and gen_inc.py emit game 5 entries only for those. The other 73 PAL_S2 rows stay mapped but are not hooked.
- loader.c: in the S2 early return, `DM_GR_S2=1` (build e91d29b5 only) applies `gr_hooks_game(m, p0, p1, 5)`, still with no Switch 1 builtin patches. Every entry is still checked by gr_words_check, all or nothing. The default (unset) path is unchanged. `DM_GR_S2_HOOKS=0` gives tier 0.
- The BufferMap GOT redirect (S1 0x46d8da8) is not applied on game 5 (S2 GOT 0x39be8e8, variable 0x3b097b8).

### Held back (mapped, not ported)

- **palg_\* / paleg_\* / palh_\* / palf_\* / pali_\* / palj_\* / palx_\* / pale_\*.** Their structs (GF draw record, ctx, resolver `(r, 0)` with the owner at +0x130, the 9-stage tables, the queue/window/device objects) have not been compared field by field for every host read. pale_draw is the next candidate: it needs pale_res -> `GR_FN(0x1596c0)(r, 0)`, owner +0x130, and helpers 0x2ade354/0x2ade3c4/0x2ade480.
- **palk_\*** (S1 code translated to C) need retranslating from S2.
- **Builtins:** dynres and fps patches (0x18060 orig word 0x110006a1, 0x3f82c/0x3f834, step 0x308bb90; the dynres sites are missing), pal_lua60 and pal_quality.

## Phase 3 (618f73e3, 0c0e3b69)

### "recorded again" at S2 startup: ours, fixed
gr_nvn_submit used a fixed ring of 16 submission lists. At S2 startup more than 16 submissions are queued before the replay thread runs, the ring wraps, and gr drops the submission (the 10 RED lines were only the log cap). A called CB list re-recorded while a queued submission still refers to it was a second, latent race. Fix (gr_rec.c, DM_GR_HOLD, default on for game 5 only): submission lists come from a pool (4096), each holds a ref on the CB lists it calls; a CB list with refs is retired at its next begin and the CB gets a fresh list; refs drop when the replay thread has run the submission. S1 keeps the old ring unless DM_GR_HOLD=1.

### Hook tiers (DM_GR_S2_HOOKS, default 3)
1. pal_* (17, phase 2).
2. pale_draw, pale_bind_texture, pale_bind_image, pale_pass_clear, pale_pass_begin_s2. Resolver on S2 is `0x1596c0(r, 0)` (S1 `0xbcbbb0(*(*(r+0x70)+0x110), r+0x30)`); pale_res/paleg_res take it on game 5. Every PS_ GOT entry (page 0x39be) maps through gr_s2_addr; helpers 0x2ade354/0x2ade3c4/0x2ade480/0x2ade178 mapped. pale_pass_begin on S2 is (ps, ctx): no render targets, no clear; viewports copied, scissors = {(int)x,(int)y,(int)(w+1.0),(int)(h+1.0)}, then depth range -> pale_pass_begin_s2.
3. palg_copy_image, palg_clear_color, palg_clear_depth_stencil, palg_downsample, palg_barrier, palg_barrier_order (mask 0x149c0 on S2, 0x49c0 on S1), palg_set_line_width, palg_set_render_targets. CB at +0xd0 (PALG_CB). S2 clear_depth_stencil aborts on an invalid mode; the C does too on game 5.

### BufferMap GOT
gr_set_main writes &gr_bufmap_slot to GOT 0x39be8e8 on game 5 (9 GOT users). The 11 direct ADRP users of 0x3b097b8 still read the game variable.

### Frame rate (loader.c pal_s2_fps, build e91d29b5)
Frame code 0x17f60: 0x18044 `LDRSB W21,[X10,#0x20]` = frame-time index (0 on S2 = 60 fps; present interval W21+1 at 0x18060). 0x18048 `LDRB W10,[X10,#0x21]` = the game's own variable step (index from measured frame time, 16.67/33.33/50/66.67 ms -> 1..4; step = table 0x308bb88 via GOT 0x39b4ce0). Default: 0x18044 -> `MOV W21,#1` (locked 30). DM_FPS_TARGET=60 instead writes 0x18048 -> `MOV W10,#1` (game's 60 with its own variable step). DM_PAL_S2_FPS=0 leaves both. The second +0x21 read at 0x1808c (long-frame rule) is untouched. No dynres sites on S2; host step 0x308bb90 unused.
4. (8e3ed6f1) palg_blend_alpha, palg_blend_alpha_cb, palg_copy_screen, paleg_copy_buf_buf, paleg_draw_tf, paleg_multi_arrays_ind_count, paleg_multi_elements_ind_count, paleg_draw_arrays_ind, paleg_copy_tex_buf. Alpha test GOT 0x39b5b60 -> slot 0x3a96d08, alpha ref slot 0x3a97248, rodata table 0x2fe3000. copy_screen: same math and locals as S1 except that the scale path is fused on S2 (FMADD at 0xc5e084 / 0xc5e090; game-5 branch with fmaf). paleg_*: CB ctx+0x28, prim ctx+0x378, index type/address ctx+0x2f0/+0x2f8, TF control ctx+0x310, buffer address GOT 0x39be900 / slot 0x3b097c0; slots via GOT 0x39bef30/40/48/50/68/78. New map row: S1 0xb56adc -> S2 0x165b74 (texture view lookup, same structure; S2 uses CASP for its counted lock). Not ported: paleg_copy_tex_tex (S2 0x165a6c is a shrink-wrapped body, entry near 0x165a40) and paleg_copy_buf_tex (S2 0x1652b8 is a copy dispatcher with the copies inlined).
5. (8e3ed6f1) palh_pool_label, palh_buffer_label, palh_sampler_label, palh_buffer_init (builder 0x40 bytes, NVNbuffer at o+0x10, o+1 bit 1 from pool flags bit 2), palh_buffer_fini, palh_buffer_map (S2 reads slot 0x3a96830 directly), palh_buffer_flush, palh_buffer_invalidate, palh_buffer_address. GOT 0x39c90e0..0x39c9170 all checked. map (0x3df0c4, 0x14 bytes) sits right before flush; the loader checks every entry before writing any, so the overlapping 8-word check windows are fine.
6. (323a5792) pali_tex_builder (S2 0x3535b0: same setter order, jump tables 0x30c79b4 / 0x30c79bd decode to the C's cases, samples table 0x2f051c0 = {2,4,8,16}), pali_texture_describe (S2 0x9298a8 inlines the samples conversion: game-5 path computes ror(s-2,1) over the table GR_RO(0x3bbf500) = S2 0x2fe2ec0), palf_device_limits (S2 also STRH +0x18 and clears +0x20), palf_sampler_finalize (identical; release fn 0x2addf3c is its direct callee).

### Fixes found in phase 3
- palg_alpha_bind read `g_gr_main + 0x3bbf000` raw; on S2 the table is at 0x2fe3000. gr.h now has `GR_RO(off)` (gr_s2_off on game 5). A raw `g_gr_main + offset` in a game 5 hook is a bug; the remaining raw ones are in unported functions (paleg_tls_scope, paleg_add_command_memory, paleg_cb_create, palh_tex_builder ..).
- Map row S1 0x15beaf0 -> S2 0x929a30 (call-graph) was wrong: 0x929a30 is S1 0xb75660 (bytes per format). Rows corrected; overrides in ovr_A.tsv.
- Audit (scratchpad aud.py): every GR_FN / GR_RO reachable from PAL_S2_PORTED (static helpers followed) maps to a byte-verified row.

### "a draw without a vertex shader"
Not a hook problem: the log shows the shader pack's chain is ptyvk while the renderer expects 1fd31029c0ab, then "no SPIR-V" for every shader; the first draw then has no vertex shader. Goes away with translated S2 (NVN2 / Ampere) shaders.

### Held back, with reasons
- palx_* (5 NVN state object caches): S2 versions use CASP locks, a different TLS allocator scope and 12+ unmapped helpers each; the game's own versions already reach the host NVN through the slots, so porting gains nothing for the picture. Not ported.
- palj_* caches / palj_buffer_create_opt / palj_pool_allocator_create, pali_shader_init, pali_attrib_vector / stream_vector: same story (layout and helper changes: +0x6098 / +0x6180 owners, new allocator calls).
- paleg_copy_tex_tex / copy_buf_tex: S2 split (shrink-wrapped body, entry near 0x165a40) and inlined dispatcher (0x1652b8).
- queue submit / present: no S2 match yet (nn::gfx 19 queue over NVN2). Recording already catches submissions at the host queue (gr_nvn_submit) and present is the host's, so these hooks are not needed for a correct frame.
- palk_* (frame job / main loop): the S1 C is a mechanical lift (palk_lift.py, no longer on disk). S2's main loop is at 0x179a0; the fps patch (0x18044 / 0x18048) covers pacing, so a new lift is not needed for 30 / 60.
