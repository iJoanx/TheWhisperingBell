import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump908.txt"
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

H = "/Game/Level/WhisperingBell/Meshes/Props/Horse/Animations/"
DIR = "/Game/Level/WhisperingBell/Blueprints/Horse"
BS = DIR + "/BS_Horse_Gaits"
HORSE = DIR + "/BP_Horse"
try:
    at = unreal.AssetToolsHelpers.get_asset_tools()
    # ---------- gait blend space ----------
    if not unreal.EditorAssetLibrary.does_asset_exist(BS):
        f = unreal.BlendSpaceFactory1D()
        f.set_editor_property("target_skeleton", unreal.load_asset(H + "horse_Skeleton"))
        bs = at.create_asset("BS_Horse_Gaits", DIR, unreal.BlendSpace1D, f)
    bs = unreal.load_asset(BS)
    bp0 = bs.get_editor_property("blend_parameters")
    p = bp0[0]
    p.set_editor_property("display_name", "Speed"); p.set_editor_property("min", 0.0); p.set_editor_property("max", 900.0); p.set_editor_property("grid_num", 9)
    bp0[0] = p
    bs.set_editor_property("blend_parameters", bp0)
    samples = []
    for an, sp in (("Idle_1", 0.0), ("Walk_F", 170.0), ("Trot_F", 380.0), ("Run_F", 850.0)):
        smp = unreal.BlendSample()
        smp.set_editor_property("animation", unreal.load_asset(H + "horse_Anim_Skeleton_Skeleton_" + an))
        smp.set_editor_property("sample_value", unreal.Vector(sp, 0, 0))
        try: smp.set_editor_property("rate_scale", 1.0)
        except Exception: pass
        samples.append(smp)
    bs.set_editor_property("sample_data", samples)
    rb = bs.get_editor_property("sample_data")
    L.append("blend space samples: %s" % [(s.get_editor_property("animation").get_name() if s.get_editor_property("animation") else None, s.get_editor_property("sample_value").x) for s in rb])
    try:
        ip = bs.get_editor_property("interpolation_param")
        L.append("interp %s" % ip)
    except Exception as e: L.append("interp err %s" % e)
    # ---------- tool schema for add_variable ----------
    try:
        T.call(T.BT, "add_variable", {})
    except Exception as e:
        L.append("add_variable schema: %s" % str(e)[:1500])
    L.append("BlueprintEditorLibrary: %s" % [n for n in dir(unreal.BlueprintEditorLibrary) if not n.startswith("_")])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
