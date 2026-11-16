import unreal, collections
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
GA, GQ = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries
MEL = unreal.MaterialEditingLibrary
def tuv(dm, ch, t): return [x for x in GQ.get_triangle_u_vs(dm, ch, t) if isinstance(x, unreal.Vector2D)]
def dmesh(path):
    dm = unreal.DynamicMesh()
    GA.copy_mesh_from_static_mesh(unreal.load_asset(path), dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
    return dm
def chk(name, fn):
    try: out.append("%-46s %s" % (name, fn()))
    except Exception as e: out.append("%-46s ERROR %s" % (name, str(e)[:150]))
# material
def mat():
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, txt = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], ''
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom': txt += str(e.get_editor_property('code'))
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    marks = {'rounding': 'floor(pk + 0.5)', 'strip A1': 'hidP', 'eaves': '63.5 / 64.0', 'eaves face normal': 'cross(ddx(WPos)', 'gable roof tint': 'tintRoof',
             'window levels': 'gLvl', 'gable windows': 'abs(slotI - 10.0) < 0.5) ? 1.0', 'vertex packing': 'VTintW', 'debug 4 colours': 'L == 8.0'}
    return {k: (v in txt) for k, v in marks.items()}
chk("M_Houses_Master changes present", mat)
def towers():
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    names = sorted(str(x.asset_name) for x in ar.get_assets_by_path('/Game/Houses/Meshes', recursive=True) if str(x.asset_name).startswith('SM_Towers'))
    noward = 0
    for n in names:
        dm = dmesh('/Game/Houses/Meshes/' + n)
        u = tuv(dm, 5, 0)
        if u and int(round(u[0].x)) % 16 == 0: noward += 1
    return "%d of %d towers still WITHOUT a ward (0 = patch kept)" % (noward, len(names))
def hope():
    bp = unreal.load_asset('/Game/ThirdPerson/Blueprints/CBP_PC_Hope')
    return "GetTeleportTraceCapsule present: %s" % ('GetTeleportTraceCapsule' in [str(n) for n in unreal.BlueprintEditorLibrary.list_graph_names(bp)] if hasattr(unreal.BlueprintEditorLibrary, 'list_graph_names') else unreal.find_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope:GetTeleportTraceCapsule') is not None)
chk("teleport capsule function", hope)
open(D + "dump394.txt", "w", encoding="utf-8").write("\n".join(out))
