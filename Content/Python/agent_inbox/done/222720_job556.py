import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump556.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    w = unreal.UnrealEditorSubsystem().get_editor_world()
    log("open level: %s" % w.get_path_name())
    ws = w.get_world_settings()
    for k in ('default_hlod_layer', 'enable_world_partition', 'b_enable_world_partition'):
        try: log("world settings %s = %s" % (k, ws.get_editor_property(k)))
        except Exception: pass
    try:
        wp = ws.get_editor_property('world_partition')
        log("world partition: %s" % (wp.get_name() if wp else None))
        if wp:
            for k in ('runtime_hash', 'enable_streaming', 'default_hlod_layer'):
                try:
                    v = wp.get_editor_property(k); log("  wp.%s = %s" % (k, v.get_name() if hasattr(v, 'get_name') else v))
                except Exception: pass
            rh = wp.get_editor_property('runtime_hash')
            for k in ('streaming_grids', 'runtime_grids', 'grids'):
                try:
                    gs = rh.get_editor_property(k)
                    for g in gs:
                        props = {}
                        for p in ('grid_name', 'cell_size', 'loading_range', 'b_block_on_slow_streaming', 'hlod_layer'):
                            try:
                                v = g.get_editor_property(p); props[p] = v.get_name() if hasattr(v, 'get_name') else str(v)
                            except Exception: pass
                        log("  grid: %s" % props)
                except Exception: pass
    except Exception as e: log("wp err %s" % str(e)[:150])
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    hl = [(str(a.package_name)) for a in ar.get_assets_by_path('/Game', recursive=True) if str(a.asset_class_path.asset_name) == 'HLODLayer']
    log("HLOD layer assets: %s" % hl)
    for p in hl:
        a = unreal.load_asset(p)
        props = {}
        for k in ('layer_type', 'hlod_actor_class', 'is_spatially_loaded', 'cell_size', 'loading_range', 'parent_layer', 'hlod_builder_settings'):
            try:
                v = a.get_editor_property(k); props[k] = v.get_name() if hasattr(v, 'get_name') else str(v)[:80]
            except Exception: pass
        log("  %s %s" % (p, props))
    # what is in the level (loaded actors only)
    from collections import Counter
    acts = unreal.EditorActorSubsystem().get_all_level_actors() if hasattr(unreal, 'EditorActorSubsystem') else []
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    cnt = Counter(a.get_class().get_name() for a in acts)
    log("loaded actors: %d ; top classes: %s" % (len(acts), cnt.most_common(15)))
    hl_assigned = Counter()
    for a in acts:
        try:
            l = a.get_editor_property('hlod_layer'); hl_assigned[l.get_name() if l else 'None'] += 1
        except Exception: pass
    log("actors per HLOD layer (loaded): %s" % dict(hl_assigned))
    sm = [a for a in acts if a.get_class().get_name() == 'StaticMeshActor']
    spatial = Counter()
    for a in sm[:5000]:
        try: spatial[str(a.get_editor_property('is_spatially_loaded'))] += 1
        except Exception: pass
    log("static mesh actors spatially loaded: %s" % dict(spatial))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
