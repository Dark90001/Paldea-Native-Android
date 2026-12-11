#version 450
// Native renderer (nr_taau.c): a temporal upscaler standing in for DLSS in a Switch 2 program. The game renders its scene smaller with a sub-pixel jitter each
// frame and hands DLSS the colour, depth and motion vectors; this rebuilds the output at full size: the current frame sampled without its jitter (Catmull-Rom),
// the last output moved by the motion vectors (taken at the nearest depth around the pixel) and clipped to the current neighbourhood's colour range (YCoCg mean
// +- 1.25 sd), then blended. Output to the game's image and to the history image (16-bit float) in one pass.
layout(location = 0) in highp vec4 in_TEXCOORD0;   // 0..1 over the output rectangle (nr_sgsr.vert)
layout(location = 0) out vec4 o_color;
layout(location = 1) out vec4 o_hist;
layout(set = 0, binding = 0) uniform sampler2D s_color;
layout(set = 0, binding = 1) uniform sampler2D s_depth;
layout(set = 0, binding = 2) uniform sampler2D s_mv;
layout(set = 0, binding = 3) uniform sampler2D s_hist;
layout(push_constant) uniform PC {
    vec4 crect;   // the colour's input rectangle in its texture's 0..1 (x, y, w, h)
    vec4 isz;     // input size in pixels, and 1 / it
    vec4 jit;     // xy: where the jittered image holds an unjittered point, in input pixels (the jitter, its signs as DM_NR_TAAU_JSIGN); zw: motion-vector scale
    vec4 mrect;   // the depth / motion input rectangle in their textures' 0..1
    vec4 par;     // x: blend weight of the current frame, y: 1 = history reset, z: 1 = depth inverted (near = larger), w: 1 = no history at all (diagnosis)
} pc;

vec3 ycocg(vec3 c) { return vec3(dot(c, vec3(0.25, 0.5, 0.25)), dot(c, vec3(0.5, 0.0, -0.5)), dot(c, vec3(-0.25, 0.5, -0.25))); }
vec3 rgb(vec3 c) { return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
// input pixels -> texture 0..1, kept inside the input rectangle (the game's dynamic resolution draws into part of its images; the rest is old)
vec2 cuv(vec2 p) { return pc.crect.xy + clamp(p, vec2(0.5), pc.isz.xy - 0.5) * pc.isz.zw * pc.crect.zw; }
vec2 muv(vec2 p) { return pc.mrect.xy + clamp(p, vec2(0.5), pc.isz.xy - 0.5) * pc.isz.zw * pc.mrect.zw; }

void main() {
    vec2 t = in_TEXCOORD0.xy;
    vec2 ip = t * pc.isz.xy;          // this output pixel in input pixels, unjittered
    vec2 jp = ip + pc.jit.xy;         // the same point in the jittered input
    // current frame: Catmull-Rom through 5 bilinear taps
    vec2 tc = floor(jp - 0.5) + 0.5, f = jp - tc;
    vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f);
    vec2 w12 = w1 + w2, p0 = tc - 1.0, p3 = tc + 2.0, p12 = tc + w2 / w12;
    float a0 = w12.x * w0.y, a1 = w0.x * w12.y, a2 = w12.x * w12.y, a3 = w3.x * w12.y, a4 = w12.x * w3.y;
    vec4 cur = textureLod(s_color, cuv(vec2(p12.x, p0.y)), 0.0) * a0 + textureLod(s_color, cuv(vec2(p0.x, p12.y)), 0.0) * a1 + textureLod(s_color, cuv(p12), 0.0) * a2
             + textureLod(s_color, cuv(vec2(p3.x, p12.y)), 0.0) * a3 + textureLod(s_color, cuv(vec2(p12.x, p3.y)), 0.0) * a4;
    cur /= (a0 + a1 + a2 + a3 + a4);
    cur.rgb = max(cur.rgb, vec3(0.0));
    if (pc.par.w > 0.5) { o_color = cur; o_hist = vec4(cur.rgb, 1.0); return; }
    // neighbourhood (3 x 3 input pixels around the nearest) and the nearest depth in it
    vec2 ctr = floor(jp) + 0.5;
    vec3 m1 = vec3(0.0), m2 = vec3(0.0); float best = pc.par.z > 0.5 ? -1.0 : 2.0; vec2 bo = vec2(0.0);
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 p = ctr + vec2(x, y);
        vec3 c = ycocg(textureLod(s_color, cuv(p), 0.0).rgb); m1 += c; m2 += c * c;
        float d = textureLod(s_depth, muv(p), 0.0).r;
        if (pc.par.z > 0.5 ? d > best : d < best) { best = d; bo = vec2(x, y); }
    }
    m1 *= 1.0 / 9.0; vec3 sd = sqrt(max(m2 * (1.0 / 9.0) - m1 * m1, vec3(0.0)));
    vec3 lo = m1 - 1.25 * sd, hi = m1 + 1.25 * sd;
    // the last output, moved: motion vectors point from this frame to the last, in input pixels once scaled
    vec2 mv = textureLod(s_mv, muv(ctr + bo), 0.0).rg * pc.jit.zw;
    vec2 pt = t + mv * pc.isz.zw;
    float a = pc.par.x;
    if (pc.par.y > 0.5 || pt.x < 0.0 || pt.y < 0.0 || pt.x > 1.0 || pt.y > 1.0) a = 1.0;
    vec3 h = clamp(ycocg(textureLod(s_hist, pt, 0.0).rgb), lo, hi);
    vec3 r = rgb(mix(h, ycocg(cur.rgb), a));
    r = max(r, vec3(0.0));
    o_color = vec4(r, cur.a);
    o_hist = vec4(r, 1.0);
}
