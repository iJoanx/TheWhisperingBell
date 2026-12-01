import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump734.txt"
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
L = []
EXIT_EVENTS = """(event EventBeginPlay)

(event EventOnInteract (Player)
  (Transformation|SetActorLocation Player (Transformation|GetWorldLocation (Variables|Default|GetCapsule)) false true)
  (bind _aspawn (Utilities|Casting|CastToPawn Player))
  (if (Pawn|IsLocallyControlled _aspawn)
    (CallFunction|ApplySewerView false)))"""
try:
    pre = EXIT + ".BP_WB_Sewer_Exit:EventGraph."
    left = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre)]
    for n in left:
        T.call(T.BT, "delete_node", {"node": T.ref(n.get_path_name())})
    L.append("cleared %d leftover node(s)" % len(left))
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(EXIT, "EventGraph"), "code": EXIT_EVENTS})
    L.append("exit EventGraph written")
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for d in dles.get_all_data_layers():
        a = d.get_asset()
        if a and a.get_name() == "DL_Sewers":
            dles.set_data_layer_initial_runtime_state(d, unreal.DataLayerRuntimeState.ACTIVATED)
            L.append("DL_Sewers initial state -> %s" % d.get_editor_property("initial_runtime_state"))
    for bp in (ENTRY, EXIT):
        r = T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})
        L.append("compile %s: %s" % (bp.split("/")[-1], r))
    for bp, g in ((ENTRY, "ApplySewerView"), (EXIT, "EventGraph"), (EXIT, "ApplySewerView")):
        L.append("---- %s %s\n%s" % (bp.split("/")[-1], g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)})))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
