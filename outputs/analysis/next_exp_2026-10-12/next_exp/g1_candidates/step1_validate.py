"""Step 1: depth blobs at turn-1 captures vs ground-truth object centres (offline check)."""
import json, sys, math, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from scene import *

ROOT = Path(__file__).resolve().parents[5]
eps = json.load(open(ROOT / 'outputs/analysis/failure_ceiling/episodes.json'))
rows = []
for e in eps:
    if not e['replay']:
        continue
    ep = capture.Episode(ROOT / e['replay'])
    names = entity_names(ep)
    cap = ep.captures()[0]
    hm = heightmap.build(cap, BOXES, with_rgb=False)
    B = blobs(hm)
    segmap = seg_cells(cap, ep, hm)
    cents = object_centres(cap, ep, names)
    # blob identity
    for b in B:
        ids, cnt = np.unique(segmap[b['iy'], b['ix']], return_counts=True)
        share = {int(i): c / cnt.sum() for i, c in zip(ids, cnt)}
        b['major'] = max(share, key=share.get)
        b['purity'] = share[b['major']]
        b['members'] = [i for i, s in share.items() if s >= 0.15 and i in cents]
    objs = ep.meta['captures'][0]['state']['objects']
    role_sid = {}
    for role, o in objs.items():
        if role in ('wall', 'table'):
            continue
        cand = [sid for sid, c in cents.items() if c['name'] == o.get('model')]
        if cand:
            role_sid[role] = min(cand, key=lambda s: math.dist((cents[s]['x'], cents[s]['y']), o['position_cm'][:2]))
    for sid, c in cents.items():
        mine = [b for b in B if b['major'] == sid]
        merged = [b for b in B if sid in b['members'] and b['major'] != sid]
        role = next((r for r, s in role_sid.items() if s == sid), None)
        gt = objs[role]['position_cm'][:2] if role else None
        b = max(mine, key=lambda b: b['area']) if mine else None
        rows.append(dict(task=e['task'], ep=e['episode'], sid=sid, name=c['name'], role=role, npix=c['n'],
                         found=bool(mine), nblobs=len(mine), merged_into_other=bool(merged and not mine),
                         shares_blob=bool([bb for bb in B if sid in bb['members'] and len(bb['members']) > 1]),
                         d_seg=math.dist((b['cx'], b['cy']), (c['x'], c['y'])) if b else None,
                         d_gt=math.dist((b['cx'], b['cy']), gt) if (b and gt) else None,
                         d_seg_gt=math.dist((c['x'], c['y']), gt) if gt else None,
                         area=b['area'] if b else None))
    print(e['task'], e['episode'], len(B), 'blobs', len(cents), 'objects', flush=True)
json.dump(rows, open(Path(__file__).parent / 'step1_rows.json', 'w'), indent=0)
