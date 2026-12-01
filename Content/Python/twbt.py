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
        if raw:
            return v
        try:
            return json.loads(v)
        except Exception:
            return v
    raise ToolError(str(last))


def schema(toolset_name):
    allj = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
    for t in allj:
        if t.get("name") == toolset_name:
            return t
    return None
