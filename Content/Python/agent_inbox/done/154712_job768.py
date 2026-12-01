import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump768.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    try:
        T.call(T.UMG, "GetWidgetDescription", {})
    except Exception as e:
        L.append("schema: %s" % str(e)[:1500])
    try:
        d = T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": T.ref(WO + ".WB_Options")})
        L.append("desc: " + json.dumps(d)[:30000])
    except Exception as e:
        L.append("desc err: %s" % str(e)[:1500])
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for cls in ("SoundClass", "SoundMix", "SoundCue", "SoundWave", "MetaSoundSource"):
        flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine" if cls != "MetaSoundSource" else "/Script/MetasoundEngine", cls)], package_paths=["/Game"], recursive_paths=True)
        a = ar.get_assets(flt)
        L.append("%s count %d: %s" % (cls, len(a), [str(x.package_name) for x in a][:25]))
    s = unreal.get_default_object(unreal.AudioSettings) if hasattr(unreal, "AudioSettings") else None
    if s:
        for p in ("default_sound_class_name", "default_base_sound_mix", "master_submix"):
            try:
                L.append("AudioSettings %s=%s" % (p, s.get_editor_property(p)))
            except Exception as e:
                L.append("AudioSettings %s err" % p)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
