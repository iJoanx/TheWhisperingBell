import unreal
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump845.txt"
L = []
try:
    WC = "/Game/Menus/WB_Controls"
    tx = unreal.load_object(None, WC + ".WB_Controls:WidgetTree.ControlsText")
    lines = str(tx.get_editor_property("text")).split("\n")
    lines = [l for l in lines if not l.startswith("H ")]
    lines.insert(0, "H   Shrink controls")
    tx.set_editor_property("text", unreal.Text("\n".join(lines)))
    T.call(T.UMG, "CompileWidgetBlueprint", {"widgetBlueprint": T.ref(WC + ".WB_Controls")})
    L.append("\n".join(lines))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
