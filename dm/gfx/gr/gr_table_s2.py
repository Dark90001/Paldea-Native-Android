"""Scarlet's Switch 2 program (Pokemon Scarlet, Switch 2 edition: SDK 19.3.9, nn::gfx 19.3.9, NVN2): the hooks of gr_table.py PAL at their Switch 2 addresses.
Generated from s2-work/re/s2_map.tsv (dm/gfx/gr/s2/s2_map.tsv): only rows whose Switch 2 function was verified (byte-verified: the disassembly compared instruction by
instruction; call-graph: matched by strings / NVN slots / callers and checked by mnemonic similarity). The loader's gr_words_check guards each entry over the Switch 2
words, so another build skips the whole table. The host functions are the Switch 1 ones: they read nn::gfx 13 layouts (CommandBufferImpl +0xb0 -> +0xd0 on Switch 2
and the other changes in s2/notes.md), so they need g_gr_game == 5 paths before DM_GR is turned on for this build: PAL_S2_PORTED lists the ones that have them."""
S2_BUILD = 'e91d29b57c7d7cb6407ff46bdf44957f'   # (main's build id)
S2_IMAGE_LEN = 61176192   # (the decompressed main.bin: text 0..0x2ec6180, rodata 0x2ec7000.., data 0x36ea000..)
PAL_S2 = [   # (host function, Switch 2 main offset, Switch 1 4.0.0 offset, basis)
    ('pal_dispatch',                    0x15ba628,  0x7f09b4, 'byte-verified'),
    ('pal_draw',                         0x1810dc,  0xc8d0f0, 'byte-verified'),
    ('pal_draw_instanced',              0x15ba63c,  0x7f09c8, 'byte-verified'),
    ('pal_draw_indexed',                0x15ba6ac,  0x7f0a30, 'byte-verified'),
    ('pal_draw_indexed_instanced',      0x15ba734,  0x7f0ab0, 'byte-verified'),
    ('pal_set_vertex_buffer',           0x15ba830,  0x7f0b9c, 'byte-verified'),
    ('pal_set_constant_buffer',            0x1e38,  0x7f1150, 'byte-verified'),
    ('pal_set_storage_buffer',          0x15bb018,  0x7f11bc, 'byte-verified'),
    ('pal_set_texture',                    0x19a4,  0xb5afc0, 'byte-verified'),
    ('pal_set_shader',                   0x181134,  0xc8d140, 'byte-verified'),
    ('pal_set_vertex_state',            0x15ba7d4,  0x7f0b48, 'byte-verified'),
    ('pal_set_scissors',                0x15baf60,  0xb6cf4c, 'byte-verified'),
    ('pal_set_viewports',               0x15bae20,  0xb6d064, 'byte-verified'),
    ('pal_set_viewport_scissor',         0x18133c,  0xc8d198, 'byte-verified'),
    ('pal_set_rasterizer',               0x181250,  0xb6d118, 'byte-verified'),
    ('pal_set_blend',                      0x1d80,  0xb5b260, 'byte-verified'),
    ('pal_set_depth_stencil',              0x1c90,  0xb5b0c4, 'byte-verified'),
    ('palg_copy_screen',                 0xc5dea8,  0x7966f8, 'byte-verified'),
    ('palg_copy_image',                 0x15ba888,  0x7f0bec, 'byte-verified'),
    ('palg_blend_alpha_cb',              0xc4b890,  0x7a57b0, 'byte-verified'),
    ('palg_blend_alpha',                 0xc4bd88,  0x7a5cd4, 'byte-verified'),
    ('palg_clear_color',                0x15baa90,  0x7f0dc8, 'byte-verified'),
    ('palg_clear_depth_stencil',        0x15bac9c,  0x7f0fd0, 'byte-verified'),
    ('palg_downsample',                 0x15badac,  0x7f10ec, 'byte-verified'),
    ('palg_barrier',                    0x15badcc,  0x7f110c, 'byte-verified'),
    ('palg_barrier_order',               0x181068,  0xc8d070, 'byte-verified'),
    ('palg_set_line_width',              0x181054,  0xc8d098, 'byte-verified'),
    ('palg_set_render_targets',          0x1811a0,  0xb6cfb4, 'byte-verified'),
    ('palg_queue_finalize',             0x2adc848,  0xbdf7a4, 'call-graph'),
    ('paleg_tf_draw',                    0x1642b0,  0xb52e20, 'call-graph'),
    ('paleg_set_render_targets',         0x163888,  0xb53978, 'call-graph'),
    ('paleg_copy_tex_buf',               0x168224,  0xb59da4, 'byte-verified'),
    ('paleg_copy_buf_buf',              0x2ade574,  0xb5a30c, 'byte-verified'),
    ('paleg_draw_tf',                   0x2ade554,  0xb59d54, 'byte-verified'),
    ('paleg_multi_arrays_ind_count',    0x2ade3c4,  0xb5a258, 'byte-verified'),
    ('paleg_multi_elements_ind_count',  0x2ade480,  0xb5a3d8, 'byte-verified'),
    ('paleg_draw_arrays_ind',           0x2ade354, 0x260b0c4, 'byte-verified'),
    ('paleg_add_command_memory',         0x163fa0,  0xb50980, 'call-graph'),
    ('palh_window_init',                 0x4d7a00,  0xbcca8c, 'call-graph'),
    ('palh_device_fini',                0x2ad81d0, 0x264c70c, 'call-graph'),
    ('palh_window_fini',                0x2adeefc, 0x264c798, 'call-graph'),
    ('palh_sync_delete',                0x2ade9ac, 0x2654328, 'call-graph'),
    ('palh_event_delete',               0x2adea58, 0x26545a8, 'call-graph'),
    ('palh_pool_label',                 0x15b9ba0,  0x7eff70, 'call-graph'),
    ('palh_buffer_label',               0x15b9bc0,  0x7eff90, 'call-graph'),
    ('palh_sampler_label',              0x15b9be0,  0x7effb0, 'call-graph'),
    ('palh_buffer_init',                0x15ba4a0,  0x7f0810, 'call-graph'),
    ('palh_buffer_fini',                0x15ba594,  0x7f08f0, 'call-graph'),
    ('palh_buffer_map',                  0x3df0c4,  0x7f0928, 'call-graph'),
    ('palh_buffer_flush',                0x3df0d8,  0x7f0940, 'call-graph'),
    ('palh_buffer_invalidate',          0x15ba5d0,  0x7f0960, 'call-graph'),
    ('palh_buffer_address',             0x15ba5f0,  0x7f0980, 'call-graph'),
    ('palh_pool_map',                   0x15bb090,  0x7f1228, 'call-graph'),
    ('palh_pool_builder',               0x15bb310,  0x7f16b4, 'call-graph'),
    ('palh_tex_builder',                0x15bb380,  0x7f1714, 'call-graph'),
    ('palh_sampler_builder',            0x15bb5f0,  0x7f1978, 'call-graph'),
    ('palh_sampler_fini',               0x15bb910,  0x7f1c84, 'call-graph'),
    ('palh_vertex_state_init',          0x15bc140,  0x7f21fc, 'call-graph'),
    ('palh_color_view_init',            0x15bc7b4,  0x7f27e0, 'call-graph'),
    ('palh_depth_view_init',            0x15bc8b8,  0x7f28e0, 'call-graph'),
    ('palh_pool_init',                   0x28f9f0,  0xcdef7c, 'call-graph'),
    ('palh_view_init',                   0x28fb80,  0xcdf1e0, 'call-graph'),
    ('palh_pool_fini',                   0x29f270,  0xd5c07c, 'call-graph'),
    ('palh_tex_fini',                    0x29f2ac,  0xd5c0b4, 'call-graph'),
    ('palh_noise_texture_init',          0xc97780,  0x7d9900, 'call-graph'),
    ('palh_shader_memory',               0x3df2c0,  0xda2920, 'call-graph'),
    ('palh_ds_init',                     0x7ac68c, 0x135b6a4, 'call-graph'),
    ('palh_smp_pool_info',               0x8f2f34, 0x1587960, 'call-graph'),
    ('palh_program_fini',               0x15bb94c, 0x261ab74, 'call-graph'),
    ('palf_device_limits',               0x4d75c0,  0xbcc290, 'call-graph'),
    ('palf_sampler_finalize',           0x2added8, 0x2653d94, 'call-graph'),
    ('palx_polygon_state',               0x15abc0,  0xb54a28, 'call-graph'),
    ('palx_multisample_state',           0x15a2a0,  0xb553f0, 'call-graph'),
    ('palx_color_state',                 0x15b440,  0xb55d98, 'call-graph'),
    ('palx_depth_stencil_state',         0x15bd60,  0xb56c7c, 'call-graph'),
    ('palx_channel_mask_state',          0x166ec0,  0xb58538, 'call-graph'),
    ('pali_shader_init',                 0x2ebc60,  0xda1db8, 'call-graph'),
    ('pali_attrib_vector',               0x112b80,  0xb769fc, 'call-graph'),
    ('pali_stream_vector',               0x112cb8,  0xb77208, 'call-graph'),
    ('pali_texture_describe',            0x9298a8, 0x15be980, 'call-graph'),
    ('pali_tex_builder',                 0x3535b0, 0x107f060, 'call-graph'),
    ('palj_buffer_create_opt',          0x2adcd88, 0x2ac72d8, 'call-graph'),
    ('palj_attrib_cache',                0xbabe80,  0xb7642c, 'call-graph'),
    ('palj_stream_cache',                0xbac4a0,  0xb76ba4, 'call-graph'),
    ('palj_pool_allocator_create',       0x8f3780, 0x1587e24, 'call-graph'),
    ('pale_draw',                        0x165500,  0xb51ef8, 'byte-verified'),
    ('pale_bind_texture',               0x2ade1a8,  0xb60e30, 'byte-verified'),
    ('pale_bind_image',                  0x167b98,  0xb578d0, 'byte-verified'),
    ('pale_pass_begin_s2',               0x1632b0,  0xb515a4, 'byte-verified'),   # (its own host function: (ps, ctx), no render targets or clears, scissors from the viewports)
    ('pale_pass_clear',                  0x163184,  0xb53564, 'byte-verified'),
]
# The host functions ported to the Switch 2 layouts (g_gr_game == 5 paths: gr_api_pal.c PAL_CB +0xd0 and the conservative raster, gr.h gr_s2_off for the slots and
#   conversions; s2/notes.md "Phase 2"). Only these go into gr_hooks.inc for game 5; the others above stay mapped but unhooked until their own layouts are compared.
PAL_S2_PORTED = {
    'pal_dispatch', 'pal_draw', 'pal_draw_instanced', 'pal_draw_indexed', 'pal_draw_indexed_instanced', 'pal_set_vertex_buffer', 'pal_set_constant_buffer',
    'pal_set_storage_buffer', 'pal_set_texture', 'pal_set_shader', 'pal_set_vertex_state', 'pal_set_scissors', 'pal_set_viewports', 'pal_set_viewport_scissor',
    'pal_set_rasterizer', 'pal_set_blend', 'pal_set_depth_stencil',
    # tier 2 (s2/notes.md phase 3): Game Freak's draw executor, binds and pass
    'pale_draw', 'pale_bind_texture', 'pale_bind_image', 'pale_pass_clear', 'pale_pass_begin_s2',
    # tier 3: nn::gfx copies, clears, barriers, render targets
    'palg_copy_image', 'palg_clear_color', 'palg_clear_depth_stencil', 'palg_downsample', 'palg_barrier', 'palg_barrier_order', 'palg_set_line_width',
    'palg_set_render_targets',
    # tier 4: the alpha-test blend binds, the screen copy, Game Freak's indirect / transform feedback draws and buffer copy
    'palg_blend_alpha', 'palg_blend_alpha_cb', 'palg_copy_screen', 'paleg_copy_buf_buf', 'paleg_draw_tf', 'paleg_multi_arrays_ind_count',
    'paleg_multi_elements_ind_count', 'paleg_draw_arrays_ind', 'paleg_copy_tex_buf',
    # tier 5: nn::gfx's BufferImpl (init, fini, map, flush, invalidate, address) and the debug labels
    'palh_pool_label', 'palh_buffer_label', 'palh_sampler_label', 'palh_buffer_init', 'palh_buffer_fini', 'palh_buffer_map', 'palh_buffer_flush',
    'palh_buffer_invalidate', 'palh_buffer_address',
    # tier 6: texture description / builder, device limits, sampler holder finalize
    'pali_tex_builder', 'pali_texture_describe', 'palf_device_limits', 'palf_sampler_finalize',
}
PAL_S2_LEAVES = {0x167b98, 0x168224, 0x181054, 0x181068, 0x3df0c4, 0x3df0d8, 0x15b9ba0, 0x15b9bc0, 0x15b9be0, 0x15ba5d0, 0x15ba628, 0x15badac, 0x15badcc, 0x15bb090, 0x2ade554, 0x2adeefc}   # (entries without PACIBSP: leaves, checked by hand in the map)
# Not mapped (no verified Switch 2 function): left out of the table; see s2/s2_map.tsv and s2/notes.md
#   palg_queue_create                S1  0xbcd35c  S2 -          none   no match yet
#   palg_queue_init                  S1  0xbcd600  S2 0x4d7e40   medium auto nvn; mnemonic 3-gram sim 0.18
#   palg_queue_submit                S1  0xcd1a74  S2 -          none   no match yet
#   palg_queue_fence                 S1  0xcd1c54  S2 0x149d8c   medium auto str+nvn+imm; mnemonic 3-gram sim 0.16
#   palg_present                     S1  0xcd268c  S2 -          none   no match yet
#   paleg_bake                       S1  0xb4fa44  S2 -          none   no match yet
#   paleg_state                      S1  0xb51134  S2 -          none   no match yet
#   paleg_blend_color                S1  0xb51b1c  S2 -          none   no match yet
#   paleg_bind_blend                 S1  0xb51cd4  S2 0x15c8b8   medium auto str+nvn+imm; mnemonic 3-gram sim 0.19
#   paleg_bind_polygon               S1  0xb52430  S2 0x165cb0   medium auto str+nvn+imm; mnemonic 3-gram sim 0.19
#   paleg_bind_depth_stencil         S1  0xb52644  S2 0x165e74   medium auto str+nvn+imm; mnemonic 3-gram sim 0.22
#   paleg_bind_channel_mask          S1  0xb52858  S2 0x1661fc   medium auto str+nvn+imm; mnemonic 3-gram sim 0.22
#   paleg_bind_multisample           S1  0xb52a6c  S2 0x1663c0   medium auto str+nvn+imm; mnemonic 3-gram sim 0.19
#   paleg_state_defaults             S1  0xb56860  S2 0x166038   low    auto str+nvn+imm; mnemonic 3-gram sim 0.06
#   paleg_copy_tex_tex               S1  0xb56998  S2 0x165a6c   medium auto str+nvn+imm; mnemonic 3-gram sim 0.27
#   paleg_copy_buf_tex               S1  0xb59578  S2 0x1652b8   medium auto str+nvn+imm; mnemonic 3-gram sim 0.17
#   paleg_counter_end                S1  0xb59a3c  S2 -          none   no match yet
#   paleg_counter_begin              S1  0xb59ac8  S2 -          none   no match yet
#   paleg_reset_counter              S1  0xb59b6c  S2 -          none   no match yet
#   paleg_frame_begin                S1  0xb6035c  S2 -          none   no match yet
#   paleg_call_material              S1  0xb60930  S2 -          none   no match yet
#   paleg_bind_tex_list              S1  0xb60b48  S2 -          none   no match yet
#   paleg_material_pass              S1  0xb64f10  S2 -          none   no match yet
#   paleg_add_control_memory         S1  0xb50d00  S2 0x163cd0   medium auto nvnset; mnemonic 3-gram sim 0.29
#   paleg_cb_create                  S1  0xb53d38  S2 -          none   no match yet
#   palh_device_setup                S1  0xbcb644  S2 0x4d6f18   low    auto callgraph; mnemonic 3-gram sim 0.04
#   palh_frame_begin                 S1  0xbcbec8  S2 0x4d7328   medium auto callgraph; mnemonic 3-gram sim 0.33
#   palh_sync_create                 S1  0xbcc1c0  S2 0x7cabe0   low    auto str+nvn+imm; mnemonic 3-gram sim 0.05
#   palh_buffer_alignment            S1  0x7f06f0  S2 0x15ba320  medium auto str+nvn+imm; mnemonic 3-gram sim 0.21
#   palh_device_caps                 S1  0x7f1400  S2 -          none   no match yet
#   palh_sampler_init                S1  0x7f1bd8  S2 0x15bb880  low    auto callgraph; mnemonic 3-gram sim 0.19
#   palh_tex_alignment               S1  0x7f26fc  S2 0x15bc688  medium auto str+nvn+imm; mnemonic 3-gram sim 0.28
#   palh_tex_size                    S1  0x7f2758  S2 0x15bc708  medium auto callgraph; mnemonic 3-gram sim 0.33
#   palh_view_set_format             S1  0x7f29a4  S2 0x15bc984  low    auto str+nvn+imm; mnemonic 3-gram sim 0.0
#   palh_tex_init                    S1  0xcdf110  S2 0x28fa8c   medium auto callgraph; mnemonic 3-gram sim 0.44
#   palh_scratch_size                S1  0xda1c84  S2 -          none   no match yet
#   palh_raster_init                 S1  0xeacacc  S2 0x3dc970   medium auto str+nvn+imm; mnemonic 3-gram sim 0.24
#   palh_blend_init                  S1  0xead338  S2 0x3dd3e0   medium auto callgraph; mnemonic 3-gram sim 0.39
#   palh_tex_pool_info               S1 0x158773c  S2 0x8f30c8   medium auto str+nvn+imm; mnemonic 3-gram sim 0.14
#   palf_downsamples                 S1  0xb60fc4  S2 -          none   no match yet
#   palf_timer_read                  S1  0xb59b80  S2 -          none   no match yet
#   palf_buffer_map                  S1  0xbcbb30  S2 -          none   no match yet
#   palf_device_initialize           S1  0xbcb5e4  S2 0x4d6eac   medium auto callgraph; mnemonic 3-gram sim 0.44
#   palf_device_create               S1  0xbcb51c  S2 0x4d6d70   medium auto callgraph; mnemonic 3-gram sim 0.29
#   palf_upload_e70                  S1 0x262d830  S2 -          none   no match yet
#   palf_upload_390                  S1 0x262d8e4  S2 -          none   no match yet
#   palf_upload_330                  S1 0x262d998  S2 -          none   no match yet
#   palf_upload_220                  S1 0x262da4c  S2 -          none   no match yet
#   palf_upload_120                  S1 0x262de60  S2 -          none   no match yet
#   palf_upload_80                   S1 0x262df10  S2 -          none   no match yet
#   palf_upload_440                  S1 0x262dfc4  S2 -          none   no match yet
#   palf_upload_6a0                  S1 0x262e078  S2 -          none   no match yet
#   palf_upload_40a                  S1 0x262e12c  S2 -          none   no match yet
#   palf_upload_10                   S1 0x26313fc  S2 -          none   no match yet
#   palf_upload_4000                 S1 0x2638824  S2 -          none   no match yet
#   palf_upload_8000                 S1 0x26388d8  S2 -          none   no match yet
#   palf_upload_50                   S1 0x2638e48  S2 -          none   no match yet
#   palf_upload_70a                  S1 0x2638efc  S2 -          none   no match yet
#   palf_upload_40b                  S1 0x263aa30  S2 -          none   no match yet
#   palf_upload_70b                  S1 0x263aae4  S2 -          none   no match yet
#   palf_upload_40c                  S1 0x263adf0  S2 -          none   no match yet
#   palf_upload_60                   S1 0x263afe4  S2 -          none   no match yet
#   palf_upload_arr16a               S1 0x262dc14  S2 -          none   no match yet
#   palf_upload_arr16b               S1 0x262ddc4  S2 -          none   no match yet
#   palf_upload_arr64                S1 0x2633730  S2 -          none   no match yet
#   palf_upload_fn                   S1 0x26173e0  S2 -          none   no match yet
#   palf_upload_u16x6                S1 0x261761c  S2 -          none   no match yet
#   palf_upload_matrices             S1 0x2629ba8  S2 -          none   no match yet
#   palf_upload_skin                 S1 0x2629100  S2 -          none   no match yet
#   palf_pool_destroy                S1 0x264c888  S2 -          none   no match yet
#   palf_sampler_pool_finalize       S1 0x2650948  S2 0x2add888  low    auto str+nvn+imm; mnemonic 3-gram sim 0.0
#   palf_texture_pool_finalize       S1 0x265095c  S2 0x2add564  low    auto str+nvn+imm; mnemonic 3-gram sim 0.0
#   palx_view_constants              S1 0x2629848  S2 -          none   no match yet
#   pali_sampler_object_init         S1  0xc07e98  S2 -          none   no match yet
#   pali_sampler_make                S1  0xc07cf8  S2 0x36ce68   medium auto callgraph; mnemonic 3-gram sim 0.27
#   pali_gpu_timer_read              S1  0xcd197c  S2 -          none   no match yet
#   pali_copy_out_98                 S1  0xedfe2c  S2 -          none   no match yet
#   pali_copy_out_a0                 S1  0xee0a78  S2 -          none   no match yet
#   pali_fill_mapped                 S1 0x183a4a8  S2 -          none   no match yet
#   pali_flush_pending               S1  0xd64be0  S2 -          none   no match yet
#   pali_copy_pages                  S1  0xe39328  S2 -          none   no match yet
#   pali_upload_16                   S1 0x2078018  S2 -          none   no match yet
#   pali_upload_indexed              S1 0x2ab8f2c  S2 -          none   no match yet
#   pali_texture_pool_init           S1 0x15875e8  S2 0x8f2f94   medium auto nvn; mnemonic 3-gram sim 0.29
#   pali_sampler_pool_init           S1 0x158779c  S2 0x8f2e04   medium auto nvn; mnemonic 3-gram sim 0.29
#   pali_buffer_create               S1  0xc571f4  S2 0x1396b0   medium auto callgraph; mnemonic 3-gram sim 0.27
#   pali_texture_create              S1 0x107ee18  S2 -          none   no match yet
#   palj_buffer_init                 S1  0xc57df4  S2 0x2adcae8  medium auto str+nvn+imm; mnemonic 3-gram sim 0.13
#   palj_buffer_texture              S1  0xc5833c  S2 0x2adcbf0  medium auto str+nvn+imm; mnemonic 3-gram sim 0.2
#   palj_object_destroy              S1  0xc58900  S2 0xc05e4    medium auto nvn; mnemonic 3-gram sim 0.23
#   palj_texture_init                S1 0x107f334  S2 0x3533d8   medium auto str+nvn+imm; mnemonic 3-gram sim 0.28
#   palj_texture_buffer              S1 0x107f914  S2 0x3537fc   medium auto str+nvn+imm; mnemonic 3-gram sim 0.29
#   palj_texture_wrap                S1  0xdc1eb8  S2 0x24d75c   medium auto str+nvn+imm; mnemonic 3-gram sim 0.23
#   palj_texture_create_opt          S1 0x2ac7530  S2 -          none   no match yet
#   palj_register_buffer             S1  0xc56874  S2 0x1390bc   low    auto callgraph; mnemonic 3-gram sim 0.19
#   palj_register_texture            S1 0x107e498  S2 -          none   no match yet
#   palj_register_wrapped            S1  0xdc13d4  S2 -          none   no match yet
#   palj_register_buffer_opt         S1 0x2ac77b8  S2 -          none   no match yet
#   palj_register_texture_opt        S1 0x2ac7d10  S2 -          none   no match yet
#   palj_sampler_get                 S1  0xc07784  S2 0x36ca60   medium auto str+nvn+imm; mnemonic 3-gram sim 0.16
#   palj_sampler_wrap                S1 0x12e94e4  S2 0x794a20   medium auto str+nvn+imm; mnemonic 3-gram sim 0.17
#   palj_program_delete              S1  0xea2ee8  S2 0x2adb4d8  medium auto str+nvn+imm; mnemonic 3-gram sim 0.18
#   palj_device_resources            S1 0x1584fe4  S2 0x8f1748   low    auto nvn; mnemonic 3-gram sim 0.07
#   palk_frame_job                   S1  0xccfe14  S2 -          none   S2 fn found, but gr_api_pal_gfx5.c is the S1 code translated instruction by instruction: retranslate from S2 f
#   palk_main_loop                   S1 0x2b79f60  S2 0x179a0    high   S2 fn found, but gr_api_pal_gfx5.c is the S1 code translated instruction by instruction: retranslate from S2 f
#   palk_blend_cache                 S1 0x14b28b8  S2 0x7d7c20   high   S2 fn found, but gr_api_pal_gfx5.c is the S1 code translated instruction by instruction: retranslate from S2 f
#   palk_view_cache                  S1 0x1664ce4  S2 -          none   S2 fn found, but gr_api_pal_gfx5.c is the S1 code translated instruction by instruction: retranslate from S2 f
#   paleg_cb_nodes_free              S1 0x2652b60  S2 0x159cd4   medium auto str+nvn+imm; mnemonic 3-gram sim 0.29
#   pale_bind_ubos                   S1  0xb507dc  S2 -          none   no match yet
#   pale_bind_ssbo                   S1  0xb537f0  S2 -          none   no match yet
#   pale_bind_textures               S1  0xb50644  S2 -          none   no match yet
#   pale_vertex                      S1  0xb51920  S2 0x1633e4   medium auto nvn; mnemonic 3-gram sim 0.19
