import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump452.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    # Gol'kosh character BP
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'Blueprint')):
        if 'golkosh' in str(a.asset_name).lower(): log("BP " + str(a.package_name))
    gp = '/Game/Characters/Golkosh/Blueprints/CBP_PC_GolKosh'
    gc = unreal.load_object(None, gp + '.CBP_PC_GolKosh_C')
    if gc:
        cdo = unreal.get_default_object(gc)
        log("parent: " + str(unreal.load_asset(gp).get_editor_property('parent_class').get_name()))
        m = cdo.get_editor_property('mesh'); cap = cdo.get_editor_property('capsule_component')
        log("anim class %s skel mesh %s meshRel %s" % (m.get_editor_property('anim_class').get_path_name() if m.get_editor_property('anim_class') else None, m.get_editor_property('skeletal_mesh_asset').get_path_name() if m.get_editor_property('skeletal_mesh_asset') else None, m.get_editor_property('relative_location')))
        log("capsule half %s radius %s BaseEyeHeight %s" % (cap.get_editor_property('capsule_half_height'), cap.get_editor_property('capsule_radius'), cdo.get_editor_property('base_eye_height')))
        cmc = cdo.get_editor_property('character_movement')
        log("cmc class " + cmc.get_class().get_name())
        for pn in ('buoyancy', 'max_swim_speed', 'swim_run_speed', 'swim_sprint_speed', 'surface_eye_clearance', 'surface_swim_eye_clearance', 'swim_capsule_half_height', 'b_tilt_body_underwater'):
            try: log("  %s=%s" % (pn, cmc.get_editor_property(pn)))
            except Exception: log("  %s n/a" % pn)
        if m.get_editor_property('skeletal_mesh_asset'):
            log("skeleton " + m.get_editor_property('skeletal_mesh_asset').get_editor_property('skeleton').get_path_name())
    # swim anims anywhere (registry only)
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'AnimSequence')):
        n = str(a.asset_name).lower()
        if any(k in n for k in ('swim', 'tread')): log("anim %s skel=%s" % (a.package_name, a.get_tag_value('Skeleton')))
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'BlendSpace1D')):
        if 'swim' in str(a.asset_name).lower(): log("BS " + str(a.package_name))
    # ABP state
    P = '/Game/Characters/Golkosh/Blueprints/ABP_PC_Golkosh.ABP_PC_Golkosh'
    acdo = unreal.get_default_object(unreal.load_object(None, P + '_C'))
    have = []
    for v in ('IsSwimming', 'SwimSpeedTier', 'SwimAlpha', 'IsFalling', 'Velocity', 'MovementComponent'):
        try: acdo.get_editor_property(v); have.append(v)
        except Exception: pass
    log("ABP vars: " + str(have))
    gs = [g['refPath'].replace(P, '') for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    log("ABP graphs: " + str(gs))
    log(dumpnodes(P + ':AnimGraph'))
    # stairs fix still on the rig?
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_BasicFootIK')
    log("rig clamps: " + str([n.get_name() for n in cr.get_model().get_nodes() if 'Limit' in n.get_name()]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
