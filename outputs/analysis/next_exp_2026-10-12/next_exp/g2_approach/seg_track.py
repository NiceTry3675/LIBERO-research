"""OFFLINE LABELS ONLY: centroids of bread / bottle entities from segmentation + depth at each capture."""
import sys, json, pickle, numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
sys.path.insert(0,'.'); sys.path.insert(0,_REPO+'/src')
from load import *
from branchlab.rtscene.geometry import backproject
NAMES={'put_bottles_dustbin':'114_bottle','place_bread_basket':'075_bread'}
out={}
for task,name in NAMES.items():
    for ep in range(10):
        m=replay_meta(task,ep)
        if m is None: continue
        ids=[int(k) for k,v in m['entity_names'].items() if v==name]
        z=np.load(RPL+f'{task}/episode_{ep:03d}/captures.npz')
        rows=[]
        for c in m['captures']:
            i=c['idx']; rec={'idx':i,'kind':c['kind'],'turn':c['turn'],'cmd_index':c['cmd_index'],'objs':{}}
            for oid in ids:
                pts=[]
                for cam in ('top_camera','agent_camera','left_camera','right_camera'):
                    seg=z[cam+'_seg'][i]; msk=seg==oid
                    if msk.sum()<5: continue
                    P,valid=backproject(z[cam+'_depth'][i],z[cam+'_K'][i],z[cam+'_extrinsic'][i])
                    pts.append(P[msk&valid])
                if not pts: rec['objs'][oid]=None; continue
                P=np.concatenate(pts)
                # remove duplicates by voxel
                v=np.unique(np.round(P/0.5).astype(int),axis=0)*0.5
                lo=np.percentile(v,2,axis=0); hi=np.percentile(v,98,axis=0)
                cen=(lo+hi)/2
                # principal axis tilt
                X=v-v.mean(0); w,U=np.linalg.eigh(X.T@X/len(X)); ax=U[:,-1]
                tilt=float(np.degrees(np.arccos(abs(ax[2]))))
                rec['objs'][oid]={'cen':cen.tolist(),'top':float(hi[2]),'n':int(len(v)),'tilt':tilt,'ext':(hi-lo).tolist()}
            rows.append(rec)
        out[(task,ep)]=rows
        print(task,ep,len(rows),flush=True)
pickle.dump(out,open('seg_track.pkl','wb'))
