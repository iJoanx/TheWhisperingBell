import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump789.txt"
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


MM = "/Game/Menus/WB_MainMenu"
MS = "/Game/Menus/WB_MenuSettings"
MMR = bpref(MM); MSR = bpref(MS)

def downstream(bp, g, event_tid):
    gobj = unreal.load_object(None, T.graph(bp, g)["refPath"])
    ns = list(BT_.find_nodes(gobj))
    info = {n.get_path_name(): (n, BT_._get_node_info(n)) for n in ns}
    start = [p for p, (n, ni) in info.items() if ni.type_id == event_tid]
    seen, q = set(), list(start)
    while q:
        p = q.pop()
        if p in seen or p not in info: continue
        seen.add(p)
        n, ni = info[p]
        for pin in list(ni.output_pins) + list(ni.input_pins):
            for c in pin.connected_pins:
                q.append(c.node.get_path_name())
    return [info[p][0] for p in seen if p not in start]

def btn(n):
    return "(Variables|WB_MainMenu|Get%s)" % n

OPEN = """(fn OpenSettings ()
  (bind (_mx my) (Math|Vector2D|BreakVector2D (UserInterface|Geometry|GetLocalSize (Widget|GetCachedGeometry (Variables|WB_MainMenu|GetMenuVerticalBox)))))
  (bind (_vx vy) (Math|Vector2D|BreakVector2D (UserInterface|Geometry|GetLocalSize (Widget|GetCachedGeometry (Variables|WB_MainMenu|GetVerticalBox_321)))))
  (Variables|Default|SetOrnamentLift (- my vy))
  (Variables|Default|SetSettingsTarget 1.0)
  (Widget|SetVisibility %s "HitTestInvisible")
  (Widget|SetVisibility %s "HitTestInvisible")
  (Widget|SetVisibility %s "HitTestInvisible")
  (Widget|SetVisibility (Variables|WB_MainMenu|GetSettingsCanvas) "SelfHitTestInvisible"))""" % (btn("Button__Play"), btn("Button_Settings"), btn("Button_Quit"))

CLOSE = """(fn CloseSettings ()
  (Variables|Default|SetSettingsTarget 0.0)
  (Widget|SetVisibility (Variables|WB_MainMenu|GetSettingsCanvas) "HitTestInvisible")
  (Widget|SetVisibility %s "Visible")
  (Widget|SetVisibility %s "Visible")
  (Widget|SetVisibility %s "Visible"))""" % (btn("Button__Play"), btn("Button_Settings"), btn("Button_Quit"))

ANIM = """(fn ApplyMenuAnim ()
  (bind a (Variables|Default|GetSettingsAlpha))
  (bind fade (Math|Float|Clamp(Float) (- 1.0 (* 2.0 a)) 0.0 1.0))
  (Widget|SetRenderOpacity (Variables|WB_MainMenu|GetSizeBox_3) fade)
  (Widget|SetRenderOpacity %s fade)
  (Widget|SetRenderOpacity %s fade)
  (Widget|SetRenderOpacity %s fade)
  (bind s (Math|Float|Clamp(Float) (* 2.0 (- a 0.25)) 0.0 1.0))
  (bind e (* (* s s) (- 3.0 (* 2.0 s))))
  (Widget|Transform|SetRenderTranslation (Variables|WB_MainMenu|GetSizeBox_1) (Math|Vector2D|MakeVector2D 0.0 (* -1.0 (* e (Variables|Default|GetOrnamentLift)))))
  (Widget|SetRenderOpacity (Variables|WB_MainMenu|GetSettingsCanvas) (Math|Float|Clamp(Float) (- (* 2.0 a) 1.0) 0.0 1.0)))""" % (btn("Button__Play"), btn("Button_Settings"), btn("Button_Quit"))

MM_EVENTS = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (!= (Variables|Default|GetSettingsAlpha) (Variables|Default|GetSettingsTarget))
    (Variables|Default|SetSettingsAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetSettingsAlpha) (Variables|Default|GetSettingsTarget) InDeltaTime 2.0))
    (CallFunction|ApplyMenuAnim)))

(event OnClicked(Button_Settings)
  (CallFunction|OpenSettings))"""

try:
    # ---- main menu ----
    T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": MMR, "widget": T.ref(MM + ".WB_MainMenu:WidgetTree.VerticalBox_321"), "bIsVariable": True})
    have = str(T.call(T.BT, "list_variables", {"blueprint": MMR}))
    for v in ("SettingsAlpha", "SettingsTarget", "OrnamentLift"):
        if v not in have:
            T.call(T.BT, "add_variable", {"blueprint": MMR, "name": v, "type_name": "float"})
    T.call(T.BT, "compile_blueprint", {"blueprint": MMR})
    for nm, code in (("ApplyMenuAnim", ANIM), ("OpenSettings", OPEN), ("CloseSettings", CLOSE)):
        setfn(MM, nm, code)
    for n in downstream(MM, "EventGraph", "AddEvent|OnClicked(Button_Settings)") + downstream(MM, "EventGraph", "AddEvent|UserInterface|EventTick"):
        BT_.delete_node(n)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MM, "EventGraph"), "code": MM_EVENTS})
    T.call(T.BT, "compile_blueprint", {"blueprint": MMR})
    L.append("MM status %s" % unreal.load_asset(MM).get_editor_property("status"))
    # ---- menu settings: Back closes the panel ----
    ms_new = replace_back(NEW)
    ms_new = ms_new[:ms_new.index("(event OnClicked(Button_MasterLeft)")]
    i = ms_new.index("(event OnClicked(Button_Back)"); j = ms_new.index("(event OnClicked(Button_WindowLeft)")
    ms_new = ms_new[:i] + """(event OnClicked(Button_Back)
  (for mm (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/Menus/WB_MainMenu.WB_MainMenu_C" :TopLevelOnly false)
    (Class|WBMainMenu|CloseSettings mm)))

""" + ms_new[j:]
    L.append("MS cleared %d" % clear_bodies(MS, "EventGraph"))
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MS, "EventGraph"), "code": ms_new})
    T.call(T.BT, "compile_blueprint", {"blueprint": MSR})
    L.append("MS status %s" % unreal.load_asset(MS).get_editor_property("status"))
    T.call(T.BT, "compile_blueprint", {"blueprint": MMR})
    L.append("MM status %s" % unreal.load_asset(MM).get_editor_property("status"))
    for g in ("OpenSettings", "ApplyMenuAnim", "EventGraph"):
        L.append("---- %s\n%s" % (g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MM, g)})))
    L.append("---- MS back\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MS, "EventGraph")})[:600])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
