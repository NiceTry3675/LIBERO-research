"""Step 2: approach decisions (descents toward objects with an open, empty gripper, and closes) from the 80 traces."""
import json, re, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tracepos import load_trace, walk, ROOT

GRIP = re.compile(r'^(left|right) gripper ([-+]?\d+(?:\.\d+)?)')
MOVEZ = re.compile(r'^(left|right) move z (-\d+(?:\.\d+)?)')
TUPLE = re.compile(r'\(\s*([-+]?\d+(?:\.\d+)?)\s*,\s*([-+]?\d+(?:\.\d+)?)(?:\s*,\s*([-+]?\d+(?:\.\d+)?))?\s*\)')
ARMWORDS = re.compile(r'gripper|arm\b|arms\b|fingertip|finger|tcp|hand\b|wrist|parked|home', re.I)
SINGLE = {'place_shoe': 'shoe', 'rotate_qrcode': 'qrcode', 'place_object_scale': 'object'}
SIDED = {'place_dual_shoes': ('left_shoe', 'right_shoe'), 'pick_diverse_bottles': ('bottle1', 'bottle2'),
         'scan_object': ('scanner', 'object')}
ANY_MODEL = {'put_bottles_dustbin': '114_bottle', 'place_bread_basket': '075_bread'}


def divergence(task, ep):
    txt = (ROOT_P / f'outputs/analysis/failure_ceiling/digests/{task}__e{ep:02d}.md').read_text()
    line = next(l for l in txt.splitlines() if l.startswith('- Replay capture'))
    if 'no replay capture' in line:
        return 0
    m = re.search(r'first differ at turn (\d+)', line) or re.search(r'stops before turn (\d+)', line)
    if m:
        return int(m.group(1)) if 'first differ' in line else int(m.group(1)) - 1
    return 999


def named_points(text):
    """(description, x, y) for coordinate tuples whose description is not about the robot's own arm."""
    out = []
    for clause in re.split(r'(?<=[.;|])\s+', text or ''):
        last = 0
        for m in TUPLE.finditer(clause):
            desc = clause[last:m.start()]
            last = m.end()
            if ARMWORDS.search(desc[-60:]):
                continue
            out.append((desc.strip()[-80:], float(m.group(1)), float(m.group(2))))
    return out


ROOT_P = Path(ROOT)
eps = json.load(open(ROOT_P / 'outputs/analysis/failure_ceiling/episodes.json'))
units = []
for e in eps:
    tr = load_trace(e['trace'])
    W = walk(tr)
    div = divergence(e['task'], e['episode'])
    o1 = tr[0]['state']['objects']
    table = tr[0]['state']['table_z_cm']
    for rec, w in zip(tr, W):
        st = rec['state']
        gstate = {}
        for a in ('left', 'right'):
            g = st[a].get('gripper_real', 1.0)
            gstate[a] = 'open' if g > 0.85 else ('empty' if g < 0.05 else 'holding')
        last_desc = {}
        for ev in w['events']:
            arm = ev['arm']
            if arm not in ('left', 'right'):
                continue
            g = GRIP.match(ev['cmd'])
            if g:
                v = float(g.group(2))
                if v >= 0.5:
                    gstate[arm] = 'open'
                elif gstate[arm] == 'open':
                    p = ev['before'][arm]
                    note = ev['note']
                    outcome = 'grasped' if 'stopped at opening' in note else ('empty' if 'closed fully' in note else 'other')
                    units.append(dict(kind='close', aim=p, outcome=outcome, i=ev['i'], arm=arm))
                    last_desc.pop(arm, None)
                    gstate[arm] = 'holding' if outcome == 'grasped' else 'empty'
                    units[-1].update(task=e['task'], ep=e['episode'], success=e['success'], turn=rec['turn'])
                else:
                    gstate[arm] = 'empty'
                continue
            m = MOVEZ.match(ev['cmd'])
            if m and gstate[arm] == 'open':
                p = ev['after'][arm]
                if p[2] < table + 25:
                    last_desc[arm] = dict(kind='descent', aim=p, outcome=None, i=ev['i'], arm=arm,
                                          task=e['task'], ep=e['episode'], success=e['success'], turn=rec['turn'])
        units.extend(last_desc.values())
    # annotate with turn-start GT (trace), intent and named points
    by_turn = {r['turn']: r for r in tr}
    for u in units:
        if u['task'] != e['task'] or u['ep'] != e['episode'] or 'gt' in u:
            continue
        rec = by_turn[u['turn']]
        objs = rec['state']['objects']
        u['table_z'] = table
        u['height'] = u['aim'][2] - table
        u['gt'] = {r: o['position_cm'] for r, o in objs.items() if r not in ('wall', 'table')}
        u['models'] = {r: o.get('model') for r, o in objs.items() if r not in ('wall', 'table')}
        if e['task'] in SINGLE:
            u['intended_roles'] = [SINGLE[e['task']]]
        elif e['task'] in SIDED:
            a, b = SIDED[e['task']]
            left_role = a if o1[a]['position_cm'][0] < o1[b]['position_cm'][0] else b
            right_role = b if left_role == a else a
            u['intended_roles'] = [left_role if u['arm'] == 'left' else right_role]
            u['other_target'] = right_role if u['arm'] == 'left' else left_role
        else:
            u['intended_roles'] = []
            u['intended_model'] = ANY_MODEL[e['task']]
        u['valid_replay'] = u['turn'] <= div
        u['div'] = div
        txt = ' | '.join(str(rec.get(k) or '') for k in ('scene', 'plan', 'progress'))
        u['named'] = named_points(txt)
        u['plan'] = (rec.get('plan') or '')[:300]
        u['scene'] = (rec.get('scene') or '')[:400]
json.dump(units, open(Path(__file__).parent / 'units.json', 'w'), indent=0)
import collections
print(len(units), collections.Counter(u['kind'] for u in units), collections.Counter((u['kind'], u.get('outcome')) for u in units))
print('valid replay', sum(u['valid_replay'] for u in units))
print(collections.Counter(u['task'] for u in units))
