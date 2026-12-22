"""GROUND-TRUTH PROXY (labelled): object shapes = point templates from a replay's turn-1 depth+segmentation (offline),
placed at the ground-truth pose of the target turn and rendered into a synthetic height map. Used only where the
replay depth no longer matches the run. Stand-in for a depth height map (depth parser centre error ~0.2 cm)."""
import sys, json, math, glob, re, numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
sys.path.insert(0,'.'); sys.path.insert(0,_REPO+'/src')
from load import *
from hm import gripper_points, penetration, cells, inner, CELL, X_RANGE, Y_RANGE
from branchlab.rtscene import heightmap
from branchlab.rtscene.geometry import backproject
from scipy import ndimage
import sweep as SW
_tpl={}
def find_source(model):
    for mp in sorted(glob.glob(RPL+'*/episode_*/meta.json')):
        m=json.load(open(mp))
        if not m['captures']: continue
        for r,o in m['captures'][0]['state']['objects'].items():
            if o.get('model')==model: return mp,m,r
    return None
def template(model, prefer=None):
    key=(model,prefer)
    if key in _tpl: return _tpl[key]
    src=None
    if prefer:
        mp=RPL+f'{prefer[0]}/episode_{prefer[1]:03d}/meta.json'
        if os.path.exists(mp):
            m=json.load(open(mp))
            if m['captures']:
                for r,o in m['captures'][0]['state']['objects'].items():
                    if o.get('model')==model and r==prefer[2]: src=(mp,m,r)
    if src is None: src=find_source(model)
    if src is None:
        _tpl[key]=None; return None
    mp,m,role=src
    c=m['captures'][0]; obj=c['state']['objects'][role]
    ids=[int(k) for k,v in m['entity_names'].items() if v==model]
    z=np.load(mp.replace('meta.json','captures.npz'))
    best=None
    for oid in ids:
        pts=[]
        for cam in ('top_camera','agent_camera','left_camera','right_camera'):
            seg=z[cam+'_seg'][0]; msk=seg==oid
            if msk.sum()<5: continue
            P,valid=backproject(z[cam+'_depth'][0],z[cam+'_K'][0],z[cam+'_extrinsic'][0]); pts.append(P[msk&valid])
        if not pts: continue
        P=np.concatenate(pts); d=np.linalg.norm(np.median(P,0)[:2]-np.array(obj['position_cm'][:2]))
        if best is None or d<best[0]: best=(d,P)
    P=best[1]
    R=quat_matrix(obj['quat_wxyz']); t=np.array(obj['position_cm'])
    loc=(P-t)@R
    loc=np.unique(np.round(loc/0.4).astype(int),axis=0)*0.4
    _tpl[key]=loc
    return loc
import os
class PH: pass
def synth_hm(task,ep,turn,objs,table_z,exclude=()):
    ny,nx=heightmap.grid_shape(); H=np.zeros((ny,nx))
    for r,o in objs.items():
        if r in ('wall',) or r in exclude: continue
        loc=template(o['model'],(task,ep,r))
        if loc is None: continue
        W=np.array(o['position_cm'])+loc@quat_matrix(o['quat_wxyz']).T
        iy,ix,ok=cells(W)
        np.maximum.at(H,(iy[ok],ix[ok]),W[ok,2]-table_z)
    H=ndimage.grey_closing(H,size=(3,3))
    h=PH(); h.height=H; h.robot=np.zeros(H.shape,bool); h.mem=np.zeros(H.shape,bool)
    h.world_xy=lambda: np.meshgrid(X_RANGE[0]+(np.arange(nx)+0.5)*CELL, Y_RANGE[0]+(np.arange(ny)+0.5)*CELL)
    return h
def rotz(v,deg):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); v=np.array(v,float)
    return np.array([c*v[0]-s*v[1], s*v[0]+c*v[1], v[2]])
def predict(state,cmd):
    s={k:(list(v) if isinstance(v,(list,tuple)) else v) for k,v in state.items()}
    m=re.match(r'(left|right) move ([xyz]) ([-+]?\d+(\.\d+)?)',cmd)
    if m:
        p=np.array(s['position_cm'],float); p['xyz'.index(m.group(2))]+=float(m.group(3)); s['position_cm']=p.tolist(); return s
    m=re.match(r'(left|right) rotate yaw ([-+]?\d+(\.\d+)?)',cmd)
    if m:
        s['approach']=rotz(s['approach'],float(m.group(2))).tolist(); s['finger_axis']=rotz(s['finger_axis'],float(m.group(2))).tolist(); return s
    m=re.match(r'(left|right) gripper ([\d.]+)',cmd)
    if m: s['gripper_real']=max(float(m.group(2))*0.94,0.0); return s
    if re.match(r'(left|right) point down$',cmd):
        f=np.array(s['finger_axis'],float); f[2]=0; f=f/np.linalg.norm(f) if np.linalg.norm(f)>1e-3 else np.array([-1,0,0.])
        s['approach']=[0,0,-1.0]; s['finger_axis']=f.tolist(); return s
    return None
def run_turn(task,ep,turn,verbose=True):
    T={r['turn']:r for r in trace(task,ep)}
    r=T[turn]; st=r['state']; tz=st.get('table_z_cm',73.3)
    H=synth_hm(task,ep,turn,st['objects'],tz)
    lab,_=ndimage.label(H.height>0.8,structure=np.ones((3,3)))
    cap=PH(); cap.table_z=tz
    arms={a:dict(st[a]) for a in ('left','right')}
    held={a:set() for a in arms}
    for a in arms:
        if 0.03<arms[a].get('gripper_real',1)<0.88:
            W=SW.inner_region_cells(arms[a]['position_cm'],arms[a]['approach'],arms[a]['finger_axis'],arms[a]['gripper_real'])
            iy,ix,ok=cells(W); held[a]|=set(np.unique(lab[iy[ok],ix[ok]]))-{0}
    out=[]
    for cmd,res in zip(r.get('commands') or [],r.get('results') or []):
        arm=cmd.split()[0]
        if arm not in arms: continue
        s0=arms[arm]; s1=predict(s0,cmd)
        if s1 is None:
            out.append((cmd,'unsupported',res.get('note','')[:60])); 
            continue
        kind='close' if re.search(r'gripper 0',cmd) else 'open' if 'gripper' in cmd else 'motion'
        if kind=='motion':
            n=max(2,int(max(math.dist(s0['position_cm'],s1['position_cm']),1)/0.7)+2)
            if 'rotate' in cmd: n=12
            vals=[]
            for (p,a,f,g) in SW.interp_states(s0,s1,n):
                W,part=gripper_points(p,a,f,g); pen,h=penetration(H,tz,W)
                iy,ix,ok=cells(W); comp=np.zeros(len(W),int); comp[ok]=lab[iy[ok],ix[ok]]
                if held[arm]: pen=np.where(np.isin(comp,list(held[arm])),np.nan,pen)
                fs=part=='finger'
                vals.append(float(np.nanmax(pen[fs])) if np.isfinite(pen[fs]).any() else -99.0)
            p0,pm=vals[0],max(vals); newpen=pm if p0<=0 else pm-p0
            out.append((cmd,'motion',round(newpen,1),round(p0,1),res.get('note','')[:60]))
        elif kind=='close':
            cf=SW.close_features(H,cap,s0,held[arm],lab)
            out.append((cmd,'close',{k:(round(v,1) if isinstance(v,float) else v) for k,v in cf.items()},res.get('note','')[:60]))
            if 'something is between' in res.get('note',''):
                W=SW.inner_region_cells(s0['position_cm'],s0['approach'],s0['finger_axis'],0.9); iy,ix,ok=cells(W); held[arm]|=set(np.unique(lab[iy[ok],ix[ok]]))-{0}
        else:
            out.append((cmd,'open')); held[arm]=set()
        arms[arm]=s1
    if verbose:
        print(f'== PROXY {task} e{ep} t{turn}')
        for o in out: print('   ',o)
    return out
if __name__=='__main__':
    for spec in sys.argv[1:]:
        t,e,tu=spec.split(':'); 
        for x in tu.split(','): run_turn(t,int(e),int(x))
