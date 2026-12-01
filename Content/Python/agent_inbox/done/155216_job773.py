import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump773.txt"
L = []
WO = "/Game/Menus/WB_Options"
WBR = T.ref(WO + ".WB_Options")
BASE = WO + ".WB_Options:WidgetTree."
ROWS = [("RenderRes", "Render Res", "1080p"), ("Master", "Master Volume", "100"), ("Music", "Music Volume", "100"), ("Effects", "Effects Volume", "100")]

def obj(name):
    return unreal.load_object(None, BASE + name)

def add(cls, name, parent):
    r = T.call(T.UMG, "AddWidget", {"widgetBlueprint": WBR, "widgetClass": T.ref(cls), "widgetDisplayName": name,
                                    "parentWidget": T.ref(BASE + parent)})
    w = obj(name)
    if w is None:
        raise RuntimeError("AddWidget %s returned %s" % (name, str(r)[:300]))
    return w

def copy(src, dst, props):
    for p in props:
        try:
            dst.set_editor_property(p, src.get_editor_property(p))
        except Exception as e:
            L.append("copy %s.%s: %s" % (dst.get_name(), p, e))

SLOTP = ("padding", "horizontal_alignment", "vertical_alignment", "size")
TEXTP = ("font", "color_and_opacity", "justification")
BTNP = ("widget_style", "background_color", "color_and_opacity", "is_focusable")

def settext(w, s):
    w.set_editor_property("text", unreal.Text(s))

try:
    lab_src, row_src = obj("AnimStyleLabel"), obj("AnimStyleRow")
    bl, ba, bt, br = obj("Button_AnimLeft"), obj("AnimLeftArrow"), obj("AnimStyleText"), obj("Button_AnimRight")
    ra = obj("AnimRightArrow")
    for i, (key, label, val) in enumerate(ROWS):
        if obj(key + "Row"):
            L.append("%s exists, skip" % key); continue
        lab = add("/Script/UMG.TextBlock", key + "Label", "VerticalBox_21")
        copy(lab_src, lab, TEXTP); settext(lab, label); copy(lab_src.slot, lab.slot, SLOTP)
        T.call(T.UMG, "MoveWidget", {"widgetBlueprint": WBR, "widget": T.ref(lab.get_path_name()), "newParent": T.ref(BASE + "VerticalBox_21"), "childIndex": 3 + i})
        row = add("/Script/UMG.HorizontalBox", key + "Row", "VerticalBox")
        copy(row_src.slot, obj(key + "Row").slot, SLOTP)
        b1 = add("/Script/UMG.Button", "Button_%sLeft" % key, key + "Row"); copy(bl, b1, BTNP); copy(bl.slot, b1.slot, SLOTP)
        a1 = add("/Script/UMG.TextBlock", "%sLeftArrow" % key, "Button_%sLeft" % key); copy(ba, a1, TEXTP); settext(a1, "<"); copy(ba.slot, a1.slot, ("padding", "horizontal_alignment", "vertical_alignment"))
        tx = add("/Script/UMG.TextBlock", "%sText" % key, key + "Row"); copy(bt, tx, TEXTP); settext(tx, val); copy(bt.slot, tx.slot, SLOTP)
        b2 = add("/Script/UMG.Button", "Button_%sRight" % key, key + "Row"); copy(br, b2, BTNP); copy(br.slot, b2.slot, SLOTP)
        a2 = add("/Script/UMG.TextBlock", "%sRightArrow" % key, "Button_%sRight" % key); copy(ra, a2, TEXTP); settext(a2, ">"); copy(ra.slot, a2.slot, ("padding", "horizontal_alignment", "vertical_alignment"))
        for wn in ("Button_%sLeft" % key, "%sText" % key, "Button_%sRight" % key):
            T.call(T.UMG, "ToggleWidgetAsVariable", {"widgetBlueprint": WBR, "widget": T.ref(BASE + wn), "bIsVariable": True})
        L.append("row %s built" % key)
    settext(obj("TextBlock"), "Dither")
    # make room: both columns taller and start higher
    for col in ("VerticalBox_21", "VerticalBox"):
        s = obj(col).slot
        ld = s.get_editor_property("layout_data")
        off = ld.offsets
        L.append("%s offsets before %s" % (col, off))
        off.top = -420.0; off.bottom = 840.0
        ld.offsets = off
        s.set_editor_property("layout_data", ld)
    r = T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": WBR})
    L.append("compile %s status %s" % (r, unreal.load_asset(WO).get_editor_property("status")))
    L.append(T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": WBR})["description"][-4000:])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
