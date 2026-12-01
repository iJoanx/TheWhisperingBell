import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump833.txt"
L = []
try:
    B._BlueprintCache._graph_node_types.clear(); B._BlueprintCache._macros.clear()
    g = T.graph("/Game/Menus/WB_Pause", "EventGraph")
    for f in ("GetCharacterMovement", "IsFlying", "SetMovementMode", "ActorEnableCollision", "GetActorOfClass", "BPWeatherManager|SetWeather", "GetPlayerCharacter"):
        L.append("%s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:10]))
    gp = T.graph("/Game/ThirdPerson/Blueprints/BP_Master_PC", "EventGraph")
    L.append("H key: %s" % [t for t in T.call(T.BT, "find_node_types", {"graph": gp, "type_id_filter": "KeyboardEvents|H", "context_pins": []})][:10])
    L.append("pause dsl:\n" + T.call(T.BT, "read_graph_dsl", {"graph": g})[:3000])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
