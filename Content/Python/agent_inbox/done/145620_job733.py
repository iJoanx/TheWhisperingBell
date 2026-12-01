import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump733.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bak733_%s.txt"
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
L = []

LAYERS = ["DL_Mountain", "DL_Sky", "DL_Sea", "DL_Walls"]
layer_dsl = "\n".join(
    """  (bind l_%d (DataLayers|GetDataLayerInstanceFromAsset :self mgr :InDataLayerAsset "/Game/Houses/DataLayers/%s.%s"))
  (if InSewer
    (DataLayers|SetDataLayerInstanceRuntimeState :self mgr :InDataLayerInstance l_%d :InState "Loaded" :bInIsRecursive false)
    (else
      (DataLayers|SetDataLayerInstanceRuntimeState :self mgr :InDataLayerInstance l_%d :InState "Activated" :bInIsRecursive false)))"""
    % (i, n, n, i, i) for i, n in enumerate(LAYERS))

APPLY = """(fn ApplySewerView (InSewer)
  (bind _outactors (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sewers"))
  (for _array_element _outactors
    (Rendering|SetActorHiddenInGame _array_element (not InSewer)))
  (bind _outactors_1 (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sky"))
  (for _array_element_1 _outactors_1
    (bind _asbp_day_night_cycle (Utilities|Casting|CastToBP_DayNightCycle _array_element_1)
      (:then
        (for _array_element_2 (Actor|GetComponentsByClass _asbp_day_night_cycle "/Script/Engine.SceneComponent")
          (Rendering|SetVisibility _array_element_2 (not InSewer)))
        (for _array_element_3 (Actor|GetComponentsByClass _asbp_day_night_cycle "/Script/Engine.VolumetricCloudComponent")
          (Rendering|SetVisibility _array_element_3)))
      (:CastFailed
        (Rendering|SetActorHiddenInGame _array_element_1 InSewer))))
  (bind _outactors_2 (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sea"))
  (for _array_element_4 _outactors_2
    (Rendering|SetActorHiddenInGame _array_element_4 InSewer)
    (Collision|SetActorEnableCollision _array_element_4 (not InSewer)))
  (bind _outactors_3 (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Walls"))
  (for _array_element_5 _outactors_3
    (Rendering|SetActorHiddenInGame _array_element_5 InSewer)
    (Collision|SetActorEnableCollision _array_element_5 (not InSewer)))
  (bind mgr (WorldPartition|GetDataLayerManager))
%s
  (bind _returnvalue (Actor|GetActorOfClass "/Game/Weather/BP_WeatherManager.BP_WeatherManager_C"))
  (Utilities|IsValid _returnvalue
    (:"Is Valid"
      (Class|BPWeatherManager|SetWeatherPaused _returnvalue InSewer))))""" % layer_dsl

EXIT_EVENTS = """(event EventBeginPlay)

(event EventOnInteract (Player)
  (Transformation|SetActorLocation Player (Transformation|GetWorldLocation (Variables|Default|GetCapsule)) false true)
  (if (Pawn|IsLocallyControlled (Variables|Actor|GetInstigator Player))
    (CallFunction|ApplySewerView false)))"""


def nodes_of(bp, gname):
    pre = "%s.%s:%s." % (bp, bp.split("/")[-1], gname)
    return [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre)]


def clear_graph(bp, gname, keep_entry=True):
    gone = 0
    for n in nodes_of(bp, gname):
        cls = n.get_class().get_name()
        if keep_entry and cls in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            continue
        T.call(T.BT, "delete_node", {"node": T.ref(n.get_path_name())})
        gone += 1
    return gone


try:
    # backups of what is there now
    for bp, g in ((ENTRY, "ApplySewerView"), (EXIT, "EventGraph")):
        try:
            open(BAK % (bp.split("/")[-1] + "_" + g), "w", encoding="utf-8").write(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)}))
        except Exception as e:
            L.append("backup %s %s: %s" % (bp, g, e))

    # 1) entry: rebuild ApplySewerView (same name + param, so its two callers keep working)
    L.append("entry: deleted %d old node(s)" % clear_graph(ENTRY, "ApplySewerView"))
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(ENTRY, "ApplySewerView"), "code": APPLY})
    L.append("entry: ApplySewerView written")

    # 2) exit: same function, and OnInteract calls it with false
    exr = T.ref(EXIT + ".BP_WB_Sewer_Exit")
    if "ApplySewerView" not in str(T.call(T.BT, "list_graphs", {"blueprint": exr})):
        T.call(T.BT, "add_function_graph", {"blueprint": exr, "graph_name": "ApplySewerView"})
        T.call(T.BT, "add_function_param", {"graph": T.graph(EXIT, "ApplySewerView"), "param_name": "InSewer",
                                            "param_type": "bool", "input_param": True})
    else:
        clear_graph(EXIT, "ApplySewerView")
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(EXIT, "ApplySewerView"), "code": APPLY})
    L.append("exit: ApplySewerView written")
    L.append("exit: deleted %d old EventGraph node(s)" % clear_graph(EXIT, "EventGraph", keep_entry=False))
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(EXIT, "EventGraph"), "code": EXIT_EVENTS})
    L.append("exit: EventGraph written")

    # 3) DL_Sewers stays activated (the sewer actors are shown / hidden by tag, so their collision is always there)
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for d in dles.get_all_data_layers():
        a = d.get_asset()
        if a and a.get_name() == "DL_Sewers":
            dles.set_data_layer_initial_runtime_state(d, unreal.DataLayerRuntimeState.ACTIVATED)
            L.append("DL_Sewers initial state -> %s" % d.get_editor_property("initial_runtime_state"))

    for bp in (ENTRY, EXIT):
        r = T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})
        L.append("compile %s: %s" % (bp.split("/")[-1], r))
    for bp, g in ((ENTRY, "ApplySewerView"), (EXIT, "ApplySewerView"), (EXIT, "EventGraph")):
        L.append("---- %s %s\n%s" % (bp.split("/")[-1], g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)})))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
