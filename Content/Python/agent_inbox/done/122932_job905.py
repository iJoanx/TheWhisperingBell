import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump905.txt"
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

def dsl(bp, g):
    try: return T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)})
    except Exception as e: return "ERR %s" % e
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    entry = unreal.load_asset("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry")
    try: L.append("sewer entry parent: %s" % entry.get_editor_property("parent_class"))
    except Exception as e: L.append("parent err %s" % e)
    try: L.append("sewer entry EventGraph head: " + dsl("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "EventGraph")[:300])
    except Exception: pass
    # character / controller chain
    for p in ("/Game/ThirdPerson/Blueprints/CBP_PC_Hope", "/Game/ThirdPerson/Blueprints/BP_PlayerController"):
        b = unreal.load_asset(p)
        chain = []; c = b.generated_class()
        while c:
            chain.append(c.get_name())
            try: c = c.get_super_class() if hasattr(c, "get_super_class") else unreal.SystemLibrary.get_super_class(c) if hasattr(unreal.SystemLibrary, "get_super_class") else None
            except Exception: c = None
            if len(chain) > 8: break
        try: L.append("%s parent %s  chain %s" % (p.split("/")[-1], b.get_editor_property("parent_class"), chain))
        except Exception as e: L.append("chain err %s" % e)
        L.append("   graphs %s" % T.call(T.BT, "list_graphs", {"blueprint": bpref(p)}))
    # who calls OnInteract
    f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game/ThirdPerson", "/Game/Level/WhisperingBell/Blueprints", "/Game/Characters"], recursive_paths=True)
    for a in ar.get_assets(f):
        p = str(a.package_name)
        try:
            gl = T.call(T.BT, "list_graphs", {"blueprint": bpref(p)})
        except Exception: continue
        names = [g for g in (gl if isinstance(gl, list) else []) if g != "UserConstructionScript"]
        for g in names:
            t = dsl(p, g)
            if "OnInteract" in t and "event EventOnInteract" not in t:
                i = t.index("OnInteract")
                L.append("CALLER %s :: %s\n%s" % (p, g, t[max(0, i - 1200): i + 300]))
    # input assets
    for cls in ("InputAction", "InputMappingContext"):
        f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/EnhancedInput", cls)], package_paths=["/Game"], recursive_paths=True)
        L.append("%s: %s" % (cls, sorted(str(a.package_name) for a in ar.get_assets(f))))
    # player mesh skeleton + candidate rider anims
    hope = unreal.get_default_object(unreal.load_asset("/Game/ThirdPerson/Blueprints/CBP_PC_Hope").generated_class())
    mc = hope.get_editor_property("mesh")
    sk = mc.get_editor_property("skeletal_mesh_asset") if mc else None
    skel = sk.get_editor_property("skeleton") if sk else None
    L.append("Hope mesh %s skeleton %s animclass %s" % (sk.get_path_name() if sk else None, skel.get_path_name() if skel else None, mc.get_editor_property("anim_class") if mc else None))
    L.append("Hope capsule %s / %s" % (hope.get_editor_property("capsule_component").get_editor_property("capsule_half_height"), hope.get_editor_property("capsule_component").get_editor_property("capsule_radius")))
    if skel:
        f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "AnimSequence")], package_paths=["/Game"], recursive_paths=True)
        sp = skel.get_path_name()
        cands = []
        for a in ar.get_assets(f):
            tag = a.get_tag_value("Skeleton")
            if tag and sp.split(".")[0] in str(tag):
                n = str(a.asset_name).lower()
                if any(k in n for k in ("sit", "ride", "riding", "mount", "crouch", "seat", "chair", "horse")):
                    cands.append(str(a.package_name))
        L.append("rider candidate anims (%d): %s" % (len(cands), cands[:40]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
