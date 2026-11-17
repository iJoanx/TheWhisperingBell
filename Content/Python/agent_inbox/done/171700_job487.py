import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump487.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for m in ('/Game/Characters/Hope/Animations/Teleport/M_Hope_Teleport_Aim', '/Game/Characters/Hope/Animations/Teleport/M_Hope_Teleport_Pull'):
        a = unreal.load_asset(m)
        props = {}
        for n in ('enable_root_motion_translation', 'enable_root_motion_rotation', 'blend_in', 'blend_out', 'blend_out_trigger_time', 'enable_auto_blend_out', 'sequence_length'):
            try: props[n] = str(a.get_editor_property(n))[:60]
            except Exception as e: props[n] = 'ERR'
        try:
            segs = a.get_editor_property('slot_anim_tracks')
            props['slots'] = [str(t.get_editor_property('slot_name')) for t in segs]
            sq = []
            for t in segs:
                for s in t.get_editor_property('anim_track').get_editor_property('anim_segments'):
                    r = s.get_editor_property('anim_reference')
                    sq.append((r.get_name() if r else None, r.get_editor_property('enable_root_motion') if r else None))
            props['seqs'] = sq
        except Exception as e: props['slots'] = 'ERR %s' % str(e)[:80]
        log("%s %s" % (m.split('/')[-1], props))
    P = '/Game/ThirdPerson/Blueprints/AC_Teleport.AC_Teleport'
    gr = call('list_graphs', {'blueprint': {'refPath': P}})
    for g in gr:
        r = g['refPath']
        log("==== " + r.split(':')[-1])
        try: log(dumpnodes(r))
        except Exception as e: log("ERR %s" % str(e)[:200])
    bp = unreal.load_asset(P.split('.')[0])
    cdo = unreal.get_default_object(bp.generated_class())
    try: log("replicates: %s" % cdo.get_editor_property('replicates'))
    except Exception as e: log("rep err %s" % str(e)[:100])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
