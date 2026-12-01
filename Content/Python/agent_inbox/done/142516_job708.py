import unreal
OUTDIR = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bp_"
BPS = ["/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit",
       "/Game/ThirdPerson/Blueprints/BP_PlayerController", "/Game/Menus/WB_SetTime", "/Game/Menus/DayButton",
       "/Game/NightSky/BP_DayNightCycle", "/Game/Menus/WB_MainMenu", "/Game/Maps/Menus/BP_MainMenuGmamemode",
       "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Sewers/BP_SewerNode", "/Game/Weather/BP_WeatherManager"]
LOG = []


import re
_RX_NAME = re.compile(r'PinName="([^"]*)"')
_RX_DIR = re.compile(r'Direction="([^"]*)"')
_RX_DEF = re.compile(r'DefaultValue="((?:[^"\\]|\\.)*)"')
_RX_OBJ = re.compile(r'DefaultObject="([^"]*)"')
_RX_LINK = re.compile(r'LinkedTo=\(([^)]*)\)')


def pin_info(p):
    try:
        t = p.export_text()
    except Exception as e:
        return {"name": str(e)}
    out = {}
    m = _RX_NAME.search(t); out["name"] = m.group(1) if m else "?"
    m = _RX_DIR.search(t); out["dir"] = "out" if m and "Output" in m.group(1) else "in"
    m = _RX_DEF.search(t); out["def"] = m.group(1) if m else None
    m = _RX_OBJ.search(t); out["obj"] = m.group(1) if m and m.group(1) not in ("None", "") else None
    m = _RX_LINK.search(t)
    out["links"] = [x.split(" ")[0] for x in m.group(1).split(",") if x.strip()] if m else []
    return out


for path in BPS:
    try:
        bp = unreal.load_asset(path)
        if not bp:
            LOG.append("missing " + path); continue
        name = path.split("/")[-1]
        lines = ["# " + path]
        nodes = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(path + ".")]
        # group by graph
        byg = {}
        for n in nodes:
            g = n.get_outer()
            byg.setdefault(g.get_name(), []).append(n)
        first = True
        for gname, ns in byg.items():
            lines.append("\n## GRAPH " + gname)
            def _pos(n):
                try:
                    q = n.get_node_pos()
                    return (q.y, q.x)
                except Exception:
                    return (0, 0)
            ns.sort(key=_pos)
            for n in ns:
                try:
                    title = str(n.get_node_title()).replace("\n", " / ")
                except Exception:
                    title = "?"
                lines.append("- %s [%s] '%s'" % (n.get_name(), n.get_class().get_name(), title))
                try:
                    pins = n.list_all_pins()
                except Exception as e:
                    pins = []
                    lines.append("    (pins: %s)" % e)
                if first and pins:
                    lines.append("    SAMPLE PIN: " + pins[0].export_text()[:600])
                    first = False
                for p in pins:
                    pi = pin_info(p)
                    if pi.get("links") or (pi.get("def") not in (None, "", "None", "false", "0", "0.0")) or pi.get("obj"):
                        lines.append("    %-3s %s%s%s%s" % (pi.get("dir"), pi.get("name"),
                                     (" = " + pi["def"]) if pi.get("def") not in (None, "") else "",
                                     (" obj " + pi["obj"]) if pi.get("obj") else "",
                                     (" -> " + ", ".join(pi["links"])) if pi.get("links") else ""))
        open(OUTDIR + name + ".txt", "w", encoding="utf-8").write("\n".join(lines))
        LOG.append("ok %s nodes=%d" % (name, len(nodes)))
    except Exception:
        import traceback; LOG.append("ERROR %s %s" % (path, traceback.format_exc()))
open(OUTDIR + "_log.txt", "w").write("\n".join(LOG))
