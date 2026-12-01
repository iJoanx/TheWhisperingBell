import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump727.txt"
SRC = "/Game/Levels/DataLayers/"
DST = "/Game/Houses/DataLayers/"
CONVERT = ["Mountain", "Sea", "Sky", "Streets", "Walls", "WalkingStatues", "ReferenceMap", "Scene"]
UNLOADED_AT_START = {"ReferenceMap"}
DELETE_EMPTY = ["Sewers", "TrollskullAlley"]
L = []
try:
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    L.append("DataLayerEditorSubsystem fns: %s" % [f for f in dir(dles) if not f.startswith("_") and f not in dir(unreal.Object)])
    inst_by_asset = {}
    for d in dles.get_all_data_layers():
        try:
            a = d.get_asset()
            if a:
                inst_by_asset[a.get_name()] = d
        except Exception:
            pass
    # 0) make sure the walls' layer is loaded in the editor so its actors are in memory while we change things
    for nm in CONVERT:
        inst = inst_by_asset.get("EDL_" + nm)
        if inst and nm != "ReferenceMap":
            try:
                dles.set_data_layer_is_loaded_in_editor(inst, True, False)
            except Exception as e:
                L.append("load-in-editor %s: %s" % (nm, e))
    # 1) runtime type + initial state, 2) rename/move
    for nm in CONVERT:
        old = SRC + "EDL_" + nm
        new = DST + "DL_" + nm
        a = unreal.load_asset(old)
        if not a:
            L.append("missing " + old); continue
        try:
            a.set_editor_property("data_layer_type", unreal.DataLayerType.RUNTIME)
        except Exception as e:
            L.append("type %s: %s" % (nm, e))
        L.append("%s type now %s" % (nm, a.get_editor_property("data_layer_type")))
        inst = inst_by_asset.get("EDL_" + nm)
        st = unreal.DataLayerRuntimeState.UNLOADED if nm in UNLOADED_AT_START else unreal.DataLayerRuntimeState.ACTIVATED
        if inst:
            ok = False
            for fn in ("set_initial_runtime_state",):
                if hasattr(inst, fn):
                    try:
                        getattr(inst, fn)(st); ok = True
                    except Exception as e:
                        L.append("  %s: %s" % (fn, e))
            if not ok:
                try:
                    inst.set_editor_property("initial_runtime_state", st); ok = True
                except Exception as e:
                    L.append("  initial_runtime_state: %s" % e)
            try:
                L.append("  instance type=%s initial=%s" % (inst.get_type() if hasattr(inst, "get_type") else "?", inst.get_editor_property("initial_runtime_state")))
            except Exception as e:
                L.append("  instance read: %s" % e)
        if unreal.EditorAssetLibrary.does_asset_exist(new):
            L.append("  SKIP rename: %s already exists" % new)
        else:
            ok = unreal.EditorAssetLibrary.rename_asset(old, new)
            L.append("  rename -> %s : %s" % (new, ok))
    # 3) empty twins: delete instance + asset (only if no actor uses them)
    descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    for nm in DELETE_EMPTY:
        an = "EDL_" + nm
        users = 0
        for d in descs:
            for x in (d.get_editor_property("data_layer_assets") or []):
                if str(x.export_text()).endswith("." + an) or str(x.export_text()).endswith(an + "'"):
                    users += 1
        L.append("%s used by %d actor(s)" % (an, users))
        if users == 0:
            inst = inst_by_asset.get(an)
            if inst:
                try:
                    dles.delete_data_layer(inst)
                    L.append("  instance deleted")
                except Exception as e:
                    L.append("  delete instance: %s" % e)
            refs = unreal.EditorAssetLibrary.find_package_referencers_for_asset(SRC + an, False)
            L.append("  asset referencers: %s" % refs)
            if not refs:
                L.append("  asset deleted: %s" % unreal.EditorAssetLibrary.delete_asset(SRC + an))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
