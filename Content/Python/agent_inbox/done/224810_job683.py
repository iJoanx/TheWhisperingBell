import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump683.txt"
L = []
try:
    for cname in ["WorldPartitionRuntimeSpatialHash", "WorldPartitionRuntimeHashSet", "WorldPartitionRuntimeHash"]:
        cls = getattr(unreal, cname, None)
        if not cls:
            L.append("no class " + cname); continue
        for o in unreal.ObjectIterator(cls):
            if "PersistentLevel_WP" not in o.get_path_name():
                continue
            L.append("%s %s" % (cname, o.get_path_name()))
            for p in ["grids", "runtime_partitions", "enable_z_culling", "preview_grids"]:
                try:
                    v = o.get_editor_property(p)
                    L.append("  %s:" % p)
                    for it in v:
                        L.append("    %s" % it)
                        for q in ["grid_name", "cell_size", "loading_range", "block_on_slow_streaming", "hlod_layer",
                                  "name", "main_layer", "hlod_setups", "partition_layer", "client_only_visible", "priority"]:
                            try:
                                val = it.get_editor_property(q)
                                L.append("      %s = %s" % (q, val))
                                if q in ("main_layer",) or (q == "runtime_partition"):
                                    pass
                            except Exception:
                                pass
                        # hashset: runtime partition object
                        for q in ["main_layer", "hlod_setups"]:
                            try:
                                obj = it.get_editor_property(q)
                                objs = obj if isinstance(obj, (list, tuple, unreal.Array)) else [obj]
                                for ob in objs:
                                    for r in ["cell_size", "loading_range", "name", "hlod_layer", "hlod_layers",
                                              "partition_layer", "runtime_partition", "is_main_partition"]:
                                        try: L.append("        %s.%s = %s" % (q, r, ob.get_editor_property(r)))
                                        except Exception: pass
                                    try:
                                        rp = ob.get_editor_property("partition_layer")
                                        for r in ["cell_size", "loading_range", "name"]:
                                            try: L.append("          rp.%s = %s" % (r, rp.get_editor_property(r)))
                                            except Exception: pass
                                    except Exception:
                                        pass
                            except Exception:
                                pass
                except Exception as e:
                    L.append("  %s ? %s" % (p, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
