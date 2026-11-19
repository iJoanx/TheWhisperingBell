import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump613.txt", "w", encoding="utf-8").write("\n".join(out))
PKG = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry'
P = PKG + '.BP_WB_Sewer_Entry'; CS = P + ':UserConstructionScript'
BEL = unreal.BlueprintEditorLibrary
def T(f, end):
    r = [t if isinstance(t, str) else t.get('type_id') for t in types(CS, f)]
    s = [t for t in r if t.endswith(end)]
    log("types %r -> %s" % (f, s or r[:10])); return s[0]
def ins(ref): return info(ref)['input_pins']
def outs(ref): return info(ref)['output_pins']
def pin(lst, name=None, exec_=None):
    for p in lst:
        if exec_ is not None and (p['type_id'] == 'Exec') != exec_: continue
        if name is None or p['name'] == name: return p
    raise RuntimeError("pin %s not in %s" % (name, [(p['name'], p['type_id']) for p in lst]))
try:
    bp = unreal.load_asset(PKG)
    # 1. Shaft -> soft object reference (Actor)
    pt = BEL.get_object_reference_type(unreal.Actor)
    for k in ('pin_category',):
        try: log("pin_category before: %s" % pt.get_editor_property(k))
        except Exception as e: log("read pin_category err %s" % e)
    pt.set_editor_property('pin_category', 'softobject')
    ok = BEL.change_member_variable_type(bp, 'Shaft', pt)
    log("change type: %s ; now: %s" % (ok, BEL.get_member_variable_type(bp, 'Shaft').get_editor_property('pin_category')))
    # 2. rebuild construction script
    entry = [x for x in nodes(CS) if 'FunctionEntry' in x][0]
    for x in nodes(CS):
        if x != entry: call('delete_node', {'node': {'refPath': x}})
    ep = info(entry)['position']; x0, y0 = ep['x'], ep['y']
    gs = node(CS, T('Shaft', 'GetShaft'), x0 + 60, y0 + 160)
    tobj = None
    for f in ('ToObject', 'Conv_SoftObjectReferenceToObject', 'Soft Object Reference'):
        try: tobj_t = T(f, 'ToObject(SoftObjectReference)'); break
        except Exception: tobj_t = None
    if not tobj_t:
        r = [t if isinstance(t, str) else t.get('type_id') for t in types(CS, 'Object')]
        log("object types: %s" % [t for t in r if 'Soft' in t][:20]); raise RuntimeError("no ToObject node")
    tobj = node(CS, tobj_t, x0 + 250, y0 + 160)
    cast = node(CS, T('CastToActor', 'CastToActor'), x0 + 450, y0)
    setw = node(CS, T('SetWorldLocation', '|SetWorldLocation'), x0 + 800, y0)
    gan = node(CS, T('ShaftAnchor', 'GetShaftAnchor'), x0 + 600, y0 + 180)
    gl = node(CS, T('GetActorLocation', 'GetActorLocation'), x0 + 650, y0 + 260)
    connect(pin(outs(gs), exec_=False), pin(ins(tobj), exec_=False))
    connect(pin(outs(entry), exec_=True), pin(ins(cast), exec_=True))
    connect(pin(outs(tobj), exec_=False), pin(ins(cast), 'Object'))
    as_actor = [p for p in outs(cast) if p['type_id'] != 'Exec'][0]
    connect(pin(outs(cast), 'then'), pin(ins(setw), exec_=True))
    connect(as_actor, pin(ins(gl), 'self'))
    connect(pin(outs(gan), exec_=False), pin(ins(setw), 'self'))
    connect(pin(outs(gl), 'ReturnValue'), pin(ins(setw), 'NewLocation'))
    try: setv(pin(ins(setw), 'bTeleport'), 'true')
    except Exception as e: log("teleport %s" % e)
    log("compile: %s" % compile_bp(P))
    log(dumpnodes(CS))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2500:])
