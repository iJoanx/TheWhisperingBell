import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump834.txt"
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

SG = "/Game/Menus/SG_TWBSettings"
WC = "/Game/Menus/WB_Controls"; WCR = bpref(WC); CB = WC + ".WB_Controls:WidgetTree."
WP = "/Game/Menus/WB_Pause"; WPR = bpref(WP); PB = WP + ".WB_Pause:WidgetTree."
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
GM = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
FONT = unreal.load_object(None, "/Game/Menus/WB_Options.WB_Options:WidgetTree.AnimStyleLabel").get_editor_property("font")

CONTROLS = "\n".join([
    "W A S D / Arrows   Move",
    "Mouse   Look",
    "Space   Jump",
    "Shift   Run",
    "Ctrl   Crouch",
    "Z   Roll",
    "E   Interact / use doors",
    "Right Mouse   Aim (teleport)",
    "C   Switch camera",
    "F   Fly",
    "K   Toggle resolution",
    "T   Set time",
    "Esc / P   Pause",
    "H   Hide / show controls",
])

def wadd(wbr, base, cls, name, parent):
    a = {"widgetBlueprint": wbr, "widgetClass": T.ref(cls), "widgetDisplayName": name}
    if parent:
        a["parentWidget"] = T.ref(base + parent)
    T.call(T.UMG, "AddWidget", a)
    return unreal.load_object(None, base + name)

def font(size):
    f = unreal.load_object(None, "/Game/Menus/WB_Options.WB_Options:WidgetTree.AnimStyleLabel").get_editor_property("font")
    f.size = size
    return f

LOAD_C = """(fn ApplySaved ()
  (if (SaveGame|DoesSaveGameExist "TWBControls" 0)
    (bind sg (Utilities|Casting|CastToSG_TWBSettings (SaveGame|LoadGamefromSlot "TWBControls" 0))
      (:then
        (if (Class|SGTWBSettings|GetHideControls sg)
          (Widget|SetVisibility (Variables|WB_Controls|GetPanel) "Collapsed"))))))"""

TOGGLE_C = """(fn ToggleShown ()
  (bind hide (Widget|IsVisible (Variables|WB_Controls|GetPanel)))
  (if hide
    (Widget|SetVisibility (Variables|WB_Controls|GetPanel) "Collapsed")
    (else
      (Widget|SetVisibility (Variables|WB_Controls|GetPanel) "HitTestInvisible")))
  (bind sg (Utilities|Casting|CastToSG_TWBSettings (SaveGame|CreateSaveGameObject "/Game/Menus/SG_TWBSettings.SG_TWBSettings_C"))
    (:then
      (Class|SGTWBSettings|SetHideControls :self sg :HideControls hide)
      (SaveGame|SaveGametoSlot sg "TWBControls" 0))))"""

EV_C = """(event UserInterface|EventConstruct
  (CallFunction|ApplySaved))"""

PC_EV = """(event H (Key)
  (bind found (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/Menus/WB_Controls.WB_Controls_C" :TopLevelOnly true))
  (if (> (Utilities|Array|Length found) 0)
    (Class|WBControls|ToggleShown (Utilities|Array|Get(acopy) found 0))
    (else
      (UserInterface|Viewport|AddtoViewport (UserInterface|CreateWidget "/Game/Menus/WB_Controls.WB_Controls_C") 5))))"""

GM_CODE = """(event EventBeginPlay
  (bind pc (Game|GetPlayerController 0))
  (Input|SetInputMode_GameOnly pc false)
  (|SetbShowMouseCursor false pc)
  (bind ld (UserInterface|CreateWidget "/Game/Menus/WB_Loading.WB_Loading_C"))
  (UserInterface|Viewport|AddtoViewport ld 100)
  (UserInterface|Viewport|AddtoViewport (UserInterface|CreateWidget "/Game/Menus/WB_Controls.WB_Controls_C") 5)
  (Utilities|FlowControl|Delay 0.5)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|LoadDither _opt)
  (Class|WBOptions|ApplyAll _opt))"""

def weather_ev(btn, k):
    return """(event OnClicked(%s)
  (Class|BPWeatherManager|SetWeather :self (Actor|GetActorOfClass "/Game/Weather/BP_WeatherManager.BP_WeatherManager_C") :Weather %d :TransitionTime 3.0))
""" % (btn, k)

REFRESH_P = """(fn RefreshDebug ()
  (bind ch (Game|GetPlayerCharacter 0))
  (Widget|SetText(Text) (Variables|WB_Pause|GetDbgFlyText) (Utilities|Text|ToText(String) (select (AI|Components|NavMovement|IsFlying (Class|Character|GetCharacterMovement ch)) "Fly: On" "Fly: Off")))
  (Widget|SetText(Text) (Variables|WB_Pause|GetDbgCollisionText) (Utilities|Text|ToText(String) (select (Collision|GetActorEnableCollision ch) "Collision: On" "Collision: Off"))))"""

PAUSE_EV = """(event UserInterface|EventConstruct
  (CallFunction|RefreshDebug))

(event OnClicked(Button_DbgFly)
  (bind cm (Class|Character|GetCharacterMovement (Game|GetPlayerCharacter 0)))
  (if (AI|Components|NavMovement|IsFlying cm)
    (Pawn|Components|CharacterMovement|SetMovementMode cm "MOVE_Walking")
    (else
      (Pawn|Components|CharacterMovement|SetMovementMode cm "MOVE_Flying")))
  (CallFunction|RefreshDebug))

(event OnClicked(Button_DbgCollision)
  (bind ch (Game|GetPlayerCharacter 0))
  (Collision|SetActorEnableCollision ch (not (Collision|GetActorEnableCollision ch)))
  (CallFunction|RefreshDebug))

""" + weather_ev("Button_WClear", 0) + "\n" + weather_ev("Button_WRain", 1) + "\n" + weather_ev("Button_WSnow", 2) + "\n" + weather_ev("Button_WStorm", 3) + "\n" + weather_ev("Button_WBlizzard", 4)

try:
    # --- save game field ---
    if "HideControls" not in str(T.call(T.BT, "list_variables", {"blueprint": bpref(SG)})):
        T.call(T.BT, "add_variable", {"blueprint": bpref(SG), "name": "HideControls", "type_name": "bool"})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(SG)})
    # --- WB_Controls ---
    if not unreal.EditorAssetLibrary.does_asset_exist(WC):
        T.call(T.UMG, "CreateWidgetBlueprint", {"folderPath": "/Game/Menus", "assetName": "WB_Controls", "parentClass": T.ref("/Script/UMG.UserWidget")})
    if not unreal.load_object(None, CB + "Root"):
        root = wadd(WCR, CB, "/Script/UMG.CanvasPanel", "Root", None)
        root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
    if not unreal.load_object(None, CB + "Panel"):
        pnl = wadd(WCR, CB, "/Script/UMG.Border", "Panel", "Root")
        pnl.set_editor_property("brush_color", unreal.LinearColor(0.0, 0.0, 0.0, 0.45))
        pnl.set_editor_property("padding", unreal.Margin(18, 12, 18, 12))
        pnl.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        ld = pnl.slot.get_editor_property("layout_data")
        o = ld.offsets; o.left = 30.0; o.top = 30.0; o.right = 100.0; o.bottom = 100.0; ld.offsets = o
        pnl.slot.set_editor_property("layout_data", ld)
        pnl.slot.set_editor_property("auto_size", True)
    if not unreal.load_object(None, CB + "ControlsText"):
        tx = wadd(WCR, CB, "/Script/UMG.TextBlock", "ControlsText", "Panel")
        tx.set_editor_property("font", font(22))
        tx.set_editor_property("text", unreal.Text(CONTROLS))
        tx.set_editor_property("shadow_offset", unreal.Vector2D(2.0, 2.0))
        tx.set_editor_property("shadow_color_and_opacity", unreal.LinearColor(0, 0, 0, 0.8))
    T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WCR, "widget": T.ref(CB + "Panel"), "bIsVariable": True})
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WCR})
    flush()
    for fn, code in (("ApplySaved", LOAD_C), ("ToggleShown", TOGGLE_C)):
        setfn(WC, fn, code)
    clear_bodies(WC, "EventGraph")
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(WC, "EventGraph"), "code": EV_C})
    T.call(T.BT, "compile_blueprint", {"blueprint": WCR})
    L.append("WB_Controls %s" % unreal.load_asset(WC).get_editor_property("status"))
    flush()
    # --- H key on the player character ---
    have_h = any(BT_._get_node_info(n).type_id == "Input|KeyboardEvents|H" for n in BT_.find_nodes(unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])))
    if not have_h:
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(PC, "EventGraph"), "code": PC_EV})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(PC)})
    L.append("BP_Master_PC %s" % unreal.load_asset(PC).get_editor_property("status"))
    # --- game mode shows it at start ---
    clear_bodies(GM, "EventGraph")
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(GM, "EventGraph"), "code": GM_CODE})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(GM)})
    L.append("GM %s" % unreal.load_asset(GM).get_editor_property("status"))
    # --- pause menu debug panel ---
    if not unreal.load_object(None, PB + "DebugPanel"):
        dp = wadd(WPR, PB, "/Script/UMG.VerticalBox", "DebugPanel", "CanvasPanel_12")
        ld = dp.slot.get_editor_property("layout_data")
        a = ld.anchors; a.minimum = unreal.Vector2D(1.0, 0.5); a.maximum = unreal.Vector2D(1.0, 0.5); ld.anchors = a
        ld.alignment = unreal.Vector2D(1.0, 0.5)
        o = ld.offsets; o.left = -60.0; o.top = 0.0; o.right = 100.0; o.bottom = 100.0; ld.offsets = o
        dp.slot.set_editor_property("layout_data", ld)
        dp.slot.set_editor_property("auto_size", True)
        tt = wadd(WPR, PB, "/Script/UMG.TextBlock", "DebugTitle", "DebugPanel")
        tt.set_editor_property("font", font(40)); tt.set_editor_property("text", unreal.Text("Debug"))
        tt.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        tt.slot.set_editor_property("padding", unreal.Margin(0, 0, 0, 12))
        src_btn = unreal.load_object(None, PB + "Button_Resume")
        for btn, txt, label in (("Button_DbgFly", "DbgFlyText", "Fly: Off"), ("Button_DbgCollision", "DbgCollisionText", "Collision: On"),
                                ("Button_WClear", "WClearText", "Weather: Clear"), ("Button_WRain", "WRainText", "Weather: Rain"),
                                ("Button_WSnow", "WSnowText", "Weather: Snow"), ("Button_WStorm", "WStormText", "Weather: Storm"),
                                ("Button_WBlizzard", "WBlizzardText", "Weather: Blizzard")):
            b = wadd(WPR, PB, "/Script/UMG.Button", btn, "DebugPanel")
            for p in ("widget_style", "background_color"):
                b.set_editor_property(p, src_btn.get_editor_property(p))
            b.slot.set_editor_property("padding", unreal.Margin(0, 4, 0, 4))
            b.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_RIGHT)
            t = wadd(WPR, PB, "/Script/UMG.TextBlock", txt, btn)
            t.set_editor_property("font", font(32)); t.set_editor_property("text", unreal.Text(label))
            T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WPR, "widget": T.ref(PB + btn), "bIsVariable": True})
        for t in ("DbgFlyText", "DbgCollisionText"):
            T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WPR, "widget": T.ref(PB + t), "bIsVariable": True})
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WPR})
    flush()
    for btn in ("Button_DbgFly", "Button_DbgCollision", "Button_WClear", "Button_WRain", "Button_WSnow", "Button_WStorm", "Button_WBlizzard"):
        try:
            T.call(T.UMG, "BindToEventProperty", {"widgetBlueprint": WPR, "eventName": "OnClicked", "propertyName": btn, "propertyClass": T.ref("/Script/UMG.Button")})
        except Exception as e:
            L.append("bind %s: %s" % (btn, str(e)[:150]))
    setfn(WP, "RefreshDebug", REFRESH_P)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(WP, "EventGraph"), "code": PAUSE_EV})
    T.call(T.BT, "compile_blueprint", {"blueprint": WPR})
    L.append("WB_Pause %s" % unreal.load_asset(WP).get_editor_property("status"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
