import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump877.txt"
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
    try:
        B._BlueprintCache._graph_node_types.clear()
    except Exception:
        pass
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
BAKD = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bak877_%s_%s.txt"

SURFACE = ("DL_Mountain", "DL_Sky", "DL_Sea", "DL_Walls")
NAMEFORM = ["(Utilities|Name|MakeLiteralName \"%s\")", "(Utilities|MakeLiteralName \"%s\")", "(Utilities|String|StringtoName \"%s\")", "(Utilities|String|ToName(String) \"%s\")"]
NF = [NAMEFORM[0]]
def lab(name, st):
    return '(DataLayers|SetDataLayerRuntimeStatebyLabel :self sub :InDataLayerLabel %s :InState "%s" :bInIsRecursive false)' % (NF[0] % name, st)
def build_set_layers():
    return """(fn SetLayers (InSewer)
  (bind sub (WorldSubsystems|GetDataLayerSubsystem))
  (if InSewer
    %s
    %s
    (else
      %s
      %s)))""" % (lab("DL_Sewers", "Activated"), "\n    ".join(lab(n, "Loaded") for n in SURFACE),
                  lab("DL_Sewers", "Loaded"), "\n      ".join(lab(n, "Activated") for n in SURFACE))

SET_TAGGED = """(fn SetTaggedActors (InSewer)
  (for sw (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sewers")
    (Rendering|SetActorHiddenInGame sw (not InSewer)))
  (for sea (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Sea")
    (Rendering|SetActorHiddenInGame sea InSewer)
    (Collision|SetActorEnableCollision sea (not InSewer)))
  (for wl (Actor|GetAllActorsOfClassWithTag "/Script/Engine.Actor" "RDL_Walls")
    (Rendering|SetActorHiddenInGame wl InSewer)
    (Collision|SetActorEnableCollision wl (not InSewer))))"""

SET_SKY = """(fn SetSkyAndWeather (InSewer)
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

APPLY = """(fn ApplySewerView (InSewer)
  (CallFunction|SetLayers :InSewer InSewer)
  (CallFunction|SetTaggedActors :InSewer InSewer)
  (CallFunction|SetSkyAndWeather :InSewer InSewer)
  (Development|PrintString :InString (Utilities|String|Append (Utilities|String|Append "SEWER VIEW  in sewer = " (Utilities|String|ToString(Boolean) InSewer)) (Utilities|String|Append "   data layer subsystem found = " (Utilities|String|ToString(Boolean) (Utilities|IsValid (WorldSubsystems|GetDataLayerSubsystem))))) :Duration 10.0))"""

LOADING = """(fn ShowSewerLoading ()
  (bind ld (UserInterface|CreateWidget "/Game/Menus/WB_Loading.WB_Loading_C"))
  (Class|WBLoading|SetHideLogo true ld)
  (UserInterface|Viewport|AddtoViewport ld 100))"""

USE_ENTRY = """(fn UseEntry (Player)
  (bind pawn (Utilities|Casting|CastToPawn Player))
  (if (Pawn|IsLocallyControlled pawn)
    (Variables|Default|SetbGoingDown (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation Player) (Transformation|GetWorldLocation (Variables|Default|GetBox))) (Math|Vector|Distance(Vector) (Transformation|GetActorLocation Player) (Transformation|GetWorldLocation (Variables|Default|GetLadder)))))
    (Transformation|SetActorLocation Player (select (Variables|Default|GetbGoingDown) (Transformation|GetWorldLocation (Variables|Default|GetCapsule)) (Transformation|GetWorldLocation (Variables|Default|GetReturnPoint))) false true)
    (CallFunction|ShowSewerLoading)
    (CallFunction|ApplySewerView :InSewer (Variables|Default|GetbGoingDown))))"""

EXIT_EV = """(event EventOnInteract (Player)
  (Transformation|SetActorLocation Player (Transformation|GetWorldLocation (Variables|Default|GetCapsule)) false true)
  (bind pawn (Utilities|Casting|CastToPawn Player))
  (if (Pawn|IsLocallyControlled pawn)
    (CallFunction|ShowSewerLoading)
    (CallFunction|ApplySewerView :InSewer false)))"""

def ensure_fn(bp, name, param):
    r = bpref(bp)
    if name not in str(T.call(T.BT, "list_graphs", {"blueprint": r})):
        T.call(T.BT, "add_function_graph", {"blueprint": r, "graph_name": name})
        if param:
            T.call(T.BT, "add_function_param", {"graph": T.graph(bp, name), "param_name": param[0], "param_type": param[1], "input_param": True})

def put(bp, name, code, param=None):
    ensure_fn(bp, name, param)
    clear_fn(bp, name)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(bp, name), "code": code})

try:
    flush()
    for bp in (ENTRY, EXIT):
        for gname in ("ApplySewerView", "EventGraph") + (("UseEntry",) if bp == ENTRY else ()):
            open(BAKD % (bp.split("/")[-1], gname), "w", encoding="utf-8").write(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, gname)}))
        ok = False
        for f in NAMEFORM:
            NF[0] = f
            try:
                put(bp, "SetLayers", build_set_layers(), ("InSewer", "bool"))
                ok = True; L.append("SetLayers ok with " + f); break
            except Exception as e:
                L.append("SetLayers fail " + f + ": " + str(e)[:160])
        if not ok:
            raise RuntimeError("no name form worked")
        put(bp, "SetTaggedActors", SET_TAGGED, ("InSewer", "bool"))
        put(bp, "SetSkyAndWeather", SET_SKY, ("InSewer", "bool"))
        put(bp, "ShowSewerLoading", LOADING)
        T.call(T.BT, "compile_blueprint", {"blueprint": bpref(bp)})
        flush()
        put(bp, "ApplySewerView", APPLY, ("InSewer", "bool"))
        L.append("%s functions written" % bp.split("/")[-1])
    # entrance: interact path; BeginPlay no longer touches the view
    put(ENTRY, "UseEntry", USE_ENTRY)
    g = unreal.load_object(None, T.graph(ENTRY, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        if ni.type_id.endswith("EventBeginPlay"):
            for p in ni.output_pins:
                for c in list(p.connected_pins):
                    BT_.delete_node(c.node)
                    L.append("entry BeginPlay call removed")
    # exit: rewrite the interact event body
    g = unreal.load_object(None, T.graph(EXIT, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        if n.get_class().get_name() not in ("K2Node_Event", "K2Node_ComponentBoundEvent"):
            BT_.delete_node(n)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(EXIT, "EventGraph"), "code": EXIT_EV})
    for bp in (ENTRY, EXIT):
        T.call(T.BT, "compile_blueprint", {"blueprint": bpref(bp)})
        L.append("%s %s" % (bp.split("/")[-1], unreal.load_asset(bp).get_editor_property("status")))
    # sewers exist from the start (safe even if a layer switch ever fails); the first trip up turns them off
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    inst = dles.get_data_layer_instance(unreal.load_asset("/Game/Houses/DataLayers/DL_Sewers"))
    inst.modify(); inst.set_editor_property("initial_runtime_state", unreal.DataLayerRuntimeState.ACTIVATED)
    L.append("DL_Sewers initial %s" % inst.get_editor_property("initial_runtime_state"))
    for gname in ("ApplySewerView", "SetLayers", "UseEntry"):
        L.append("---- %s\n%s" % (gname, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(ENTRY, gname)})))
    L.append("---- exit\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph(EXIT, "EventGraph")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
