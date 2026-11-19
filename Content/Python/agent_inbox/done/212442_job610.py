import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump610.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings()
    wp = ws.get_editor_property('world_partition')
    log("wp: %s" % wp)
    cand = [n for n in dir(wp) if 'transform' in n.lower() or 'stack' in n.lower()]
    log("wp attrs with transform/stack: %s" % cand)
    for k in ('runtime_cells_transformer_stack', 'runtime_cell_transformer_stack', 'runtime_cells_transformers'):
        try:
            v = wp.get_editor_property(k); log("  %s = %s" % (k, [x.get_class().get_name() if x else None for x in v]))
            keep = [x for x in v if x and 'FastGeo' not in x.get_class().get_name()]
            if len(keep) != len(v):
                wp.modify(); ws.modify()
                wp.set_editor_property(k, keep)
                world.get_outermost().mark_package_dirty() if hasattr(world.get_outermost(), 'mark_package_dirty') else None
                log("  removed FastGeo; now %s" % [x.get_class().get_name() for x in wp.get_editor_property(k)])
        except Exception as e: log("  %s err %s" % (k, str(e)[:150]))
    BEL = unreal.BlueprintEditorLibrary
    log("\nBlueprintEditorLibrary: %s" % [f for f in dir(BEL) if not f.startswith('_') and ('var' in f.lower() or 'type' in f.lower())])
    try:
        pt = BEL.get_object_reference_type(unreal.Actor)
        log("pin type props: %s" % pt.to_dict() if hasattr(pt, 'to_dict') else pt)
    except Exception as e: log("pintype err %s" % e)
    CS = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry.BP_WB_Sewer_Entry:UserConstructionScript'
    for f in ('SoftObjectReference', 'Resolve Soft', 'CastToActor'):
        r = [t if isinstance(t, str) else t.get('type_id') for t in types(CS, f)]
        log("types %r: %s" % (f, r[:12]))
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
