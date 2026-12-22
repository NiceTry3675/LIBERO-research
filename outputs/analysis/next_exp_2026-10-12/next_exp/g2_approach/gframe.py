import json, sys, numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
sys.path.insert(0,_REPO+'/src')
from branchlab.rtscene.geometry import link_frame
boxes=json.load(open(_REPO+'/src/branchlab/rtscene/robot_boxes.json'))
root=_REPO+'/outputs/robodawn_colab/rt8d/replay/eval_baseline/'
res={}
for ep in ['place_shoe/episode_005','scan_object/episode_000','place_dual_shoes/episode_003','pick_diverse_bottles/episode_000']:
    m=json.load(open(root+ep+'/meta.json'))
    for c in m['captures'][:12]:
        links=c['robot']['left']['links']
        for arm,pre in (('left','fl'),('right','fr')):
            st=c['state'][arm]
            a=np.array(st['approach'],float); f=np.array(st['finger_axis'],float)
            a/=np.linalg.norm(a); f/=np.linalg.norm(f); n=np.cross(a,f)
            tcp=np.array(st['position_cm']); g=st['gripper_real']
            for L in ('link6','link7','link8'):
                name=pre+'_'+L
                if name not in links: continue
                R,o=link_frame(links[name]); lo,hi=np.array(boxes[name][0]),np.array(boxes[name][1])
                corners=np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
                W=o+corners@R.T
                loc=(W-tcp)@np.stack([a,f,n],1)
                res.setdefault(L,[]).append((g, loc.min(0).round(1), loc.max(0).round(1)))
for L,v in res.items():
    print(L)
    for g,lo,hi in v[::7]: print('  open %.2f'%g, 'a',lo[0],hi[0],' f',lo[1],hi[1],' n',lo[2],hi[2])
print(list(m['captures'][0]['robot']['left']['links'].keys()))
