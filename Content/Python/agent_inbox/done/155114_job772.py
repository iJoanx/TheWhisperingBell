import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump772.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    eff = unreal.load_asset("/Game/Sounds/Classes/SCl_Effects")
    for cls, mod in (("SoundCue", "/Script/Engine"), ("MetaSoundSource", "/Script/MetasoundEngine")):
        for x in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath(mod, cls)], package_paths=["/Game"], recursive_paths=True)):
            if str(x.package_name).startswith("/Game/Music"):
                continue
            a_ = unreal.load_asset(str(x.package_name))
            if a_.get_editor_property("sound_class_object") is None:
                a_.modify(); a_.set_editor_property("sound_class_object", eff)
                L.append("effects class -> %s" % x.package_name)
            else:
                L.append("kept %s (%s)" % (x.package_name, a_.get_editor_property("sound_class_object")))
    # anim row details to mirror
    def dump(path):
        o = unreal.load_object(None, path)
        out = {"cls": o.get_class().get_name()}
        for p in ("padding", "horizontal_alignment", "vertical_alignment", "size", "font", "color_and_opacity", "justification", "background_color", "widget_style", "is_focusable"):
            try:
                v = o.get_editor_property(p)
                out[p] = str(v)[:300]
            except Exception:
                pass
        return out
    base = WO + ".WB_Options:WidgetTree."
    for w in ("AnimStyleRow", "Button_AnimLeft", "AnimLeftArrow", "AnimStyleText", "Button_AnimRight", "AnimStyleLabel"):
        o = unreal.load_object(None, base + w)
        L.append("%s %s slot=%s" % (w, dump(base + w), dump(o.slot.get_path_name()) if o.slot else None))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
