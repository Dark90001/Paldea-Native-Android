// Native renderer: a temporal upscaler standing in for DLSS in a Switch 2 program (OP_DLSS, hle_nvn.c nvnCommandBufferEvaluateDlss; gr_exec.c runs it through
// nr_exec.c nr_exec_dlss). Scarlet's Switch 2 program renders its scene at 1920x1080 or less (its own dynamic resolution) with a Halton sub-pixel jitter each
// frame (S25+ 12-11: +-0.5 input pixels) and asks DLSS for 2560x1440. Before this a linear scaled copy stood in: the jitter went through to the picture, which
// shook by up to two thirds of an output pixel every frame, and the edges stayed aliased. Here one full-screen fragment pass (taau/nr_taau.frag) writes the
// output and a 16-bit float history: the current frame sampled without its jitter, the history moved by the game's motion vectors, clipped to the current
// neighbourhood, blended. Called outside any pass with the submission's command buffer; barriers of its own before and after.
// Switches: DM_NR_TAAU=0 the copy as before (hle_nvn.c); DM_NR_TAAU_MVSIGN=-1 motion vectors taken the other way; DM_NR_TAAU_ALPHA the current frame's weight (default 0.1); DM_NR_TAAU_JSIGN "sx,sy" the jitter's signs
//   (default 1,1: the jitter moves the picture, a point shows at its place plus the jitter); DM_NR_TAAU_NOHIST=1 the current frame alone (diagnosis).
// S25+ 12-11, the house from the autosave, 10 shots in a row, luma change over still furniture: the old copy 2.21; history off with signs -1,-1 6.56 (the shake
//   doubled), 1,1 2.32 (left: each jitter's own aliasing); history on with 1,1 0.32. Walking: motion-vector sign 1 sharp, -1 smeared. Frame time unchanged
//   (p50 33.4 ms, 0 uneven)
#include "nr.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "sgsr/nr_sgsr_spv.h"
#include "taau/nr_taau_spv.h"

#define HFMT VK_FORMAT_R16G16B16A16_SFLOAT
static struct {
    VkPipelineLayout pl; VkDescriptorSetLayout dsl; VkSampler lin, near; int failed;
    struct { VkFormat fmt; int rp; VkPipeline p; } pipe[8]; int np;
    nr_img h[2]; uint32_t hw, hh; int cur;   // (history: written h[cur], read h[cur ^ 1])
    float alpha, js[2], mvs; int nohist;
    uint64_t runs, fails;
} T;

static int t_base(void) {
    if (T.pl) return 1;
    if (T.failed) return 0;
    VkSamplerCreateInfo sci = { .sType = VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO, .magFilter = VK_FILTER_LINEAR, .minFilter = VK_FILTER_LINEAR, .mipmapMode = VK_SAMPLER_MIPMAP_MODE_NEAREST,
        .addressModeU = VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE, .addressModeV = VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE, .addressModeW = VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE, .maxLod = 0.25f };
    VkSamplerCreateInfo nci = sci; nci.magFilter = nci.minFilter = VK_FILTER_NEAREST;
    VkDescriptorSetLayoutBinding b[4]; for (int i = 0; i < 4; i++) b[i] = (VkDescriptorSetLayoutBinding){ (uint32_t)i, VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1, VK_SHADER_STAGE_FRAGMENT_BIT, NULL };
    VkDescriptorSetLayoutCreateInfo dli = { .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO, .bindingCount = 4, .pBindings = b };
    VkPushConstantRange pr = { VK_SHADER_STAGE_FRAGMENT_BIT, 0, 80 };
    if (nrv.vkCreateSampler(N.dev, &sci, NULL, &T.lin) || nrv.vkCreateSampler(N.dev, &nci, NULL, &T.near) || nrv.vkCreateDescriptorSetLayout(N.dev, &dli, NULL, &T.dsl)) goto fail;
    VkPipelineLayoutCreateInfo pli = { .sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO, .setLayoutCount = 1, .pSetLayouts = &T.dsl, .pushConstantRangeCount = 1, .pPushConstantRanges = &pr };
    if (nrv.vkCreatePipelineLayout(N.dev, &pli, NULL, &T.pl)) { T.pl = VK_NULL_HANDLE; goto fail; }
    { const char *e = getenv("DM_NR_TAAU_ALPHA"); T.alpha = e && *e ? (float)atof(e) : 0.1f; if (!(T.alpha > 0.0f) || T.alpha > 1.0f) T.alpha = 0.1f; }
    { const char *e = getenv("DM_NR_TAAU_JSIGN"); T.js[0] = T.js[1] = 1.0f; if (e && *e) { float a = 1, c = 1; if (sscanf(e, "%f,%f", &a, &c) == 2) { T.js[0] = a; T.js[1] = c; } } }
    { const char *e = getenv("DM_NR_TAAU_NOHIST"); T.nohist = e && *e && atoi(e); }
    { const char *e = getenv("DM_NR_TAAU_MVSIGN"); T.mvs = e && *e ? (float)atof(e) : 1.0f; }   // (-1: the motion vectors point from the last frame to this one)
    NLOG("DLSS stood in for by the temporal upscaler: current frame weight %.2f, jitter signs %g,%g, motion-vector sign %g%s", T.alpha, T.js[0], T.js[1], T.mvs, T.nohist ? ", no history (DM_NR_TAAU_NOHIST)" : "");
    return 1;
fail:
    T.failed = 1; NRED_ONCE(260, "temporal upscaler: its samplers / layout not made: DLSS stays a scaled copy"); return 0;
}

static VkPipeline t_pipe(VkFormat fmt, int rp) {   // one per output format and route (render pass or dynamic rendering)
    for (int i = 0; i < T.np; i++) if (T.pipe[i].fmt == fmt && T.pipe[i].rp == rp) return T.pipe[i].p;
    if (T.np == 8) return VK_NULL_HANDLE;
    VkShaderModule vm = VK_NULL_HANDLE, fm = VK_NULL_HANDLE;
    VkShaderModuleCreateInfo mv = { .sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO, .codeSize = sizeof nr_sgsr_vert_spv, .pCode = nr_sgsr_vert_spv }, mf = mv;
    mf.codeSize = sizeof nr_taau_frag_spv; mf.pCode = nr_taau_frag_spv;
    nrv.vkCreateShaderModule(N.dev, &mv, NULL, &vm); nrv.vkCreateShaderModule(N.dev, &mf, NULL, &fm);
    VkPipelineShaderStageCreateInfo st[2] = { { .sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, .stage = VK_SHADER_STAGE_VERTEX_BIT, .module = vm, .pName = "main" },
                                              { .sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, .stage = VK_SHADER_STAGE_FRAGMENT_BIT, .module = fm, .pName = "main" } };
    VkPipelineVertexInputStateCreateInfo vi = { .sType = VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO };
    VkPipelineInputAssemblyStateCreateInfo ia = { .sType = VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO, .topology = VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST };
    VkPipelineViewportStateCreateInfo vp = { .sType = VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO, .viewportCount = 1, .scissorCount = 1 };
    VkPipelineRasterizationStateCreateInfo rs = { .sType = VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO, .polygonMode = VK_POLYGON_MODE_FILL, .cullMode = VK_CULL_MODE_NONE, .lineWidth = 1 };
    VkPipelineMultisampleStateCreateInfo ms = { .sType = VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO, .rasterizationSamples = VK_SAMPLE_COUNT_1_BIT };
    VkPipelineColorBlendAttachmentState cba[2] = { { .colorWriteMask = 0xf }, { .colorWriteMask = 0xf } };
    VkPipelineColorBlendStateCreateInfo cb = { .sType = VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO, .attachmentCount = 2, .pAttachments = cba };
    VkDynamicState dyn[2] = { VK_DYNAMIC_STATE_VIEWPORT, VK_DYNAMIC_STATE_SCISSOR };
    VkPipelineDynamicStateCreateInfo dy = { .sType = VK_STRUCTURE_TYPE_PIPELINE_DYNAMIC_STATE_CREATE_INFO, .dynamicStateCount = 2, .pDynamicStates = dyn };
    VkFormat fs[2] = { fmt, HFMT };
    VkPipelineRenderingCreateInfo rci = { .sType = VK_STRUCTURE_TYPE_PIPELINE_RENDERING_CREATE_INFO, .colorAttachmentCount = 2, .pColorAttachmentFormats = fs };
    uint32_t cf[8] = { (uint32_t)fmt, (uint32_t)HFMT };
    VkRenderPass rpo = rp ? nr_rp_compat(cf, 2, 0, 1) : VK_NULL_HANDLE;
    VkGraphicsPipelineCreateInfo gi = { .sType = VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO, .pNext = rp ? NULL : &rci, .stageCount = 2, .pStages = st, .pVertexInputState = &vi, .pInputAssemblyState = &ia,
        .pViewportState = &vp, .pRasterizationState = &rs, .pMultisampleState = &ms, .pColorBlendState = &cb, .pDynamicState = &dy, .layout = T.pl, .renderPass = rpo };
    VkPipeline p = VK_NULL_HANDLE;
    VkResult r = (rp && !rpo) || !vm || !fm ? VK_ERROR_INITIALIZATION_FAILED : nrv.vkCreateGraphicsPipelines(N.dev, VK_NULL_HANDLE, 1, &gi, NULL, &p);
    if (vm) nrv.vkDestroyShaderModule(N.dev, vm, NULL);
    if (fm) nrv.vkDestroyShaderModule(N.dev, fm, NULL);
    if (r) { p = VK_NULL_HANDLE; NRED_ONCE(261, "temporal upscaler: pipeline for format %d not made (%d): DLSS stays a scaled copy", fmt, r); }
    else NLOG("temporal upscaler pipeline ready (output format %d%s)", fmt, rp ? ", a render pass" : "");
    T.pipe[T.np].fmt = fmt; T.pipe[T.np].rp = rp; T.pipe[T.np++].p = p;   // (a failure is kept too: not tried again)
    return p;
}

static void h_free(void) {
    for (int k = 0; k < 2; k++) { nr_img *x = &T.h[k];
        for (int i = 0; i < x->nviews; i++) if (x->views[i].v) nrv.vkDestroyImageView(N.dev, x->views[i].v, NULL);
        free(x->views); if (x->img) nrv.vkDestroyImage(N.dev, x->img, NULL); if (x->dmem) nrv.vkFreeMemory(N.dev, x->dmem, NULL); memset(x, 0, sizeof *x); }
    T.hw = T.hh = 0;
}
static int h_make(VkCommandBuffer cb, uint32_t w, uint32_t h) {   // the history pair at the output rectangle's size (made again when it changes: the GPU idle first)
    if (T.hw == w && T.hh == h && T.h[0].img) return 1;
    if (T.h[0].img) { nr_finish(); h_free(); }
    for (int k = 0; k < 2; k++) { nr_img *x = &T.h[k];
        VkImageCreateInfo ci = { .sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO, .imageType = VK_IMAGE_TYPE_2D, .format = HFMT, .extent = { w, h, 1 }, .mipLevels = 1, .arrayLayers = 1,
            .samples = VK_SAMPLE_COUNT_1_BIT, .tiling = VK_IMAGE_TILING_OPTIMAL, .usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_SAMPLED_BIT, .initialLayout = VK_IMAGE_LAYOUT_UNDEFINED };
        if (nrv.vkCreateImage(N.dev, &ci, NULL, &x->img)) { h_free(); return 0; }
        VkMemoryRequirements rq; nrv.vkGetImageMemoryRequirements(N.dev, x->img, &rq);
        VkMemoryAllocateInfo ai = { .sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, .allocationSize = rq.size, .memoryTypeIndex = nr_mem_type(rq.memoryTypeBits, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT) };
        if (nrv.vkAllocateMemory(N.dev, &ai, NULL, &x->dmem) || nrv.vkBindImageMemory(N.dev, x->img, x->dmem, 0)) { h_free(); return 0; }
        x->fmt = HFMT; x->w = x->lw = w; x->h = x->lh = h; x->depth = 1; x->levels = 1; x->layers = 1; x->samples = 1; x->aspect = VK_IMAGE_ASPECT_COLOR_BIT; x->usage = ci.usage;
        VkImageMemoryBarrier ib = { .sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER, .srcAccessMask = 0, .dstAccessMask = VK_ACCESS_SHADER_READ_BIT | VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
            .oldLayout = VK_IMAGE_LAYOUT_UNDEFINED, .newLayout = VK_IMAGE_LAYOUT_GENERAL, .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED, .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
            .image = x->img, .subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 } };
        nrv.vkCmdPipelineBarrier(cb, VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0, 0, NULL, 0, NULL, 1, &ib); }
    T.hw = w; T.hh = h; T.cur = 0;
    NLOG("temporal upscaler: history %ux%u (2 x %.1f MB)", w, h, w * h * 8 / 1048576.0);
    return 2;   // (new: nothing in it yet)
}

int nr_taau_run(VkCommandBuffer cb, const p_dlss *d, nr_img *c, nr_img *z, nr_img *m, nr_img *o) {
    if (!cb || !t_base()) return 0;
    if (c->samples > 1 || z->samples > 1 || m->samples > 1 || o->samples > 1 || c->is3d || o->is3d || !(o->usage & VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT) || nr_fmt_is_int(o->fmt) ||
        !(c->usage & VK_IMAGE_USAGE_SAMPLED_BIT) || !(z->usage & VK_IMAGE_USAGE_SAMPLED_BIT) || !(m->usage & VK_IMAGE_USAGE_SAMPLED_BIT) || !(z->aspect & VK_IMAGE_ASPECT_DEPTH_BIT)) {
        T.fails++; NRED_ONCE(262, "temporal upscaler: an input or the output of a shape it does not take (colour %d, depth %d, motion %d, output %d formats): DLSS stays a scaled copy", c->fmt, z->fmt, m->fmt, o->fmt); return 0; }
    if (d->base[3][0] || d->base[3][1] || d->iw <= 0 || d->ih <= 0 || d->ow <= 0 || d->oh <= 0) { T.fails++; NRED_ONCE(263, "temporal upscaler: an output rectangle not at 0,0: DLSS stays a scaled copy"); return 0; }
    int rp = nr_rp_on(); if (!rp && !N.dynren) return 0;
    VkPipeline p = t_pipe(o->fmt, rp); if (!p) return 0;
    // the output rectangle in o's own pixels (o may be drawn smaller: DM_NR_RES_SCALE)
    uint32_t w = (uint32_t)(d->ow * nr_img_sx(o) + 0.5f), h = (uint32_t)(d->oh * nr_img_sy(o) + 0.5f); if (w > o->w) w = o->w; if (h > o->h) h = o->h; if (!w || !h) return 0;
    int fresh = h_make(cb, w, h); if (!fresh) { T.fails++; NRED_ONCE(264, "temporal upscaler: no history images: DLSS stays a scaled copy"); return 0; }
    nr_img *hw_ = &T.h[T.cur], *hr = &T.h[T.cur ^ 1];
    VkImageView cv = nr_view_get(c, VK_IMAGE_VIEW_TYPE_2D, c->fmt, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_COLOR_BIT);
    VkImageView zv = nr_view_get(z, VK_IMAGE_VIEW_TYPE_2D, z->fmt, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_DEPTH_BIT);
    VkImageView mvv = nr_view_get(m, VK_IMAGE_VIEW_TYPE_2D, m->fmt, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_COLOR_BIT);
    VkImageView ov = nr_view_get(o, VK_IMAGE_VIEW_TYPE_2D, o->fmt, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_COLOR_BIT);
    VkImageView hwv = nr_view_get(hw_, VK_IMAGE_VIEW_TYPE_2D, HFMT, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_COLOR_BIT), hrv = nr_view_get(hr, VK_IMAGE_VIEW_TYPE_2D, HFMT, 0, 1, 0, 1, NULL, VK_IMAGE_ASPECT_COLOR_BIT);
    VkDescriptorSet ds = cv && zv && mvv && ov && hwv && hrv ? nr_desc_alloc(T.dsl) : VK_NULL_HANDLE; if (!ds) { T.fails++; return 0; }
    VkDescriptorImageInfo ii[4] = { { T.lin, cv, VK_IMAGE_LAYOUT_GENERAL }, { T.near, zv, VK_IMAGE_LAYOUT_GENERAL }, { T.near, mvv, VK_IMAGE_LAYOUT_GENERAL }, { T.lin, hrv, VK_IMAGE_LAYOUT_GENERAL } };
    VkWriteDescriptorSet wr[4]; for (int i = 0; i < 4; i++) wr[i] = (VkWriteDescriptorSet){ .sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET, .dstSet = ds, .dstBinding = (uint32_t)i, .descriptorCount = 1,
        .descriptorType = VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, .pImageInfo = &ii[i] };
    nrv.vkUpdateDescriptorSets(N.dev, 4, wr, 0, NULL);
    // push constants (nr_taau.frag): rectangles in each texture's 0..1 over the size the game gave it (a scaled image covers the same 0..1)
    float clw = (float)(c->lw ? c->lw : c->w), clh = (float)(c->lh ? c->lh : c->h), mlw = (float)(m->lw ? m->lw : m->w), mlh = (float)(m->lh ? m->lh : m->h);
    float pc[20] = { d->base[0][0] / clw, d->base[0][1] / clh, d->iw / clw, d->ih / clh,
                     (float)d->iw, (float)d->ih, 1.0f / d->iw, 1.0f / d->ih,
                     T.js[0] * d->jitter[0], T.js[1] * d->jitter[1], T.mvs * d->mv[0], T.mvs * d->mv[1],
                     d->base[2][0] / mlw, d->base[2][1] / mlh, d->iw / mlw, d->ih / mlh,
                     T.alpha, (d->reset || fresh == 2) ? 1.0f : 0.0f, (d->flags & 8) ? 1.0f : 0.0f, T.nohist ? 1.0f : 0.0f };
    if ((z->lw ? z->lw : z->w) != (uint32_t)mlw || (z->lh ? z->lh : z->h) != (uint32_t)mlh) NRED_ONCE(265, "temporal upscaler: depth %ux%u and motion %ux%u differ: depth read at the motion's places", z->lw, z->lh, m->lw, m->lh);
    nr_barrier_all(cb);   // (the inputs were just drawn; the output and the history may still be read by an earlier pass)
    nr_pass_ts_begin(cb, w, h, (uint32_t)o->fmt, 0);   // (DM_NR_PASSGPU: its GPU time with the passes')
    VkRenderingAttachmentInfo ca[2] = { { .sType = VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO, .imageView = ov, .imageLayout = VK_IMAGE_LAYOUT_GENERAL,
        .loadOp = VK_ATTACHMENT_LOAD_OP_LOAD, .storeOp = VK_ATTACHMENT_STORE_OP_STORE }, { .sType = VK_STRUCTURE_TYPE_RENDERING_ATTACHMENT_INFO, .imageView = hwv,
        .imageLayout = VK_IMAGE_LAYOUT_GENERAL, .loadOp = VK_ATTACHMENT_LOAD_OP_DONT_CARE, .storeOp = VK_ATTACHMENT_STORE_OP_STORE } };   // (load the output: outside the rectangle it keeps what it held)
    VkRenderingInfo ri = { .sType = VK_STRUCTURE_TYPE_RENDERING_INFO, .renderArea = { { 0, 0 }, { w, h } }, .layerCount = 1, .colorAttachmentCount = 2, .pColorAttachments = ca };
    if (rp) { uint32_t cf[8] = { (uint32_t)o->fmt, (uint32_t)HFMT }, aw[9] = { o->w, w }, ah[9] = { o->h, h }, al[9] = { 1, 1 }; nr_img *ax[9] = { o, hw_ };
        if (!nr_rp_begin_fb(cb, &ri, cf, 0, 1, ax, aw, ah, al, VK_SUBPASS_CONTENTS_INLINE, w, h)) { T.fails++; return 0; } }
    else nrv.vkCmdBeginRendering(cb, &ri);
    VkViewport v = { 0, 0, (float)w, (float)h, 0, 1 }; VkRect2D sc = { { 0, 0 }, { w, h } };
    nrv.vkCmdBindPipeline(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, p); nrv.vkCmdSetViewport(cb, 0, 1, &v); nrv.vkCmdSetScissor(cb, 0, 1, &sc);
    nrv.vkCmdBindDescriptorSets(cb, VK_PIPELINE_BIND_POINT_GRAPHICS, T.pl, 0, 1, &ds, 0, NULL);
    nrv.vkCmdPushConstants(cb, T.pl, VK_SHADER_STAGE_FRAGMENT_BIT, 0, sizeof pc, pc);
    nrv.vkCmdDraw(cb, 3, 1, 0, 0);
    if (rp) nr_rp_end(cb); else nrv.vkCmdEndRendering(cb);
    nr_pass_ts_end(cb, 1);
    nr_barrier_all(cb);   // (the game's next pass reads the output)
    T.cur ^= 1;
    if (T.runs++ < 4) NLOG("temporal upscaler: %dx%d (%ux%u image, format %d) -> %ux%u (format %d), jitter %.3f %.3f, motion-vector scale %g %g, depth %s", d->iw, d->ih, c->w, c->h, c->fmt,
                           w, h, o->fmt, d->jitter[0], d->jitter[1], d->mv[0], d->mv[1], (d->flags & 8) ? "inverted" : "near small");
    return 1;
}
