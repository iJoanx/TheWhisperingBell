import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump606.txt", "w", encoding="utf-8").write("\n".join(out))
PKG = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry'
P = PKG + '.BP_WB_Sewer_Entry'; CS = P + ':UserConstructionScript'
def tid(f, must=None):
    r = [t if isinstance(t, str) else t.get('type_id') for t in types(CS, f)]
    sel = [t for t in r if (must is None or must(t))]
    log("types %r -> %s" % (f, sel[:6] if sel else r[:10]))
    return sel[0]
def ex_in(ref): return [p for p in info(ref)['input_pins'] if p['type_id'] == 'Exec'][0]
def ex_out(ref, name=None):
    ps = [p for p in info(ref)['output_pins'] if p['type_id'] == 'Exec']
    return [p for p in ps if p['name'] == name][0] if name else ps[0]
def opin(ref, i=0): return [p for p in info(ref)['output_pins'] if p['type_id'] != 'Exec'][i]
try:
    bp = unreal.load_asset(PKG)
    SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
    def handles(): return {str(SL.get_variable_name(SL.get_data(x))): x for x in SDS.k2_gather_subobject_data_for_blueprint(bp)}
    hs = handles()
    # 1. ShaftAnchor
    if 'ShaftAnchor' not in hs:
        r = SDS.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=hs['DefaultSceneRoot'], new_class=unreal.SceneComponent, blueprint_context=bp))
        SDS.rename_subobject(r[0] if isinstance(r, tuple) else r, unreal.Text("ShaftAnchor"))
        hs = handles()
    # 2. Capsule and Ladder under ShaftAnchor
    for n in ('Capsule', 'Ladder'):
        ok = SDS.attach_subobject(hs['ShaftAnchor'], hs[n])
        log("attach %s -> ShaftAnchor: %s" % (n, ok))
    hs = handles()
    cap = SL.get_object_for_blueprint(SL.get_data(hs['Capsule']), bp)
    lad = SL.get_object_for_blueprint(SL.get_data(hs['Ladder']), bp)
    lad.set_editor_property('relative_location', unreal.Vector(0, 0, cap.get_editor_property('relative_location').z - cap.get_editor_property('capsule_half_height')))
    log("defaults: Capsule rel=%s Ladder rel=%s" % (cap.get_editor_property('relative_location'), lad.get_editor_property('relative_location')))
    # 3. Shaft variable
    vs = call('list_variables', {'blueprint': {'refPath': P}})
    if 'Shaft' not in str(vs):
        log("add var: %s" % call('add_object_variable', {'blueprint': {'refPath': P}, 'name': 'Shaft', 'object_class': {'refPath': '/Script/Engine.Actor'}}))
    log("instance editable: %s" % call('set_variable_instance_editable', {'blueprint': {'refPath': P}, 'name': 'Shaft', 'instance_editable': True}))
    log("compile1: %s" % compile_bp(P))
    # 4. construction script: if Shaft valid -> ShaftAnchor.SetWorldLocationAndRotation(Shaft loc, rot)
    entry = [x for x in nodes(CS) if 'FunctionEntry' in x][0]
    ep = info(entry)['position']; x0, y0 = ep['x'], ep['y']
    tv = tid('IsValid', lambda t: t.endswith('|IsValid') and 'Utilities' in t)
    isv = node(CS, tv, x0 + 300, y0)
    gs1 = node(CS, tid('Shaft', lambda t: t.endswith('GetShaft')), x0 + 80, y0 + 150)
    old_then = [c for c in (ex_out(entry).get('connected_pins') or [])]
    log("entry previously connected to: %s" % old_then)
    connect(ex_out(entry), ex_in(isv))
    connect(opin(gs1), [p for p in info(isv)['input_pins'] if p['type_id'] != 'Exec'][0])
    setw = node(CS, tid('SetWorldLocationAndRotation', lambda t: t.endswith('SetWorldLocationAndRotation') or t.endswith('SetWorldLocationAndRotation(Rotator)')), x0 + 650, y0)
    gan = node(CS, tid('ShaftAnchor', lambda t: t.endswith('GetShaftAnchor')), x0 + 450, y0 + 150)
    gs2 = node(CS, tid('Shaft', lambda t: t.endswith('GetShaft')), x0 + 250, y0 + 260)
    gl = node(CS, tid('GetActorLocation', lambda t: t.endswith('GetActorLocation')), x0 + 450, y0 + 240)
    gr = node(CS, tid('GetActorRotation', lambda t: t.endswith('GetActorRotation')), x0 + 450, y0 + 330)
    outs = [p for p in info(isv)['output_pins'] if p['type_id'] == 'Exec']
    log("IsValid exec outs: %s" % [p['name'] for p in outs])
    connect([p for p in outs if 'Is Valid' in p['name'] or p['name'] in ('IsValid', 'Is Valid')][0], ex_in(setw))
    def ip(ref, names): return [p for p in info(ref)['input_pins'] if p['name'] in names][0]
    connect(opin(gan), ip(setw, ('self', 'Target')))
    connect(opin(gs2), ip(gl, ('self', 'Target'))); connect(opin(gs2), ip(gr, ('self', 'Target')))
    connect(opin(gl), ip(setw, ('NewLocation',))); connect(opin(gr), ip(setw, ('NewRotation',)))
    try: setv(ip(setw, ('bTeleport',)), 'true')
    except Exception as e: log("teleport pin %s" % e)
    for c in old_then:
        try: call('connect_pins', {'output_pin': ex_out(setw)['pin_id'], 'input_pin': c['pin_id']})
        except Exception as e: log("reconnect err %s" % e)
    log("compile2: %s" % compile_bp(P))
    log("\n== ConstructionScript\n%s" % dumpnodes(CS))
    log("components: %s" % list(handles().keys()))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2500:])
