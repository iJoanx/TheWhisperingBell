import unreal, os, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump809.txt"
L = []
WS = "/Game/Walls/BP_WallSpline"
try:
    bp = unreal.load_asset(WS)
    fn = getattr(unreal.BlueprintEditorLibrary, "set_blueprint_variable_instance_editable", None)
    L.append("has fn %s" % bool(fn))
    if fn:
        fn(bp, "DoorCenters", True)
    T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(WS + ".BP_WallSpline")})
    n_act = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() != "BP_WallSpline_C":
            continue
        cs = [unreal.SystemLibrary.get_component_bounds(b)[0] for b in a.get_editor_property("DoorBoxes")]
        a.modify()
        a.set_editor_property("DoorCenters", cs)
        n_act += 1
    L.append("baked DoorCenters on %d walls" % n_act)
    # where do the walls / TowerDoors come from?
    hits = []
    for root in (r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python", r"C:\Users\Admin\Documents\Blender"):
        for dp, dn, fns in os.walk(root):
            if "agent_inbox" in dp:
                continue
            for f in fns:
                if f.endswith(".py"):
                    p = os.path.join(dp, f)
                    try:
                        t = open(p, encoding="utf-8", errors="ignore").read()
                    except Exception:
                        continue
                    if "TowerDoors" in t or "DoorTargets" in t or "DoorBoxes" in t:
                        hits.append(p)
    L.append("generator scripts: %s" % hits)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
