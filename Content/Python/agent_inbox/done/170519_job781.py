import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump781.txt"
L = []
WO = "/Game/Menus/WB_Options"
WBR = T.ref(WO + ".WB_Options")
BASE = WO + ".WB_Options:WidgetTree."
def o(n):
    return unreal.load_object(None, BASE + n)
def desc():
    return T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": WBR})
try:
    # 1) both columns side by side in one HorizontalBox
    r = T.call(T.UMG, "WrapWidgets", {"widgetBlueprint": WBR, "widgets": [T.ref(BASE + "VerticalBox_21"), T.ref(BASE + "VerticalBox")],
                                      "wrapperClass": T.ref("/Script/UMG.HorizontalBox")})
    L.append("wrap1: %s" % str(r)[:400])
    d = desc()
    par = {w["widgetName"]: (w["parent"]["refPath"] if isinstance(w["parent"], dict) else w["parent"]) for w in d["widgets"]}
    cols = par["VerticalBox_21"].split(".")[-1]
    L.append("columns wrapper: %s" % cols)
    # 2) wrap that in a VerticalBox and move Apply/Back under it
    r = T.call(T.UMG, "WrapWidgets", {"widgetBlueprint": WBR, "widgets": [T.ref(BASE + cols)], "wrapperClass": T.ref("/Script/UMG.VerticalBox")})
    d = desc()
    par = {w["widgetName"]: (w["parent"]["refPath"] if isinstance(w["parent"], dict) else w["parent"]) for w in d["widgets"]}
    outer = par[cols].split(".")[-1]
    L.append("outer: %s" % outer)
    T.call(T.ObjectTools if hasattr(T, "ObjectTools") else T.UMG, "RenameWidget", {"widgetBlueprint": WBR, "widget": T.ref(BASE + outer), "newDisplayName": "OptionsPanel"}) if False else None
    for b in ("Button_Apply", "Button_Back"):
        T.call(T.UMG, "MoveWidget", {"widgetBlueprint": WBR, "widget": T.ref(BASE + b), "newParent": T.ref(BASE + outer), "childIndex": -1})
        s = o(b).slot
        s.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
        s.set_editor_property("padding", unreal.Margin(0.0, 20.0 if b == "Button_Apply" else 10.0, 0.0, 10.0))
    # 3) column slots: top aligned, auto size
    for c in ("VerticalBox_21", "VerticalBox"):
        s = o(c).slot
        s.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_TOP)
        s.set_editor_property("size", unreal.SlateChildSize(1.0, unreal.SlateSizeRule.AUTOMATIC))
    o(cols).slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    # 4) outer panel centred on screen and sized to its content
    cs = o(outer).slot
    ld = cs.get_editor_property("layout_data")
    a = ld.anchors; a.minimum = unreal.Vector2D(0.5, 0.5); a.maximum = unreal.Vector2D(0.5, 0.5); ld.anchors = a
    ld.alignment = unreal.Vector2D(0.5, 0.5)
    off = ld.offsets; off.left = 0.0; off.top = 0.0; off.right = 100.0; off.bottom = 100.0; ld.offsets = off
    cs.set_editor_property("layout_data", ld)
    cs.set_editor_property("auto_size", True)
    L.append("compile %s" % T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WBR}))
    L.append("status %s" % unreal.load_asset(WO).get_editor_property("status"))
    L.append("\n".join(l[:160] for l in desc()["description"].splitlines()))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
