"""Run-time heightmap from depth (rtscene.heightmap, robot masked by link poses) + gripper swept-volume check."""
import sys, json, math, numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
sys.path.insert(0,_REPO+'/src'); sys.path.insert(0,'.')
from branchlab.rtscene import robot_model, heightmap
from branchlab.rtscene.capture import Episode
from branchlab.rtscene.heightmap import CELL, X_RANGE, Y_RANGE
from load import RPL
BOXES=robot_model.load()
import os
MEMORY=os.environ.get('HM_MEMORY','1')=='1'
_eps={}
def episode(task,ep):
    k=(task,ep)
    if k not in _eps: _eps[k]=Episode(RPL+f'{task}/episode_{ep:03d}')
    return _eps[k]
_hm={}
def turn_hm(task,ep,turn):
    k=(task,ep,turn)
    if k in _hm: return _hm[k]
    E=episode(task,ep)
    caps=[c for c in E.captures() if c.kind=='turn' and c.turn==turn]
    if not caps: _hm[k]=None; return None
    cap=caps[0]
    H=heightmap.build(cap,BOXES,with_rgb=False)
    H.mem=np.zeros(H.height.shape,bool)
    if MEMORY and turn>1:
        prev=turn_hm(task,ep,turn-1)
        if prev is not None:
            Hp=prev[0]
            fill=~np.isfinite(H.height)&np.isfinite(Hp.height)
            H.height=np.where(fill,Hp.height,H.height); H.mem=fill|(Hp.mem&fill)
    _hm[k]=(H,cap)
    return _hm[k]

# gripper geometry in the gripper frame (a=approach, f=finger axis, n=a x f), cm, from robot_boxes.json at captures
FING_A=(-5.1,3.5); FING_N=(-2.9,3.1); FING_T=3.6         # finger thickness along f
BASE_A=(-11.8,-4.3); BASE_F=(-8.6,8.8); BASE_N=(-2.9,6.2)
def inner(opening): return 4.75*opening

def gripper_points(tcp,a,f,opening,step=0.7,base=True,infl=0.0):
    a=np.asarray(a,float); a/=np.linalg.norm(a); f=np.asarray(f,float); f/=np.linalg.norm(f); n=np.cross(a,f)
    pts=[]; part=[]
    gi=inner(opening)
    A=np.arange(FING_A[0]-infl,FING_A[1]+infl+1e-6,step); N=np.arange(FING_N[0]-infl,FING_N[1]+infl+1e-6,step)
    for s in (-1,1):
        F=s*np.arange(gi-infl,gi+FING_T+infl+1e-6,step)
        g=np.stack(np.meshgrid(A,F,N,indexing='ij'),-1).reshape(-1,3)
        pts.append(g); part+= ['finger']*len(g)
    if base:
        A=np.arange(BASE_A[0]-infl,BASE_A[1]+infl+1e-6,step*1.5); F=np.arange(BASE_F[0]-infl,BASE_F[1]+infl+1e-6,step*1.5); N=np.arange(BASE_N[0]-infl,BASE_N[1]+infl+1e-6,step*1.5)
        g=np.stack(np.meshgrid(A,F,N,indexing='ij'),-1).reshape(-1,3); pts.append(g); part+=['base']*len(g)
    L=np.concatenate(pts)
    W=np.asarray(tcp,float)+L[:,0:1]*a+L[:,1:2]*f+L[:,2:3]*n
    return W,np.array(part)

def cells(W):
    ix=np.floor((W[:,0]-X_RANGE[0])/CELL).astype(int); iy=np.floor((W[:,1]-Y_RANGE[0])/CELL).astype(int)
    ny,nx=heightmap.grid_shape(); ok=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
    return iy,ix,ok

from scipy import ndimage as _ndi
def _edt(H):
    if getattr(H,'_edt',None) is None:
        F=np.nan_to_num(H.height,nan=-1)>0.8
        H._edt=_ndi.distance_transform_edt(F)*CELL
    return H._edt
def intrusion(H,table_z,W,raised=0.8):
    """min(depth below the local top, horizontal distance to the footprint edge): how far a point is inside an object."""
    iy,ix,ok=cells(W)
    out=np.full(len(W),np.nan)
    hh=H.height[iy[ok],ix[ok]]; z=W[ok,2]-table_z
    E=_edt(H)[iy[ok],ix[ok]]
    out[ok]=np.where(np.isfinite(hh)&(hh>raised)&(z>-0.5), np.minimum(hh-z,E), np.nan)
    return out
def penetration(H,table_z,W,raised=0.8):
    """For world points W: depth below the local object top (cm, >0 = inside the column), NaN where unknown or no object."""
    iy,ix,ok=cells(W)
    pen=np.full(len(W),np.nan); h=np.full(len(W),np.nan)
    hh=H.height[iy[ok],ix[ok]]
    h[ok]=hh
    z=W[ok,2]-table_z
    p=np.where(np.isfinite(hh)&(hh>raised)&(z>-0.5), hh-z, np.nan)
    pen[ok]=p
    return pen,h
