// Houses VS VMisc
// inputs [Name("UV1"), Name("UV2"), Name("UV5"), Name("Pal"), Name("SetsPerWard"), Name("NumWards"), Name("ColourStride"), Name("MaskStride"), Name("Which")]
// VERTEX side of M_Houses_Master: Special1/2 code (tile index + 1 + 1000 * variant) and the house random 0..1024
float pk = floor((1.0 - UV2.y) + 0.5);
float oneTile = floor((pk + 0.5) / 100000.0);
return float2(pk - oneTile * 100000.0, floor((1.0 - UV5.y) * 1024.0 + 0.5));
