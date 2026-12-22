import json, datetime as dt, re, collections
rows = json.load(open('ep_table.json'))
idx = {(r['pool'], r['task'], r['ep']): r for r in rows}
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
C=_REPO+'/outputs/robodawn_colab/'
runs = {'rt8a rest_standard': ('B8', C+'rt8a/robodawn/rest_standard/status.tsv', 3),
        'rt8b rest_standard': ('B8', C+'rt8b/robodawn/rest_standard/status.tsv', 3),
        'rt8c rest_standard': ('B8', C+'rt8c/robodawn/rest_standard/status.tsv', 3),
        'robotwin flex (6 tasks)': ('B10', C+'robotwin/robodawn/subset_flex_robotwin/status.tsv', 3),
        'robotwin2 flex (4 tasks)': ('B10', C+'robotwin2/robodawn/subset_flex_robotwin2/status.tsv', 3),
        'rt9b dev': ('D', C+'rt9b/robodawn_dev/subset_relay_baseline_standard_rt9b/status.tsv', 3)}
for name, (pool, f, jobs) in runs.items():
    ev = []
    for line in open(f):
        p = line.rstrip('\n').split('\t')
        ev.append((dt.datetime.strptime(p[0], '%Y-%m-%d %H:%M:%S'), p[1], p[2]))
    t0 = min(e[0] for e in ev); t1 = max(e[0] for e in ev)
    span = (t1 - t0).total_seconds()
    done = [e for e in ev if e[2] == 'done']
    eps = []
    for _, k, _ in done:
        m = re.match(r'(\S+) episodes (\d+)-(\d+)', k) or re.match(r'(\S+) (\d+)$', k)
        if m:
            task = m.group(1); a = int(m.group(2)); b = int(m.group(3)) if m.lastindex >= 3 else a
            eps += [(task, e) for e in range(a, b + 1)]
    eps = [e for e in eps if (pool, e[0], e[1]) in idx]
    wall = sum(idx[(pool, t, e)]['wall_s'] for t, e in eps)
    print(f"{name:26s} jobs {jobs} span {span/3600:.2f} h, episodes credited {len(eps)}, ep/h {len(eps)/(span/3600):.2f}, "
          f"sum wall {wall/3600:.1f} h, utilisation {wall/(jobs*span):.0%}")
