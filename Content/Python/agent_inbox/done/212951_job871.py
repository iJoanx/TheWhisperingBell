import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump871.txt"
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
def setfn(bp, name, code):
    r = bpref(bp)
    if name not in str(T.call(T.BT, "list_graphs", {"blueprint": r})):
        T.call(T.BT, "add_function_graph", {"blueprint": r, "graph_name": name})
    clear_fn(bp, name)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(bp, name), "code": code})
    L.append("fn %s written" % name)

VARS = ["RenderResIndex", "MasterVol", "MusicVol", "EffectsVol"]

def vclamp(v, hi):
    return "(Math|Integer|Clamp(Integer) (Class|SGTWBSettings|Get%s sg) 0 %d)" % (v, hi)

LOAD = """(fn LoadDither ()
  (Variables|Default|SetResolutionindex 2)
  (Variables|Default|SetRenderResIndex 2)
  (Variables|Default|SetMasterVol 10)
  (Variables|Default|SetMusicVol 10)
  (Variables|Default|SetEffectsVol 10)
  (if (SaveGame|DoesSaveGameExist "%(slot)s" 0)
    (bind sg (Utilities|Casting|CastToSG_TWBSettings (SaveGame|LoadGamefromSlot "%(slot)s" 0))
      (:then
        (Variables|Default|SetResolutionindex %(d)s)
        (Variables|Default|SetRenderResIndex %(r)s)
        (Variables|Default|SetMasterVol %(ma)s)
        (Variables|Default|SetMusicVol %(mu)s)
        (Variables|Default|SetEffectsVol %(ef)s)))))""" % {"slot": SLOT, "d": vclamp("DitherIndex", 2), "r": vclamp("RenderResIndex", 2),
                                                          "ma": vclamp("MasterVol", 10), "mu": vclamp("MusicVol", 10), "ef": vclamp("EffectsVol", 10)}

SAVE = """(fn SaveDither ()
  (bind sg (Utilities|Casting|CastToSG_TWBSettings (SaveGame|CreateSaveGameObject "/Game/Menus/SG_TWBSettings.SG_TWBSettings_C"))
    (:then
      (Class|SGTWBSettings|SetDitherIndex :self sg :DitherIndex (Variables|Default|GetResolutionindex))
      (Class|SGTWBSettings|SetRenderResIndex :self sg :RenderResIndex (Variables|Default|GetRenderResIndex))
      (Class|SGTWBSettings|SetMasterVol :self sg :MasterVol (Variables|Default|GetMasterVol))
      (Class|SGTWBSettings|SetMusicVol :self sg :MusicVol (Variables|Default|GetMusicVol))
      (Class|SGTWBSettings|SetEffectsVol :self sg :EffectsVol (Variables|Default|GetEffectsVol))
      (SaveGame|SaveGametoSlot sg "%s" 0))))""" % SLOT

RENDER = """(fn ApplyRenderRes ()
  (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
  (bind idx (Variables|Default|GetRenderResIndex))
  (bind target (select (== idx 0) 480.0 (select (== idx 1) 720.0 1080.0)))
  (if (> vy 1.0)
    (Development|ExecuteConsoleCommand :Command (+ "r.ScreenPercentage " (Utilities|String|ToString(Float) (Math|Float|Clamp(Float) (/ (* 100.0 target) vy) 10.0 100.0))))))"""

AUDIO = """(fn ApplyAudio ()
  (bind mus (* 0.01 (Math|Conversions|ToFloat(Integer) (* (Variables|Default|GetMasterVol) (Variables|Default|GetMusicVol)))))
  (bind eff (* 0.01 (Math|Conversions|ToFloat(Integer) (* (Variables|Default|GetMasterVol) (Variables|Default|GetEffectsVol)))))
  (Audio|SetSoundMixClassOverride :InSoundMixModifier "%(mix)s" :InSoundClass "/Game/Sounds/Classes/SCl_Music.SCl_Music" :Volume mus :Pitch 1.0 :FadeInTime 0.0 :bApplyToChildren true)
  (Audio|SetSoundMixClassOverride :InSoundMixModifier "%(mix)s" :InSoundClass "/Game/Sounds/Classes/SCl_Effects.SCl_Effects" :Volume eff :Pitch 1.0 :FadeInTime 0.0 :bApplyToChildren true)
  (Audio|PushSoundMixModifier :InSoundMixModifier "%(mix)s"))""" % {"mix": MIX}

TEXTS = """(fn RefreshTexts ()
  (bind idx (Variables|Default|GetRenderResIndex))
  (Widget|SetText(Text) (Variables|WB_Options|GetRenderResText) (Utilities|Text|ToText(String) (select (== idx 0) "480p" (select (== idx 1) "720p" "1080p"))))
  (Widget|SetText(Text) (Variables|WB_Options|GetMasterText) (Utilities|Text|ToText(Integer) (* 10 (Variables|Default|GetMasterVol))))
  (Widget|SetText(Text) (Variables|WB_Options|GetMusicText) (Utilities|Text|ToText(Integer) (* 10 (Variables|Default|GetMusicVol))))
  (Widget|SetText(Text) (Variables|WB_Options|GetEffectsText) (Utilities|Text|ToText(Integer) (* 10 (Variables|Default|GetEffectsVol)))))"""

ALL = """(fn ApplyAll ()
  (CallFunction|ApplyDither)
  (CallFunction|ApplyRenderRes)
  (CallFunction|ApplyAudio)
  (CallFunction|RefreshTexts))"""

def vol_events(k):
    return """(event OnClicked(Button_%(k)sLeft)
  (Variables|Default|Set%(k)sVol (Math|Integer|Clamp(Integer) (- (Variables|Default|Get%(k)sVol) 1) 0 10))
  (CallFunction|ApplyAudio)
  (CallFunction|RefreshTexts)
  (CallFunction|SaveDither))

(event OnClicked(Button_%(k)sRight)
  (Variables|Default|Set%(k)sVol (Math|Integer|Clamp(Integer) (+ (Variables|Default|Get%(k)sVol) 1) 0 10))
  (CallFunction|ApplyAudio)
  (CallFunction|RefreshTexts)
  (CallFunction|SaveDither))
""" % {"k": k}

OLD = open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\old_events_775.txt", encoding="utf-8").read()
NEW = OLD.replace("""(Settings|SaveSettings _returnvalue)
  (CallFunction|SaveDither))""", """(Settings|SaveSettings _returnvalue)
  (CallFunction|ApplyAll)
  (CallFunction|SaveDither))""").replace("""  (CallFunction|LoadDither)
  (CallFunction|ApplyDither))""", """  (CallFunction|LoadDither)
  (CallFunction|ApplyAll))""").replace("(Widget|SetVisibility _array_element))", '(Widget|SetVisibility _array_element "Visible"))')
NEW += """
(event OnClicked(Button_RenderResLeft)
  (if (!= (Variables|Default|GetRenderResIndex) 0)
    (Variables|Default|SetRenderResIndex (- (Variables|Default|GetRenderResIndex) 1))
    (else
      (Variables|Default|SetRenderResIndex 2)))
  (CallFunction|ApplyRenderRes)
  (CallFunction|RefreshTexts)
  (CallFunction|SaveDither))

(event OnClicked(Button_RenderResRight)
  (if (!= (Variables|Default|GetRenderResIndex) 2)
    (Variables|Default|SetRenderResIndex (+ (Variables|Default|GetRenderResIndex) 1))
    (else
      (Variables|Default|SetRenderResIndex 0)))
  (CallFunction|ApplyRenderRes)
  (CallFunction|RefreshTexts)
  (CallFunction|SaveDither))

""" + vol_events("Master") + "\n" + vol_events("Music") + "\n" + vol_events("Effects")

GM_MAIN = """(event EventBeginPlay
  (Utilities|FlowControl|Delay 0.5)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|LoadDither _opt)
  (Class|WBOptions|ApplyAll _opt))"""


BACK_OLD_START = "(event OnClicked(Button_Back)"
def replace_back(txt):
    i = txt.index(BACK_OLD_START); j = txt.index("(event OnClicked(Button_WindowLeft)")
    return txt[:i] + """(event OnClicked(Button_Back)
  (Widget|RemoveFromParent)
  (if (Variables|Default|GetFromMainMenu)
    (for mm (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/Menus/WB_MainMenu.WB_MainMenu_C" :TopLevelOnly false)
      (Widget|SetVisibility mm "Visible"))
    (else
      (bind pz (UserInterface|CreateWidget "/Game/Menus/WB_Pause.WB_Pause_C"))
      (Variables|Default|SetPause pz)
      (UserInterface|Viewport|AddtoViewport pz))))

""" + txt[j:]

def slider_events(k):
    return """(event OnValueChanged(%(k)sSlider) (Value)
  (Variables|Default|Set%(k)sVol (Math|Float|Round (* Value 10.0)))
  (CallFunction|ApplyAudio)
  (Widget|SetText(Text) (Variables|WB_Options|Get%(k)sText) (Utilities|Text|ToText(Integer) (* 10 (Variables|Default|Get%(k)sVol)))))

(event OnMouseCaptureEnd(%(k)sSlider)
  (CallFunction|SaveDither))

(event OnControllerCaptureEnd(%(k)sSlider)
  (CallFunction|SaveDither))
""" % {"k": k}

TEXTS2 = TEXTS[:-1] + """
  (Class|Slider|SetValue :self (Variables|WB_Options|GetMasterSlider) :Value (* 0.1 (Math|Conversions|ToFloat(Integer) (Variables|Default|GetMasterVol))))
  (Class|Slider|SetValue :self (Variables|WB_Options|GetMusicSlider) :Value (* 0.1 (Math|Conversions|ToFloat(Integer) (Variables|Default|GetMusicVol))))
  (Class|Slider|SetValue :self (Variables|WB_Options|GetEffectsSlider) :Value (* 0.1 (Math|Conversions|ToFloat(Integer) (Variables|Default|GetEffectsVol)))))"""


import editor_toolset.toolsets.blueprint as B
def flush():
    B._BlueprintCache._graph_node_types.clear(); B._BlueprintCache._macros.clear()

ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bak848_%s_ApplySewerView.txt"

def state(path, st):
    return '(DataLayers|SetDataLayerInstanceRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "%s") "%s")' % (path, st)

SURF = ["/Game/Houses/DataLayers/DL_Mountain.DL_Mountain", "/Game/Houses/DataLayers/DL_Sky.DL_Sky",
        "/Game/Houses/DataLayers/DL_Sea.DL_Sea", "/Game/Houses/DataLayers/DL_Walls.DL_Walls"]

def fn_surface():
    a = "\n      ".join(state(p, "Loaded") for p in SURF)
    b = "\n        ".join(state(p, "Activated") for p in SURF)
    return """(fn SetSurfaceLayers (InSewer)
  (bind mgr (WorldPartition|GetDataLayerManagerforObject (Game|GetPlayerController 0)))
  (Development|PrintString :InString (Utilities|String|Append "SEWER VIEW  layer manager found = " (Utilities|String|ToString(Boolean) (Utilities|IsValid mgr))) :Duration 10.0)
  (if InSewer
      %s
    (else
        %s)))""" % (a, b)

def fn_sewer(dl):
    return """(fn SetSewerLayer (InSewer)
  (bind mgr (WorldPartition|GetDataLayerManagerforObject (Game|GetPlayerController 0)))
  (Development|PrintString :InString (Utilities|String|Append "SEWER VIEW  layer manager found = " (Utilities|String|ToString(Boolean) (Utilities|IsValid mgr))) :Duration 10.0)
  (if InSewer
    %s
    (else
      %s)))""" % (state(dl, "Activated"), state(dl, "Loaded"))

FN_SKY = """(fn SetSkyEffects (InSewer)
  (for sky (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sky")
    (bind dn (Utilities|Casting|CastToBP_DayNightCycle sky)
      (:then
        (for c (Actor|GetComponentsByClass dn "/Script/Engine.SceneComponent")
          (Rendering|SetVisibility c (not InSewer)))
        (for cl (Actor|GetComponentsByClass dn "/Script/Engine.VolumetricCloudComponent")
          (Rendering|SetVisibility cl (not InSewer))))
      (:CastFailed
        (Rendering|SetActorHiddenInGame sky InSewer))))
  (bind wm (Actor|GetActorOfClass "/Game/Weather/BP_WeatherManager.BP_WeatherManager_C"))
  (if (Utilities|IsValid wm)
    (Class|BPWeatherManager|SetWeatherPaused wm InSewer)))"""

FN_APPLY = """(fn ApplySewerView (InSewer)
  (CallFunction|SetSewerLayer :InSewer InSewer)
  (CallFunction|SetSurfaceLayers :InSewer InSewer)
  (CallFunction|SetSkyEffects :InSewer InSewer))"""

def ensure_fn(bp, name):
    r = bpref(bp)
    if name not in str(T.call(T.BT, "list_graphs", {"blueprint": r})):
        T.call(T.BT, "add_function_graph", {"blueprint": r, "graph_name": name})
        T.call(T.BT, "add_function_param", {"graph": T.graph(bp, name), "param_name": "InSewer", "param_type": "bool", "input_param": True})

def insert_before(bp, graph, call_suffix, new_fn):
    """Put CallFunction|new_fn in front of the node calling ...call_suffix (exec)."""
    g = unreal.load_object(None, T.graph(bp, graph)["refPath"])
    nodes = list(BT_.find_nodes(g))
    if any(BT_._get_node_info(n).type_id.endswith(new_fn) for n in nodes):
        return "already"
    tgt = [n for n in nodes if BT_._get_node_info(n).type_id.endswith(call_suffix)]
    if len(tgt) != 1:
        return "targets %d" % len(tgt)
    ti = BT_._get_node_info(tgt[0])
    tin = [p for p in ti.input_pins if p.type_id == "Exec"][0]
    srcs = list(tin.connected_pins)
    call = BT_.create_node(g, "CallFunction|" + new_fn, unreal.IntPoint(tgt[0].get_editor_property("node_pos_x"), tgt[0].get_editor_property("node_pos_y") - 160))
    ci = BT_._get_node_info(call)
    cin = [p for p in ci.input_pins if p.type_id == "Exec"][0]
    cout = [p for p in ci.output_pins if p.type_id == "Exec"][0]
    for s in srcs:
        BT_.connect_pins(s, cin.pin_id)       # an exec output has one link: this moves it
    BT_.connect_pins(cout.pin_id, tin.pin_id)
    return "inserted (%d sources)" % len(srcs)

try:
    # which DL_Sewers do the sewer actors use?
    used = set()
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if "RDL_Sewers" in [str(t) for t in a.tags]:
            for d in (a.get_editor_property("data_layer_assets") or []):
                if d and d.get_name() == "DL_Sewers":
                    used.add(d.get_path_name())
    L.append("DL_Sewers used: %s" % used)
    dl_sewers = sorted(used)[0]
    flush()
    for bp in (ENTRY, EXIT):
        for name, code in (("SetSurfaceLayers", fn_surface()), ("SetSewerLayer", fn_sewer(dl_sewers))):
            clear_fn(bp, name)
            T.call(T.BT, "write_graph_dsl", {"graph": T.graph(bp, name), "code": code})
        T.call(T.BT, "compile_blueprint", {"blueprint": bpref(bp)})
        L.append("%s %s" % (bp.split("/")[-1], unreal.load_asset(bp).get_editor_property("status")))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(ENTRY, "SetSewerLayer")}))
    g = unreal.load_object(None, T.graph(ENTRY, "SetSewerLayer")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if "GetDataLayerManager" in ni.type_id:
            L.append("mgr node %s pins %s" % (ni.type_id, [(p.name, p.type_id) for p in ni.input_pins]))
            L.append("manager node exec in: %s" % [len(p.connected_pins) for p in ni.input_pins if p.type_id == "Exec"])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
