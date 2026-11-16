import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    hits = []
    for a in ar.get_all_assets():
        p = str(a.package_name)
        if not p.startswith('/Game/'): continue
        n = str(a.asset_name).lower()
        if any(k in n for k in ('foot', 'step', 'splash', 'swim', 'water')) and str(a.asset_class_path.asset_name) not in ('StaticMesh', 'Texture2D', 'Material', 'MaterialInstanceConstant'):
            hits.append("%s [%s]" % (p, a.asset_class_path.asset_name))
    out.append("\n".join(sorted(hits)[:150]))
    # notifies used in the walk/jog anims of Hope's ABP
    for p in ('/Game/Characters/Mannequins/Anims/Unarmed/Walk', '/Game/Characters/Mannequins/Anims/Unarmed/Jog'):
        for a in ar.get_assets_by_path(p, recursive=True)[:3]:
            s = a.get_asset()
            if isinstance(s, unreal.AnimSequence):
                ev = []
                for nt in s.get_editor_property('notifies'):
                    o = nt.get_editor_property('notify')
                    ev.append("%s@%.2f" % (o.get_class().get_name() if o else str(nt.get_editor_property('notify_name')), nt.get_editor_property('trigger_time_offset') + 0))
                out.append("%s notifies: %s" % (a.asset_name, ev[:8]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump397.txt", "w", encoding="utf-8").write("\n".join(out))
