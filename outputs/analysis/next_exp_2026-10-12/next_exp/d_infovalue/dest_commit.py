"""Free: when does Gemini commit to the release xy during a held run, and how many calls follow that are pure execution?
For each held run (grasp -> 'gripper opened') in B10/B8 episodes:
  xy_cmd(k) = arm fingertip xy at turn k start + sum of that arm's xy moves in turn k (world-frame relative moves)
  xy_rel    = fingertip xy at turn E start + that arm's xy moves in turn E before its gripper-open command
  commit call k* = first held call whose xy_cmd is within R cm of xy_rel (R = 3)
  exec_after = E - k*  (calls after the commit up to and including the release call; replaceable if the destination is captured at k*)
Also the vertical gap still to cover after k*, and whether rotations occur after k* (facing still open)."""
import json,collections,re,statistics as st, sys
from pathlib import Path
COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
rows=json.load(open('../g3_scale/ep_table.json'))
R=float(sys.argv[1]) if len(sys.argv)>1 else 3.0
def find_trace(pool, task, ep):
    pats = {'B10': ['robotwin', 'robotwin2'], 'B8': ['rt8b', 'rt8c', 'rt8a'], 'D': ['rt9b']}[pool]
    for vm in pats:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
mv=re.compile(r'(left|right) move ([xyz]) ([+-]?[\d.]+)')
def arm_xy_after(t, arm, stop_at_open=False):
    x,y=t['state'][arm]['position_cm'][:2]
    for c in t.get('commands') or []:
        cl=c.strip().lower()
        if stop_at_open and cl.startswith(arm+' gripper'):
            try:
                if float(cl.split()[-1])>=0.5: break
            except: pass
        m=mv.match(cl)
        if m and m.group(1)==arm:
            v=float(m.group(3))
            if m.group(2)=='x': x+=v
            elif m.group(2)=='y': y+=v
    return x,y
out=collections.defaultdict(collections.Counter); rec=[]
for r in rows:
    if r['pool']=='D': continue
    tr=sorted([t for t in json.loads(find_trace(r['pool'],r['task'],r['ep']).read_text()) if 'turn' in t],key=lambda t:t['turn'])
    runs={'left':None,'right':None}
    key=(r['pool'],r['success'])
    for i,t in enumerate(tr):
        for c,res in zip(t.get('commands') or [], t.get('results') or []):
            if res.get('kind')!='gripper': continue
            arm='left' if c.strip().lower().startswith('left') else 'right'
            note=str(res.get('note',''))
            if 'between them' in note and runs[arm] is None:
                runs[arm]=i
            elif ('opened' in note or note.startswith('fingers closed fully')) and runs[arm] is not None:
                S=runs[arm]; runs[arm]=None
                if 'opened' not in note or i==S: continue
                E=i
                xr,yr=arm_xy_after(tr[E],arm,stop_at_open=True)
                kstar=None
                for k in range(S+1,E+1):
                    stop = (k==E)
                    xk,yk=arm_xy_after(tr[k],arm,stop_at_open=stop)
                    if ((xk-xr)**2+(yk-yr)**2)**.5<=R: kstar=k; break
                n=E-S
                ex=E-kstar
                rot_after=any(any(cc.strip().lower().startswith(arm) and (' rotate ' in cc.lower() or ' point ' in cc.lower()) for cc in (tr[k].get('commands') or [])) for k in range(kstar+1,E+1))
                out[key]['runs']+=1; out[key]['run_calls']+=n; out[key]['exec_after']+=ex
                out[key]['commit_at_first']+= (kstar==S+1)
                if rot_after: out[key]['exec_after_rot']+=ex; out[key]['runs_rot_after']+=1
                rec.append(dict(pool=r['pool'],task=r['task'],ep=r['ep'],success=r['success'],S=tr[S]['turn'],E=tr[E]['turn'],n=n,kstar=tr[kstar]['turn'],exec_after=ex,rot_after=rot_after))
calls={}
for r in rows:
    if r['pool']!='D': calls.setdefault((r['pool'],r['success']),0); calls[(r['pool'],r['success'])]+=r['calls']-1
for k in sorted(out):
    c=out[k]
    print(k,dict(c),'| exec_after share of non-first calls %.1f%% (non-rot %.1f%%)'%(100*c['exec_after']/calls[k],100*(c['exec_after']-c['exec_after_rot'])/calls[k]))
ex=[x['exec_after'] for x in rec if x['success']]
print('success runs exec_after dist',collections.Counter(ex).most_common())
json.dump(rec,open(f'dest_commit_R{R:g}.json','w'))
