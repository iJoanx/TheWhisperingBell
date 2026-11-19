import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump575.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SL = unreal.SystemLibrary
    for cv in ('p.Chaos.EnableAsyncInitBody', 's.StreamableAssets.UseSimpleStreamableAssetManager', 'FastGeo.Enable', 'FastGeo.EnableTransformer'):
        try: log("%s = %s" % (cv, SL.get_console_variable_int_value(cv)))
        except Exception as e: log("%s err %s" % (cv, e))
    cls = getattr(unreal, 'FastGeoWorldPartitionRuntimeCellTransformer', None)
    log("transformer class: %s" % cls)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings()
    wp = None
    for k in ('world_partition',):
        try: wp = ws.get_editor_property(k)
        except Exception as e: log("ws.%s err %s" % (k, e))
    log("world partition: %s" % wp)
    if wp and cls:
        stack = None; key = None
        for k in ('runtime_cells_transformer_stack', 'runtime_cell_transformer_stack', 'runtime_cells_transformers'):
            try: stack = list(wp.get_editor_property(k)); key = k; break
            except Exception: pass
        log("stack property=%s value=%s" % (key, stack))
        if key is not None:
            existing = [t for t in stack if t and isinstance(t, cls)]
            if existing:
                t = existing[0]; log("already present")
            else:
                wp.modify()
                t = unreal.new_object(cls, outer=wp)
                stack.append(t)
                wp.set_editor_property(key, stack)
                ws.modify()
                log("added; stack now %s" % list(wp.get_editor_property(key)))
            # list editable props of the transformer
            names = [n for n in dir(t) if not n.startswith('_')]
            vals = {}
            for n in ('enabled', 'debug_mode', 'debug_mode_on_selection', 'generate_surrogate_components', 'instance_storage_mode', 'settings'):
                try: vals[n] = t.get_editor_property(n)
                except Exception as e: vals[n] = 'n/a'
            log("transformer props: %s" % vals)
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
