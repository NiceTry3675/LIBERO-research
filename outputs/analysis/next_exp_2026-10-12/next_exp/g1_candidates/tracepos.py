"""Reconstruct fingertip positions after each command from a trace (turn-start states + command results)."""
import json, re, math
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
ROOT = _REPO+'/'
MOVE = re.compile(r'^(left|right) move ([xyz]) ([-+]?\d+(?:\.\d+)?)')
GRIP = re.compile(r'^(left|right) gripper ([-+]?\d+(?:\.\d+)?)')

def load_trace(path):
    return [r for r in json.load(open(ROOT + path)) if 'turn' in r]

def walk(trace):
    """Yield per turn: list of events (cmd_index, command, arm, pos_before, pos_after, result) with positions
    reconstructed forward from the turn-start state. Also returns end-of-turn reconstruction for validation."""
    out = []
    for i, rec in enumerate(trace):
        st = rec['state']
        pos = {a: list(st[a]['position_cm']) for a in ('left', 'right')}
        grip = {a: st[a].get('gripper_real', 1.0) for a in ('left', 'right')}
        evs = []
        uncertain = {a: False for a in pos}
        for j, (c, x) in enumerate(zip(rec.get('commands') or [], rec.get('results') or [])):
            arm = x.get('arm') or (c.split()[0] if c.split() and c.split()[0] in pos else None)
            before = {a: list(v) for a, v in pos.items()}
            m = MOVE.match(c)
            if m and arm in pos:
                ax = 'xyz'.index(m.group(2))
                if x.get('ok'):
                    pos[arm][ax] += float(m.group(3))
                else:
                    mv = x.get('moved_cm')
                    if isinstance(mv, (list, tuple)) and len(mv) == 3:
                        for k in range(3):
                            pos[arm][k] += mv[k]
                    else:
                        mm = re.search(r'fingertips moved \(([-+\d.]+), ([-+\d.]+), ([-+\d.]+)\)', x.get('note', ''))
                        if mm:
                            for k in range(3):
                                pos[arm][k] += float(mm.group(k + 1))
            elif c.split()[1:2] == ['home'] and arm in pos:
                uncertain[arm] = True
            elif any(w in c for w in ('rotate', 'point')) and arm in pos:
                pass  # assume the fingertip stays (validated against the next turn start)
            evs.append(dict(i=j, cmd=c, arm=arm, before=before, after={a: list(v) for a, v in pos.items()},
                            ok=x.get('ok'), note=x.get('note', ''), uncertain=dict(uncertain)))
        nxt = trace[i + 1]['state'] if i + 1 < len(trace) else None
        err = None
        if nxt:
            err = {a: math.dist(pos[a], nxt[a]['position_cm']) for a in pos}
        out.append(dict(turn=rec['turn'], events=evs, end=pos, end_err=err, uncertain=uncertain))
    return out
