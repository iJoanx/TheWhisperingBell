"""Helper for agent jobs: call the editor's MCP toolsets (ToolsetRegistry) directly from Python."""
import json
import unreal

BT = "editor_toolset.toolsets.blueprint.BlueprintTools"
UMG = "UMGToolSet.UMGToolSet"
OBJ = "editor_toolset.toolsets.object.ObjectTools"
ASSET = "editor_toolset.toolsets.asset.AssetTools"


class ToolError(RuntimeError):
    pass


def call(toolset, tool, args=None, raw=False):
    """Run tool `tool` of `toolset` with a dict of arguments. Returns the parsed JSON result (or the raw string)."""
    names = [tool, toolset + "." + tool] if not tool.startswith(toolset) else [tool]
    last = None
    for nm in names:
        r = unreal.ToolsetRegistry.execute_tool(toolset, nm, json.dumps(args or {}))
        err = r.error if hasattr(r, "error") else ""
        if err and "Unknown tool" in str(err):
            last = err
            continue
        done_ = r.is_complete() if callable(r.is_complete) else r.is_complete
        if not done_:
            raise ToolError("tool %s did not complete synchronously" % tool)
        if err:
            raise ToolError("%s: %s" % (tool, err))
        v = r.get_value_as_json_string() if hasattr(r, "get_value_as_json_string") else r.value
        # results come back JSON-encoded (sometimes twice) and wrapped in {"returnValue": ...}
        for _ in range(3):
            if isinstance(v, str):
                try:
                    v = json.loads(v)
                    continue
                except Exception:
                    break
            break
        if isinstance(v, dict) and set(v.keys()) == {"returnValue"}:
            v = v["returnValue"]
        return v
    raise ToolError(str(last))


def schema(toolset_name):
    allj = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
    for t in allj:
        if t.get("name") == toolset_name:
            return t
    return None


def ref(path):
    return {"refPath": path}


def graph(bp_path, name):
    """refPath dict of a graph of a blueprint asset (/Game/X/BP_Y)"""
    g = call(BT, "get_graph", {"blueprint": ref(bp_path + "." + bp_path.split("/")[-1]), "graph_name": name})
    return ref(g["refPath"] if isinstance(g, dict) else g)
