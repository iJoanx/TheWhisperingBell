import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump771.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    g = T.graph(WO, "EventGraph")
    for f in ("BreakVector2D", "ToText(String)", "ToText(Integer)", "ToFloat(Integer)", "ToString(Integer)", "Float|Clamp", "SetSoundMixClassOverride", "PushSoundMixModifier"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:10]))
    for t in ("Audio|SetSoundMixClassOverride", "Audio|PushSoundMixModifier", "Viewport|GetViewportSize"):
        r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": t})
        L.append("pins %s in=%s out=%s" % (t, [(p["name"], p["type_id"], p["value"]) for p in r["input_pins"]], [(p["name"], p["type_id"]) for p in r["output_pins"]]))
        T.call(T.BT, "delete_node", {"node": r["node"]})
    # sound assets
    at = unreal.AssetToolsHelpers.get_asset_tools()
    for nm, cls, fac in (("SCl_Music", unreal.SoundClass, unreal.SoundClassFactory()), ("SCl_Effects", unreal.SoundClass, unreal.SoundClassFactory()),
                         ("SMix_Settings", unreal.SoundMix, unreal.SoundMixFactory())):
        p = "/Game/Sounds/Classes/" + nm
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            a = at.create_asset(nm, "/Game/Sounds/Classes", cls, fac)
            L.append("created %s" % a)
        else:
            L.append("exists %s" % p)
    # music -> Music class
    ms = unreal.load_asset("/Game/Music/MS_Journeys")
    L.append("MS_Journeys class before: %s" % ms.get_editor_property("sound_class_object"))
    ms.modify()
    ms.set_editor_property("sound_class_object", unreal.load_asset("/Game/Sounds/Classes/SCl_Music"))
    L.append("MS_Journeys class now: %s" % ms.get_editor_property("sound_class_object"))
    aus = unreal.get_default_object(unreal.AudioSettings)
    for p in ("default_sound_class_name", "default_media_sound_class_name", "default_base_sound_mix"):
        try:
            L.append("AudioSettings %s=%s" % (p, aus.get_editor_property(p)))
        except Exception as e:
            L.append("AudioSettings %s err %s" % (p, e))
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
