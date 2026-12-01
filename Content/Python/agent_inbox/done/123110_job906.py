import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump906.txt"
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
    f = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game"], recursive_paths=True)
    bps = [str(a.package_name) for a in ar.get_assets(f)]
    L.append("blueprints: %d" % len(bps))
    for p in bps:
        if any(x in p for x in ("/Houses/", "/Sewers/", "/Walls/", "/Menus/", "/Water/", "/Weather/", "/Debug/", "/Bar_People", "/LevelPrototyping/")): continue
        try: gl = T.call(T.BT, "list_graphs", {"blueprint": bpref(p)})
        except Exception: continue
        for g in gl:
            gname = g["refPath"].split(":")[-1]
            if gname == "UserConstructionScript": continue
            t = dsl(p, gname)
            if "OnInteract" in t and "(event EventOnInteract" not in t:
                i = t.index("OnInteract")
                L.append("CALLER %s :: %s\n%s\n" % (p, gname, t[max(0, i - 1500): i + 400]))
            if "Master_PC" in p or "Possess" in t:
                pass
        if "Master_PC" in p or "PC_Hope" in p and False:
            L.append("== %s graphs %s" % (p, [g["refPath"].split(":")[-1] for g in gl]))
    # IMC mappings
    for imc in ("/Game/Input/IMC_Default", "/Game/ThirdPerson/Input/IMC_Default", "/Game/Input/IMC_MouseLook"):
        m = unreal.load_asset(imc)
        try:
            maps = m.get_editor_property("default_key_mappings").get_editor_property("mappings")
        except Exception:
            try: maps = m.get_editor_property("mappings")
            except Exception as e: maps = []; L.append("imc err %s" % e)
        L.append("%s: %s" % (imc, [(mp.get_editor_property("action").get_path_name().split(".")[-1] if mp.get_editor_property("action") else None, str(mp.get_editor_property("key").get_editor_property("key_name"))) for mp in maps]))
    # who adds mapping contexts
    for p in bps:
        if not any(x in p for x in ("Controller", "_PC", "Character", "Hope")): continue
        try: gl = T.call(T.BT, "list_graphs", {"blueprint": bpref(p)})
        except Exception: continue
        for g in gl:
            gname = g["refPath"].split(":")[-1]
            t = dsl(p, gname)
            if "AddMappingContext" in t:
                i = t.index("AddMappingContext")
                L.append("IMC ADDED in %s :: %s : %s" % (p, gname, t[max(0, i - 300): i + 200].replace("\n", " ")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
