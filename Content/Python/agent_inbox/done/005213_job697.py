import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump697.txt"
WARDS = ["Sea", "North", "Castle", "Trades", "South", "Dock", "CODD", "Field"]
COL = ["BottomFloor", "BottomFloorEmpty", "TopFloor", "TopFloorNarrow", "TopFloorEmpty", "TopFloorNarrowEmpty", "Door",
       "Special1", "Special2", "BarnRoof", "GableFlat", "Foundation", "FoundationStairs", "Tiles", "Chimney",
       "TopSpecial1", "TopSpecial2"]
MSK = COL[:11] + ["TopSpecial1", "TopSpecial2"]
L = []
try:
    for name, slots in (("HouseArray", COL), ("MaskArray", MSK)):
        srcs = unreal.load_asset("/Game/Houses/" + name).get_editor_property("source_textures")
        bad = 0
        for i, t in enumerate(srcs):
            blk, k = divmod(i, len(slots))
            w, s = divmod(blk, 4)
            want_folder = "Atlas_%s_%02d" % (WARDS[w], s + 1)
            want = ("T_" if name == "HouseArray" else "T_Mask_") + slots[k]
            folder = t.get_path_name().split("/")[-2] if t else None
            nm = t.get_name() if t else None
            if folder != want_folder or nm != want:
                bad += 1
                if bad <= 40:
                    L.append("%s[%d] block %d slot %d: has %s/%s, expected %s/%s" % (name, i, blk, k, folder, nm, want_folder, want))
        L.append("%s: %d slices, %d out of place" % (name, len(srcs), bad))
    # source images of the 4th set of every ward vs the 1st (are the files the same content?)
    for w in WARDS:
        for slot in ("Tiles", "TopFloor", "BarnRoof"):
            a = unreal.load_asset("/Game/Houses/Source/Atlas_%s_04/T_%s" % (w, slot))
            L.append("  %s_04 T_%s src=%s" % (w, slot, a.get_editor_property("asset_import_data").get_first_filename().split("textures/")[-1] if a else None))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
