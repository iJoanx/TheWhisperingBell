import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump688.txt"
L = []
def setp(o, p, v):
    try:
        o.set_editor_property(p, v); L.append("  set %s = %s" % (p, v))
    except Exception as e:
        L.append("  FAIL %s: %s" % (p, e))
try:
    # 1) palette: uncompressed, no mips, never streamed -> every pixel is exactly the colour in the png
    pal = unreal.load_asset("/Game/Houses/T_WardPalette")
    L.append("palette before: comp=%s mips=%s" % (pal.get_editor_property("compression_settings"), pal.get_editor_property("mip_gen_settings")))
    setp(pal, "compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)   # "UserInterface2D (RGBA)" = BGRA8
    setp(pal, "mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    setp(pal, "never_stream", True)
    setp(pal, "lod_group", unreal.TextureGroup.TEXTUREGROUP_PIXELS2D)
    setp(pal, "address_x", unreal.TextureAddress.TA_CLAMP)
    setp(pal, "address_y", unreal.TextureAddress.TA_CLAMP)

    # 2) HLOD layers: plain mesh merge that keeps the source materials (no baking)
    for path in ["/Game/Levels/PersistentLevel_HLODLayer_Instanced", "/Game/Levels/PersistentLevel_HLODLayer_Merged"]:
        lay = unreal.load_asset(path)
        L.append(path)
        setp(lay, "layer_type", unreal.HLODLayerType.MESH_MERGE)
        bs = lay.get_editor_property("hlod_builder_settings")
        mms = bs.get_editor_property("mesh_merge_settings")
        for p in ["merge_materials", "merge_physics_data", "generate_light_map_uv", "pivot_point_at_zero",
                  "merge_equivalent_materials", "lod_selection_type", "specific_lod", "use_vertex_data_for_baking_material",
                  "use_landscape_culling", "include_imposters", "allow_distance_field", "reuse_mesh_lightmap_u_vs",
                  "create_merged_material", "bake_vertex_data_to_mesh", "use_texture_binning"]:
            try: L.append("    before %s = %s" % (p, mms.get_editor_property(p)))
            except Exception: pass
        for p, v in [("merge_materials", False), ("create_merged_material", False), ("merge_equivalent_materials", True),
                     ("generate_light_map_uv", False), ("merge_physics_data", False), ("allow_distance_field", False)]:
            try: mms.set_editor_property(p, v); L.append("    set %s = %s" % (p, v))
            except Exception as e: L.append("    skip %s (%s)" % (p, e))
        bs.set_editor_property("mesh_merge_settings", mms)
        mms2 = bs.get_editor_property("mesh_merge_settings")
        L.append("    now merge_materials = %s" % mms2.get_editor_property("merge_materials"))
        lay.modify()
    w = unreal.EditorLevelLibrary.get_editor_world()
    unreal.SystemLibrary.execute_console_command(w, "wp.Runtime.HLOD 1")
    L.append("wp.Runtime.HLOD = %s" % unreal.SystemLibrary.get_console_variable_float_value("wp.Runtime.HLOD"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
