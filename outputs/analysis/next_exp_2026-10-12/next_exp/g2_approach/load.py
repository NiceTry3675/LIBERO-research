"""Shared loading: the 80 episodes, original traces, replay command logs, coding. Offline only."""
import json, re, math, glob, os
import numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
REPO=_REPO+'/'
DIG=REPO+'outputs/analysis/failure_ceiling/digests/'
RPL=REPO+'outputs/robodawn_colab/rt8d/replay/eval_baseline/'

def quat_matrix(q):
    w,x,y,z=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def rel_angles(q,qr):
    R=quat_matrix(q)@quat_matrix(qr).T
    tot=math.degrees(math.acos(max(-1,min(1,(np.trace(R)-1)/2))))
    tilt=math.degrees(math.acos(max(-1,min(1,R[2,2]))))
    yaw=math.degrees(math.atan2(R[1,0],R[0,0]))
    return tot,tilt,yaw

def coding():
    d=json.load(open(REPO+'outputs/analysis/failure_ceiling/coding.json'))
    return d['post_skeptic']

def digest_info(task,ep):
    txt=open(DIG+f'{task}__e{ep:02d}.md').read()
    tr=re.search(r'Trace \(full record, prompts and replies\): (\S+)',txt).group(1)
    rl=[l for l in txt.splitlines() if l.startswith('- Replay capture')][0]
    valid=None  # last valid turn (inclusive) for replay, None if no replay
    m=re.search(r'first differ at turn (\d+)',rl)
    if 'none; no replay' in rl: valid=None
    elif m: valid=int(m.group(1))-1
    elif re.search(r'replay stops before turn (\d+)',rl): valid=int(re.search(r'replay stops before turn (\d+)',rl).group(1))-1
    elif 'match on every turn' in rl: valid=999
    return {'trace':REPO+tr,'replay_valid_turn':valid,'digest':txt}

def trace(task,ep):
    info=digest_info(task,ep)
    return [r for r in json.load(open(info['trace'])) if 'turn' in r]

def replay_meta(task,ep):
    p=RPL+f'{task}/episode_{ep:03d}/meta.json'
    return json.load(open(p)) if os.path.exists(p) else None

TASKS=['pick_diverse_bottles','place_bread_basket','place_dual_shoes','place_object_scale','place_shoe','put_bottles_dustbin','rotate_qrcode','scan_object']
