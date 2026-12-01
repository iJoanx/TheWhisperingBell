import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump623.txt", "w", encoding="utf-8").write("\n".join(out))
PIXEL = "\n// UE flips v when it imports an FBX (v_ue = 1 - v_blender). Undo that for the logic; textures are sampled\n// with the UE value (vUE) because it already matches UE's image orientation.\nfloat u = UV0.x;\nfloat vUE = UV0.y;\nfloat v = 1.0 - vUE;                                // Blender's v: floor(v) = floor row, etc.\n// per-face / per-house values, decoded ONCE per vertex (M_Houses_Master's vertex-side Custom nodes -> Vertex Interpolators),\n// packed as whole numbers (powers of two, so the unpacking is exact):\n//   VTintW = wall tint (0.5 grey = no ward), w = first colour slice + 512 * first mask slice\n//   VTintR = roof tint,                      w = face class + 16 * one-tile-wide + 32 * door column + 4096 * tile rows\n//   VMisc  = Special1/2 code, house random 0..1024\nfloat pkF = floor(VTintR.w + 0.5);\nfloat rows = floor(pkF / 4096.0);\nfloat pkR = pkF - rows * 4096.0;\nfloat special = floor(pkR / 32.0);                  // door column + 1 (UVSpecial.u), 0 = none\npkR -= special * 32.0;\nfloat oneTile = floor(pkR / 16.0);                  // 1 = the wall is only ONE tile wide\nfloat cls = pkR - oneTile * 16.0;                   // face class (stored in Blender as UV1.v)\n\nfloat isWall  = abs(cls - 1.0) < 0.5 ? 1.0 : 0.0;\nfloat isFound = abs(cls - 2.0) < 0.5 ? 1.0 : 0.0;\nfloat isAlt   = abs(cls - 3.0) < 0.5 ? 1.0 : 0.0;\nfloat isCTop  = abs(cls - 4.0) < 0.5 ? 1.0 : 0.0;\nfloat isChim  = abs(cls - 5.0) < 0.5 ? 1.0 : 0.0;\nfloat isCler  = abs(cls - 6.0) < 0.5 ? 1.0 : 0.0;\nfloat isMans  = abs(cls - 7.0) < 0.5 ? 1.0 : 0.0;\nfloat isGFlat = abs(cls - 8.0) < 0.5 ? 1.0 : 0.0;\nfloat isCGab  = abs(cls - 9.0) < 0.5 ? 1.0 : 0.0;\nfloat wallish = max(isWall, isAlt);\n\nfloat fl = floor(u);\nfloat fr = frac(u);\nfloat parity = fmod(fl, 2.0);                       // 1 = column 2 (mirrored)\n\nfloat pkS = floor(VTintW.w + 0.5);\nfloat mb = floor(pkS / 512.0);                      // first mask slice of this set\nfloat cb = pkS - mb * 512.0;                        // first colour slice of this set\n\n// wall images: mirrored in column 2 (also on the alternating gable ends).\n// A single tile (0..1) is pulled half a texel inwards (TexSize x TexSize slices) so the wrap sampler never blends in\n// the opposite edge: (x * (TexSize - 1) + 0.5) / TexSize\nfloat parW = parity * wallish;\nfloat2 uvm = float2(lerp(fr, 1.0 - fr, parW), 1.0 - frac(v));\nfloat2 qm = saturate(uvm) * 0.9999;\n    qm.x = lerp(qm.x, (saturate(uvm).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n\nfloat ground = (isWall > 0.5 && floor(v) < 0.5) ? 1.0 : 0.0;        // first floor of a wall\n\n// pick the slot and the sampling uv of this part (default = ordinary roof: Tiles)\nfloat slotI = 13.0;\nfloat2 qS = UV0;\nif (isCler > 0.5)                                                   // clerestory flat parts: TopFloor, plain uv\n    slotI = 2.0;\nelse if (isMans > 0.5)                                              // mansard flat top: Tiles\n    slotI = 13.0;\nelse if (isChim > 0.5 || isCTop > 0.5)                              // chimney: slot 14, ONE image in four quadrants\n{\n    // top-left quadrant = chimney top, bottom-left = chimney sides (v repeats up the side); the right half is free.\n    // Each quadrant is pulled 2 % inwards so the neighbouring quadrant never bleeds in.\n    float qe = 0.02;\n    float tx = saturate(u) * (1.0 - 2.0 * qe) + qe;\n    float ty = (isCTop > 0.5) ? saturate(v) : frac(v);              // v = Blender's v (up)\n    ty = saturate(ty) * (1.0 - 2.0 * qe) + qe;\n    qS = float2(0.5 * tx, (isCTop > 0.5) ? 0.5 * (1.0 - ty) : 1.0 - 0.5 * ty);\n    slotI = 14.0;                                                   // Chimney\n}\nelse if (isFound > 0.5)\n    slotI = 11.0;                                                   // Foundation\nelse if (isGFlat > 0.5)\n{\n    // the gable triangle spans u 0..2, apex on u = 1: left half = the image, right half = its mirror\n    float ug = u - 2.0 * floor(u * 0.5);\n    float gx = 1.0 - abs(1.0 - ug);\n    qS = saturate(float2(gx, vUE)) * 0.9999;\n    qS.x = lerp(qS.x, (saturate(float2(gx, vUE)).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n    slotI = 10.0;                                                   // GableFlat\n}\nelse if (isCGab > 0.5)\n{\n    qS = saturate(UV0) * 0.9999;\n    qS.x = lerp(qS.x, (saturate(UV0).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n    slotI = 9.0;                                                    // BarnRoof\n}\nelse if (wallish > 0.5)\n{\n    qS = qm;\n    if (ground > 0.5)\n        slotI = 0.0;                                                // BottomFloor\n    else if (oneTile > 0.5 && isWall > 0.5)\n        slotI = 3.0;                                                // TopFloorNarrow\n    else\n        slotI = 2.0;                                                // TopFloor\n}\n\n// ---- windows hidden behind a neighbouring house (walls only) ----\n// The wall has 18 slots along its length, 3 bits each = how many floors from the ground the neighbour in front of\n// that slot covers (0..7). Three 18-bit chunks (6 slots each): UV3.x = c0, UV3.y = c1, UV4.x = c2,\n// UV4.y = tiles on the wall (UV y comes in flipped)\nfloat c0 = floor(UV3.x + 0.5);\nfloat c1 = floor((1.0 - UV3.y) + 0.5);\nfloat c2 = floor(UV4.x + 0.5);\nfloat wn = max(floor((1.0 - UV4.y) + 0.5), 1.0);\nfloat hid = 0.0;\nfloat hidP = 0.0;     // the partner tile of the pair (columns 0|1, 2|3, ...) is hidden -> half windows next to it, see below\nif (HideWindows > 0.5 && isWall > 0.5)               // the decode only runs on wall tiles (roofs, foundations, chimneys skip it)\n{\n    float fv = floor(v);\n    // this tile and its partner: middle of the tile along the wall (0..1) -> 1/18 slot -> floors the neighbour covers (0..7)\n    float2 cen = (float2(fl, fl + ((parity < 0.5) ? 1.0 : -1.0)) + 0.5) / wn;\n    float2 slot = clamp(floor(cen * 18.0 - 0.02), 0.0, 17.0);   // the -0.02 keeps a slot edge from flipping\n    float2 chunk = floor(slot / 6.0);\n    float2 sl6 = slot - chunk * 6.0;\n    float2 cv = float2(chunk.x < 0.5 ? c0 : (chunk.x < 1.5 ? c1 : c2), chunk.y < 0.5 ? c0 : (chunk.y < 1.5 ? c1 : c2));\n    float2 cov = fmod(floor((cv + 0.5) / exp2(3.0 * sl6)), 8.0);\n    hid = (fv < cov.x - 0.5) ? 1.0 : 0.0;\n    // half windows next to a hidden tile: the green window is split across the seam of a tile pair; in image space its half\n    // always sits at the tile's x = 1 edge (column 2 of a pair is mirrored). Upper floors: the empty image over a strip of\n    // GreenStripWidth (whole texels) along that edge; ground floor: the whole tile.\n    float pcolOk = (cen.y > 0.0 && cen.y < 1.0) ? 1.0 : 0.0;\n    hidP = (hid < 0.5 && pcolOk > 0.5 && fv < cov.y - 0.5) ? 1.0 : 0.0;\n}\nif (hidP > 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5)) && (ground > 0.5 || floor(saturate(qm.x) * TexSize) >= TexSize - floor(GreenStripWidth * TexSize + 0.5)))\n{\n    qS = qm;\n    slotI = (ground > 0.5) ? 1.0 : ((oneTile > 0.5) ? 5.0 : 4.0);   // the empty version of this tile, only in the strip\n}\nif (hid > 0.5)\n{\n    qS = qm;\n    slotI = (ground > 0.5) ? 1.0 : ((oneTile > 0.5) ? 5.0 : 4.0);    // BottomFloorEmpty / TopFloorNarrowEmpty / TopFloorEmpty\n}\n\n// door tile: column index + 1 == UVSpecial.u; on walls it is the first floor, on the foundation the\n// tile row next to the ground (the top row: floor(v) + 1 == rows)\nfloat isSpec = (special > 0.5 && abs(fl + 1.0 - special) < 0.01) ? 1.0 : 0.0;\nfloat foundTop = (isFound > 0.5 && abs(floor(v) + 1.0 - rows) < 0.01) ? 1.0 : 0.0;\nfloat sGround = max(ground, foundTop);\nif (isSpec * sGround > 0.5 && hid < 0.5)       // an empty (hidden-window) tile always wins over the door\n{\n    float parS = parity * max(isWall, isFound);\n    float2 uvs = float2(lerp(fr, 1.0 - fr, parS), 1.0 - frac(v));\n    qS = saturate(uvs) * 0.9999;\n    qS.x = lerp(qS.x, (saturate(uvs).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n    slotI = (isFound > 0.5) ? 12.0 : 6.0;                           // FoundationStairs / Door\n}\n\n// Special1 / Special2: first floor of a wall only (the foundation is never changed). UVRows.y packs\n// tile index + 1 + 1000 * variant (variant 0..1); 0 = none. Not where the window is hidden.\nfloat p2 = floor(VMisc.x + 0.5);                    // Special1/2: tile index + 1 + 1000 * variant (decoded per vertex)\nfloat var2 = floor((p2 + 0.5) / 1000.0);\nfloat t2 = p2 - var2 * 1000.0;\nif (p2 > 0.5 && ground > 0.5 && hid < 0.5 && abs(fl + 1.0 - t2) < 0.01)\n{\n    float2 uv2 = float2(lerp(fr, 1.0 - fr, parity), 1.0 - frac(v));\n    qS = saturate(uv2) * 0.9999;\n    qS.x = lerp(qS.x, (saturate(uv2).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n    slotI = 7.0 + min(var2, 1.0);                                   // Special1 / Special2\n}\n\n// TopSpecial1 / TopSpecial2: any wall tile ABOVE the first floor, picked by a hash (no mesh data needed). Not on a one-tile-wide wall,\n// not where the window is hidden or half hidden. Every tile rolls for itself, so a column can get none, one or several. Never glows.\nif (isWall > 0.5 && floor(v) > 0.5 && oneTile < 0.5 && hid < 0.5 && hidP < 0.5 && TopSpecialChance > 0.0001)\n{\n    float RqT = floor(VMisc.y + 0.5);                               // the house's random number as a whole number 0..1024\n    float rowT = floor(v + 0.001);\n    float colT = floor(fl + 0.5);\n    float wallT = fmod(c0 + 17.0 * c2 + 101.0 * wn, 997.0);       // identifies the wall\n    float3 pT = frac(float3(RqT + 1031.0, colT + 5.0 * rowT + 37.0, wallT + 389.0) * float3(0.1031, 0.1030, 0.0973));\n    pT += dot(pT, pT.yxz + 33.33);\n    float hT = frac((pT.x + pT.y) * pT.z);                          // special tile here?\n    float3 pV = frac(float3(RqT + 2063.0, colT + 5.0 * rowT + 91.0, wallT + 613.0) * float3(0.1031, 0.1030, 0.0973));\n    pV += dot(pV, pV.yxz + 33.33);\n    float hV = frac((pV.x + pV.y) * pV.z);                          // which variant?\n    if (hT < TopSpecialChance)\n    {\n        float2 uvT = float2(lerp(fr, 1.0 - fr, parity), 1.0 - frac(v));\n        qS = saturate(uvT) * 0.9999;\n        qS.x = lerp(qS.x, (saturate(uvT).x * (TexSize - 1.0) + 0.5) / TexSize, EdgeInset);   // horizontal only\n        slotI = (hV < TopSpecial2Chance) ? 16.0 : 15.0;             // TopSpecial2 / TopSpecial1\n    }\n}\n\n// roof undersides (eaves): one flat colour, the centre of the Tiles image's bottom-left texel, so no texel edge runs through them\n// the FACE's own direction (from the screen-space change of the position), so smooth-shaded normals can't blur the edge;\n// flipped to the side of the shading normal so its sign is right\nfloat3 fN = normalize(cross(ddx(WPos), ddy(WPos)));\nfN = (dot(fN, Nrm) < 0.0) ? -fN : fN;\nif (abs(slotI - 13.0) < 0.5 && fN.z < -0.5)\n    qS = float2(0.5 / TexSize, (TexSize - 0.5) / TexSize);\n\n// the colour image, then the tint: masked slots (0..10 and the two top specials 15, 16) where the mask's blue is on, Tiles (13) as a whole\nfloat3 col = Arr.SampleLevel(ArrSampler, float3(qS, cb + slotI), 0).rgb;     // level 0: the arrays have no mips (pixel art). A plain Sample() is not allowed in the ray tracing hit shaders\nfloat amt = 0.0;\nfloat roofRow = 0.0;\nfloat3 amtRaw = float3(0.0, 0.0, 0.0);\nfloat maskSlot = (slotI < 10.5) ? slotI : ((slotI > 14.5) ? slotI - 4.0 : -1.0);     // slots 15, 16 -> mask slots 11, 12\nif (maskSlot > -0.5)\n{\n    amtRaw = MaskArr.SampleLevel(MaskArrSampler, float3(qS, mb + maskSlot), 0).rgb;     // the ONE mask read: blue = tint, red / green = the two windows\n    amt = amtRaw.b;\n}\nelse if (abs(slotI - 13.0) < 0.5)\n{\n    amt = 1.0;\n    roofRow = 1.0;\n}\nfloat3 tint = (roofRow > 0.5) ? VTintR.rgb : VTintW.rgb;     // looked up per vertex; 0.5 grey (= no change) when the house has no ward\n// OVERLAY blend of the tint over the painted colour (not multiply): dark parts get darker, light parts lighter, so the\n// painted detail survives; neutral grey (0.5) leaves the colour as it is\nfloat3 ovl = lerp(2.0 * col * tint, 1.0 - 2.0 * (1.0 - col) * (1.0 - tint), step(0.5, col));\ncol = lerp(col, ovl, saturate(amt * TintStrength));\n// roof gable: the mask's RED marks the parts that take the ROOF tint (the palette's roof row of this ward)\nif (abs(slotI - 10.0) < 0.5)\n{\n    float3 tintRoof = VTintR.rgb;\n    float3 ovlRoof = lerp(2.0 * col * tintRoof, 1.0 - 2.0 * (1.0 - col) * (1.0 - tintRoof), step(0.5, col));\n    col = lerp(col, ovlRoof, saturate(amtRaw.r * TintStrength));\n}\n// ---- lit windows: every window in the mask's GREEN channel is lit or dark, at random (see the levels below) ----\n// A window is made of TWO tile halves: column 2 of every pair is mirrored, so the tiles meet green-to-green (columns 0|1, 2|3, ...)\n// (the 255 window); both halves of it share one random decision (keyG below), so a window is\n// never half lit. The hash only uses whole numbers (rounded first), so every pixel of a window gets exactly the same answer:\n// no flicker from tiny interpolation differences in the house's random number.\nfloat winTile = ((isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))) || abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;   // BottomFloor / TopFloor / TopFloorNarrow / GableFlat (its 255 window sits on the apex, shared by both mirrored halves)\nfloat glow = 0.0;\nfloat litR = 0.0;\nfloat litG = 0.0;\nfloat dbgCol = 0.0;\nfloat dbgRow = 0.0;\nfloat gDbg = 0.0;                                                  // the window level as decided (0, 1/8 .. 7/8, 1 = 255)\nif ((Night > 0.001 || DebugView > 0.5) && winTile > 0.5)       // by day (Night = 0) the whole block is skipped\n{\n    float Rq   = floor(VMisc.y + 0.5);                             // the house's random number as a whole number 0..1024\n    float rowK = floor(v + 0.001);                                  // floor (row) of the tile\n    float colK = floor(fl + 0.5);                                   // column of the tile\n    float wallK = fmod(c0 + 17.0 * c2 + 101.0 * wn, 997.0);         // identifies the wall\n    // the 255 window sits on the seam inside a tile pair (columns 2k | 2k+1): both halves share key = floor(col / 2)\n    // WindowPairing = 0: every tile decides by itself\n    float keyG = (WindowPairing > 0.5) ? floor(colK * 0.5) : colK;\n    // Which window: the GREEN level of the mask.\n    //   255             = the window split across the seam of a tile pair: both halves share ONE decision (keyG, the pair)\n    //   32, 64, ... 224 = a window inside this tile: each level is its own window with its own decision\n    //   0               = no window\n    float gLvl = floor(amtRaw.g * 255.0 / 32.0 + 0.5);               // the mask array is nearest-filtered: amtRaw.g is the exact texel                  // 0 none, 1..7 single windows, 8 = 255 = the shared window\n    float isShared = gLvl > 7.5 ? 1.0 : 0.0;\n    float isSingle = (gLvl > 0.5 && gLvl < 7.5) ? 1.0 : 0.0;\n    float keyW = (isShared > 0.5) ? keyG : (colK * 8.0 + gLvl);\n    float seed = (isShared > 0.5) ? 517.0 : 1301.0;\n    float3 pW = frac(float3(Rq + seed, keyW + 3.0 * rowK + 211.0, wallK + 89.0) * float3(0.1031, 0.1030, 0.0973));\n    pW += dot(pW, pW.yxz + 33.33);\n    float hW = frac((pW.x + pW.y) * pW.z);\n    litG = isShared * step(hW, GreenChance);                       // GreenChance: how often the shared (seam) windows are lit\n    litR = isSingle * step(hW, RedChance);                         // RedChance:   how often the single windows are lit\n    dbgCol = colK;\n    dbgRow = rowK;\n    gDbg = gLvl / 8.0;\n    glow = saturate(max(litR, litG));\n}\n// DebugView (a material instance parameter, 0 = off): paints the base colour so the logic can be SEEN (set Night to 0 or 1, either works)\n//   1 = the mask as it is read: red = the red window, green = the green window, blue = the tint region\n//   2 = which windows are lit: a lit window shows its own green level, a dark one is dark blue; outside windows = grey\n//   4 = window ids: each green level its own colour (32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow); grey = not a window tile\n//   3 = tile layout: red = odd columns, green = odd floors, blue = position across the tile (a 0..1 ramp; shows where each tile starts)\nif (DebugView > 0.5)\n{\n    glow = 0.0;\n    if (DebugView < 1.5)\n        col = amtRaw;\n    else if (DebugView < 2.5)\n        col = (winTile > 0.5 && gDbg > 0.01) ? ((litR + litG > 0.5) ? float3(0.0, gDbg, 0.0) : float3(0.05, 0.05, 0.12)) : float3(0.15, 0.15, 0.15);\n    else if (DebugView < 3.5)\n        col = float3(fmod(floor(fl + 0.5), 2.0), fmod(floor(v + 0.001), 2.0), fr);\n    else\n    {\n        // one colour per window level: 32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow (shared)\n        float L = floor(gDbg * 8.0 + 0.5);\n        float3 c = float3(0.0, 0.0, 0.0);\n        if      (L == 1.0) c = float3(1.0, 0.0, 0.0);\n        else if (L == 2.0) c = float3(1.0, 0.5, 0.0);\n        else if (L == 3.0) c = float3(0.0, 0.3, 1.0);\n        else if (L == 4.0) c = float3(1.0, 0.0, 1.0);\n        else if (L == 5.0) c = float3(0.0, 1.0, 1.0);\n        else if (L == 6.0) c = float3(1.0, 1.0, 1.0);\n        else if (L == 7.0) c = float3(0.5, 0.0, 1.0);\n        else if (L == 8.0) c = float3(1.0, 1.0, 0.0);\n        col = (winTile > 0.5) ? c : float3(0.15, 0.15, 0.15);\n    }\n}\nreturn float4(col, glow);\n"
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Houses/M_Houses_Master')
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(mat)
    def graph():
        seen = {}; stack = []
        for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_METALLIC'):
            n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
            if n: stack.append(n)
        while stack:
            e = stack.pop()
            if e.get_name() in seen: continue
            seen[e.get_name()] = e
            stack += [x for x in lib.get_inputs_for_material_expression(mat, e) if x]
        return seen
    G = graph()
    def pname(e):
        try: return str(e.get_editor_property('parameter_name'))
        except Exception: return ''
    def desc(e):
        try: return str(e.get_editor_property('description'))
        except Exception: return ''
    byp = {pname(e): e for e in G.values() if pname(e)}
    px = [e for e in G.values() if desc(e) == 'HouseTiles'][0]
    # ---- 1. pixel Custom node: new code + three new inputs, every old connection kept
    old_names = [str(i.get_editor_property('input_name')) for i in px.get_editor_property('inputs')]
    old_src = dict(zip(old_names, lib.get_inputs_for_material_expression(mat, px)))
    log("pixel inputs before: %s" % {k: (v.get_name() if v else None) for k, v in old_src.items()})
    new_names = old_names + [n for n in ('TexSize', 'TopSpecialChance', 'TopSpecial2Chance') if n not in old_names]
    ins = []
    for n in new_names:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    px.set_editor_property('inputs', ins)
    px.set_editor_property('code', PIXEL)
    for n, src in old_src.items():
        if src: lib.connect_material_expressions(src, "", px, n)
    # ---- 2. new parameters
    def scalar(name, val, group):
        e = byp.get(name)
        if not e:
            e = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, 0, 0)
            e.set_editor_property('parameter_name', name); byp[name] = e
        e.set_editor_property('default_value', val); e.set_editor_property('group', group)
        return e
    tex = 64
    try:
        tex = int(unreal.load_asset('/Game/Houses/HouseArray').get_editor_property('source_textures')[0].blueprint_get_size_x()) or 64
    except Exception as ex: log("tex size read failed, using 64: %s" % ex)
    lib.connect_material_expressions(scalar('TexSize', float(tex), 'Tiles'), "", px, 'TexSize')
    lib.connect_material_expressions(scalar('TopSpecialChance', 0.15, 'Special tiles'), "", px, 'TopSpecialChance')
    lib.connect_material_expressions(scalar('TopSpecial2Chance', 0.5, 'Special tiles'), "", px, 'TopSpecial2Chance')
    scalar('ColourStride', 17.0, 'Tiles'); scalar('MaskStride', 13.0, 'Tiles')
    for n in ('GreenStripWidth',): 
        if n in byp: byp[n].set_editor_property('group', 'Window lighting')
    log("TexSize=%d, ColourStride 17, MaskStride 13" % tex)
    # ---- 3. tidy layout
    G = graph()
    byp = {pname(e): e for e in G.values() if pname(e)}
    def cls(e): return e.get_class().get_name().replace('MaterialExpression', '')
    pos = {}
    def put(e, x, y):
        if e: pos[e.get_name()] = (e, x, y)
    for e in G.values():
        if cls(e) == 'TextureCoordinate':
            put(e, -3200, -2000 + 120 * int(e.get_editor_property('coordinate_index')))
    for i, n in enumerate(('HouseArray', 'MaskArray', 'WardPalette')): put(byp.get(n), -3200, -1150 + 200 * i)
    for i, n in enumerate(('SetsPerWard', 'NumWards', 'ColourStride', 'MaskStride')): put(byp.get(n), -3200, -450 + 110 * i)
    vs = {desc(e): e for e in G.values() if desc(e).startswith('Houses VS')}
    for i, d in enumerate(('Houses VS VTintW', 'Houses VS VTintR', 'Houses VS VMisc')):
        e = vs.get(d)
        if not e: continue
        y = -2000 + 600 * i
        put(e, -2600, y)
        for x in lib.get_inputs_for_material_expression(mat, e):
            if x and cls(x) == 'Constant': put(x, -2800, y + 380)
        for itp in [v for v in G.values() if cls(v) == 'VertexInterpolator' and e in lib.get_inputs_for_material_expression(mat, v)]:
            put(itp, -2150, y)
    pxp = ['TintStrength', 'TexSize', 'GreenStripWidth', 'RedChance', 'GreenChance', 'TopSpecialChance', 'TopSpecial2Chance', 'DebugView']
    for i, n in enumerate(pxp): put(byp.get(n), -2150, -150 + 110 * i)
    for i, n in enumerate(('HideWindows', 'EdgeInset', 'WindowPairing', 'DebugViews')):
        e = byp.get(n)
        if not e: continue
        y = 800 + 220 * i
        put(e, -2150, y)
        for k, x in enumerate([x for x in lib.get_inputs_for_material_expression(mat, e) if x and cls(x) == 'Constant']): put(x, -2400, y + 80 * k)
    for e in G.values():
        if cls(e) == 'WorldPosition': put(e, -2150, 1750)
        if cls(e) == 'VertexNormalWS': put(e, -2150, 1870)
    # night chain
    put(byp.get('NightElevationStart'), -2900, 2150); put(byp.get('NightElevationEnd'), -2900, 2260)
    for e in G.values():
        c = cls(e)
        if c == 'CollectionParameter': put(e, -2900, 2370)
        elif c == 'SmoothStep': put(e, -2550, 2250)
        elif c == 'OneMinus': put(e, -2350, 2250)
        elif c == 'Reroute': put(e, -1500, 2250)
    put(px, -1400, -300)
    masks = [e for e in G.values() if cls(e) == 'ComponentMask']
    for e in masks:
        rgb = bool(e.get_editor_property('r'))
        put(e, -700, -300 if rgb else 400)
    put(byp.get('SnowReceive'), -700, -150)
    for e in G.values():
        if cls(e) == 'MaterialFunctionCall': put(e, -400, -300)
    put(byp.get('WindowGlowColor'), -700, 550); put(byp.get('WindowGlowStrength'), -450, 550)
    mul = sorted([e for e in G.values() if cls(e) == 'Multiply'], key=lambda e: e.get_name())
    for i, e in enumerate(mul): put(e, -450 + 200 * i, 400)
    for n, (e, x, y) in pos.items():
        e.set_editor_property('material_expression_editor_x', x); e.set_editor_property('material_expression_editor_y', y)
    left = [n for n in G if n not in pos]
    log("placed %d of %d nodes; not placed: %s" % (len(pos), len(G), left))
    # ---- 4. comment boxes (old ones removed)
    gone = 0
    for i in range(300):
        c = unreal.find_object(mat, "MaterialExpressionComment_%d" % i)
        if c:
            lib.delete_material_expression(mat, c); gone += 1
    log("old comments removed: %d" % gone)
    def comment(text, x, y, w, h, col):
        c = lib.create_material_expression(mat, unreal.MaterialExpressionComment, x, y)
        c.set_editor_property('text', text); c.set_editor_property('size_x', w); c.set_editor_property('size_y', h)
        c.set_editor_property('comment_color', unreal.LinearColor(*col))
    comment("MESH UVs  (0 tiles, 1 class/door, 2 rows/special, 3-4 hidden windows, 5 ward/set/random)", -3240, -2080, 330, 820, (0.2, 0.3, 0.45, 1))
    comment("TEXTURES  (HouseArray colour sRGB on, MaskArray sRGB off, WardPalette tints)", -3240, -1220, 330, 640, (0.25, 0.4, 0.25, 1))
    comment("ARRAY LAYOUT  (set = ward x SetsPerWard + set;  17 colour / 13 mask slices per set)", -3240, -520, 330, 520, (0.45, 0.35, 0.2, 1))
    comment("VERTEX SIDE  (decoded once per vertex: wall tint + slices, roof tint + face code, specials + random)", -2840, -2080, 950, 1820, (0.3, 0.3, 0.5, 1))
    comment("PIXEL PARAMETERS  (tint, texel size, windows, top-floor specials, debug)", -2190, -220, 330, 960, (0.5, 0.45, 0.15, 1))
    comment("STATIC SWITCHES  (compiled in or out)", -2440, 740, 580, 920, (0.35, 0.25, 0.45, 1))
    comment("FACE DIRECTION  (eave undersides)", -2190, 1690, 330, 300, (0.25, 0.25, 0.25, 1))
    comment("NIGHT  (MPC_Date.Elevation -> 0 day .. 1 night; drives window glow)", -2940, 2080, 1600, 420, (0.15, 0.2, 0.45, 1))
    comment("HOUSE TILES  (picks image + mask slice, tints by ward palette, hidden / special tiles, lit windows)", -1440, -380, 560, 760, (0.4, 0.25, 0.45, 1))
    comment("BASE COLOUR  (+ snow)", -740, -380, 600, 400, (0.2, 0.3, 0.45, 1))
    comment("WINDOW GLOW -> EMISSIVE  (glow x colour x strength x night)", -740, 330, 900, 380, (0.5, 0.45, 0.15, 1))
    lib.recompile_material(mat)
    names_now = [str(i.get_editor_property('input_name')) for i in px.get_editor_property('inputs')]
    src_now = lib.get_inputs_for_material_expression(mat, px)
    missing = [n for n, s in zip(names_now, src_now) if not s]
    log("pixel inputs now: %d, unconnected: %s" % (len(names_now), missing))
    # ---- 5. material instances overriding the strides
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in [x for x in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'MaterialInstanceConstant')) if str(x.package_path).startswith('/Game/Houses')]:
        mi = unreal.load_asset(str(a.package_name))
        try:
            par = mi.get_editor_property('parent')
            if not par or par.get_path_name() != mat.get_path_name(): continue
            ov = {str(s.get_editor_property('parameter_info').get_editor_property('name')): s.get_editor_property('parameter_value') for s in mi.get_editor_property('scalar_parameter_values')}
            log("instance %s overrides: %s" % (a.package_name, {k: v for k, v in ov.items() if k in ('ColourStride', 'MaskStride', 'TexSize')} or 'none of the strides'))
        except Exception as ex: log("instance %s: %s" % (a.package_name, ex))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2500:])
