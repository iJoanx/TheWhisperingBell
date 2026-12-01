import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump808.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bak808_WallSpline_UseDoorNet.txt"
L = []
WS = "/Game/Walls/BP_WallSpline"
WSR = T.ref(WS + ".BP_WallSpline")
try:
    open(BAK, "w", encoding="utf-8").write(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(WS, "UseDoorNet")}))
    if "DoorCenters" not in str(T.call(T.BT, "list_variables", {"blueprint": WSR})):
        T.call(T.BT, "add_variable", {"blueprint": WSR, "name": "DoorCenters", "type_name": "Vector", "container_type": "ARRAY"})
    T.call(T.BT, "compile_blueprint", {"blueprint": WSR})
    B._BlueprintCache._graph_node_types.clear(); B._BlueprintCache._macros.clear()
    g = T.graph(WS, "UseDoorNet")
    getc = [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "DoorCenters", "context_pins": []}) if "Get" in t and t.startswith("Variables")][0]
    code = """(fn UseDoorNet (Player)
  (bind loc (Transformation|GetActorLocation Player))
  (bind islocal (Pawn|IsLocallyControlled (Utilities|Casting|CastToPawn Player)))
  (if (or (Networking|HasAuthority Player) islocal)
    (Variables|Doors|SetBestDoor -1)
    (Variables|Doors|SetBestDist 800.0)
    (for i (range (Utilities|Array|Length (%(gc)s)))
      (bind dd (Math|Vector|Distance(Vector) loc (Utilities|Array|Get(acopy) (%(gc)s) i)))
      (if (< dd (Variables|Doors|GetBestDist))
        (Variables|Doors|SetBestDist dd)
        (Variables|Doors|SetBestDoor i)))
    (if (>= (Variables|Doors|GetBestDoor) 0)
      (bind t (Utilities|Array|Get(acopy) (Variables|Doors|GetDoorTargets) (Variables|Doors|GetBestDoor)))
      (Transformation|Teleport Player (.location t) (.rotation t))
      (if islocal
        (Pawn|SetControlRotation (Pawn|GetController (Utilities|Casting|CastToPawn Player)) (.rotation t))))))""" % {"gc": getc}
    gobj = unreal.load_object(None, g["refPath"])
    for n in BT_.find_nodes(gobj):
        if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT_.delete_node(n)
    try:
        T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code})
        L.append("UseDoorNet rewritten")
    except Exception as e:
        L.append("write failed, restoring: %s" % str(e)[:800])
        for n in BT_.find_nodes(gobj):
            if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
                BT_.delete_node(n)
        T.call(T.BT, "write_graph_dsl", {"graph": g, "code": open(BAK, encoding="utf-8").read()})
        raise
    T.call(T.BT, "compile_blueprint", {"blueprint": WSR})
    L.append("status %s" % unreal.load_asset(WS).get_editor_property("status"))
    # bake the door centres on every placed wall (from the editor bounds of each door box)
    n_act = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() != "BP_WallSpline_C":
            continue
        boxes = list(a.get_editor_property("DoorBoxes"))
        cs = []
        for b in boxes:
            o, e, r = unreal.SystemLibrary.get_component_bounds(b)
            cs.append(o)
        a.modify()
        a.set_editor_property("DoorCenters", cs)
        n_act += 1
    L.append("baked DoorCenters on %d walls" % n_act)
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": g}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
