import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    an = unreal.load_asset('/Game/Characters/Aalayah/Animations/Aalayah_Run')
    out.append("anim attrs: %s" % [f for f in dir(an) if any(k in f.lower() for k in ('model', 'controller', 'bone', 'track'))])
    out.append("AnimationLibrary: %s" % [f for f in dir(unreal.AnimationLibrary) if any(k in f.lower() for k in ('bone', 'track', 'model', 'controller', 'pose'))])
    for cls in ('AnimationDataController', 'AnimDataController', 'AnimationDataModel', 'AnimDataModel'):
        c = getattr(unreal, cls, None)
        if c: out.append("%s: %s" % (cls, [f for f in dir(c) if any(k in f.lower() for k in ('bone', 'track', 'rename', 'key', 'open', 'bracket'))]))
    for p in ('data_model', 'data_model_interface', 'controller'):
        try: out.append("prop %s -> %s" % (p, an.get_editor_property(p)))
        except Exception as e: out.append("prop %s ERR %s" % (p, str(e)[:80]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump521.txt", "w").write("\n".join(out))
