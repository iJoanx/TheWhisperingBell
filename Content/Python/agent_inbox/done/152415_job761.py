import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump761.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bak749_WB_Options_EventGraph.txt"
L = []
WO = "/Game/Menus/WB_Options"
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])

def live(bp, g):
    return [n["refPath"] for n in T.call(T.BT, "find_nodes", {"graph": T.graph(bp, g), "title": ""})]

def clear(bp, g):
    n = 0
    for p in live(bp, g):
        if "FunctionEntry" in p or "FunctionResult" in p:
            continue
        T.call(T.BT, "delete_node", {"node": T.ref(p)}); n += 1
    return n

def setw(i):
    return """      (if (== (Variables|Default|GetResolutionindex) %d)
        (Utilities|Struct|SetmembersinWeightedBlendable (Utilities|Array|Get(aref) _array %d) 1.0)
        (else
          (Utilities|Struct|SetmembersinWeightedBlendable (Utilities|Array|Get(aref) _array %d) 0.0)))""" % (i, i, i)

FUNCS = {
"LoadDither": """(fn LoadDither ()
  (Variables|Default|SetResolutionindex 2)
  (if (SaveGame|DoesSaveGameExist "TWBSettings" 0)
    (bind _assg_twbsettings (Utilities|Casting|CastToSG_TWBSettings (SaveGame|LoadGamefromSlot "TWBSettings" 0))
      (:then (Variables|Default|SetResolutionindex (Math|Integer|Clamp(Integer) (Class|SGTWBSettings|GetDitherIndex _assg_twbsettings) 0 2))))))""",
"ApplyDither": None,
"SaveDither": """(fn SaveDither ()
  (bind _assg_twbsettings (Utilities|Casting|CastToSG_TWBSettings (SaveGame|CreateSaveGameObject "/Game/Menus/SG_TWBSettings.SG_TWBSettings_C"))
    (:then
      (Class|SGTWBSettings|SetDitherIndex _assg_twbsettings (Variables|Default|GetResolutionindex))
      (SaveGame|SaveGametoSlot _assg_twbsettings "TWBSettings" 0))))""",
}

PAUSE_BACK = """      (Utilities|IsValid (Variables|Default|GetPause)
        (:"Is Valid"
          (UserInterface|Viewport|AddToViewport (Variables|Default|SetPause (UserInterface|CreateWidget "/Game/Menus/WB_Pause.WB_Pause_C"))))
        (:"Is Not Valid"
          (bind _returnvalue (UserInterface|CreateWidget "/Game/Menus/WB_Pause.WB_Pause_C"))
          (bind _output_get (Variables|Default|SetPause _returnvalue))))"""

EVENTS = """(event OnClicked(Button_Back)
  (Widget|RemoveFromParent)
  (if (Variables|Default|GetFromMainMenu)
    (for _mm (Widget|GetAllWidgetsOfClass :WidgetClass "/Game/Menus/WB_MainMenu.WB_MainMenu_C" :TopLevelOnly false)
      (Widget|SetVisibility _mm "Visible"))
    (else
%s)))

(event OnClicked(Button_WindowLeft)
  (Variables|Default|SetWindowmode (Utilities|Enum|BytetoEnumEWindowMode (Math|Conversions|ToByte(Integer) (Math|Integer|Clamp(Integer) (- (Math|Conversions|ToInteger(Byte) (Variables|Default|GetWindowmode)) 1) 0 2)))))

(event OnClicked(Button_WindowRigt)
  (Variables|Default|SetWindowmode (Utilities|Enum|BytetoEnumEWindowMode (Math|Conversions|ToByte(Integer) (Math|Integer|Clamp(Integer) (+ (Math|Conversions|ToInteger(Byte) (Variables|Default|GetWindowmode)) 1) 0 2)))))

(event OnClicked(Button_ResolutionRight)
  (if (!= (Variables|Default|GetResolutionindex) 2)
    (Variables|Default|SetResolutionindex (+ (Variables|Default|GetResolutionindex) 1))
    (else
      (Variables|Default|SetResolutionindex 0)))
  (CallFunction|ApplyDither)
  (CallFunction|SaveDither))

(event OnClicked(Button_ResolutionLeft)
  (if (!= (Variables|Default|GetResolutionindex) 0)
    (Variables|Default|SetResolutionindex (- (Variables|Default|GetResolutionindex) 1))
    (else
      (Variables|Default|SetResolutionindex 2)))
  (CallFunction|ApplyDither)
  (CallFunction|SaveDither))

(event OnClicked(Button_Apply)
  (bind _returnvalue (Settings|GetGameUserSettings))
  (Settings|SetFullscreenMode _returnvalue (Variables|Default|GetWindowmode))
  (Settings|ApplyNonResolutionSettings _returnvalue)
  (Settings|SaveSettings _returnvalue)
  (CallFunction|SaveDither))

(event UserInterface|EventConstruct
  (bind _returnvalue (Settings|GetGameUserSettings))
  (Settings|LoadSettings _returnvalue)
  (Variables|Default|SetWindowmode (Settings|GetFullscreenMode _returnvalue))
  (Widget|SetText(Text) (Variables|WB_Options|GetAnimStyleText) (TWB|AnimationStyle|GetAnimStepRateText))
  (CallFunction|LoadDither)
  (CallFunction|ApplyDither))

(event OnClicked(Button_AnimLeft)
  (TWB|AnimationStyle|CycleAnimStepRate -1)
  (Widget|SetText(Text) (Variables|WB_Options|GetAnimStyleText) (TWB|AnimationStyle|GetAnimStepRateText)))

(event OnClicked(Button_AnimRight)
  (TWB|AnimationStyle|CycleAnimStepRate 1)
  (Widget|SetText(Text) (Variables|WB_Options|GetAnimStyleText) (TWB|AnimationStyle|GetAnimStepRateText)))""" % PAUSE_BACK

def write_dsl(gref, code):
    from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
    from editor_toolset.toolsets import blueprint_dsl
    graph = unreal.load_object(None, gref["refPath"])
    def cn(g, tid, pos, declaring_class=None):
        if tid == "Rendering|AddorUpdateBlendable":
            declaring_class = unreal.PostProcessVolume.static_class()
        return BT_.create_node(g, tid, pos, declaring_class)
    blueprint_dsl.Transpiler(graph, cn, BT_.connect_pins, BT_._get_node_info, BT_.set_pin_value,
                             lambda g: BT_.find_nodes(g), delete_node_fn=BT_.delete_node,
                             find_node_types_fn=lambda f: BT_.find_node_types(graph, f)).transpile(code)

try:
    wr = bpref(WO)
    vars_ = str(T.call(T.BT, "list_variables", {"blueprint": wr}))
    if "FromMainMenu" not in vars_:
        T.call(T.BT, "add_variable", {"blueprint": wr, "name": "FromMainMenu", "type_name": "bool"})
    L.append("types AllWidgets: %s" % T.call(T.BT, "find_node_types", {"graph": T.graph(WO, "EventGraph"), "type_id_filter": "AllWidgets", "context_pins": []}))
    ppv = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.PostProcessVolume) and "Pixel" in [str(t) for t in a.tags]][0]
    mats = [b.object.get_path_name() if b.object else None for b in ppv.settings.weighted_blendables.array]
    L.append("blendables: %s" % mats)
    tl = T.call(T.BT, "find_node_types", {"graph": T.graph(WO, "EventGraph"), "type_id_filter": "AddorUpdateBlendable", "context_pins": []})
    L.append("AddOrUpdate types: %s" % tl)
    tid = [t for t in tl if "PostProcessVolume" in t] or tl
    tid = tid[0]
    body = ""
    for i in (1, 2):
        body += """      (if (== (Variables|Default|GetResolutionindex) %d)
        (%s _aspostprocessvolume "%s" 1.0)
        (else
          (%s _aspostprocessvolume "%s" 0.0)))
""" % (i, tid, mats[i], tid, mats[i])
    FUNCS["ApplyDither"] = """(fn ApplyDither ()
  (bind _outactors (Actor|GetAllActorsOfClassWithTag "/Script/Engine.PostProcessVolume" "Pixel"))
  (for _array_element _outactors
    (bind _aspostprocessvolume (Utilities|Casting|CastToPostProcessVolume _array_element)
      (:then
%s))))""" % body.rstrip()
    L.append(FUNCS["ApplyDither"])
    for btn in ("Button_Back", "Button_WindowLeft", "Button_WindowRigt", "Button_ResolutionRight", "Button_ResolutionLeft",
                "Button_Apply", "Button_AnimLeft", "Button_AnimRight"):
        try:
            r = T.call(T.UMG, "BindToEventProperty", {"widgetBlueprint": T.ref(WO + ".WB_Options"), "eventName": "OnClicked",
                                                     "propertyName": btn, "propertyClass": T.ref("/Script/UMG.Button")})
            L.append("bind %s: %s" % (btn, r))
        except Exception as e:
            L.append("bind %s err %s" % (btn, str(e)[:400]))
    L.append("live nodes now: %s" % [n["refPath"].split(".")[-1] for n in T.call(T.BT, "find_nodes", {"graph": T.graph(WO, "EventGraph"), "title": ""})])
    pass
    try:
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(WO, "EventGraph"), "code": EVENTS})
        L.append("EventGraph written")
    except Exception as e:
        L.append("EventGraph write FAILED, restoring backup: %s" % str(e)[:1500])
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(WO, "EventGraph"), "code": open(BAK, encoding="utf-8").read()})
    # default index -> Psx
    L.append("compile: %s" % T.call(T.BT, "compile_blueprint", {"blueprint": wr}))
    cdo = unreal.get_default_object(unreal.load_object(None, WO + ".WB_Options_C"))
    try:
        cdo.set_editor_property("Resolutionindex", 2)
    except Exception as e:
        L.append("cdo idx: %s" % e)
    for g in list(FUNCS) + ["EventGraph"]:
        L.append("---- %s\n%s" % (g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(WO, g)})))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
