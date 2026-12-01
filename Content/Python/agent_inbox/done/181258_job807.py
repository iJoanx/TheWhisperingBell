import unreal, math
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump807.txt"
L = []
def d(a, b):
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (a.z - b.z) ** 2)
try:
    ws = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() == "BP_WallSpline_C"]
    bad = 0; total = 0
    for a in ws:
        boxes = list(a.get_editor_property("DoorBoxes")); tg = list(a.get_editor_property("DoorTargets"))
        if not boxes:
            continue
        origins = []
        for b in boxes:
            o, e, r = unreal.SystemLibrary.get_component_bounds(b) if b else (None, None, None)
            origins.append(o)
        line = []
        for i, t in enumerate(tg):
            total += 1
            if i >= len(origins) or origins[i] is None:
                line.append("%d:nobox" % i); bad += 1; continue
            near = sorted(range(len(origins)), key=lambda j: d(t.translation, origins[j]))[0]
            dd = d(t.translation, origins[near]); own = d(t.translation, origins[i])
            ok = near != i and dd < 600
            if not ok:
                bad += 1
            line.append("%d->near box %d (%.0f) own %.0f%s" % (i, near, dd, own, "" if ok else " BAD"))
        L.append("%s boxes=%d targets=%d: %s" % (a.get_actor_label(), len(boxes), len(tg), "; ".join(line)))
    L.append("TOTAL %d targets, %d suspicious" % (total, bad))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L)[:100000])
