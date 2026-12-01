import unreal, re
import twbt2 as T
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump854.txt"
L = []
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
try:
    g = unreal.load_object(None, T.graph(EXIT, "EventGraph")["refPath"])
    for n in BT_.find_nodes(g):
        ni = BT_._get_node_info(n)
        L.append("%s [%s] in=%s out=%s" % (n.get_name(), ni.type_id,
                 [(p.name, p.value, [c.node.get_name() for c in p.connected_pins]) for p in ni.input_pins],
                 [(p.name, [c.node.get_name() for c in p.connected_pins]) for p in ni.output_pins]))
        try:
            fr = n.get_editor_property("function_reference")
            L.append("    fn ref: %s" % fr)
        except Exception:
            pass
    # placed sewer actors and which one sits at the ladder top
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cn = a.get_class().get_name()
        if "Sewer" in cn or "Ladder" in cn:
            L.append("ACTOR %s (%s) at %s" % (a.get_actor_label(), cn, a.get_actor_location()))
    # any other blueprint that toggles the sewer view
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for x in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game/Level"], recursive_paths=True)):
        p = str(x.package_name)
        if "Sewer" in p or "Ladder" in p:
            L.append("BP %s graphs %s" % (p, [gg["refPath"].split(":")[-1] for gg in T.call(T.BT, "list_graphs", {"blueprint": T.ref(p + "." + p.split("/")[-1])})]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L)[:30000])
