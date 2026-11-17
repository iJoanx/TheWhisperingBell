import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump490.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope'
EG = P + ':EventGraph'
N = lambda n: EG + '.' + n
def ex_in(ref): return [p for p in info(ref)['input_pins'] if p['type_id'] == 'Exec'][0]
def ex_out(ref, name='then'): return pin(ref, name, 'out')
def unlink(o, i): call('break_pins', {'output_pin': o['pin_id'], 'input_pin': i['pin_id']})
def pos(ref): return info(ref)['position']
MONT = '/Game/Characters/Hope/Animations/Teleport/AM_TP_Dash.AM_TP_Dash'
try:
    # sanity: the nodes we rely on are what we expect
    for n, t in (('K2Node_CustomEvent_7', 'S_TeleportCompleted'), ('K2Node_CustomEvent_3', 'MC_PlayMontage'), ('K2Node_CallFunction_50', 'MC_PlayMontage'),
                 ('K2Node_CallFunction_56', 'S_TeleportCompleted'), ('K2Node_VariableSet_29', 'SetTeleportStartLocation'), ('K2Node_PlayMontage_1', 'PlayMontage'),
                 ('K2Node_VariableGet_25', 'GetMesh'), ('K2Node_VariableGet_13', 'GetMeshOwnerSee'), ('K2Node_VariableGet_24', 'GetTWBCharacterMovementComponent'),
                 ('K2Node_CallFunction_49', 'GetTimeRange')):
        tid = info(N(n))['type_id']
        assert tid.endswith(t), "%s is %s, expected %s" % (n, tid, t)
    log("nodes verified")

    # 1) trust the client's position (CMC defaults on CBP_PC_Hope)
    bp = unreal.load_asset(P.split('.')[0])
    cmc = unreal.get_default_object(bp.generated_class()).get_editor_property('character_movement')
    cmc.modify(); bp.modify()
    cmc.set_editor_property('ignore_client_movement_error_checks_and_correction', True)
    cmc.set_editor_property('server_accept_client_authoritative_position', True)
    log("CMC: ignore corrections=%s accept client position=%s" % (cmc.get_editor_property('ignore_client_movement_error_checks_and_correction'), cmc.get_editor_property('server_accept_client_authoritative_position')))

    # 2) owning client plays the montage immediately, before telling the server
    vs29 = N('K2Node_VariableSet_29'); s_call = N('K2Node_CallFunction_56')
    o = ex_out(vs29); i = ex_in(s_call); unlink(o, i)
    p0 = pos(s_call)
    ma = node(EG, 'Animation|Montage|PlayMontage', p0['x'], p0['y'] + 250)
    mb = node(EG, 'Animation|Montage|PlayMontage', p0['x'] + 350, p0['y'] + 250)
    for m, meshget in ((ma, 'K2Node_VariableGet_25'), (mb, 'K2Node_VariableGet_13')):
        connect(info(N(meshget))['output_pins'][0], pin(m, 'InSkeletalMeshComponent', 'in'))
        setv(pin(m, 'MontageToPlay', 'in'), MONT)
        setv(pin(m, 'bShouldStopAllMontages', 'in'), 'true')
    connect(o, ex_in(ma)); connect(ex_out(ma), ex_in(mb)); connect(ex_out(mb), i)
    log("client: SetTeleportStartLocation -> PlayMontage(Mesh) -> PlayMontage(MeshOwnerSee) -> S_TeleportCompleted; montage=%s" % pin(ma, 'MontageToPlay', 'in').get('value'))

    # 3) multicast skips the owning client (it already played it)
    ev3 = N('K2Node_CustomEvent_3'); pm1 = N('K2Node_PlayMontage_1')
    o = ex_out(ev3); i = ex_in(pm1); unlink(o, i)
    pe = pos(ev3)
    br = node(EG, 'Utilities|FlowControl|Branch', pe['x'] + 200, pe['y'] + 150)
    lc = node(EG, 'Pawn|IsLocallyControlled', pe['x'], pe['y'] + 250)
    connect(pin(lc, 'ReturnValue', 'out'), pin(br, 'Condition', 'in'))
    connect(o, ex_in(br)); connect(pin(br, 'else', 'out'), i)
    log("MC_PlayMontage -> Branch(IsLocallyControlled) False -> PlayMontage")

    # 4) server: Flying for the dash, back to Walking when the curve ends
    ev7 = N('K2Node_CustomEvent_7'); mc_call = N('K2Node_CallFunction_50')
    o = ex_out(ev7); i = ex_in(mc_call); unlink(o, i)
    pe = pos(ev7)
    fly = node(EG, 'Pawn|Components|CharacterMovement|SetMovementMode', pe['x'] + 250, pe['y'] + 200)
    connect(info(N('K2Node_VariableGet_24'))['output_pins'][0], pin(fly, 'self', 'in'))
    setv(pin(fly, 'NewMovementMode', 'in'), 'MOVE_Flying')
    connect(o, ex_in(fly)); connect(ex_out(fly), i)
    dl = node(EG, 'Utilities|FlowControl|Delay', pe['x'] + 900, pe['y'] + 200)
    connect(pin(N('K2Node_CallFunction_49'), 'MaxTime', 'out'), pin(dl, 'Duration', 'in'))
    connect(ex_out(mc_call), ex_in(dl))
    walk = node(EG, 'Pawn|Components|CharacterMovement|SetMovementMode', pe['x'] + 1150, pe['y'] + 200)
    connect(info(N('K2Node_VariableGet_24'))['output_pins'][0], pin(walk, 'self', 'in'))
    setv(pin(walk, 'NewMovementMode', 'in'), 'MOVE_Walking')
    connect(ex_out(dl, 'Completed') if any(p['name'] == 'Completed' for p in info(dl)['output_pins']) else ex_out(dl), ex_in(walk))
    log("S_TeleportCompleted -> SetMovementMode(Flying) -> MC_PlayMontage -> Delay(TeleportCurve length) -> SetMovementMode(Walking)")
    log("fly mode pin=%s walk mode pin=%s" % (pin(fly, 'NewMovementMode', 'in').get('value'), pin(walk, 'NewMovementMode', 'in').get('value')))

    r = compile_bp(P); log("compiled: %s (not saved)" % str(r)[:300])
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
print("ok")
