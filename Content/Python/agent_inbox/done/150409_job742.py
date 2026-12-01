import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump742.txt"
DSL = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dsl_%s.txt"
L = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume) and any(str(t) == "Pixel" for t in a.tags):
            s = a.get_editor_property("settings")
            wb = s.get_editor_property("weighted_blendables").get_editor_property("array")
            L.append("PPV %s unbound=%s" % (a.get_actor_label(), a.get_editor_property("unbound")))
            for i, b in enumerate(wb):
                o = b.get_editor_property("object")
                L.append("  [%d] w=%s %s" % (i, b.get_editor_property("weight"), o.get_path_name() if o else None))
    # main menu map PPVs are not loaded here; options widget variables + defaults
    for bp, cls in (("/Game/Menus/WB_Options", "WB_Options_C"), ("/Game/Menus/WB_MainMenu", "WB_MainMenu_C")):
        L.append("vars %s: %s" % (bp, T.call(T.BT, "list_variables", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})))
        gen = unreal.load_object(None, bp + "." + cls)
        cdo = unreal.get_default_object(gen)
        for v in ("resolutionindex", "Resolution", "Weight", "windowmode"):
            try:
                L.append("  default %s = %s" % (v, cdo.get_editor_property(v)))
            except Exception:
                pass
    for bp, g in (("/Game/Menus/WB_Options", "EventGraph"),):
        open(DSL % "WB_Options__EventGraph", "w", encoding="utf-8").write(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)}))
    # main menu widget tree
    r = T.call(T.UMG, "GetWidgetDescription", {"WidgetBlueprint": T.ref("/Game/Menus/WB_MainMenu.WB_MainMenu")})
    open(DSL % "WB_MainMenu__tree", "w", encoding="utf-8").write(json.dumps(r, indent=1) if not isinstance(r, str) else r)
    L.append("main menu tree saved")
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
