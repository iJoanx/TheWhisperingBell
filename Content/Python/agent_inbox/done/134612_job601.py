import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump601.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    bps = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'Blueprint')) if 'sewer' in str(a.asset_name).lower()]
    log("bp: %s" % [str(a.package_name) for a in bps]); bps = [a for a in bps if str(a.asset_name) == 'BP_WB_Sewer_Exit']
    sm = [str(a.package_name) for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if 'ladder' in str(a.asset_name).lower()]
    log("ladder meshes: %s" % sm)
    for p in sm:
        m = unreal.load_asset(p); b = m.get_bounds()
        log("  %s bounds o=%s e=%s pivot-rel min z=%.1f" % (p, b.origin, b.box_extent, b.origin.z - b.box_extent.z))
    bp = unreal.load_asset(str(bps[0].package_name))
    path = bp.get_path_name()
    log("parent class: %s" % unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp) if hasattr(unreal.BlueprintEditorLibrary,'get_blueprint_parent_class') else 'n/a')
    gc = unreal.load_object(None, path + '_C') if False else None
    cdo = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(str(bps[0].package_name)))
    pass
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if 'Sewer_E' in a.get_class().get_name()]
    from collections import Counter
    log("level actors: %s" % Counter(a.get_class().get_name() for a in acts))
    SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = SDS.k2_gather_subobject_data_for_blueprint(bp)
    SL = unreal.SubobjectDataBlueprintFunctionLibrary
    for hd in handles:
        d = SL.get_data(hd)
        o = SL.get_object_for_blueprint(d, bp)
        if not o: continue
        extra = ''
        if isinstance(o, unreal.StaticMeshComponent):
            extra = " mesh=%s vis=%s hiddenInGame=%s coll=%s" % (o.static_mesh.get_name() if o.static_mesh else None, o.get_editor_property('visible'), o.get_editor_property('hidden_in_game'), o.get_collision_profile_name())
        elif isinstance(o, unreal.ShapeComponent):
            extra = " shape coll=%s" % o.get_collision_profile_name()
        if isinstance(o, unreal.SceneComponent):
            par = o.get_attach_parent()
            extra += " rel=%s %s %s parent=%s" % (o.get_editor_property('relative_location'), o.get_editor_property('relative_rotation'), o.get_editor_property('relative_scale3d'), par.get_name() if par else None)
        log("comp %s : %s%s" % (SL.get_variable_name(d), o.get_class().get_name(), extra))
    for g in ('EventGraph', 'UserConstructionScript'):
        try:
            log("\n== %s\n%s" % (g, dumpnodes(path + ':' + g)))
        except Exception as e: log("graph %s err %s" % (g, e))
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
