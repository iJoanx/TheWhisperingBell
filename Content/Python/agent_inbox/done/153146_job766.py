import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump766.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
GMS = ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Maps/Menus/BP_MainMenuGmamemode"]
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_

def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])

def nodes(bp, g):
    return list(BT_.find_nodes(unreal.load_object(None, T.graph(bp, g)["refPath"])))

REVEAL = """(fn RevealMenu ()
  (Widget|SetVisibility (Widget|GetParent (Widget|GetParent (Variables|WB_MainMenu|GetUI_Logo))) "SelfHitTestInvisible"))"""

SETTINGS = """(event OnClicked(Button_Settings)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|SetFromMainMenu true _opt)
  (UserInterface|Viewport|AddtoViewport _opt)
  (Widget|SetVisibility self "Collapsed"))"""

GM_BEGIN = """(event EventBeginPlay
  (Utilities|FlowControl|Delay 0.5)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|LoadDither _opt)
  (Class|WBOptions|ApplyDither _opt))"""

try:
    # 1) main menu panel hidden at design time
    w = unreal.load_object(None, MM + ".WB_MainMenu:WidgetTree.ScaleBoxLogo")
    w.modify()
    w.set_editor_property("visibility", unreal.SlateVisibility.HIDDEN)
    L.append("ScaleBoxLogo visibility -> %s" % w.get_editor_property("visibility"))
    mmr = bpref(MM)
    # 2) RevealMenu function
    if "RevealMenu" not in str(T.call(T.BT, "list_graphs", {"blueprint": mmr})):
        T.call(T.BT, "add_function_graph", {"blueprint": mmr, "graph_name": "RevealMenu"})
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MM, "RevealMenu"), "code": REVEAL})
    L.append("RevealMenu written")
    # 3) call it after Set BlinkEnd (any-key chain)
    g_obj = unreal.load_object(None, T.graph(MM, "EventGraph")["refPath"])
    setb = [n for n in nodes(MM, "EventGraph") if BT_._get_node_info(n).type_id == "|SetBlinkEnd"][0]
    ni = BT_._get_node_info(setb)
    then = [p for p in ni.output_pins if p.name == "then"][0]
    if not then.connected_pins:
        call = BT_.create_node(g_obj, "CallFunction|RevealMenu", unreal.IntPoint(setb.get_editor_property("node_pos_x") + 300, setb.get_editor_property("node_pos_y")))
        cni = BT_._get_node_info(call)
        ex = [p for p in cni.input_pins if p.type_id == "Exec"][0]
        BT_.connect_pins(then.pin_id, ex.pin_id)
        L.append("RevealMenu call wired after Set BlinkEnd")
    else:
        L.append("Set BlinkEnd then already connected: %s" % then.connected_pins)
    # 4) Settings button
    n0 = len(nodes(MM, "EventGraph"))
    try:
        T.call(T.UMG, "BindToEventProperty", {"widgetBlueprint": mmr, "eventName": "OnClicked",
                                             "propertyName": "Button_Settings", "propertyClass": T.ref("/Script/UMG.Button")})
    except Exception as e:
        L.append("bind settings: %s" % str(e)[:300])
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MM, "EventGraph"), "code": SETTINGS})
    L.append("Settings written; nodes %d -> %d" % (n0, len(nodes(MM, "EventGraph"))))
    T.call(T.BT, "compile_blueprint", {"blueprint": mmr})
    L.append("MM status %s" % unreal.load_asset(MM).get_editor_property("status"))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MM, "EventGraph")}))
    # 5) game modes apply the saved dither at start
    for gm in GMS:
        try:
            before = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(gm, "EventGraph")})
            L.append("%s before: %r" % (gm.split("/")[-1], before))
            T.call(T.BT, "write_graph_dsl", {"graph": T.graph(gm, "EventGraph"), "code": GM_BEGIN})
            T.call(T.BT, "compile_blueprint", {"blueprint": bpref(gm)})
            L.append("%s status %s\n%s" % (gm.split("/")[-1], unreal.load_asset(gm).get_editor_property("status"),
                                            T.call(T.BT, "read_graph_dsl", {"graph": T.graph(gm, "EventGraph")})))
        except Exception as e:
            L.append("%s err %s" % (gm, str(e)[:800]))
    # 6) level default: Psx on
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume) and "Pixel" in [str(t) for t in a.tags]:
            a.modify()
            s = a.get_editor_property("settings")
            wb = s.weighted_blendables
            arr = list(wb.array)
            for i, b in enumerate(arr):
                b.weight = 1.0 if i == 2 else 0.0
            wb.array = arr
            s.weighted_blendables = wb
            a.set_editor_property("settings", s)
            L.append("PPV weights now %s" % [b.weight for b in a.settings.weighted_blendables.array])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
