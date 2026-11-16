import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
AG = P + ':AnimGraph'
def dump(): open(D + "dump403.txt", "w", encoding="utf-8").write("\n".join(out))
def pinname(r, names, d):
    x = info(r)
    for p in x['input_pins' if d == 'in' else 'output_pins']:
        if p['name'] in names: return p
    raise Exception("no pin %s on %s: %s" % (names, r, [p['name'] for p in x['input_pins' if d == 'in' else 'output_pins']]))
try:
    # 1) variables
    for n, t in (('IsSwimming', 'bool'), ('SwimAlpha', 'float')):
        try: call('add_variable', {'blueprint': {'refPath': P}, 'name': n, 'type_name': t}); out.append("var " + n)
        except Exception as e: out.append("var %s: %s" % (n, str(e)[:150]))
    compile_bp(P)
    # 2) UpdateSwim function (sets the two variables; no foot IK while swimming)
    CODE = '''(fn UpdateSwim ()
  (bind cmc (Variables|Default|GetTWBCharacterMovementComponent))
  (Variables|Default|SetIsSwimming (AI|Components|NavMovement|IsSwimming cmc))
  (Variables|Default|SetSwimAlpha (select (Swimming|IsFloatingatSurface cmc) (Swimming|GetSurfaceSwimAlpha cmc) (select (> (Math|Vector|VectorLength (Variables|Default|GetVelocity)) 40.0) 1.0 0.0)))
  (if (Variables|Default|GetIsSwimming)
    (Variables|Default|SetIKAlpha 0.0)))'''
    g = call('add_function_graph', {'blueprint': {'refPath': P}, 'graph_name': 'UpdateSwim'})['refPath']
    call('write_graph_dsl', {'graph': {'refPath': g}, 'code': CODE})
    compile_bp(P)
    # call it at the end of Event Blueprint Update Animation
    EG = P + ':EventGraph'
    last = None
    for x in infos(nodes(EG)):
        if x['type_id'].endswith('SetIsSliding'): last = x
    then = [p for p in last['output_pins'] if p['name'] == 'then'][0]
    pos = info(last['node']['refPath'])['position']
    cn = node(EG, 'CallFunction|UpdateSwim', pos['x'] + 400, pos['y'])
    connect(then, pin(cn, 'execute', 'in'))
    out.append("UpdateSwim called after SetIsSliding")
    # 3) AnimGraph: Slot -> [Blend Poses by bool: swimming ? BS_Swim : Slot] -> foot IK control rig
    slot = AG + '.AnimGraphNode_Slot_0'; cr = AG + '.AnimGraphNode_ControlRig_0'
    sp = info(slot)['position']
    src_in = pinname(cr, ('Source',), 'in'); slot_out = info(slot)['output_pins'][0]
    call('break_pins', {'output_pin': slot_out['pin_id'], 'input_pin': src_in['pin_id']})
    bb = node(AG, 'Animation|Blends|BlendPosesbybool', sp['x'] + 300, sp['y'] + 150)
    bsp = node(AG, "Animation|BlendSpaces|BlendspacePlayer'BS_Swim'", sp['x'], sp['y'] + 300)
    gv_s = node(AG, 'Variables|Default|GetIsSwimming', sp['x'], sp['y'] + 200)
    gv_a = node(AG, 'Variables|Default|GetSwimAlpha', sp['x'] - 250, sp['y'] + 340)
    out.append("blend pins in %s out %s" % ([p['name'] for p in info(bb)['input_pins']], [p['name'] for p in info(bb)['output_pins']]))
    out.append("bs pins in %s" % [p['name'] for p in info(bsp)['input_pins']])
    connect(info(gv_s)['output_pins'][0], pinname(bb, ('bActiveValue', 'Active Value', 'ActiveValue'), 'in'))
    connect(pinname(bsp, ('Pose',), 'out') if False else info(bsp)['output_pins'][0], pinname(bb, ('TruePose', 'True Pose'), 'in'))
    connect(slot_out, pinname(bb, ('FalsePose', 'False Pose'), 'in'))
    connect(info(gv_a)['output_pins'][0], pinname(bsp, ('X',), 'in'))
    connect(info(bb)['output_pins'][0], src_in)
    # blend times
    o = unreal.find_object(None, bb)
    try:
        nd = o.get_editor_property('node'); nd.set_editor_property('true_blend_time', 0.3); nd.set_editor_property('false_blend_time', 0.3); o.set_editor_property('node', nd)
        out.append("blend times 0.3")
    except Exception as e: out.append("blend time err " + str(e)[:150])
    compile_bp(P); out.append("compiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1800:])
dump(); print("ok")
