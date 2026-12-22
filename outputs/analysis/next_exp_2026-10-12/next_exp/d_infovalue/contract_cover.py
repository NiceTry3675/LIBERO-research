"""Free: upper bound of Gemini calls a held-phase destination contract could replace in successful episodes.
For each held run (grasp confirmed by 'something is between them' -> release by 'gripper opened'):
  n_run = Gemini calls made while holding, up to and including the call whose commands open that gripper.
  savings if the contract is set from Gemini's first held call (no prompt change): n_run - 1
  savings if set at the grasp call (needs destination stated at grasp): n_run
Runs containing a rotate/point command while held are tagged 'facing' (semantic predicate needed)."""
import json,collections,re,statistics as st
from pathlib import Path
COLAB = (Path(__file__).resolve().parents[5]/'outputs/robodawn_colab')
rows=json.load(open('../g3_scale/ep_table.json'))
def find_trace(pool, task, ep):
    pats = {'B10': ['robotwin', 'robotwin2'], 'B8': ['rt8b', 'rt8c', 'rt8a'], 'D': ['rt9b']}[pool]
    for vm in pats:
        for p in sorted(COLAB.glob(f'{vm}/*/*/{task}/shard_*/episode_{ep:03d}/trace.json')):
            if 'gateclef' in str(p): continue
            return p
res_all=collections.defaultdict(collections.Counter)
runlog=[]
for r in rows:
    if r['pool']=='D': continue
    tr=sorted([t for t in json.loads(find_trace(r['pool'],r['task'],r['ep']).read_text()) if 'turn' in t],key=lambda t:t['turn'])
    held={'left':None,'right':None}   # turn index of grasp
    calls_nonfirst=len(tr)-1
    key=(r['pool'],r['success'])
    res_all[key]['eps']+=1; res_all[key]['calls']+=calls_nonfirst
    runs={'left':None,'right':None}
    for i,t in enumerate(tr):
        cmds=[c.strip().lower() for c in t.get('commands') or []]
        if i>0:
            for arm in ('left','right'):
                if runs[arm] is not None:
                    runs[arm]['n']+=1
                    if any(c.startswith(arm) and (' rotate ' in c or ' point ' in c) for c in cmds): runs[arm]['facing']=True
        for c,res in zip(t.get('commands') or [], t.get('results') or []):
            if res.get('kind')!='gripper': continue
            arm='left' if c.strip().lower().startswith('left') else 'right'
            note=str(res.get('note',''))
            if 'between them' in note and runs[arm] is None:
                runs[arm]={'n':0,'facing':False,'start':t['turn']}
            elif ('opened' in note or note.startswith('fingers closed fully')) and runs[arm] is not None:
                ru=runs[arm]; runs[arm]=None
                kind='release' if 'opened' in note else 'lost'
                if kind=='release' and ru['n']>=1:
                    res_all[key]['runs']+=1
                    res_all[key]['run_calls']+=ru['n']
                    res_all[key]['save_after_first']+=ru['n']-1
                    res_all[key]['save_at_grasp']+=ru['n']
                    if ru['facing']:
                        res_all[key]['facing_runs']+=1; res_all[key]['facing_save_after_first']+=ru['n']-1
                    runlog.append(dict(pool=r['pool'],task=r['task'],ep=r['ep'],success=r['success'],start=ru['start'],end=t['turn'],n=ru['n'],facing=ru['facing']))
for k in sorted(res_all):
    c=res_all[k]
    print(k, dict(c))
    print('   save_after_first share of non-first calls %.1f%%, at_grasp %.1f%%, facing-run part %.1f%%' % (100*c['save_after_first']/c['calls'],100*c['save_at_grasp']/c['calls'],100*c['facing_save_after_first']/c['calls']))
json.dump(runlog,open('contract_runs.json','w'))
# by task for successes
bt=collections.defaultdict(lambda:[0,0,0,0])
for x in runlog:
    if not x['success']: continue
    b=bt[x['task']]; b[0]+=1; b[1]+=x['n']; b[2]+=x['n']-1; b[3]+=x['facing']
calls_by_task=collections.Counter()
for r in rows:
    if r['pool']!='D' and r['success']: calls_by_task[r['task']]+=r['calls']-1
for k,v in sorted(bt.items()): print(k,'runs',v[0],'run calls',v[1],'save_after_first',v[2],'facing runs',v[3],'of task success calls',calls_by_task[k])
