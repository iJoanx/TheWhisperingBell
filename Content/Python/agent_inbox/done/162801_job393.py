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
    codes = []
    for e in m.get_editor_property('expressions') if hasattr(m, 'get_editor_property') else []:
        pass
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
chk("tower ward patch", towers)
chk("tower 135 matches house Irregular_1155", lambda: (round(tuv(dmesh('/Game/Houses/Meshes/SM_Towers_Towers_135'), 5, 0)[0].x), round(tuv(dmesh('/Game/Houses/Meshes/SM_Houses_Irregular_1155'), 5, 0)[0].x)))
chk("house 6187 triangles (44 = chimney removed)", lambda: GQ.get_num_triangle_i_ds(dmesh('/Game/Houses/Meshes/SM_Houses_6187')))
def rig():
    g = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK').get_default_model()
    return {n: g.find_node_by_name(n) is not None for n in ('PelvisLimit', 'FootLimit_VariableNode', 'FootLimit_VariableNode_8')}
chk("foot IK clamps", rig)
def hope():
    import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
    import h
    gs = [g['refPath'].split(':')[-1] for g in h.call('list_graphs', {'blueprint': {'refPath': '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope'}})]
    return "GetTeleportTraceCapsule present: %s" % ('GetTeleportTraceCapsule' in gs)
chk("teleport capsule function", hope)
def wallbp():
    import walls_spline as ws
    bp = unreal.load_asset(ws.BP_PATH)
    cdo = unreal.get_default_object(bp.generated_class())
    try: cdo.get_editor_property('DoorRotations'); return True
    except Exception: return False
chk("wall BP DoorRotations variable", wallbp)
chk("ABP_Hope_Al still exists", lambda: unreal.EditorAssetLibrary.does_asset_exist('/Game/Characters/Hope/Blueprints/ABP_Hope_Al'))
open(D + "dump393.txt", "w", encoding="utf-8").write("\n".join(out))
