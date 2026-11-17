import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump520.txt", "w", encoding="utf-8").write("\n".join(out))
SKS = ('/Game/Characters/Rat/Meshes/Rat_Skeleton', '/Game/Characters/Aalayah/Meshes/Rat_Skeleton')
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for sp in SKS:
        sk = unreal.load_asset(sp)
        log("\n== skeleton %s" % sp)
        try:
            socks = sk.get_editor_property('sockets')
            log("skeleton sockets: %s" % [(str(s.get_editor_property('socket_name')), str(s.get_editor_property('bone_name'))) for s in socks])
        except Exception as e: log("skeleton sockets: ERR %s" % str(e)[:100])
        for a in ar.get_assets_by_path('/Game', recursive=True):
            c = str(a.asset_class_path.asset_name)
            if c not in ('SkeletalMesh', 'AnimSequence', 'AnimMontage', 'PoseAsset'): continue
            sv = str(a.get_tag_value('Skeleton'))
            if sp.split('/')[-1] not in sv or sp not in sv: continue
            x = unreal.load_asset(str(a.package_name))
            if c == 'SkeletalMesh':
                mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(x)
                log("  MESH %s bones=%s" % (a.package_name, [str(b) for b in mod.get_all_bone_names() if 'face' in str(b) or 'head' in str(b)]))
            elif c == 'AnimSequence':
                try:
                    model = x.get_editor_property('data_model') if False else x.get_data_model()
                    tracks = [str(t) for t in model.get_bone_track_names()]
                except Exception as e: tracks = "ERR %s" % str(e)[:100]
                log("  ANIM %s face/head tracks=%s" % (a.package_name, [t for t in tracks if 'face' in t or 'head' in t] if isinstance(tracks, list) else tracks))
            else:
                log("  %s %s" % (c, a.package_name))
    an = unreal.load_asset('/Game/Characters/Aalayah/Animations/Aalayah_Run')
    ctrl = an.get_controller() if hasattr(an, 'get_controller') else None
    log("\ncontroller funcs: %s" % [f for f in dir(ctrl) if 'bone' in f.lower() or 'track' in f.lower() or 'rename' in f.lower()])
    model = an.get_data_model()
    log("model funcs: %s" % [f for f in dir(model) if 'bone' in f.lower() or 'track' in f.lower() or 'key' in f.lower()])
    log("AnimationLibrary funcs: %s" % [f for f in dir(unreal.AnimationLibrary) if 'bone' in f.lower() or 'track' in f.lower()][:40])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
