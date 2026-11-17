import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump516.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Aalayah/Blueprints/ABP_Aalayah.ABP_Aalayah'
try:
    gr = call('list_graphs', {'blueprint': {'refPath': P}})
    log("graphs: %s" % [g['refPath'].split(':')[-1] for g in gr])
    for g in gr:
        for x in infos(nodes(g['refPath'])):
            t = x['type_id']; ref = x['node']['refPath']
            vals = [(p['name'], p.get('value')) for p in x['input_pins'] if p.get('value') and 'face' in str(p.get('value')).lower()]
            if vals: log("PIN %s [%s] %s" % (ref.split(':')[-1], t, vals))
            if t.startswith('AnimGraph') or 'AnimGraphNode' in ref:
                o = unreal.load_object(None, ref)
                if o is None: continue
                try: txt = unreal.SystemLibrary.get_object_name(o)
                except Exception: txt = ''
                for prop in ('node',):
                    try:
                        s = str(o.get_editor_property(prop))
                        if 'face' in s.lower(): log("NODE %s: ...%s..." % (ref.split(':')[-1], s[max(0, s.lower().find('face') - 200): s.lower().find('face') + 80]))
                    except Exception: pass
    # anims played: which skeleton do the Aalayah anims use?
    for a in ('Aalayah_Idle_02', 'Aalayah_Jump', 'Aalayah_Run'):
        an = unreal.load_asset('/Game/Characters/Aalayah/Animations/' + a)
        log("%s skeleton=%s" % (a, an.get_editor_property('skeleton').get_path_name() if an else None))
    sk = unreal.load_asset('/Game/Characters/Aalayah/Meshes/Rat_Skeleton')
    try: log("Aalayah skeleton compatible list: %s" % [s.get_path_name() for s in sk.get_editor_property('compatible_skeletons')])
    except Exception as e: log("compat err %s" % str(e)[:100])
    sk2 = unreal.load_asset('/Game/Characters/Rat/Meshes/Rat_Skeleton')
    try: log("Rat skeleton compatible list: %s" % [s.get_path_name() for s in sk2.get_editor_property('compatible_skeletons')])
    except Exception as e: log("compat err %s" % str(e)[:100])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
