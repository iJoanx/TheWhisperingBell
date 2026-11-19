import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump579.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    # --- API availability
    for modname in ('GeometryScript_Collision', 'GeometryScript_AssetUtils', 'GeometryScript_Primitives', 'GeometryScript_MeshQueries'):
        m = getattr(unreal, modname, None)
        log("%s: %s" % (modname, [f for f in dir(m) if not f.startswith('_')] if m else None))
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    log("SMES collision fns: %s" % [f for f in dir(sms) if 'coll' in f.lower() or 'convex' in f.lower()])
    # --- towers
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    meshes = {}
    for a in acts:
        if a.get_class().get_name() != 'StaticMeshActor': continue
        c = a.static_mesh_component; m = c.static_mesh if c else None
        if m and 'tower' in m.get_name().lower(): meshes.setdefault(m.get_path_name(), [m, 0])[1] += 1
    log("\nunique tower meshes: %d" % len(meshes))
    for p, (m, n) in list(meshes.items())[:6]:
        b = m.get_bounds(); bs = m.get_editor_property('body_setup')
        info = {}
        try:
            ag = bs.get_editor_property('agg_geom')
            for k in ('convex_elems', 'box_elems', 'sphyl_elems', 'sphere_elems'):
                try: info[k] = len(ag.get_editor_property(k))
                except Exception as e: info[k] = 'err'
            try:
                ce = ag.get_editor_property('convex_elems')
                if ce:
                    e0 = ce[0]
                    info['convex0_props'] = [x for x in dir(e0) if not x.startswith('_')][:40]
                    try:
                        vd = e0.get_editor_property('vertex_data'); zs = [v.z for v in vd]
                        info['convex0_z'] = (min(zs), max(zs), len(vd))
                    except Exception as e: info['vd_err'] = str(e)
            except Exception as e: info['ce_err'] = str(e)
        except Exception as e: info['agg_err'] = str(e)
        try: info['ctf'] = str(bs.get_editor_property('collision_trace_flag'))
        except Exception: pass
        log("%s x%d bounds origin=%s extent=%s %s" % (m.get_name(), n, b.origin, b.box_extent, info))
    # --- SM_Houses_5905
    log("")
    for a in acts:
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh and c.static_mesh.get_name() == 'SM_Houses_5905':
            m = c.static_mesh; b = m.get_bounds()
            log("house actor %s loc=%s rot=%s scale=%s mesh=%s bounds o=%s e=%s tris=%s" % (a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(), m.get_path_name(), b.origin, b.box_extent, sms.get_number_verts(m, 0)))
            ex = os.path.join(unreal.Paths.project_saved_dir(), 'AgentExport'); os.makedirs(ex, exist_ok=True)
            t = unreal.AssetExportTask(); t.object = m; t.filename = os.path.join(ex, 'SM_Houses_5905.obj'); t.automated = True; t.prompt = False; t.replace_identical = True
            log("export obj: %s -> %s" % (unreal.Exporter.run_asset_export_task(t), t.filename))
            break
    # --- HLOD editor settings
    for cn in ('WorldPartitionEditorPerProjectUserSettings', 'WorldPartitionEditorSettings'):
        cls = getattr(unreal, cn, None)
        if not cls: log("%s: n/a" % cn); continue
        cdo = unreal.get_default_object(cls)
        log("%s: %s" % (cn, [x for x in dir(cdo) if 'hlod' in x.lower()]))
        for x in dir(cdo):
            if 'hlod' in x.lower() and not x.startswith('_'):
                try: log("   %s = %s" % (x, cdo.get_editor_property(x)))
                except Exception: pass
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
