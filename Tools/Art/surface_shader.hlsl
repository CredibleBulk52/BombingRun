// M_BRSurface custom node. World-aligned (no UV dependency): every Induction block, slab and custom mesh
// gets consistent texel density whatever its scale. Main output: base colour. Extra outputs: NormalWS,
// Rough, Metal, AO. The material uses world-space normals (TangentSpaceNormal off).
//
// Layers, from architectural scale down to player scale:
//   macro     - low-frequency tone and roughness drift over tens of metres (breaks large flat planes)
//   panels    - cast-in-place pour / cladding plate grid on walls: per-panel tone, recessed joints, tie holes
//   slabs     - floor slab grid: per-slab tone, saw-cut joints
//   texture   - the material's own photo texture, anti-tiled (second rotated sample blended by noise)
//   detail    - fine detail normal at close range
#define SG(t, uv, gx, gy) Texture2DSampleGrad(t, t##Sampler, uv, gx, gy)

struct BRF
{
    float h31(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
    float h21(float2 p) { float3 q = frac(float3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return frac((q.x + q.y) * q.z); }
    float vn(float3 x)
    {
        float3 i = floor(x); float3 f = frac(x); f = f * f * (3.0 - 2.0 * f);
        float a = lerp(h31(i), h31(i + float3(1, 0, 0)), f.x);
        float b = lerp(h31(i + float3(0, 1, 0)), h31(i + float3(1, 1, 0)), f.x);
        float c = lerp(h31(i + float3(0, 0, 1)), h31(i + float3(1, 0, 1)), f.x);
        float d = lerp(h31(i + float3(0, 1, 1)), h31(i + float3(1, 1, 1)), f.x);
        return lerp(lerp(a, b, f.y), lerp(c, d, f.y), f.z);
    }
    float fbm(float3 x) { return 0.55 * vn(x) + 0.3 * vn(x * 2.07 + 7.13) + 0.15 * vn(x * 4.31 + 3.71); }
    float2 rot(float2 v, float a) { float s = sin(a), c = cos(a); return float2(c * v.x - s * v.y, s * v.x + c * v.y); }
    float3 un(float4 s) { float2 xy = s.xy * 2.0 - 1.0; return float3(xy, sqrt(saturate(1.0 - dot(xy, xy)))); }
    float ch(float4 v, float i) { return i < -0.5 ? 1.0 : (i < 0.5 ? v.r : (i < 1.5 ? v.g : (i < 2.5 ? v.b : v.a))); }
};
BRF F;

float3 N = normalize(WN);
float3 P = WP;
float3 dPx = ddx(P), dPy = ddy(P);
// projection is chosen from the true face direction, so boxes with averaged vertex normals don't crease along triangle edges
float3 Nf = cross(dPy, dPx);
Nf = (dot(Nf, Nf) > 1e-12) ? normalize(Nf) : N;
Nf *= sign(dot(Nf, N) + 1e-5);
float3 NP = normalize(lerp(N, Nf, FaceProj));
float3 w = pow(abs(NP), 24.0); w /= (w.x + w.y + w.z + 1e-5);   // near-hard axis pick: the pack textures carry painted seams, so a soft blend on oblique faces shows two crossing seam sets
float floorW = (NP.z > 0.0) ? smoothstep(TopThreshold - 0.08, TopThreshold + 0.08, NP.z) : 0.0;
float mAT = smoothstep(0.3, 0.7, F.vn(P / max(WallTile * 1.7, 1.0) + 5.3)) * AntiTile;
float macroA = F.fbm(P / max(MacroScale, 1.0));
float macroB = F.fbm(P / max(MacroScale * 0.27, 1.0) + 19.7);

float3 col = 0; float3 nW = 0; float rough = 0; float metal = 0; float ao = 0;

[unroll] for (int k = 0; k < 3; k++)
{
    float wk = (k == 0) ? w.x : ((k == 1) ? w.y : w.z);
    [branch] if (wk > 0.015)
    {
        float2 uv; float3 T; float3 B; float depth;
        if (k == 0)      { uv = float2(P.y, P.z); T = float3(0, 1, 0); B = float3(0, 0, 1); depth = P.x; }
        else if (k == 1) { uv = float2(P.x, P.z); T = float3(1, 0, 0); B = float3(0, 0, 1); depth = P.y; }
        else             { uv = float2(P.x, P.y); T = float3(1, 0, 0); B = float3(0, 1, 0); depth = P.z; }
        float fw = (k == 2) ? floorW : 0.0;
        float2 iuv = float2(uv.x, -uv.y);            // image up = +B
        float2 gx = (k == 0) ? float2(dPx.y, -dPx.z) : ((k == 1) ? float2(dPx.x, -dPx.z) : float2(dPx.x, -dPx.y));
        float2 gy = (k == 0) ? float2(dPy.y, -dPy.z) : ((k == 1) ? float2(dPy.x, -dPy.z) : float2(dPy.x, -dPy.y));

        float4 cA = 0, nA = 0, rA = 0, cF = 0, nF = 0, rF = 0;
        float3 tnA = float3(0, 0, 1), tnF = float3(0, 0, 1);
        [branch] if (fw < 0.999)
        {
            float2 a1 = iuv / WallTile, a2 = F.rot(iuv, 0.73) / (WallTile * 1.37) + 0.41;
            float2 x1 = gx / WallTile, y1 = gy / WallTile, x2 = F.rot(gx, 0.73) / (WallTile * 1.37), y2 = F.rot(gy, 0.73) / (WallTile * 1.37);
            cA = lerp(SG(WallColor, a1, x1, y1), SG(WallColor, a2, x2, y2), mAT);
            rA = lerp(SG(WallORM, a1, x1, y1), SG(WallORM, a2, x2, y2), mAT);
            float3 t1 = F.un(SG(WallNormal, a1, x1, y1)), t2 = F.un(SG(WallNormal, a2, x2, y2));
            t2.xy = F.rot(t2.xy, -0.73);
            tnA = normalize(lerp(t1, t2, mAT));
        }
        [branch] if (fw > 0.001)
        {
            float2 b1 = iuv / FloorTile, b2 = F.rot(iuv, 1.31) / (FloorTile * 1.41) + 0.23;
            float2 x1 = gx / FloorTile, y1 = gy / FloorTile, x2 = F.rot(gx, 1.31) / (FloorTile * 1.41), y2 = F.rot(gy, 1.31) / (FloorTile * 1.41);
            cF = lerp(SG(FloorColor, b1, x1, y1), SG(FloorColor, b2, x2, y2), mAT);
            rF = lerp(SG(FloorORM, b1, x1, y1), SG(FloorORM, b2, x2, y2), mAT);
            float3 t1 = F.un(SG(FloorNormal, b1, x1, y1)), t2 = F.un(SG(FloorNormal, b2, x2, y2));
            t2.xy = F.rot(t2.xy, -1.31);
            tnF = normalize(lerp(t1, t2, mAT));
        }
        float4 c = lerp(cA, cF, fw);
        float4 r = lerp(rA, rF, fw);
        r = pow(max(r, 1e-4), ORMGamma);             // pack ORM maps saved as sRGB need re-encoding
        float3 tn = normalize(lerp(tnA, tnF, fw));
        tn.y *= GreenSign;
        tn.xy *= NormalStrength;

        // detail normal, player scale
        float dT = max(DetailTile, 1.0);
        float3 dn = F.un(SG(DetailNormal, iuv / dT, gx / dT, gy / dT));
        tn.xy += dn.xy * DetailStrength;

        // architectural grid: wall panels or floor slabs
        float isSlab = step(0.5, fw);
        float2 cellSize = lerp(float2(PanelW, PanelH), float2(SlabW, SlabH), isSlab);
        float jw = lerp(JointW, SlabJointW, isSlab) * 0.5;
        float tone = 1.0, grooveDark = 0.0, grooveRough = 0.0;
        // the grid only belongs on faces that square up to this projection: sloped faces get none
        float axk = (k == 0) ? abs(NP.x) : ((k == 1) ? abs(NP.y) : abs(NP.z));
        float gk = smoothstep(0.985, 0.997, axk);
        [branch] if (cellSize.x > 1.0 && cellSize.y > 1.0 && gk > 0.0)
        {
            float2 q = uv / cellSize;
            float2 cell = floor(q);
            float2 pq = (frac(q) - 0.5) * cellSize;
            float2 dE = cellSize * 0.5 - abs(pq);           // distance to the panel edge, cm
            float g = max(1.0 - smoothstep(jw, jw + 0.8, dE.x), 1.0 - smoothstep(jw, jw + 0.8, dE.y));
            float bev = jw * 1.5 + 0.6;
            float2 sl = step(jw, dE) * step(dE, jw + bev) * saturate(1.0 - (dE - jw) / bev);
            tn.xy += sign(pq) * sl * JointDepth * gk;
            float h = F.h21(cell + float2(k * 17.31, floor(depth / 37.0) * 3.17));
            float var = lerp(PanelVar, SlabVar, isSlab);
            tone = 1.0 + var * (h - 0.5) * 2.0 * gk;
            grooveDark = g * gk;
            grooveRough = g * gk;
            // tie holes (walls only)
            [branch] if (isSlab < 0.5 && TieSpacing > 1.0)
            {
                float2 tq = (frac((pq + cellSize * 0.5 - TieSpacing * 0.5) / TieSpacing) - 0.5) * TieSpacing;
                float dt = length(tq);
                float edgeOK = step(TieSpacing * 0.35, min(dE.x, dE.y));
                float hole = (1.0 - smoothstep(TieRadius, TieRadius + 0.7, dt)) * edgeOK;
                float rim = (dt > TieRadius && dt < TieRadius + 1.2) ? 1.0 : 0.0;
                tn.xy += normalize(tq + 1e-4) * rim * edgeOK * JointDepth * 0.6 * gk;
                grooveDark = max(grooveDark, hole * 0.8 * gk);
            }
        }

        float3 tint = lerp(WallTint, FloorTint, fw);
        float3 base = c.rgb * tint * tone * (1.0 - JointDark * grooveDark);
        float rr = saturate(F.ch(r, ChRough) * RoughMul + RoughAdd + JointRough * grooveRough);
        float mm = saturate(F.ch(r, ChMetal) * MetalMul);
        float oo = lerp(1.0, F.ch(r, ChAO), AOAmount);

        float3 Tt = normalize(T - N * dot(T, N));
        float3 Bt = normalize(B - N * dot(B, N));
        float3 wn = normalize(Tt * tn.x + Bt * tn.y + N * max(tn.z, 0.05));

        col += base * wk; rough += rr * wk; metal += mm * wk; ao += oo * wk; nW += wn * wk;
    }
}
float wsum = max(w.x * step(0.015, w.x) + w.y * step(0.015, w.y) + w.z * step(0.015, w.z), 1e-4);
col /= wsum; rough /= wsum; metal /= wsum; ao /= wsum;
col *= 1.0 + MacroAmount * (macroA - 0.5) * 2.0;
rough = saturate(rough + RoughVar * (macroB - 0.5) * 2.0);
NormalWS = normalize(nW + N * 1e-3);
Rough = rough;
Metal = metal;
AO = ao;
return max(col, 0.0);
