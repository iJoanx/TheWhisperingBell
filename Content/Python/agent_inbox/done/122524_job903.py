import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump903.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    root = "/Game/Level/WhisperingBell/Meshes/Props/Horse"
    assets = ar.get_assets_by_path(root, recursive=True)
    L.append("assets under %s: %d" % (root, len(assets)))
    for a in sorted(assets, key=lambda x: (str(x.asset_class_path.asset_name), str(x.package_name))):
        cls = str(a.asset_class_path.asset_name); pkg = str(a.package_name)
        line = "%-22s %s" % (cls, pkg)
        if cls in ("AnimSequence",):
            s = unreal.load_asset(pkg)
            try:
                line += "  len %.2fs  frames %s  rootmotion %s  loop? %s  skel %s" % (s.get_editor_property("sequence_length") if hasattr(s, "get_editor_property") else 0, unreal.AnimationLibrary.get_num_frames(s) if hasattr(unreal, "AnimationLibrary") else "?", s.get_editor_property("enable_root_motion"), s.get_editor_property("loop") if True else "?", s.get_editor_property("skeleton").get_name())
            except Exception as e:
                try: line += "  len %.2f rootmotion %s skel %s" % (s.get_play_length(), s.get_editor_property("enable_root_motion"), s.get_editor_property("skeleton").get_name())
                except Exception as e2: line += "  (%s)" % e2
        elif cls == "SkeletalMesh":
            m = unreal.load_asset(pkg)
            sk = m.get_editor_property("skeleton")
            o, ext = m.get_bounds().origin, m.get_bounds().box_extent
            line += "  skeleton %s  bounds extent %s" % (sk.get_path_name() if sk else None, ext)
            try:
                bones = [str(unreal.SkeletalMeshEditorSubsystem.get_bone_name(m, i)) for i in range(5)] if False else []
            except Exception: pass
            try:
                socks = [s.get_editor_property("socket_name") for s in (m.get_editor_property("sockets") or [])]
                line += "  mesh sockets %s" % socks
            except Exception: pass
        elif cls == "Skeleton":
            sk = unreal.load_asset(pkg)
            try:
                refs = sk.get_reference_pose() if hasattr(sk, "get_reference_pose") else None
                names = [str(n) for n in refs.get_bone_names()] if refs else []
                line += "  bones %d: %s" % (len(names), names[:60])
            except Exception as e:
                line += "  (bones err %s)" % e
        L.append(line)
    # player characters for reference
    for p in ("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", ):
        if unreal.EditorAssetLibrary.does_asset_exist(p): L.append("exists %s" % p)
    gm = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode")
    if gm:
        cdo = unreal.get_default_object(gm.generated_class())
        L.append("game mode pawn %s  pc %s" % (cdo.get_editor_property("default_pawn_class"), cdo.get_editor_property("player_controller_class")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
