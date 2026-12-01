import unreal
OUTDIR = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\bp_"
BPS = ["/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit",
       "/Game/ThirdPerson/Blueprints/BP_PlayerController", "/Game/Menus/WB_SetTime", "/Game/Menus/DayButton",
       "/Game/NightSky/BP_DayNightCycle", "/Game/Menus/WB_MainMenu", "/Game/Maps/Menus/BP_MainMenuGmamemode",
       "/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Sewers/BP_SewerNode", "/Game/Weather/BP_WeatherManager"]
LOG = []


def pin_info(p):
    """read-only: name, direction, literal value, wires"""
    out = {}
    try: out["name"] = str(p.get_pin_name())
    except Exception: out["name"] = "?"
    try: out["dir"] = "out" if "OUTPUT" in str(p.get_pin_direction()) else "in"
    except Exception: out["dir"] = "?"
    try:
        v = p.get_pin_value()
        out["def"] = str(v) if v is not None else None
    except Exception:
        out["def"] = None
    try:
        ls = []
        for q in p.list_connected_pins():
            ls.append("%s.%s" % (q.get_owning_node().get_name(), q.get_pin_name()))
        out["links"] = ls
    except Exception:
        out["links"] = []
    out["obj"] = None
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
