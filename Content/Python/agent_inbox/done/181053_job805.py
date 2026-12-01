import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump805.txt"
L = []
def f(v):
    return "(%.0f,%.0f,%.0f)" % (v.x, v.y, v.z)
try:
    ws = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name().startswith(("BP_WallSpline", "BP_DoorPair"))]
    L.append("count %d" % len(ws))
    for a in ws[:12]:
        L.append("== %s (%s) loc=%s rot=%s" % (a.get_actor_label(), a.get_class().get_name(), f(a.get_actor_location()), a.get_actor_rotation()))
        for p in ("DoorTargets", "DoorRotations", "DoorBoxes", "BestDoor", "NoWall"):
            try:
                v = a.get_editor_property(p)
                if p == "DoorTargets":
                    L.append("  %s[%d]: %s" % (p, len(v), [(f(t.translation), round(t.rotation.rotator().yaw)) for t in v][:12]))
                elif p == "DoorBoxes":
                    L.append("  %s[%d]: %s" % (p, len(v), [(b.get_name() if b else None, f(b.get_world_location()) if b else None) for b in v][:12]))
                else:
                    L.append("  %s: %s" % (p, str(list(v) if hasattr(v, "__len__") else v)[:300]))
            except Exception as e:
                L.append("  %s err %s" % (p, e))
        comps = [c for c in a.get_components_by_class(unreal.BoxComponent)]
        L.append("  boxes in actor: %d %s" % (len(comps), [(c.get_name(), f(c.get_world_location())) for c in comps][:8]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:100000])
