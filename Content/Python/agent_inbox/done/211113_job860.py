import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump860.txt"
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
BASE = """(fn ApplySewerView (InSewer)
  (CallFunction|SetSewerLayer :InSewer InSewer)
  (CallFunction|SetSurfaceLayers :InSewer InSewer)
  (CallFunction|SetSkyEffects :InSewer InSewer)
  (Development|PrintString :InString (Utilities|String|Append "SEWER VIEW  in sewer = " (Utilities|String|ToString(Boolean) InSewer)) :Duration 10.0)"""
LATER = """
  (Utilities|FlowControl|Delay 1.0)
  (Development|PrintString :InString (Utilities|String|Append "SEWER VIEW  DL_Sky state after 1s (0 unloaded, 1 loaded, 2 activated) = " (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceRuntimeState (WorldPartition|GetDataLayerManager) (DataLayers|GetDataLayerInstanceFromAsset (WorldPartition|GetDataLayerManager) "/Game/Houses/DataLayers/DL_Sky.DL_Sky")))) :Duration 10.0)"""

FLY = """(fn ToggleFly ()
  (bind cm (Variables|Character|GetCharacterMovement))
  (if (AI|Components|NavMovement|IsFlying cm)
    (Pawn|Components|CharacterMovement|SetMovementMode cm "MOVE_Falling")
    (else
      (Pawn|Components|CharacterMovement|SetMovementMode cm "MOVE_Flying")))
  (Development|PrintString :InString (select (AI|Components|NavMovement|IsFlying cm) "Fly: on" "Fly: off") :Duration 2.0))"""

NOCLIP = """(fn ToggleCollision ()
  (Collision|SetActorEnableCollision :self self :bNewActorEnableCollision (not (Collision|GetActorEnableCollision self)))
  (Development|PrintString :InString (select (Collision|GetActorEnableCollision self) "Collision: on" "Collision: off (no-clip)") :Duration 2.0))"""

def wire_key(gobj, type_id, pin_name, fn, y):
    ns = [n for n in BT_.find_nodes(gobj) if BT_._get_node_info(n).type_id == type_id]
    if not ns:
        ns = [BT_.create_node(gobj, type_id, unreal.IntPoint(0, y))]
    pin = [p for p in BT_._get_node_info(ns[0]).output_pins if p.name == pin_name][0]
    if pin.connected_pins:
        return "%s already wired" % type_id
    call = BT_.create_node(gobj, "CallFunction|" + fn, unreal.IntPoint(400, y))
    cin = [p for p in BT_._get_node_info(call).input_pins if p.type_id == "Exec"][0]
    BT_.connect_pins(pin.pin_id, cin.pin_id)
    return "%s -> %s" % (type_id, fn)

try:
    # F = fly, N = collision, on the player character
    flush()
    gobj = unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])
    fly_t = [t for t in T.call(T.BT, "find_node_types", {"graph": T.graph(PC, "EventGraph"), "type_id_filter": "IA_Fly", "context_pins": []})]
    L.append("fly types %s" % fly_t)
    # which IA_Fly does the active mapping use, and which IA_Jump does the character listen to?
    jump = [n for n in BT_.find_nodes(gobj) if "IA_Jump" in BT_._get_node_info(n).type_id][0]
    jpath = jump.get_editor_property("input_action").get_path_name()
    want = jpath.rsplit("/", 1)[0] + "/IA_Fly.IA_Fly"
    for imc in ("/Game/Input/IMC_Default", "/Game/ThirdPerson/Input/IMC_Default"):
        m = unreal.load_asset(imc)
        L.append("%s IA_Fly -> %s" % (imc, [x.get_editor_property("action").get_path_name() for x in m.get_editor_property("default_key_mappings").get_editor_property("mappings") if x.get_editor_property("action") and x.get_editor_property("action").get_name() == "IA_Fly"]))
    L.append("jump action %s, want %s" % (jpath, want))
    existing = [n for n in BT_.find_nodes(gobj) if n.get_class().get_name() == "K2Node_EnhancedInputAction" and n.get_editor_property("input_action") and n.get_editor_property("input_action").get_name() == "IA_Fly"]
    if not existing:
        node = BT_.create_node(gobj, "Input|EnhancedActionEvents|IA_Fly", unreal.IntPoint(0, 6600))
        if node.get_editor_property("input_action").get_path_name() != want:
            node.set_editor_property("input_action", unreal.load_asset(want.split(".")[0]))
            node.reconstruct_node() if hasattr(node, "reconstruct_node") else None
        existing = [node]
    L.append("fly node action %s" % existing[0].get_editor_property("input_action").get_path_name())
    pin = [p for p in BT_._get_node_info(existing[0]).output_pins if p.name == "Started"][0]
    if not pin.connected_pins:
        call = BT_.create_node(gobj, "CallFunction|ToggleFly", unreal.IntPoint(400, 6600))
        cin = [p for p in BT_._get_node_info(call).input_pins if p.type_id == "Exec"][0]
        BT_.connect_pins(pin.pin_id, cin.pin_id)
        L.append("IA_Fly Started -> ToggleFly")
    L.append(wire_key(gobj, "Input|KeyboardEvents|N", "Pressed", "ToggleCollision", 6900))
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(PC)})
    L.append("BP_Master_PC %s" % unreal.load_asset(PC).get_editor_property("status"))
    tx = unreal.load_object(None, WC + ".WB_Controls:WidgetTree.ControlsText")
    lines = [l for l in str(tx.get_editor_property("text")).split("\n") if not l.startswith(("F ", "N "))]
    i = [k for k, l in enumerate(lines) if l.startswith("L ")]
    i = i[0] if i else len(lines) - 1
    lines[i:i] = ["F   Fly on / off (debug)", "N   Collision on / off (debug)"]
    tx.set_editor_property("text", unreal.Text("\n".join(lines)))
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": T.ref(WC + ".WB_Controls")})
    L.append("\n".join(lines))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
