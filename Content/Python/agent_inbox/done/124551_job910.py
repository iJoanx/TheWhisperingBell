import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump910.txt"
L = []
WO = "/Game/Menus/WB_Options"
SG = "/Game/Menus/SG_TWBSettings"
GMS = ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Maps/Menus/BP_MainMenuGmamemode"]
SLOT = "TWBSettings2"
MIX = "/Game/Sounds/Classes/SMix_Settings.SMix_Settings"
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
def gnodes(bp, g):
    return list(BT_.find_nodes(unreal.load_object(None, T.graph(bp, g)["refPath"])))
def clear_fn(bp, g):
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT_.delete_node(n)
def clear_bodies(bp, g):
    k = 0
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_Event", "K2Node_ComponentBoundEvent"):
            BT_.delete_node(n); k += 1
    return k

HORSE = "/Game/Level/WhisperingBell/Blueprints/Horse/BP_Horse"
try:
    bp = unreal.load_asset(HORSE)
    BEL = unreal.BlueprintEditorLibrary
    if "Rider" not in str(T.call(T.BT, "list_variables", {"blueprint": bpref(HORSE)})):
        try:
            pt = BEL.get_object_reference_type(unreal.Character.static_class())
            L.append("add Rider: %s" % BEL.add_member_variable(bp, "Rider", pt))
        except Exception as e: L.append("add Rider err %s" % e)
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(HORSE)})
    L.append("vars: %s" % T.call(T.BT, "list_variables", {"blueprint": bpref(HORSE)}))
    try:
        d = T.call(T.BT, "get_graph_dsl_docs", {})
        open(OUT.replace("dump910", "dsl_docs"), "w", encoding="utf-8").write(str(d))
        L.append("docs saved %d chars" % len(str(d)))
    except Exception as e: L.append("docs err %s" % e)
    g = T.graph(HORSE, "EventGraph")
    for flt in ("Components|Animation|", "SetPlayRate", "Math|Float|Clamp", "MakeRotator", "BreakRotator", "Math|Vector|MakeVector", "GetCharacterMovement", "NavMovement|IsFalling", "GetAttachedActors", "Utilities|Array|Get"):
        try:
            r = T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": flt, "context_pins": []})
            L.append("%s: %s" % (flt, [x for x in r if "Casting" not in x and "Interchange" not in x][:25]))
        except Exception as e: L.append("%s err %s" % (flt, e))
    for tid in ("Game|Player|IsInputKeyDown", "Game|Player|GetInputMouseDelta", "Animation|SetBlendSpacePosition", "Transformation|AttachActorToComponent", "Pawn|Possess", "Components|Animation|SetAnimationMode"):
        try: L.append("PINS %s: %s" % (tid, T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": tid})))
        except Exception as e: L.append("pins %s err %s" % (tid, str(e)[:300]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
