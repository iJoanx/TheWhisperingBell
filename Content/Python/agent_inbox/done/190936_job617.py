import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump617.txt", "w", encoding="utf-8").write("\n".join(out))
PKG = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry'
P = PKG + '.BP_WB_Sewer_Entry'; CS = P + ':UserConstructionScript'; EG = P + ':EventGraph'
def T(g, f, end):
    r = [t if isinstance(t, str) else t.get('type_id') for t in types(g, f)]
    s = [t for t in r if t.endswith(end)]
    log("types %r -> %s" % (f, s[:4] or r[:10])); return s[0]
def ins(ref): return info(ref)['input_pins']
def outs(ref): return info(ref)['output_pins']
def pk(lst, name=None, exec_=None):
    for p in lst:
        if exec_ is not None and (p['type_id'] == 'Exec') != exec_: continue
        if name is None or p['name'] == name: return p
    raise RuntimeError("pin %s not in %s" % (name, [(p['name'], p['type_id']) for p in lst]))
try:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(PKG)
    # 0. remember each placed manhole's current shaft location (before the snap logic changes)
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_class() == cls]
    saved = {}
    for a in acts:
        s = a.get_editor_property('Shaft')
        anc = [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == 'ShaftAnchor'][0]
        saved[a.get_actor_label()] = (s.get_actor_location() if s else anc.get_world_location(), s.get_actor_label() if s else None)
    log("manholes before: %s" % {k: (str(v[1])) for k, v in saved.items()})
    # 1. construction script: remove the automatic snap
    # 2. SnapToShaft custom event, callable in editor
    ev = call('add_event', {'blueprint': {'refPath': P}, 'event_name': 'SnapToShaft', 'position': {'x': 0, 'y': 1600}})
    ev = ev['refPath'] if isinstance(ev, dict) else str(ev)
    log("event: %s" % ev)
    evo = unreal.find_object(None, ev)
    flag = None
    for k in ('call_in_editor', 'b_call_in_editor'):
        try: evo.set_editor_property(k, True); flag = evo.get_editor_property(k); log("set %s -> %s" % (k, flag)); break
        except Exception as e: log("set %s failed: %s" % (k, str(e)[:150]))
    if not flag:
        try: log("props: %s" % [p for p in call('list_properties', {'instance': {'refPath': ev}}, OBT) if 'ditor' in str(p) or 'all' in str(p)])
        except Exception as e: log("list_properties err %s" % str(e)[:200])
        raise RuntimeError("could not set Call In Editor")
    x0, y0 = 0, 1600
    gs = node(EG, T(EG, 'Shaft', 'GetShaft'), x0 + 100, y0 + 150)
    isv = node(EG, T(EG, 'IsValid', 'Utilities|IsValid'), x0 + 300, y0)
    connect(pk(outs(ev), exec_=True), pk(ins(isv), exec_=True))
    connect(pk(outs(gs), exec_=False), pk(ins(isv), exec_=False))
    setw = node(EG, T(EG, 'SetWorldLocation', '|SetWorldLocation'), x0 + 650, y0)
    gan = node(EG, T(EG, 'ShaftAnchor', 'GetShaftAnchor'), x0 + 450, y0 + 160)
    gl = node(EG, T(EG, 'GetActorLocation', 'GetActorLocation'), x0 + 450, y0 + 250)
    connect(pk(outs(isv), 'Is Valid'), pk(ins(setw), exec_=True))
    connect(pk(outs(gan), exec_=False), pk(ins(setw), 'self'))
    connect(pk(outs(gs), exec_=False), pk(ins(gl), 'self'))
    connect(pk(outs(gl), 'ReturnValue'), pk(ins(setw), 'NewLocation'))
    try: setv(pk(ins(setw), 'bTeleport'), 'true')
    except Exception as e: log("teleport %s" % e)
    clr = node(EG, T(EG, 'Shaft', 'SetShaft'), x0 + 1000, y0)
    connect(pk(outs(setw), 'then'), pk(ins(clr), exec_=True))
    log("compile: %s" % compile_bp(P))
    log("\n== SnapToShaft\n" + "\n".join(l for l in dumpnodes(EG).splitlines() if any(k in l for k in (ev.split('.')[-1], gs.split('.')[-1], isv.split('.')[-1], setw.split('.')[-1], gan.split('.')[-1], gl.split('.')[-1], clr.split('.')[-1]))))
    log("== ConstructionScript\n" + dumpnodes(CS))
    # 3. existing manholes: snap to their current shaft and clear the reference
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_class() == cls]
    for a in acts:
        loc, sname = saved.get(a.get_actor_label(), (None, None))
        anc = [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == 'ShaftAnchor'][0]
        a.modify(); anc.modify()
        if loc is not None and sname:
            anc.set_world_location(loc, False, True)
        a.set_editor_property('Shaft', None)
        log("%s: shaft %s -> anchor at %s, Shaft cleared=%s" % (a.get_actor_label(), sname, anc.get_world_location(), a.get_editor_property('Shaft') is None))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2500:])
