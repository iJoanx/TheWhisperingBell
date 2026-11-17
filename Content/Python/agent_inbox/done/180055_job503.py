import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
try:
    dirty = [str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    out.append("unsaved packages: %s" % dirty)
    def cdo(n): return unreal.get_default_object(unreal.load_asset(B + n).generated_class())
    for n in ('BP_Master_PC', 'BP_Master_Familiar', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_Familiar_Rat', 'CBP_Rat_Milka'):
        c = cdo(n); m = c.get_editor_property('character_movement')
        out.append("%s: trust=%s/%s hold=%.2f listenSmooth=%.2f/%.3f" % (n, m.get_editor_property('ignore_client_movement_error_checks_and_correction'), m.get_editor_property('server_accept_client_authoritative_position'),
            c.get_editor_property('jump_max_hold_time'), m.get_editor_property('listen_server_network_simulated_smooth_location_time'), m.get_editor_property('listen_server_network_simulated_smooth_rotation_time')))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path('/Game/ThirdPerson/Blueprints', recursive=True):
        if 'Rat' in str(a.asset_name): out.append("%s parent=%s" % (a.asset_name, str(a.get_tag_value('ParentClass')).split('.')[-1]))
    import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
    import importlib, h; importlib.reload(h)
    from h import nodes, info
    H = B + 'CBP_PC_Hope.CBP_PC_Hope:EventGraph'
    ts = [info(r)['type_id'] for r in nodes(H)]
    out.append("Hope teleport: PlayMontage nodes=%d, IsLocallyControlled=%d, Delay=%d, SetMovementMode=%d" % (ts.count('Animation|Montage|PlayMontage'), ts.count('Pawn|IsLocallyControlled'), ts.count('Utilities|FlowControl|Delay'), ts.count('Pawn|Components|CharacterMovement|SetMovementMode')))
    for a in ('ABP_PC_Hope', 'ABP_PC_GolKosh'):
        g = '/Game/Characters/Mannequins/Anims/Unarmed/%s.%s:EventGraph' % (a, a)
        out.append("%s SmoothGroundSpeed called: %s" % (a, any(info(r)['type_id'].endswith('SmoothGroundSpeed') for r in nodes(g))))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump503.txt", "w").write("\n".join(out))
