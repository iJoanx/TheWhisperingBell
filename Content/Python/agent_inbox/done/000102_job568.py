import unreal, os, re
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump568.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    # 1) engine source: does the HLOD mesh-merge builder strip mesh descriptions?
    src = os.path.abspath(unreal.Paths.engine_source_dir())
    pat = re.compile(r'MeshDescription|ClearMeshDescription|bStrip|BuildFromMeshDescription|CommitMeshDescription|Build\(|FullPrecision', re.I)
    for dp, dn, fn in os.walk(src):
        for f in fn:
            if f.startswith('HLODBuilder') and f.endswith('.cpp') or f in ('WorldPartitionHLODUtilities.cpp',):
                p = os.path.join(dp, f)
                lines = open(p, encoding='utf-8', errors='ignore').read().splitlines()
                hits = [(i+1, l.strip()) for i, l in enumerate(lines) if pat.search(l)]
                if hits:
                    log("---- " + p.replace(src, ''))
                    for i, l in hits[:25]: log("  %d: %s" % (i, l[:160]))
    # 2) loaded HLOD actors in the editor world
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    acts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD)
    log("\nloaded HLOD actors: %d" % len(acts))
    for a in acts[:4]:
        log("actor %s" % a.get_actor_label())
        for c in a.get_components_by_class(unreal.StaticMeshComponent)[:3]:
            m = c.static_mesh
            if not m: continue
            log("  mesh %s path=%s" % (m.get_name(), m.get_path_name()))
            try:
                n = unreal.EditorStaticMeshLibrary.get_number_lods(m) if hasattr(unreal, 'EditorStaticMeshLibrary') else m.get_num_lods()
            except Exception as e: n = e
            log("    lods=%s" % n)
            try:
                bs = unreal.StaticMeshEditorSubsystem and unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_lod_build_settings(m, 0)
                log("    full_precision_uvs=%s" % bs.get_editor_property('use_full_precision_u_vs'))
            except Exception as e: log("    build settings err: %s" % e)
            try:
                md = m.get_static_mesh_description(0)
                log("    mesh description: %s" % (md and md.get_vertex_count()))
            except Exception as e: log("    mesh description err: %s" % e)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
