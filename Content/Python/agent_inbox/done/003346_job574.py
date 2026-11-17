import unreal, os, re, json
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump574.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    eng = os.path.abspath(unreal.Paths.engine_plugins_dir())
    found = []
    for dp, dn, fn in os.walk(eng):
        for f in fn:
            if f.endswith('.uplugin') and 'fastgeo' in f.lower(): found.append(os.path.join(dp, f))
    log("plugins: %s" % found)
    proj = json.load(open(unreal.Paths.get_project_file_path(), encoding='utf-8'))
    log("project plugins: %s" % [p for p in proj.get('Plugins', []) if 'fast' in p.get('Name','').lower()])
    pat = re.compile(r'Transformable|CanTransform|IsSupported|bAllowFastGeo|NotTransformable|Reason|UPROPERTY|meta=|static TAutoConsoleVariable|TEXT\("[a-z]+\.[A-Za-z.]+"', re.I)
    for up in found:
        log("\n==== " + up); log(open(up, encoding='utf-8').read()[:1200])
        root = os.path.dirname(up)
        for dp, dn, fn in os.walk(os.path.join(root, 'Source')):
            for f in fn:
                if not f.endswith(('.h', '.cpp')): continue
                if not re.search(r'Transformer|Settings|Subsystem|EditorModule|Module', f): continue
                p = os.path.join(dp, f)
                lines = open(p, encoding='utf-8', errors='ignore').read().splitlines()
                hits = [(i+1, l.strip()) for i, l in enumerate(lines) if pat.search(l) and len(l.strip()) > 8]
                if hits:
                    log("---- " + p.replace(root, ''))
                    for i, l in hits[:60]: log("  %d: %s" % (i, l[:200]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
