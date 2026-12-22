import sys, pickle, numpy as np
sys.path.insert(0,'.')
import metrics as M
from tune import flag, newpen
from load import *
cod=coding()
rows=pickle.load(open('sweep_rows.pkl','rb'))
R={(r['task'],r['ep'],r['turn'],r['k']):r for r in rows}
seg=pickle.load(open('seg_track.pkl','rb'))
def caseset():
    S27=[];U=[]
    for k,e in cod.items():
        if e['outcome']!='failure': continue
        J={j['type']:j for j in e['judgments']}
        a=J['alignment']; c=J['collision_risk']
        in27=a['ceiling'] in ('likely','possible') or c['ceiling'] in ('likely','possible')
        if in27 or e.get('decisive_judgment')=='collision_risk' or e.get('primary_cause')=='collision_knockover':
            U.append((k,in27))
    return U
if __name__=='__main__':
    for k,in27 in sorted(caseset()):
        task,ep=k.split('#'); ep=int(ep); e=cod[k]; J={j['type']:j for j in e['judgments']}
        vt=digest_info(task,ep)['replay_valid_turn']
        print(f"\n=== {k} {'[27]' if in27 else '[+13]'} prim={e['primary_cause']} dec={e['decisive_judgment']}@{e['decisive_turn']} col={J['collision_risk']['ceiling']}@{J['collision_risk']['turn']} ali={J['alignment']['ceiling']}@{J['alignment']['turn']} replay_valid<={vt}")
        hi=(e['decisive_turn'] or 5)+1
        for key in sorted(x for x in R if x[0]==task and x[1]==ep and x[2]<=hi):
            r=R[key]
            if r.get('kind') not in ('motion','close'): continue
            lab=M.LAB.get(key)
            if lab is None: continue
            d,t,o,on,rel,nr=lab
            mark=''
            if (d>=1 or t>=10) and not rel: mark='ONSET' if on else 'cont'
            if not mark and r.get('kind')=='motion' and not flag(r,0.5,'',False,True): continue
            fl='FLAG' if (r.get('kind')=='motion' and flag(r,0.5,'',False,True)) else '    '
            print(f"   t{key[2]}.{key[3]} {r['command']:<24} {fl} {mark:<5} obj={o} d={d:.1f} tilt={t:.0f} newpen_f={newpen(r,'f',''):.1f} pf0={r.get('pf0',-99):.1f} hold={r.get('holding')} unk={r.get('unknown_f',0):.2f} {r['note'][:45]}")
