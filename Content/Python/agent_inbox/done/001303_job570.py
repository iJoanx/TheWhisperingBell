import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump570.txt", "w", encoding="utf-8").write("\n".join(out))
def props(o, keys):
    r = {}
    for k in keys:
        try: r[k] = o.get_editor_property(k)
        except Exception as e: pass
    return r
try:
    for p in ('/Game/Levels/PersistentLevel_HLODLayer_Instanced', '/Game/Levels/PersistentLevel_HLODLayer_Merged'):
        l = unreal.load_asset(p)
        log("%s: %s dirty=%s" % (p.split('/')[-1], props(l, ('layer_type','is_spatially_loaded','spatially_loaded','cell_size','loading_range','parent_layer','runtime_grid')), l.get_outermost().is_dirty()))
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    wp = world.get_world_partition() if hasattr(world, 'get_world_partition') else None
    ws = world.get_world_settings()
    log("world partition: %s" % wp)
    if wp:
        for k in ('runtime_hash', 'default_hlod_layer'):
            try: log("  %s = %s" % (k, wp.get_editor_property(k)))
            except Exception as e: log("  %s err %s" % (k, e))
        try:
            rh = wp.get_editor_property('runtime_hash')
            for k in ('grids', 'streaming_grids', 'hlod_layer_grids'):
                try:
                    gs = rh.get_editor_property(k)
                    log("  %s: %d" % (k, len(gs)))
                    for g in gs:
                        log("    %s" % props(g, ('grid_name','name','cell_size','loading_range','block_on_slow_streaming','hlod_layer','priority','debug_color','client_only_visible','grid_index')))
                except Exception as e: log("  %s err %s" % (k, e))
        except Exception as e: log("  runtime hash err %s" % e)
    # what grid do HLOD actors of each layer sit in
    acts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD)
    from collections import Counter
    c = Counter()
    for a in acts:
        try: g = a.get_editor_property('runtime_grid')
        except Exception: g = '?'
        c[(a.get_actor_label().split('/')[0], str(g), a.is_editor_only_actor() if hasattr(a,'is_editor_only_actor') else '')] += 1
    for k, v in c.items(): log("HLOD actors %s x%d" % (k, v))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
