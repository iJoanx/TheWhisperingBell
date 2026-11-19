import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump602.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry.BP_WB_Sewer_Entry'
try:
    bp = unreal.load_asset(P)
    try: log("graphs: %s" % call('get_graphs', {'blueprint': {'refPath': P}}))
    except Exception as e: log("get_graphs err %s" % str(e)[:200])
    for g in ('UseEntry', 'ApplySewerView', 'UpdateUndersides', 'Interact', 'CanInteract', 'GetInteractText'):
        try: log("\n== %s\n%s" % (g, dumpnodes(P + ':' + g)))
        except Exception as e: log("== %s: %s" % (g, str(e)[:120]))
    # class defaults / variables
    cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry')
    try: log("\ninterfaces: %s" % [str(i) for i in bp.get_editor_property('implemented_interfaces')])
    except Exception as e: log("interfaces err %s" % str(e)[:100])
    # placed instances
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_class() == cls]
    for a in acts:
        comps = {c.get_name(): c for c in a.get_components_by_class(unreal.SceneComponent)}
        sb = comps.get('SewerBox'); rp = comps.get('ReturnPoint'); cap = comps.get('Capsule'); box = comps.get('Box')
        def w(c): return "None" if not c else "%s rel=%s" % (c.get_world_location(), c.get_editor_property('relative_location'))
        log("\nactor %s loc=%s rot=%s" % (a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation()))
        log("   SewerBox %s extent=%s rot=%s hiddenInGame=%s visible=%s" % (w(sb), sb.get_editor_property('box_extent') if sb else None, sb.get_editor_property('relative_rotation') if sb else None, sb.get_editor_property('hidden_in_game') if sb else None, sb.get_editor_property('visible') if sb else None))
        log("   ReturnPoint %s ; Capsule %s ; Box %s extent=%s" % (w(rp), w(cap), w(box), box.get_editor_property('box_extent') if box else None))
        if sb:
            try:
                r = sb.get_collision_response_to_channels() if hasattr(sb, 'get_collision_response_to_channels') else None
            except Exception: r = None
            log("   SewerBox collision enabled=%s objtype=%s" % (sb.get_collision_enabled(), sb.get_collision_object_type()))
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
