import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump788.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
MS = "/Game/Menus/WB_MenuSettings"
MMR = T.ref(MM + ".WB_MainMenu")
MSR = T.ref(MS + ".WB_MenuSettings")
MB = MM + ".WB_MainMenu:WidgetTree."
SB = MS + ".WB_MenuSettings:WidgetTree."
def mo(n):
    return unreal.load_object(None, MB + n)
def so(n):
    return unreal.load_object(None, SB + n)
def parents(wbr):
    d = T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": wbr})
    return {w["widgetName"]: (w["parent"]["refPath"].split(".")[-1] if isinstance(w["parent"], dict) else None) for w in d["widgets"]}
def add(wbr, base, cls, name, parent):
    T.call(T.UMG, "AddWidget", {"widgetBlueprint": wbr, "widgetClass": T.ref(cls), "widgetDisplayName": name, "parentWidget": T.ref(base + parent)})
    return unreal.load_object(None, base + name)
try:
    # ---------- WB_MenuSettings: compact stacked copy of WB_Options ----------
    if not unreal.EditorAssetLibrary.does_asset_exist(MS):
        unreal.EditorAssetLibrary.duplicate_asset("/Game/Menus/WB_Options", MS)
        L.append("duplicated WB_Options -> WB_MenuSettings")
    if so("Image_35"):
        T.call(T.UMG, "RemoveWidget", {"widgetBlueprint": MSR, "widget": T.ref(SB + "Image_35")})
    if so("CanvasPanel_12"):
        T.call(T.UMG, "ReplaceWidgetWithChild", {"widgetBlueprint": MSR, "widgetToReplace": T.ref(SB + "CanvasPanel_12")})
    L.append("MS parents: %s" % parents(MSR))
    if not so("Stack"):
        add(MSR, SB, "/Script/UMG.VerticalBox", "Stack", "VerticalBox_0")
        T.call(T.UMG, "MoveWidget", {"widgetBlueprint": MSR, "widget": T.ref(SB + "Stack"), "newParent": T.ref(SB + "VerticalBox_0"), "childIndex": 0})
        so("Stack").slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        pairs = [("TextBlock_28", "HorizontalBox_43"), ("TextBlock", "HorizontalBox"), ("AnimStyleLabel", "AnimStyleRow"), ("RenderResLabel", "RenderResRow")]
        for lab, row in pairs:
            for w in (lab, row):
                T.call(T.UMG, "MoveWidget", {"widgetBlueprint": MSR, "widget": T.ref(SB + w), "newParent": T.ref(SB + "Stack"), "childIndex": -1})
                s = so(w).slot
                s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
                s.set_editor_property("padding", unreal.Margin(0.0, 18.0, 0.0, 0.0) if w == lab else unreal.Margin(0.0, 0.0, 0.0, 6.0))
            for c in so(row).get_all_children() if hasattr(so(row), "get_all_children") else []:
                if isinstance(c, unreal.Button):
                    c.slot.set_editor_property("padding", unreal.Margin(0.0, 2.0, 0.0, 2.0))
        if so("HorizontalBox_4"):
            T.call(T.UMG, "RemoveWidget", {"widgetBlueprint": MSR, "widget": T.ref(SB + "HorizontalBox_4")})
    L.append("MS compile %s" % T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": MSR}))
    L.append("\n".join(l[:120] for l in T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": MSR})["description"].splitlines()))

    # ---------- WB_MainMenu: overlay with a settings layer ----------
    p = parents(MMR)
    if p.get("MenuVerticalBox") == "ScaleBoxLogo":
        mvb_slot = mo("MenuVerticalBox").slot
        ha, va = mvb_slot.get_editor_property("horizontal_alignment"), mvb_slot.get_editor_property("vertical_alignment")
        T.call(T.UMG, "WrapWidgets", {"widgetBlueprint": MMR, "widgets": [T.ref(MB + "MenuVerticalBox")], "wrapperClass": T.ref("/Script/UMG.Overlay")})
        p = parents(MMR)
        ov = p["MenuVerticalBox"]
        T.call(T.UMG, "RenameWidget", {"widgetBlueprint": MMR, "widget": T.ref(MB + ov), "newDisplayName": "MenuOverlay"})
        mo("MenuOverlay").slot.set_editor_property("horizontal_alignment", ha)
        mo("MenuOverlay").slot.set_editor_property("vertical_alignment", va)
        s = mo("MenuVerticalBox").slot
        s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    if not mo("SettingsCanvas"):
        cv = add(MMR, MB, "/Script/UMG.CanvasPanel", "SettingsCanvas", "MenuOverlay")
        cv.slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
        cv.slot.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
        cv.set_editor_property("render_transform", mo("MenuVerticalBox").get_editor_property("render_transform"))
        cv.set_editor_property("visibility", unreal.SlateVisibility.HIT_TEST_INVISIBLE)
        cv.set_editor_property("render_opacity", 0.0)
        sc = add(MMR, MB, "/Script/UMG.ScaleBox", "SettingsScale", "SettingsCanvas")
        sc.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
        sc.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
        ld = sc.slot.get_editor_property("layout_data")
        a = ld.anchors; a.minimum = unreal.Vector2D(0.0, 0.0); a.maximum = unreal.Vector2D(1.0, 1.0); ld.anchors = a
        o = ld.offsets; o.left = 0.0; o.top = 40.0; o.right = 0.0; o.bottom = 40.0; ld.offsets = o
        sc.slot.set_editor_property("layout_data", ld)
        add(MMR, MB, MS + ".WB_MenuSettings_C", "MenuSettings", "SettingsScale")
    for w in ("SizeBox_1", "SizeBox_3", "MenuVerticalBox", "SettingsCanvas", "MenuSettings"):
        T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": MMR, "widget": T.ref(MB + w), "bIsVariable": True})
    L.append("MM compile %s" % T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": MMR}))
    L.append("\n".join(l[:120] for l in T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": MMR})["description"].splitlines()))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
