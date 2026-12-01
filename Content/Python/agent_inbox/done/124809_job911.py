import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump911.txt"
L = []
WO = "/Game/Menus/WB_Options"
SG = "/Game/Menus/SG_TWBSettings"
GMS = ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Maps/Menus/BP_MainMenuGmamemode"]
SLOT = "TWBSettings2"
MIX = "/Game/Sounds/Classes/SMix_Settings.SMix_Settings"
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
def gnodes(bp, g):
    return list(BT_.find_nodes(unreal.load_object(None, T.graph(bp, g)["refPath"])))
def clear_fn(bp, g):
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT_.delete_node(n)
def clear_bodies(bp, g):
    k = 0
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_Event", "K2Node_ComponentBoundEvent"):
            BT_.delete_node(n); k += 1
    return k

import editor_toolset.toolsets.blueprint as B
def flush():
    try: B._BlueprintCache._graph_node_types.clear()
    except Exception: pass
    try:
        if B._BlueprintCache._macros is not None: B._BlueprintCache._macros.clear()
    except Exception: pass
HORSE = "/Game/Level/WhisperingBell/Blueprints/Horse/BP_Horse"
A = "/Game/Level/WhisperingBell/Meshes/Props/Horse/Animations/horse_Anim_Skeleton_Skeleton_%s.horse_Anim_Skeleton_Skeleton_%s"
def an(n): return '"%s"' % (A % (n, n))
CROUCH = '"/Game/Characters/Hope/Animations/MovementSystem/Crouch/Crouch_Idle.Crouch_Idle"'
def key(pc, k): return '(Game|Player|IsInputKeyDown %s "%s")' % (pc, k)

FNS = {}
FNS["UpdateAnim"] = """(fn UpdateAnim ()
  (bind mesh (Variables|Character|GetMesh))
  (bind spd (Math|Vector|VectorLengthXY (Transformation|GetVelocity)))
  (bind st (select (AI|Components|NavMovement|IsFalling (Variables|Character|GetCharacterMovement)) 4 (select (< spd 15.0) 0 (select (< spd 275.0) 1 (select (< spd 600.0) 2 3)))))
  (bind nom (select (== st 1) (Variables|Default|GetWalkSpeed) (select (== st 2) (Variables|Default|GetTrotSpeed) (Variables|Default|GetGallopSpeed))))
  (Components|Animation|SetPlayRate :self mesh :Rate (select (or (== st 0) (== st 4)) 1.0 (Math|Float|Clamp(Float) (/ spd nom) 0.6 1.5)))
  (if (!= st (Variables|Default|GetAnimState))
    (Variables|Default|SetAnimState st)
    (switch int st
      (:0 (Components|Animation|PlayAnimation :self mesh :NewAnimToPlay %s :bLooping true))
      (:1 (Components|Animation|PlayAnimation :self mesh :NewAnimToPlay %s :bLooping true))
      (:2 (Components|Animation|PlayAnimation :self mesh :NewAnimToPlay %s :bLooping true))
      (:3 (Components|Animation|PlayAnimation :self mesh :NewAnimToPlay %s :bLooping true))
      (:4 (Components|Animation|PlayAnimation :self mesh :NewAnimToPlay %s :bLooping false)))))""" % (an("Idle_1"), an("Walk_F"), an("Trot_F"), an("Run_F"), an("Jump_Run"))

FNS["RideInput"] = """(fn RideInput ()
  (bind pc (Game|GetPlayerController 0))
  (bind fwd (- (select (or %s %s) 1.0 0.0) (select (or %s %s) 1.0 0.0)))
  (bind side (- (select (or %s %s) 1.0 0.0) (select (or %s %s) 1.0 0.0)))
  (bind yawrot (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw (.yaw (Pawn|GetControlRotation))))
  (Pawn|Input|AddMovementInput :WorldDirection (Math|Vector|GetForwardVector yawrot) :ScaleValue fwd)
  (Pawn|Input|AddMovementInput :WorldDirection (Math|Vector|GetRightVector yawrot) :ScaleValue side)
  (bind (dx dy) (Game|Player|GetInputMouseDelta pc))
  (bind look (Variables|Default|GetLookScale))
  (Pawn|Input|AddControllerYawInput (* dx look))
  (Pawn|Input|AddControllerPitchInput (* (- dy) look))
  (Class|CharacterMovementComponent|SetMaxWalkSpeed :self (Variables|Character|GetCharacterMovement) :MaxWalkSpeed (select (Variables|Default|GetGalloping) (Variables|Default|GetGallopSpeed) (select %s (Variables|Default|GetTrotSpeed) (Variables|Default|GetWalkSpeed)))))""" % (
    key("pc", "W"), key("pc", "Up"), key("pc", "S"), key("pc", "Down"), key("pc", "D"), key("pc", "Right"), key("pc", "A"), key("pc", "Left"), key("pc", "LeftShift"))

FNS["Mount"] = """(fn Mount ()
  (bind rider (Game|GetPlayerCharacter 0))
  (bind pc (Game|GetPlayerController 0))
  (bind hloc (Transformation|GetActorLocation))
  (bind hrot (Transformation|GetActorRotation))
  (Variables|Default|SetRider rider)
  (Variables|Default|SetMounted true)
  (Pawn|Components|CharacterMovement|DisableMovement :self (Variables|Character|GetCharacterMovement :self rider))
  (Collision|SetActorEnableCollision rider false)
  (Transformation|SetActorLocationAndRotation :self rider :NewLocation (+ hloc (Math|Vector|RotateVector (Variables|Default|GetRiderOffset) hrot)) :NewRotation hrot :bSweep false :bTeleport true)
  (Transformation|AttachActorToComponent :self rider :Parent (Variables|Character|GetMesh) :SocketName "Spine_04_04" :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)
  (Components|Animation|PlayAnimation :self (Variables|Character|GetMesh :self rider) :NewAnimToPlay %s :bLooping true)
  (Pawn|SetControlRotation :self pc :NewRotation hrot)
  (Pawn|Possess :self pc :InPawn self))""" % CROUCH

FNS["Dismount"] = """(fn Dismount ()
  (bind rider (Variables|Default|GetRider))
  (bind pc (Game|GetPlayerController 0))
  (bind hloc (Transformation|GetActorLocation))
  (bind hyaw (.yaw (Transformation|GetActorRotation)))
  (Variables|Default|SetMounted false)
  (Variables|Default|SetGalloping false)
  (Transformation|DetachFromActor :self rider :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
  (Transformation|SetActorLocationAndRotation :self rider :NewLocation (+ (+ hloc (* (Transformation|GetActorRightVector) -150.0)) (Math|Vector|MakeVector 0.0 0.0 -15.0)) :NewRotation (Math|Rotator|MakeRotator :Roll 0.0 :Pitch 0.0 :Yaw hyaw) :bSweep false :bTeleport true)
  (Collision|SetActorEnableCollision rider true)
  (Pawn|Components|CharacterMovement|SetMovementMode :self (Variables|Character|GetCharacterMovement :self rider) :NewMovementMode "Walking")
  (Components|Animation|SetAnimationMode :self (Variables|Character|GetMesh :self rider) :InAnimationMode "AnimationBlueprint")
  (Pawn|Possess :self pc :InPawn rider))"""

FNS["OnUseKey"] = """(fn OnUseKey ()
  (if (Variables|Default|GetMounted)
    (CallFunction|Dismount)
    (else
      (bind pl (Game|GetPlayerCharacter 0))
      (if (< (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self pl) (Transformation|GetActorLocation)) (Variables|Default|GetMountRange))
        (CallFunction|Mount)))))"""

FNS["ToggleGallop"] = """(fn ToggleGallop ()
  (if (Variables|Default|GetMounted)
    (Variables|Default|SetGalloping (not (Variables|Default|GetGalloping)))))"""

FNS["HorseJump"] = """(fn HorseJump ()
  (if (Variables|Default|GetMounted)
    (Character|Jump)))"""

EVENTS = """(event EventBeginPlay
  (Input|EnableInput :self self :PlayerController (Game|GetPlayerController 0)))

(event EventTick (DeltaSeconds)
  (CallFunction|UpdateAnim)
  (if (Variables|Default|GetMounted)
    (CallFunction|RideInput)))"""

def ensure_fn(name):
    r = bpref(HORSE)
    if name not in [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]:
        T.call(T.BT, "add_function_graph", {"blueprint": r, "graph_name": name})
def put(name, code):
    ensure_fn(name); clear_fn(HORSE, name)
    T.call(T.BT, "write_graph_dsl", {"graph": T.graph(HORSE, name), "code": code})
def compile_():
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(HORSE)}); flush()

try:
    bp = unreal.load_asset(HORSE)
    BEL = unreal.BlueprintEditorLibrary
    vars_ = T.call(T.BT, "list_variables", {"blueprint": bpref(HORSE)})
    if "Rider" not in vars_:
        L.append("add Rider: %s" % BEL.add_member_variable(bp, "Rider", BEL.get_object_reference_type(unreal.Character.static_class())))
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.get_editor_property("character_movement").set_editor_property("run_physics_with_no_controller", True)
    compile_()
    ok = {}
    # leaf functions first, then the ones that call them
    for name in ("UpdateAnim", "RideInput", "Mount", "Dismount", "ToggleGallop", "HorseJump"):
        try: put(name, FNS[name]); ok[name] = True; L.append("%s written" % name)
        except Exception as e: ok[name] = False; L.append("%s FAIL %s" % (name, str(e)[:400]))
    compile_()
    for name in ("OnUseKey",):
        try: put(name, FNS[name]); ok[name] = True; L.append("%s written" % name)
        except Exception as e: ok[name] = False; L.append("%s FAIL %s" % (name, str(e)[:400]))
    compile_()
    # events
    try:
        clear_bodies(HORSE, "EventGraph")
        T.call(T.BT, "write_graph_dsl", {"graph": T.graph(HORSE, "EventGraph"), "code": EVENTS})
        L.append("events written")
    except Exception as e: L.append("EVENTS FAIL %s" % str(e)[:400])
    # keys: E -> OnUseKey, CapsLock -> ToggleGallop, SpaceBar -> HorseJump (never swallow the key)
    gobj = unreal.load_object(None, T.graph(HORSE, "EventGraph")["refPath"])
    y = 800
    for k, fn in (("E", "OnUseKey"), ("CapsLock", "ToggleGallop"), ("SpaceBar", "HorseJump")):
        if not ok.get(fn): continue
        tid = "Input|KeyboardEvents|" + k
        ks = [n for n in BT_.find_nodes(gobj) if BT_._get_node_info(n).type_id == tid]
        kn = ks[0] if ks else BT_.create_node(gobj, tid, unreal.IntPoint(0, y))
        try: kn.set_editor_property("consume_input", False)
        except Exception as e: L.append("consume err %s" % e)
        pressed = [p for p in BT_._get_node_info(kn).output_pins if p.name == "Pressed"][0]
        if not pressed.connected_pins:
            call = BT_.create_node(gobj, "CallFunction|" + fn, unreal.IntPoint(350, y))
            cin = [p for p in BT_._get_node_info(call).input_pins if p.type_id == "Exec"][0]
            BT_.connect_pins(pressed.pin_id, cin.pin_id)
        L.append("key %s -> %s wired" % (k, fn)); y += 250
    compile_()
    L.append("STATUS %s" % unreal.load_asset(HORSE).get_editor_property("status"))
    for name in list(FNS.keys()) + ["EventGraph"]:
        try: L.append("---- %s\n%s" % (name, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(HORSE, name)})[:1500]))
        except Exception as e: L.append("read %s err %s" % (name, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
