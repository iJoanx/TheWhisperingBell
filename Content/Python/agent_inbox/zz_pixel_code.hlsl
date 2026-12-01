
// UE flips v when it imports an FBX (v_ue = 1 - v_blender). Undo that for the logic; textures are sampled
// with the UE value (vUE) because it already matches UE's image orientation.
float u = UV0.x;
float vUE = UV0.y;
float v = 1.0 - vUE;                                // Blender's v: floor(v) = floor row, etc.
// per-face / per-house values, decoded ONCE per vertex (M_Houses_Master's vertex-side Custom nodes -> Vertex Interpolators),
// packed as whole numbers (powers of two, so the unpacking is exact):
//   VTintW = wall tint (0.5 grey = no ward), w = first colour slice + 512 * first mask slice
//   VTintR = roof tint,                      w = face class + 16 * one-tile-wide + 32 * door column + 4096 * tile rows
//   VMisc  = Special1/2 code, house random 0..1024
float pkF = floor(VTintR.w + 0.5);
float rows = floor(pkF / 4096.0);
float pkR = pkF - rows * 4096.0;
float special = floor(pkR / 32.0);                  // door column + 1 (UVSpecial.u), 0 = none
pkR -= special * 32.0;
float oneTile = floor(pkR / 16.0);                  // 1 = the wall is only ONE tile wide
float cls = pkR - oneTile * 16.0;                   // face class (stored in Blender as UV1.v)

float isWall  = abs(cls - 1.0) < 0.5 ? 1.0 : 0.0;
float isFound = abs(cls - 2.0) < 0.5 ? 1.0 : 0.0;
float isAlt   = abs(cls - 3.0) < 0.5 ? 1.0 : 0.0;
float isCTop  = abs(cls - 4.0) < 0.5 ? 1.0 : 0.0;
float isChim  = abs(cls - 5.0) < 0.5 ? 1.0 : 0.0;
float isCler  = abs(cls - 6.0) < 0.5 ? 1.0 : 0.0;
float isMans  = abs(cls - 7.0) < 0.5 ? 1.0 : 0.0;
float isGFlat = abs(cls - 8.0) < 0.5 ? 1.0 : 0.0;
float isCGab  = abs(cls - 9.0) < 0.5 ? 1.0 : 0.0;
float wallish = max(isWall, isAlt);

float fl = floor(u);
float fr = frac(u);
float parity = fmod(fl, 2.0);                       // 1 = column 2 (mirrored)

float pkS = floor(VTintW.w + 0.5);
float mb = floor(pkS / 512.0);                      // first mask slice of this set
float cb = pkS - mb * 512.0;                        // first colour slice of this set

// wall images: mirrored in column 2 (also on the alternating gable ends).
// A single tile (0..1) is pulled half a texel inwards (TexSize x TexSize slices) so the wrap sampler never blends in
// the opposite edge: (x * (TexSize - 1) + 0.5) / TexSize
float parW = parity * wallish;
float2 uvm = float2(lerp(fr, 1.0 - fr, parW), 1.0 - frac(v));
float2 qm = saturate(uvm) * 0.9999;
    qm.x = lerp(qm.x, (saturate(uvm).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only

float ground = (isWall > 0.5 && floor(v) < 0.5) ? 1.0 : 0.0;        // first floor of a wall

// pick the slot and the sampling uv of this part (default = ordinary roof: Tiles)
float slotI = 13.0;
float2 qS = UV0 * RoofUVScale;                                  // RoofUVScale (material parameter): < 1 = bigger roof tiles = lower pixel density
if (isCler > 0.5)                                                   // clerestory flat parts: TopFloor, plain uv
    slotI = 2.0;
else if (isMans > 0.5)                                              // mansard flat top: Tiles
    slotI = 13.0;
else if (isChim > 0.5 || isCTop > 0.5)                              // chimney: slot 14, ONE image in four quadrants
{
    // top-left quadrant = chimney top, bottom-left = chimney sides (v repeats up the side); the right half is free.
    // Each quadrant is pulled 2 % inwards so the neighbouring quadrant never bleeds in.
    float qe = 0.02;
    float tx = saturate(u) * (1.0 - 2.0 * qe) + qe;
    float ty = (isCTop > 0.5) ? saturate(v) : frac(v);              // v = Blender's v (up)
    ty = saturate(ty) * (1.0 - 2.0 * qe) + qe;
    qS = float2(0.5 * tx, (isCTop > 0.5) ? 0.5 * (1.0 - ty) : 1.0 - 0.5 * ty);
    slotI = 14.0;                                                   // Chimney
}
else if (isFound > 0.5)
    slotI = 11.0;                                                   // Foundation
else if (isGFlat > 0.5)
{
    // the gable triangle spans u 0..2, apex on u = 1: left half = the image, right half = its mirror
    float ug = u - 2.0 * floor(u * 0.5);
    float gx = 1.0 - abs(1.0 - ug);
    qS = saturate(float2(gx, vUE)) * 0.9999;
    qS.x = lerp(qS.x, (saturate(float2(gx, vUE)).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only
    slotI = 10.0;                                                   // GableFlat
}
else if (isCGab > 0.5)
{
    qS = saturate(UV0) * 0.9999;
    qS.x = lerp(qS.x, (saturate(UV0).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only
    slotI = 9.0;                                                    // BarnRoof
}
else if (wallish > 0.5)
{
    qS = qm;
    if (ground > 0.5)
        slotI = 0.0;                                                // BottomFloor
    else if (oneTile > 0.5 && isWall > 0.5)
        slotI = 3.0;                                                // TopFloorNarrow
    else
        slotI = 2.0;                                                // TopFloor
}

// ---- windows hidden behind a neighbouring house (walls only) ----
// The wall has 18 slots along its length, 3 bits each = how many floors from the ground the neighbour in front of
// that slot covers (0..7). Three 18-bit chunks (6 slots each): UV3.x = c0, UV3.y = c1, UV4.x = c2,
// UV4.y = tiles on the wall (UV y comes in flipped)
float c0 = floor(UV3.x + 0.5);
float c1 = floor((1.0 - UV3.y) + 0.5);
float c2 = floor(UV4.x + 0.5);
float wn = max(floor((1.0 - UV4.y) + 0.5), 1.0);
float hid = 0.0;
float hidP = 0.0;     // the partner tile of the pair (columns 0|1, 2|3, ...) is hidden -> half windows next to it, see below
if (HideWindows > 0.5 && isWall > 0.5)               // the decode only runs on wall tiles (roofs, foundations, chimneys skip it)
{
    float fv = floor(v);
    // this tile and its partner: middle of the tile along the wall (0..1) -> 1/18 slot -> floors the neighbour covers (0..7)
    float2 cen = (float2(fl, fl + ((parity < 0.5) ? 1.0 : -1.0)) + 0.5) / wn;
    float2 slot = clamp(floor(cen * 18.0 - 0.02), 0.0, 17.0);   // the -0.02 keeps a slot edge from flipping
    float2 chunk = floor(slot / 6.0);
    float2 sl6 = slot - chunk * 6.0;
    float2 cv = float2(chunk.x < 0.5 ? c0 : (chunk.x < 1.5 ? c1 : c2), chunk.y < 0.5 ? c0 : (chunk.y < 1.5 ? c1 : c2));
    float2 cov = fmod(floor((cv + 0.5) / exp2(3.0 * sl6)), 8.0);
    hid = (fv < cov.x - 0.5) ? 1.0 : 0.0;
    // half windows next to a hidden tile: the green window is split across the seam of a tile pair; in image space its half
    // always sits at the tile's x = 1 edge (column 2 of a pair is mirrored). Upper floors: the empty image over a strip of
    // GreenStripWidth (whole texels) along that edge; ground floor: the whole tile.
    float pcolOk = (cen.y > 0.0 && cen.y < 1.0) ? 1.0 : 0.0;
    hidP = (hid < 0.5 && pcolOk > 0.5 && fv < cov.y - 0.5) ? 1.0 : 0.0;
}
if (hidP > 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5)) && (ground > 0.5 || floor(saturate(qm.x) * TexSize) >= TexSize - floor(GreenStripWidth * TexSize + 0.5)))
{
    qS = qm;
    slotI = (ground > 0.5) ? 1.0 : ((oneTile > 0.5) ? 5.0 : 4.0);   // the empty version of this tile, only in the strip
}
if (hid > 0.5)
{
    qS = qm;
    slotI = (ground > 0.5) ? 1.0 : ((oneTile > 0.5) ? 5.0 : 4.0);    // BottomFloorEmpty / TopFloorNarrowEmpty / TopFloorEmpty
}

// door tile: column index + 1 == UVSpecial.u; on walls it is the first floor, on the foundation the
// tile row next to the ground (the top row: floor(v) + 1 == rows)
float isSpec = (special > 0.5 && abs(fl + 1.0 - special) < 0.01) ? 1.0 : 0.0;
float foundTop = (isFound > 0.5 && abs(floor(v) + 1.0 - rows) < 0.01) ? 1.0 : 0.0;
float sGround = max(ground, foundTop);
if (isSpec * sGround > 0.5 && hid < 0.5)       // an empty (hidden-window) tile always wins over the door
{
    float parS = parity * max(isWall, isFound);
    float2 uvs = float2(lerp(fr, 1.0 - fr, parS), 1.0 - frac(v));
    qS = saturate(uvs) * 0.9999;
    qS.x = lerp(qS.x, (saturate(uvs).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only
    slotI = (isFound > 0.5) ? 12.0 : 6.0;                           // FoundationStairs / Door
}

// Special1 / Special2: first floor of a wall only (the foundation is never changed). UVRows.y packs
// tile index + 1 + 1000 * variant (variant 0..1); 0 = none. Not where the window is hidden.
float p2 = floor(VMisc.x + 0.5);                    // Special1/2: tile index + 1 + 1000 * variant (decoded per vertex)
float var2 = floor((p2 + 0.5) / 1000.0);
float t2 = p2 - var2 * 1000.0;
if (p2 > 0.5 && ground > 0.5 && hid < 0.5 && abs(fl + 1.0 - t2) < 0.01)
{
    float2 uv2 = float2(lerp(fr, 1.0 - fr, parity), 1.0 - frac(v));
    qS = saturate(uv2) * 0.9999;
    qS.x = lerp(qS.x, (saturate(uv2).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only
    slotI = 7.0 + min(var2, 1.0);                                   // Special1 / Special2
}

// TopSpecial1 / TopSpecial2: any wall tile ABOVE the first floor, picked by a hash (no mesh data needed). Not on a one-tile-wide wall,
// not where the window is hidden or half hidden. Every tile rolls for itself, so a column can get none, one or several. Never glows.
if (isWall > 0.5 && floor(v) > 0.5 && oneTile < 0.5 && hid < 0.5 && hidP < 0.5 && TopSpecialChance > 0.0001)
{
    float RqT = floor(VMisc.y + 0.5);                               // the house's random number as a whole number 0..1024
    float rowT = floor(v + 0.001);
    float colT = floor(fl + 0.5);
    float wallT = fmod(c0 + 17.0 * c2 + 101.0 * wn, 997.0);       // identifies the wall
    float3 pT = frac(float3(RqT + 1031.0, colT + 5.0 * rowT + 37.0, wallT + 389.0) * float3(0.1031, 0.1030, 0.0973));
    pT += dot(pT, pT.yxz + 33.33);
    float hT = frac((pT.x + pT.y) * pT.z);                          // special tile here?
    float3 pV = frac(float3(RqT + 2063.0, colT + 5.0 * rowT + 91.0, wallT + 613.0) * float3(0.1031, 0.1030, 0.0973));
    pV += dot(pV, pV.yxz + 33.33);
    float hV = frac((pV.x + pV.y) * pV.z);                          // which variant?
    if (hT < TopSpecialChance)
    {
        float2 uvT = float2(lerp(fr, 1.0 - fr, parity), 1.0 - frac(v));
        qS = saturate(uvT) * 0.9999;
        qS.x = lerp(qS.x, (saturate(uvT).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only
        slotI = (hV < TopSpecial2Chance) ? 16.0 : 15.0;             // TopSpecial2 / TopSpecial1
    }
}

// roof undersides (eaves): one flat colour, the centre of the Tiles image's bottom-left texel, so no texel edge runs through them
// the FACE's own direction (from the screen-space change of the position), so smooth-shaded normals can't blur the edge;
// flipped to the side of the shading normal so its sign is right
float3 fN = normalize(cross(ddx(WPos), ddy(WPos)));
fN = (dot(fN, Nrm) < 0.0) ? -fN : fN;
if (abs(slotI - 13.0) < 0.5 && fN.z < -0.5)
    qS = float2(0.5 / TexSize, (TexSize - 0.5) / TexSize);

// the colour image, then the tint: masked slots (0..10 and the two top specials 15, 16) where the mask's blue is on, Tiles (13) as a whole
float3 col = Arr.SampleLevel(ArrSampler, float3(qS, cb + slotI), 0).rgb;     // level 0: the arrays have no mips (pixel art). A plain Sample() is not allowed in the ray tracing hit shaders
float amt = 0.0;
float roofRow = 0.0;
float3 amtRaw = float3(0.0, 0.0, 0.0);
float maskSlot = (slotI < 10.5) ? slotI : ((slotI > 14.5) ? slotI - 4.0 : -1.0);     // slots 15, 16 -> mask slots 11, 12
if (maskSlot > -0.5)
{
    amtRaw = MaskArr.SampleLevel(MaskArrSampler, float3(qS, mb + maskSlot), 0).rgb;     // the ONE mask read: blue = tint, red / green = the two windows
    amt = amtRaw.b;
}
else if (abs(slotI - 13.0) < 0.5)
{
    amt = 1.0;
    roofRow = 1.0;
}
float3 tint = (roofRow > 0.5) ? VTintR.rgb : VTintW.rgb;     // looked up per vertex; 0.5 grey (= no change) when the house has no ward
// OVERLAY blend of the tint over the painted colour (not multiply): dark parts get darker, light parts lighter, so the
// painted detail survives; neutral grey (0.5) leaves the colour as it is
float3 ovl = lerp(2.0 * col * tint, 1.0 - 2.0 * (1.0 - col) * (1.0 - tint), step(0.5, col));
col = lerp(col, ovl, saturate(amt * TintStrength));
// roof gable: the mask's RED marks the parts that take the ROOF tint (the palette's roof row of this ward)
if (abs(slotI - 10.0) < 0.5)
{
    float3 tintRoof = VTintR.rgb;
    float3 ovlRoof = lerp(2.0 * col * tintRoof, 1.0 - 2.0 * (1.0 - col) * (1.0 - tintRoof), step(0.5, col));
    col = lerp(col, ovlRoof, saturate(amtRaw.r * TintStrength));
}
// ---- lit windows: every window in the mask's GREEN channel is lit or dark, at random (see the levels below) ----
// A window is made of TWO tile halves: column 2 of every pair is mirrored, so the tiles meet green-to-green (columns 0|1, 2|3, ...)
// (the 255 window); both halves of it share one random decision (keyG below), so a window is
// never half lit. The hash only uses whole numbers (rounded first), so every pixel of a window gets exactly the same answer:
// no flicker from tiny interpolation differences in the house's random number.
float winTile = ((isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))) || abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;   // BottomFloor / TopFloor / TopFloorNarrow / GableFlat (its 255 window sits on the apex, shared by both mirrored halves)
float glow = 0.0;
float litR = 0.0;
float litG = 0.0;
float dbgCol = 0.0;
float dbgRow = 0.0;
float gDbg = 0.0;                                                  // the window level as decided (0, 1/8 .. 7/8, 1 = 255)
if ((Night > 0.001 || DebugView > 0.5) && winTile > 0.5)       // by day (Night = 0) the whole block is skipped
{
    float Rq   = floor(VMisc.y + 0.5);                             // the house's random number as a whole number 0..1024
    float rowK = floor(v + 0.001);                                  // floor (row) of the tile
    float colK = floor(fl + 0.5);                                   // column of the tile
    float wallK = fmod(c0 + 17.0 * c2 + 101.0 * wn, 997.0);         // identifies the wall
    // the 255 window sits on the seam inside a tile pair (columns 2k | 2k+1): both halves share key = floor(col / 2)
    // WindowPairing = 0: every tile decides by itself
    float keyG = (WindowPairing > 0.5) ? floor(colK * 0.5) : colK;
    // Which window: the GREEN level of the mask.
    //   255             = the window split across the seam of a tile pair: both halves share ONE decision (keyG, the pair)
    //   32, 64, ... 224 = a window inside this tile: each level is its own window with its own decision
    //   0               = no window
    float gLvl = floor(amtRaw.g * 255.0 / 32.0 + 0.5);               // the mask array is nearest-filtered: amtRaw.g is the exact texel                  // 0 none, 1..7 single windows, 8 = 255 = the shared window
    float isShared = gLvl > 7.5 ? 1.0 : 0.0;
    float isSingle = (gLvl > 0.5 && gLvl < 7.5) ? 1.0 : 0.0;
    float keyW = (isShared > 0.5) ? keyG : (colK * 8.0 + gLvl);
    float seed = (isShared > 0.5) ? 517.0 : 1301.0;
    float3 pW = frac(float3(Rq + seed, keyW + 3.0 * rowK + 211.0, wallK + 89.0) * float3(0.1031, 0.1030, 0.0973));
    pW += dot(pW, pW.yxz + 33.33);
    float hW = frac((pW.x + pW.y) * pW.z);
    litG = isShared * step(hW, GreenChance);                       // GreenChance: how often the shared (seam) windows are lit
    litR = isSingle * step(hW, RedChance);                         // RedChance:   how often the single windows are lit
    dbgCol = colK;
    dbgRow = rowK;
    gDbg = gLvl / 8.0;
    glow = saturate(max(litR, litG));
}
// DebugView (a material instance parameter, 0 = off): paints the base colour so the logic can be SEEN (set Night to 0 or 1, either works)
//   1 = the mask as it is read: red = the red window, green = the green window, blue = the tint region
//   2 = which windows are lit: a lit window shows its own green level, a dark one is dark blue; outside windows = grey
//   4 = window ids: each green level its own colour (32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow); grey = not a window tile
//   3 = tile layout: red = odd columns, green = odd floors, blue = position across the tile (a 0..1 ramp; shows where each tile starts)
if (DebugView > 0.5)
{
    glow = 0.0;
    if (DebugView < 1.5)
        col = amtRaw;
    else if (DebugView < 2.5)
        col = (winTile > 0.5 && gDbg > 0.01) ? ((litR + litG > 0.5) ? float3(0.0, gDbg, 0.0) : float3(0.05, 0.05, 0.12)) : float3(0.15, 0.15, 0.15);
    else if (DebugView < 3.5)
        col = float3(fmod(floor(fl + 0.5), 2.0), fmod(floor(v + 0.001), 2.0), fr);
    else
    {
        // one colour per window level: 32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow (shared)
        float L = floor(gDbg * 8.0 + 0.5);
        float3 c = float3(0.0, 0.0, 0.0);
        if      (L == 1.0) c = float3(1.0, 0.0, 0.0);
        else if (L == 2.0) c = float3(1.0, 0.5, 0.0);
        else if (L == 3.0) c = float3(0.0, 0.3, 1.0);
        else if (L == 4.0) c = float3(1.0, 0.0, 1.0);
        else if (L == 5.0) c = float3(0.0, 1.0, 1.0);
        else if (L == 6.0) c = float3(1.0, 1.0, 1.0);
        else if (L == 7.0) c = float3(0.5, 0.0, 1.0);
        else if (L == 8.0) c = float3(1.0, 1.0, 0.0);
        col = (winTile > 0.5) ? c : float3(0.15, 0.15, 0.15);
    }
}
return float4(col, glow);


//////

// VERTEX side of M_Houses_Master: Special1/2 code (tile index + 1 + 1000 * variant) and the house random 0..1024
float pk = floor((1.0 - UV2.y) + 0.5);
float oneTile = floor((pk + 0.5) / 100000.0);
return float2(pk - oneTile * 100000.0, floor((1.0 - UV5.y) * 1024.0 + 0.5));


//////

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


//////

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
