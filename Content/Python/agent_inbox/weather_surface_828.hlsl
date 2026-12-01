// Weather surface. Style (MPC SnowStyle): 0 = drift patches with soft faded edges, 1 = chunky PS1 drifts, 2 = normal blend (hardness + height)
// CoverageMask (per material, 0-1) = how steep a surface can still hold snow.
//   1.0 -> roofs: snow on everything except near-vertical faces (up to ~80 deg)
//   0.6 -> grass: full up to ~50 deg
//   0.4 -> mountain: full up to ~40 deg
//   0   -> no snow
// Rain (MPC Wetness): everything exposed darkens a little, and wet patches (same drift pattern as the
// snow, same chunky/soft style) spread and join as the wetness builds up, darkening the colour underneath.
float s = saturate(Snow);
float wt = saturate(Wet);
float cov = saturate(Mask);
float rcv = saturate(Receive) * (1.0 - step(0.5, Indoor));
float chunky = step(0.5, Style) * step(Style, 1.5);
// drift noise: patches that grow and join as snow / wetness builds up
// Off (MPC SnowPatchOffset) shifts the pattern: the WeatherManager picks a new one each time snow starts on bare ground
float n = 0.5;
if (Style <= 1.5 || wt > 0.001)
{
    float2 p = WPos.xy + Off.xy;
    float2 g = lerp(p, floor(p / 40.0) * 40.0, chunky);
    n = 0.0;
    float w = 0.0;
    float sc = 1.0 / 700.0;
    float amp = 1.0;
    for (int o = 0; o < 2; o++)
    {
        float2 q = g * sc + o * 17.31;
        float2 i = floor(q);
        float2 f = frac(q);
        f = f * f * (3.0 - 2.0 * f);
        // corner hash without sin(), so BP_FootprintComponent (SnowPatchAt) can compute the same patches on the CPU
        float hv[4];
        for (int k = 0; k < 4; k++)
        {
            float2 c = i + float2(k % 2, k / 2);
            // exact integer hash (mod 289 permutation): every step stays a whole number below 2^24, so the GPU and BP_FootprintComponent.CellHash
            // always agree, and two neighbouring cells always get the same value for their shared corner (the old float hash could flip there)
            float2 cm = c - floor((c + 0.5) / 289.0) * 289.0;
            float ha = (cm.x * 34.0 + 1.0) * cm.x;
            ha = ha - floor((ha + 0.5) / 289.0) * 289.0;
            float hb = ha + cm.y;
            hb = (hb * 34.0 + 1.0) * hb;
            hb = hb - floor((hb + 0.5) / 289.0) * 289.0;
            hv[k] = hb / 289.0;
        }
        n += amp * lerp(lerp(hv[0], hv[1], f.x), lerp(hv[2], hv[3], f.x), f.y);
        w += amp;
        sc *= 3.1;
        amp *= 0.45;
    }
    n /= w;
}
float m = 0.0;
if (Style > 1.5)
{
    float s2 = s * cov;
    m = saturate((PN.z + N.z - (2.0 - s2 * 2.0)) * Hard);
}
else
{
    float edge = lerp(0.1, 0.0001, chunky);
    float cover = s * 1.5 - 0.15;
    float patch = smoothstep(n - edge, n + edge, cover);
    // steepness limit: roofs (cov 1) keep snow almost to vertical, lower masks hold it only on gentler slopes
    float thr = lerp(0.85, 0.15, cov * cov);
    float soft = lerp(0.1, 0.0001, chunky);
    float slope = smoothstep(thr - soft, thr + soft, N.z);
    m = patch * slope * step(0.001, cov);
}
m *= rcv * step(0.001, s);
m *= step(Water, WPos.z);  // no snow below the sea surface (MPC WaterLevel)

// rain: a light overall darkening plus wet patches (strongest on faces looking up, still there on walls)
float wedge = lerp(0.08, 0.0001, chunky);
float wpatch = smoothstep(n - wedge, n + wedge, wt * 1.6 - 0.3) * step(0.001, wt);
float up = saturate(N.z * 0.5 + 0.5);
float dark = lerp(1.0, 0.85, wt) * lerp(1.0, 0.55, wpatch * lerp(0.6, 1.0, up));
float3 col = Col * lerp(1.0, dark, rcv * (1.0 - m));
return lerp(col, SnowCol.rgb, m);
