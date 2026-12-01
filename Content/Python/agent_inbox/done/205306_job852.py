import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump852.txt"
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
TORCH = "/Game/Debug/BP_DebugTorch"
TCLS = TORCH + ".BP_DebugTorch_C"
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
WP = "/Game/Menus/WB_Pause"; WPR = bpref(WP); PB = WP + ".WB_Pause:WidgetTree."
WC = "/Game/Menus/WB_Controls"

TOGGLE = """(fn ToggleTorch ()
  (bind t (Actor|GetActorOfClass "%(c)s"))
  (if (Utilities|IsValid t)
    (Actor|DestroyActor :self t)
    (else
      (bind n (Game|SpawnActorfromClass :Class "%(c)s" :SpawnTransform (Transformation|GetActorTransform)))
      (Transformation|AttachActorToComponent :self n :Parent (Variables|Character|GetMesh) :SocketName "head" :LocationRule "SnapToTarget" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false))))""" % {"c": TCLS}

REFRESH_P = """(fn RefreshDebug ()
  (bind ch (Game|GetPlayerCharacter 0))
  (Widget|SetText(Text) (Variables|WB_Pause|GetDbgFlyText) (Utilities|Text|ToText(String) (select (AI|Components|NavMovement|IsFlying (Class|Character|GetCharacterMovement ch)) "Fly: On" "Fly: Off")))
  (Widget|SetText(Text) (Variables|WB_Pause|GetDbgCollisionText) (Utilities|Text|ToText(String) (select (Collision|GetActorEnableCollision ch) "Collision: On" "Collision: Off")))
  (Widget|SetText(Text) (Variables|WB_Pause|GetDbgTorchText) (Utilities|Text|ToText(String) (select (Utilities|IsValid (Actor|GetActorOfClass "%s")) "Torch: On" "Torch: Off"))))""" % TCLS

PAUSE_EV = """(event OnClicked(Button_DbgTorch)
  (bind pc (Utilities|Casting|CastToBP_Master_PC (Game|GetPlayerCharacter 0))
    (:then
      (Class|BPMasterPC|ToggleTorch pc)
      (CallFunction|RefreshDebug))))"""

try:
    # --- the torch actor: hidden sphere that still lights the scene ---
    if not unreal.EditorAssetLibrary.does_asset_exist(TORCH):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.Actor)
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_DebugTorch", "/Game/Debug", unreal.Blueprint, f)
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        h, fail = sds.add_new_subobject(params)
        sds.rename_subobject(h, unreal.Text("TorchSphere"))
        comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        comp.set_editor_property("static_mesh", unreal.load_asset("/Engine/BasicShapes/Sphere"))
        comp.set_editor_property("override_materials", [unreal.load_asset("/Game/Level/WhisperingBell/Materials/Main/MI_Emissive_2200_50")])
        comp.set_editor_property("relative_scale3d", unreal.Vector(0.3, 0.3, 0.3))
        comp.set_editor_property("hidden_in_game", True)
        comp.set_editor_property("affect_indirect_lighting_while_hidden", True)
        comp.set_editor_property("affect_distance_field_lighting", True)
        comp.set_editor_property("cast_shadow", False)
        comp.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        comp.set_collision_profile_name("NoCollision")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        L.append("BP_DebugTorch created (fail=%s)" % fail)
    flush()
    # --- ToggleTorch on the character + L key ---
    setfn(PC, "ToggleTorch", TOGGLE)
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(PC)})
    gobj = unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])
    ls = [n for n in BT_.find_nodes(gobj) if BT_._get_node_info(n).type_id == "Input|KeyboardEvents|L"]
    if not ls:
        ls = [BT_.create_node(gobj, "Input|KeyboardEvents|L", unreal.IntPoint(0, 6300))]
    pressed = [p for p in BT_._get_node_info(ls[0]).output_pins if p.name == "Pressed"][0]
    if not pressed.connected_pins:
        call = BT_.create_node(gobj, "CallFunction|ToggleTorch", unreal.IntPoint(300, 6300))
        cin = [p for p in BT_._get_node_info(call).input_pins if p.type_id == "Exec"][0]
        BT_.connect_pins(pressed.pin_id, cin.pin_id)
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(PC)})
    L.append("BP_Master_PC %s" % unreal.load_asset(PC).get_editor_property("status"))
    # --- pause debug panel button ---
    if not unreal.load_object(None, PB + "Button_DbgTorch"):
        src_btn = unreal.load_object(None, PB + "Button_DbgCollision")
        T.call(T.UMG, "AddWidget", {"widgetBlueprint": WPR, "widgetClass": T.ref("/Script/UMG.Button"), "widgetDisplayName": "Button_DbgTorch", "parentWidget": T.ref(PB + "DebugPanel")})
        T.call(T.UMG, "MoveWidget", {"widgetBlueprint": WPR, "widget": T.ref(PB + "Button_DbgTorch"), "newParent": T.ref(PB + "DebugPanel"), "childIndex": 3})
        b = unreal.load_object(None, PB + "Button_DbgTorch")
        for p in ("widget_style", "background_color"):
            b.set_editor_property(p, src_btn.get_editor_property(p))
        b.slot.set_editor_property("padding", src_btn.slot.get_editor_property("padding"))
        b.slot.set_editor_property("horizontal_alignment", src_btn.slot.get_editor_property("horizontal_alignment"))
        T.call(T.UMG, "AddWidget", {"widgetBlueprint": WPR, "widgetClass": T.ref("/Script/UMG.TextBlock"), "widgetDisplayName": "DbgTorchText", "parentWidget": T.ref(PB + "Button_DbgTorch")})
        t = unreal.load_object(None, PB + "DbgTorchText")
        t.set_editor_property("font", unreal.load_object(None, PB + "DbgCollisionText").get_editor_property("font"))
        t.set_editor_property("text", unreal.Text("Torch: Off"))
        for w in ("Button_DbgTorch", "DbgTorchText"):
            T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WPR, "widget": T.ref(PB + w), "bIsVariable": True})
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WPR})
    flush()
    try:
        T.call(T.UMG, "BindToEventProperty", {"widgetBlueprint": WPR, "eventName": "OnClicked", "propertyName": "Button_DbgTorch", "propertyClass": T.ref("/Script/UMG.Button")})
    except Exception as e:
        L.append("bind: %s" % str(e)[:150])
    setfn(WP, "RefreshDebug", REFRESH_P)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(WP, "EventGraph"), "code": PAUSE_EV})
    T.call(T.BT, "compile_blueprint", {"blueprint": WPR})
    L.append("WB_Pause %s" % unreal.load_asset(WP).get_editor_property("status"))
    # --- controls list ---
    tx = unreal.load_object(None, WC + ".WB_Controls:WidgetTree.ControlsText")
    lines = str(tx.get_editor_property("text")).split("\n")
    if not any(l.startswith("L ") for l in lines):
        lines.insert(len(lines) - 1, "L   Torch (debug)")
        tx.set_editor_property("text", unreal.Text("\n".join(lines)))
        T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": T.ref(WC + ".WB_Controls")})
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(PC, "ToggleTorch")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
