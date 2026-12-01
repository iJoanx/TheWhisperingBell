import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump794.txt"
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


LD = "/Game/Menus/WB_Loading"
LDR = bpref(LD)
LB = LD + ".WB_Loading:WidgetTree."
MM = "/Game/Menus/WB_MainMenu"
MMR = bpref(MM)
GM = "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode"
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


def lo(n):
    return unreal.load_object(None, LB + n)
def ladd(cls, name, parent):
    a = {"widgetBlueprint": LDR, "widgetClass": T.ref(cls), "widgetDisplayName": name}
    if parent:
        a["parentWidget"] = T.ref(LB + parent)
    T.call(T.UMG, "AddWidget", a)
    return lo(name)

TICK = """(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (Variables|Default|SetElapsed (+ (Variables|Default|GetElapsed) InDeltaTime))
  (bind t (Variables|Default|GetElapsed))
  (Widget|SetRenderOpacity (Variables|WB_Loading|GetBell) (+ 0.7 (* 0.3 (Math|Trig|Sin(Radians) (* 2.5 t)))))
  (bind dots (% (Math|Float|Truncate (* 2.0 t)) 4))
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
          (Progress|SetPercent (Variables|WB_Loading|GetBar) (* 0.9 (/ t (+ t 2.0))))
          (bind done (Streaming|IsAllStreamingCompleted (WorldSubsystems|GetWorldPartitionSubsystem)))
          (if (and done (> t 1.5))
            (Variables|Default|SetDone true)))))))"""

PLAY = """(event OnClicked(Button__Play)
  (bind ld (UserInterface|CreateWidget "/Game/Menus/WB_Loading.WB_Loading_C"))
  (Class|WBLoading|SetIsTravel true ld)
  (UserInterface|Viewport|AddtoViewport ld 100)
  (Widget|SetVisibility (Variables|WB_MainMenu|GetButton__Play) "HitTestInvisible")
  (Utilities|FlowControl|Delay 0.15)
  (Game|OpenLevel(byObjectReference) "/Game/Levels/PersistentLevel_WP.PersistentLevel_WP")
  (Input|SetInputMode_GameOnly (Game|GetPlayerController 0) false))"""

GM_CODE = """(event EventBeginPlay
  (bind ld (UserInterface|CreateWidget "/Game/Menus/WB_Loading.WB_Loading_C"))
  (UserInterface|Viewport|AddtoViewport ld 100)
  (Utilities|FlowControl|Delay 0.5)
  (bind _opt (UserInterface|CreateWidget "/Game/Menus/WB_Options.WB_Options_C"))
  (Class|WBOptions|LoadDither _opt)
  (Class|WBOptions|ApplyAll _opt))"""

try:
    if unreal.EditorAssetLibrary.does_asset_exist(LD):
        unreal.EditorAssetLibrary.delete_asset(LD)
        L.append("deleted partial WB_Loading")
    if not unreal.EditorAssetLibrary.does_asset_exist(LD):
        T.call(T.UMG, "CreateWidgetBlueprint", {"folderPath": "/Game/Menus", "assetName": "WB_Loading", "parentClass": T.ref("/Script/UMG.UserWidget")})
    if not lo("Root"):
        root = ladd("/Script/UMG.CanvasPanel", "Root", None)
        root.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        blk = ladd("/Script/UMG.Image", "Black", "Root")
        blk.set_editor_property("color_and_opacity", unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
        ld_ = blk.slot.get_editor_property("layout_data")
        a = ld_.anchors; a.minimum = unreal.Vector2D(0, 0); a.maximum = unreal.Vector2D(1, 1); ld_.anchors = a
        o = ld_.offsets; o.left = 0; o.top = 0; o.right = 0; o.bottom = 0; ld_.offsets = o
        blk.slot.set_editor_property("layout_data", ld_)
        c = ladd("/Script/UMG.VerticalBox", "Center", "Root")
        ld_ = c.slot.get_editor_property("layout_data")
        a = ld_.anchors; a.minimum = unreal.Vector2D(0.5, 0.5); a.maximum = unreal.Vector2D(0.5, 0.5); ld_.anchors = a
        ld_.alignment = unreal.Vector2D(0.5, 0.5)
        o = ld_.offsets; o.left = 0; o.top = 0; o.right = 100; o.bottom = 100; ld_.offsets = o
        c.slot.set_editor_property("layout_data", ld_)
        c.slot.set_editor_property("auto_size", True)
        bell = ladd("/Script/UMG.Image", "Bell", "Center")
        br = bell.get_editor_property("brush")
        br.resource_object = unreal.load_asset("/Game/Menus/Asset/SVG/UI_Logo")
        try:
            br.image_size = unreal.DeprecateSlateVector2D(572.0, 272.0)
        except Exception as e:
            L.append("image size: %s" % e)
        bell.set_editor_property("brush", br)
        bell.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        tx = ladd("/Script/UMG.TextBlock", "LoadingText", "Center")
        f = unreal.load_object(None, "/Game/Menus/WB_Options.WB_Options:WidgetTree.AnimStyleLabel").get_editor_property("font")
        f.size = 36
        tx.set_editor_property("font", f)
        tx.set_editor_property("text", unreal.Text("Loading"))
        tx.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        tx.slot.set_editor_property("padding", unreal.Margin(0, 40, 0, 0))
        sz = ladd("/Script/UMG.SizeBox", "BarSize", "Center")
        sz.set_editor_property("width_override", 600.0); sz.set_editor_property("override_width_override", True)
        sz.set_editor_property("height_override", 8.0); sz.set_editor_property("override_height_override", True)
        sz.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        sz.slot.set_editor_property("padding", unreal.Margin(0, 24, 0, 0))
        bar = ladd("/Script/UMG.ProgressBar", "Bar", "BarSize")
        bar.set_editor_property("fill_color_and_opacity", unreal.LinearColor(0.9, 0.85, 0.75, 1.0))
        bar.set_editor_property("percent", 0.0)
        for w in ("Bell", "LoadingText", "Bar"):
            T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": LDR, "widget": T.ref(LB + w), "bIsVariable": True})
    have = str(T.call(T.BT, "list_variables", {"blueprint": LDR}))
    for v, ty in (("Elapsed", "float"), ("FadeT", "float"), ("Done", "bool"), ("IsTravel", "bool")):
        if v not in have:
            T.call(T.BT, "add_variable", {"blueprint": LDR, "name": v, "type_name": ty})
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": LDR})
    clear_bodies(LD, "EventGraph")
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(LD, "EventGraph"), "code": TICK})
    T.call(T.BT, "compile_blueprint", {"blueprint": LDR})
    L.append("LD status %s" % unreal.load_asset(LD).get_editor_property("status"))
    # main menu Play
    for n in downstream(MM, "EventGraph", "AddEvent|OnClicked(Button__Play)"):
        BT_.delete_node(n)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(MM, "EventGraph"), "code": PLAY})
    T.call(T.BT, "compile_blueprint", {"blueprint": MMR})
    L.append("MM status %s" % unreal.load_asset(MM).get_editor_property("status"))
    # game mode
    clear_bodies(GM, "EventGraph")
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(GM, "EventGraph"), "code": GM_CODE})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(GM)})
    L.append("GM status %s" % unreal.load_asset(GM).get_editor_property("status"))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(LD, "EventGraph")}))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(MM, "EventGraph")})[-900:])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
