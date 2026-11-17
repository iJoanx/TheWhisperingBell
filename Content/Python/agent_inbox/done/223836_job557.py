import unreal
from collections import Counter, defaultdict
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump557.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    log("loaded actors: %d" % len(acts))
    by_folder = defaultdict(Counter)
    nonspatial = defaultdict(list)
    sewerish = Counter()
    for a in acts:
        cls = a.get_class().get_name()
        try: sp = a.get_editor_property('is_spatially_loaded')
        except Exception: sp = None
        folder = str(a.get_folder_path())
        top = folder.split('/')[0] if folder and folder != 'None' else '(no folder)'
        by_folder[top]['spatial' if sp else 'NOT spatial'] += 1
        try: inc = a.get_editor_property('enable_auto_lod_generation')
        except Exception: inc = '?'
        by_folder[top]['in HLOD' if inc is True else 'excluded' if inc is False else 'hlod?'] += 1
        if sp is False:
            o, e = a.get_actor_bounds(False)
            mesh = ''
            if cls == 'StaticMeshActor':
                sm = a.static_mesh_component.get_editor_property('static_mesh'); mesh = sm.get_name() if sm else ''
            nonspatial[top].append((a.get_actor_label(), cls, mesh, round(max(e.x, e.y, e.z) * 2 / 100, 1), round(o.z)))
        lbl = (a.get_actor_label() + ' ' + folder + ' ' + cls).lower()
        if 'sewer' in lbl or 'sewage' in lbl: sewerish[top + ' :: ' + cls] += 1
    log("\n== per top-level Outliner folder")
    for f, c in sorted(by_folder.items(), key=lambda x: -sum(x[1].values())):
        log("  %-40s %s" % (f, dict(c)))
    log("\n== NOT spatially loaded, by folder (label, class, mesh, size m, z)")
    for f, lst in sorted(nonspatial.items(), key=lambda x: -len(x[1])):
        meshes = Counter(m for _, _, m, _, _ in lst)
        big = sorted(lst, key=lambda t: -t[3])[:5]
        log("  %s: %d  meshes=%s  biggest=%s" % (f, len(lst), meshes.most_common(8), big))
    log("\n== anything named/foldered sewer: %s" % sewerish.most_common(40))
    try:
        dls = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
        log("data layers: %s" % [d.get_name() for d in dls.get_all_data_layers()] if hasattr(dls, 'get_all_data_layers') else "data layers: n/a")
    except Exception as e: log("data layers err %s" % str(e)[:100])
    for p in ('/Game/Levels/PersistentLevel_HLODLayer_Merged', '/Game/Levels/PersistentLevel_HLODLayer_Instanced'):
        l = unreal.load_asset(p); s = l.get_editor_property('hlod_builder_settings')
        log("\n%s builder settings class %s" % (p.split('/')[-1], s.get_class().get_name()))
        for k in ('mesh_merge_settings', 'hlod_material', 'mesh_simplify_settings'):
            try:
                v = s.get_editor_property(k)
                if k == 'mesh_merge_settings':
                    for kk in ('merge_materials', 'merge_equivalent_materials', 'merge_physics_data', 'bake_vertex_data_to_mesh', 'use_vertex_data_for_baking_material', 'lod_selection_type', 'specific_lod', 'pivot_point_at_zero', 'merge_mesh_sockets', 'use_landscape_culling', 'allow_distance_field', 'generate_light_map_uv'):
                        try: log("  merge.%s = %s" % (kk, v.get_editor_property(kk)))
                        except Exception: pass
                else: log("  %s = %s" % (k, v.get_name() if hasattr(v, 'get_name') else v))
            except Exception: pass
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
