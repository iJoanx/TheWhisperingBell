// Houses VS VTintR
// inputs [Name("UV1"), Name("UV2"), Name("UV5"), Name("Pal"), Name("SetsPerWard"), Name("NumWards"), Name("ColourStride"), Name("MaskStride"), Name("Which")]
// VERTEX side of M_Houses_Master: decodes the per-face / per-house values once per vertex.
// Which = 0: wall tint, w = colour slice + 512 * mask slice; 1: roof tint, w = class + 16 * one-tile + 32 * door column + 4096 * rows
float special = UV1.x;
float cls = 1.0 - UV1.y;
float rows = UV2.x;
float pk = floor((1.0 - UV2.y) + 0.5);
float oneTile = floor((pk + 0.5) / 100000.0);
float p2 = pk - oneTile * 100000.0;
// ward / set / random (UV channel 5: u = (ward + 1) + 16 * set, v = random; v comes in flipped)
float hCode = floor(UV5.x + 0.5);
float setRaw = floor(hCode / 16.0);
float wardPlus = hCode - setRaw * 16.0;
float hasWard = wardPlus > 0.5 ? 1.0 : 0.0;
float wi = max(wardPlus - 1.0, 0.0);
float setI = clamp(setRaw, 0.0, SetsPerWard - 1.0);
float Rand = 1.0 - UV5.y;
float blk = wi * SetsPerWard + setI;
if (Which < 0.5)
{
    float3 t = Pal.SampleLevel(PalSampler, float2(saturate(Rand), (wi * 2.0 + 0.5) / (NumWards * 2.0)), 0).rgb;
    return float4(lerp(float3(0.5, 0.5, 0.5), t, hasWard), blk * ColourStride + 512.0 * blk * MaskStride);
}
float3 t = Pal.SampleLevel(PalSampler, float2(saturate(Rand), (wi * 2.0 + 1.5) / (NumWards * 2.0)), 0).rgb;
return float4(lerp(float3(0.5, 0.5, 0.5), t, hasWard), floor(cls + 0.5) + 16.0 * oneTile + 32.0 * floor(special + 0.5) + 4096.0 * floor(rows + 0.5));
