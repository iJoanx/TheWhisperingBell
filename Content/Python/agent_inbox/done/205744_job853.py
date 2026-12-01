import unreal
import twbt2 as T
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump853.txt"
L = []
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
try:
    # 1) entrances no longer reset the view when they stream in
    g = unreal.load_object(None, T.graph(ENTRY, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if ni.type_id == "AddEvent|EventBeginPlay" or ni.type_id.endswith("EventBeginPlay"):
            then = [p for p in ni.output_pins if p.type_id == "Exec"][0]
            for c in list(then.connected_pins):
                BT_.delete_node(c.node)
                L.append("removed BeginPlay call %s" % c.node.get_name())
    T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(ENTRY + ".BP_WB_Sewer_Entry")})
    L.append("entry %s" % unreal.load_asset(ENTRY).get_editor_property("status"))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(ENTRY, "EventGraph")})[:300])
    # 2) the game starts outside: sewers start Loaded (hidden), the surface layers Activated
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for path, st in (("/Game/Houses/DataLayers/DL_Sewers", unreal.DataLayerRuntimeState.LOADED),):
        asset = unreal.load_asset(path)
        inst = dles.get_data_layer_instance(asset)
        if inst:
            inst.modify()
            inst.set_editor_property("initial_runtime_state", st)
            L.append("%s initial state -> %s" % (path, inst.get_editor_property("initial_runtime_state")))
        else:
            L.append("no instance for %s" % path)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
