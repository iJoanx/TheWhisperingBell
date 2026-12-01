import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump870.txt"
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
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
WC = "/Game/Menus/WB_Controls"
LD = "/Game/Menus/WB_Loading"
TICK = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (Variables|Default|SetElapsed (+ (Variables|Default|GetElapsed) InDeltaTime))
  (bind t (Variables|Default|GetElapsed))
  (if (Variables|Default|GetHideLogo)
    (Widget|SetVisibility (Variables|WB_Loading|GetBellSize) "Collapsed"))
  (Widget|SetRenderOpacity (Variables|WB_Loading|GetBell) (+ 0.7 (* 0.3 (Math|Trig|Sin(Radians) (* 2.5 t)))))
  (bind dots (- (Math|Float|Truncate (* 2.0 t)) (* 4 (Math|Float|Truncate (* 0.5 t)))))
  (Widget|SetText(Text) (Variables|WB_Loading|GetLoadingText) (Utilities|Text|ToText(String) (select (== dots 0) "Loading" (select (== dots 1) "Loading." (select (== dots 2) "Loading.." "Loading...")))))
  (if (Variables|Default|GetIsTravel)
    (Progress|SetPercent (Variables|WB_Loading|GetBar) 0.05)
    (else
      (if (Variables|Default|GetDone)
        (Variables|Default|SetFadeT (+ (Variables|Default|GetFadeT) InDeltaTime))
        (Progress|SetPercent (Variables|WB_Loading|GetBar) 1.0)
        (Widget|SetRenderOpacity self (- 1.0 (Math|Float|Clamp(Float) (/ (Variables|Default|GetFadeT) 0.6) 0.0 1.0)))
        (if (> (Variables|Default|GetFadeT) 0.6)
          (Widget|RemoveFromParent))
        (else
          (if (Utilities|IsValid (Game|GetPlayerCharacter 0))
            (Pawn|Components|CharacterMovement|SetMovementMode (Class|Character|GetCharacterMovement (Game|GetPlayerCharacter 0)) "MOVE_None"))
          (Progress|SetPercent (Variables|WB_Loading|GetBar) (* 0.9 (/ t (+ t 2.0))))
          (bind done (Streaming|IsAllStreamingCompleted (WorldSubsystems|GetWorldPartitionSubsystem)))
          (if (and done (> t 1.5))
            (Variables|Default|SetDone true)
            (bind mgr (WorldPartition|GetDataLayerManager))
            (Development|PrintString :InString (Utilities|String|Append "LAYERS (0 unloaded 1 loaded 2 active): " (Utilities|String|Append (Utilities|String|Append "DL_Sewers=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Sewers.DL_Sewers")))) (Utilities|String|Append "  " (Utilities|String|Append (Utilities|String|Append "DL_Sky=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Sky.DL_Sky")))) (Utilities|String|Append "  " (Utilities|String|Append (Utilities|String|Append "DL_Mountain=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Mountain.DL_Mountain")))) (Utilities|String|Append "  " (Utilities|String|Append "DL_Walls=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Walls.DL_Walls"))))))))))) :Duration 15.0)
            (if (Utilities|IsValid (Game|GetPlayerCharacter 0))
              (Pawn|Components|CharacterMovement|SetMovementMode (Class|Character|GetCharacterMovement (Game|GetPlayerCharacter 0)) "MOVE_Walking"))))))))"""
PLAIN = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (Variables|Default|SetElapsed (+ (Variables|Default|GetElapsed) InDeltaTime))
  (bind t (Variables|Default|GetElapsed))
  (if (Variables|Default|GetHideLogo)
    (Widget|SetVisibility (Variables|WB_Loading|GetBellSize) "Collapsed"))
  (Widget|SetRenderOpacity (Variables|WB_Loading|GetBell) (+ 0.7 (* 0.3 (Math|Trig|Sin(Radians) (* 2.5 t)))))
  (bind dots (- (Math|Float|Truncate (* 2.0 t)) (* 4 (Math|Float|Truncate (* 0.5 t)))))
  (Widget|SetText(Text) (Variables|WB_Loading|GetLoadingText) (Utilities|Text|ToText(String) (select (== dots 0) "Loading" (select (== dots 1) "Loading." (select (== dots 2) "Loading.." "Loading...")))))
  (if (Variables|Default|GetIsTravel)
    (Progress|SetPercent (Variables|WB_Loading|GetBar) 0.05)
    (else
      (if (Variables|Default|GetDone)
        (Variables|Default|SetFadeT (+ (Variables|Default|GetFadeT) InDeltaTime))
        (Progress|SetPercent (Variables|WB_Loading|GetBar) 1.0)
        (Widget|SetRenderOpacity self (- 1.0 (Math|Float|Clamp(Float) (/ (Variables|Default|GetFadeT) 0.6) 0.0 1.0)))
        (if (> (Variables|Default|GetFadeT) 0.6)
          (Widget|RemoveFromParent))
        (else
          (if (Utilities|IsValid (Game|GetPlayerCharacter 0))
            (Pawn|Components|CharacterMovement|SetMovementMode (Class|Character|GetCharacterMovement (Game|GetPlayerCharacter 0)) "MOVE_None"))
          (Progress|SetPercent (Variables|WB_Loading|GetBar) (* 0.9 (/ t (+ t 2.0))))
          (bind done (Streaming|IsAllStreamingCompleted (WorldSubsystems|GetWorldPartitionSubsystem)))
          (if (and done (> t 1.5))
            (Variables|Default|SetDone true)
            (if (Utilities|IsValid (Game|GetPlayerCharacter 0))
              (Pawn|Components|CharacterMovement|SetMovementMode (Class|Character|GetCharacterMovement (Game|GetPlayerCharacter 0)) "MOVE_Walking"))))))))"""
try:
    # loading screen prints the real layer states when it finishes
    flush()
    clear_bodies(LD, "EventGraph")
    try:
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(LD, "EventGraph"), "code": PLAIN})
        L.append("loading: print removed")
    except Exception as e:
        L.append("layer print failed: %s" % str(e)[:300])
        clear_bodies(LD, "EventGraph")
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(LD, "EventGraph"), "code": TICK.replace('\n            (Development|PrintString :InString (Utilities|String|Append "LAYERS (0 unloaded 1 loaded 2 active): " (Utilities|String|Append (Utilities|String|Append "DL_Sewers=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Sewers.DL_Sewers")))) (Utilities|String|Append "  " (Utilities|String|Append (Utilities|String|Append "DL_Sky=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Sky.DL_Sky")))) (Utilities|String|Append "  " (Utilities|String|Append (Utilities|String|Append "DL_Mountain=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Mountain.DL_Mountain")))) (Utilities|String|Append "  " (Utilities|String|Append "DL_Walls=" (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceEffectiveRuntimeState mgr (DataLayers|GetDataLayerInstanceFromAsset mgr "/Game/Houses/DataLayers/DL_Walls.DL_Walls"))))))))))) :Duration 15.0)', "")})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(LD)})
    L.append("WB_Loading %s" % unreal.load_asset(LD).get_editor_property("status"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
