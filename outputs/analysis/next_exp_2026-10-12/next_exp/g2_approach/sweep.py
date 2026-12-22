"""For every replay-valid turn: turn-start depth heightmap (run-time info only), then sweep each commanded motion's
gripper volume (fingers + base) through it. Commands' end poses come from the replay command log (stand-in for the
pose a code predictor computes from 'move x +d' etc.). Labels (object motion) are attached from cmd_events.pkl."""
import sys, os, json, math, pickle, re, numpy as np
sys.path.insert(0,'.')
from hm import *
from load import *
from scipy import ndimage

INFLS=(0.0,-0.75,-1.5)
def holding_after_close(note): return 'something is between' in note

def interp_states(s0,s1,n):
    out=[]
    p0,p1=np.array(s0['position_cm']),np.array(s1['position_cm'])
    a0,a1=np.array(s0['approach'],float),np.array(s1['approach'],float)
    f0,f1=np.array(s0['finger_axis'],float),np.array(s1['finger_axis'],float)
    g0,g1=s0.get('gripper_real',1),s1.get('gripper_real',1)
    for u in np.linspace(0,1,n):
        a=(1-u)*a0+u*a1; f=(1-u)*f0+u*f1
        if np.linalg.norm(a)<1e-3: a=a1
        if np.linalg.norm(f)<1e-3: f=f1
        a=a/np.linalg.norm(a); f=f-np.dot(f,a)*a
        f=f/np.linalg.norm(f) if np.linalg.norm(f)>1e-3 else f1/np.linalg.norm(f1)
        out.append(((1-u)*p0+u*p1,a,f,max(g0,g1)))   # widest opening along the path (conservative)
    return out

def comp_labels(H):
    up=np.nan_to_num(H.height,nan=-1)>0.8
    lab,n=ndimage.label(up,structure=np.ones((3,3)))
    return lab

def inner_region_cells(tcp,a,f,opening):
    a=np.asarray(a,float); a/=np.linalg.norm(a); f=np.asarray(f,float); f/=np.linalg.norm(f); n=np.cross(a,f)
    gi=max(inner(opening),0.5)+1.0
    A=np.arange(-5.0,3.6,0.5); F=np.arange(-gi,gi+1e-6,0.5); N=np.arange(-3.5,3.6,0.5)
    g=np.stack(np.meshgrid(A,F,N,indexing='ij'),-1).reshape(-1,3)
    W=np.asarray(tcp,float)+g[:,0:1]*a+g[:,1:2]*f+g[:,2:3]*n
    return W

def close_features(H,cap,st,excl,lab):
    a=np.asarray(st['approach'],float); a/=np.linalg.norm(a); f=np.asarray(st['finger_axis'],float); f/=np.linalg.norm(f); n=np.cross(a,f)
    tcp=np.asarray(st['position_cm'],float); gi=inner(st.get('gripper_real',1))
    out={'gap_in':gi}
    # occupancy of the closing volume: a in [-5.1,3.5], |f|<gi, |n|<3
    A=np.arange(-5.0,3.6,0.5); F=np.arange(-gi,gi+1e-6,0.5); N=np.arange(-3.0,3.01,0.5)
    g=np.stack(np.meshgrid(A,F,N,indexing='ij'),-1).reshape(-1,3)
    W=tcp+g[:,0:1]*a+g[:,1:2]*f+g[:,2:3]*n
    pen,h=penetration(H,cap.table_z,W)
    iy,ix,ok=cells(W); comp=np.zeros(len(W),int); comp[ok]=lab[iy[ok],ix[ok]]
    unk=np.zeros(len(W),bool); unk[ok]=~np.isfinite(H.height[iy[ok],ix[ok]])
    occ=np.isfinite(pen)&(pen>0.3)
    out['occ_n']=int(occ.sum()); out['occ_unknown']=float(unk.mean())
    if occ.sum()>=3:
        fo=g[occ,1]; no=g[occ,2]
        out['occ_fmin']=float(fo.min()); out['occ_fmax']=float(fo.max()); out['occ_fc']=float((fo.min()+fo.max())/2); out['occ_nc']=float(np.median(no))
        cs=comp[occ]; cs=cs[cs>0]
        if len(cs):
            c=np.bincount(cs).argmax()
            # the object's whole footprint (component) relative to the gripper: centroid offset and extent along f / n
            yy,xx=np.nonzero(lab==c); X0=heightmap.X_RANGE[0]+(xx+0.5)*CELL; Y0=heightmap.Y_RANGE[0]+(yy+0.5)*CELL
            rel=np.stack([X0-tcp[0],Y0-tcp[1]],1)
            f2=f[:2]/max(np.linalg.norm(f[:2]),1e-6); n2=np.array([-f2[1],f2[0]])
            out['obj_cf']=float((rel@f2).mean()); out['obj_cn']=float((rel@n2).mean()); out['obj_ext_f']=float(np.ptp(rel@f2)); out['obj_ext_n']=float(np.ptp(rel@n2))
            out['obj_h']=float(np.nanpercentile(H.height[yy,xx],95)); out['tcp_z_rel']=float(tcp[2]-cap.table_z)
    else:
        # nearest object footprint to the fingertips (top view)
        F0=np.nan_to_num(H.height,nan=-1)>0.8
        yy,xx=np.nonzero(F0)
        if len(yy):
            X0=heightmap.X_RANGE[0]+(xx+0.5)*CELL; Y0=heightmap.Y_RANGE[0]+(yy+0.5)*CELL
            d=np.hypot(X0-tcp[0],Y0-tcp[1]); out['near_cell']=float(d.min())
    return out

def run(task,ep,cmd_ev):
    info=digest_info(task,ep); vt=info['replay_valid_turn']
    m=replay_meta(task,ep)
    E=episode(task,ep)
    rows=[]
    byturn={}
    for e in cmd_ev: byturn.setdefault(e['turn'],[]).append(e)
    for t,cmds in sorted(byturn.items()):
        if t>vt: break
        r=turn_hm(task,ep,t)
        if r is None: continue
        H,cap=r
        lab=comp_labels(H)
        held_comps={'left':set(),'right':set()}
        # arms already holding at turn start: exclude components under their inner region
        for arm in ('left','right'):
            st=cap.arms[arm]
            if 0.03<st.get('gripper_real',1)<0.88:
                W=inner_region_cells(st['position_cm'],st['approach'],st['finger_axis'],st['gripper_real'])
                iy,ix,ok=cells(W); held_comps[arm]|=set(np.unique(lab[iy[ok],ix[ok]]))-{0}
        for e in cmds:
            cmd=e['command']; arm=cmd.split()[0]
            row={'task':task,'ep':ep,'turn':t,'k':e['k'],'command':cmd,'ok':e['ok'],'note':e['note'],'arm':arm}
            # labels
            dist=[]
            for rname,o in e['objs'].items():
                if o['held_before'] or o['held_after'] and o['d']>2: pass
                dist.append((rname,o['d'],o['dtilt'],bool(o['held_before']),bool(o['held_after'])))
            row['objs']=dist
            if arm not in ('left','right'):
                rows.append(row); continue
            s0=e['arms_before'][arm]; s1=e['arms_after'][arm]
            kind='close' if re.search(r'gripper 0',cmd) else 'open' if re.search(r'gripper (1|0\.[5-9])',cmd) else 'gripper' if 'gripper' in cmd else 'motion'
            row['kind']=kind
            row['holding']=bool(0.03<s0.get('gripper_real',1)<0.88)
            row['z0']=s0['position_cm'][2]-cap.table_z; row['z1']=s1['position_cm'][2]-cap.table_z
            row['dz']=s1['position_cm'][2]-s0['position_cm'][2]
            row['dxy']=math.dist(s1['position_cm'][:2],s0['position_cm'][:2])
            excl=held_comps[arm]
            if kind=='motion':
                n=max(2,int(max(row['dxy'],abs(row['dz']))/0.7)+2)
                if n>60: n=60
                if not np.allclose(s0['approach'],s1['approach'],atol=0.02) or not np.allclose(s0['finger_axis'],s1['finger_axis'],atol=0.02): n=max(n,10)
                states=interp_states(s0,s1,n)
            else:
                states=interp_states(s1,s1,1)
            best={'pen_f':-99,'pen_b':-99,'n_f1':0,'n_b1':0,'h_f':None,'comp_f':None,'unknown_f':0}
            for infl in INFLS:
                pf_path=[]; pb_path=[]; comp_path=[]
                for (p,a,f,g) in states:
                    W,part=gripper_points(p,a,f,g,infl=infl)
                    pen,h=penetration(H,cap.table_z,W)
                    iy,ix,ok=cells(W)
                    comp=np.zeros(len(W),int); comp[ok]=lab[iy[ok],ix[ok]]
                    bad=np.isin(comp,list(excl)) if excl else np.zeros(len(W),bool)
                    pen=np.where(bad,np.nan,pen)
                    itr=np.where(bad,np.nan,intrusion(H,cap.table_z,W))
                    fs=(part=='finger'); bs=(part=='base')
                    if infl==0:
                        ifv=float(np.nanmax(itr[fs])) if np.isfinite(itr[fs]).any() else -99.0
                        ibv=float(np.nanmax(itr[bs])) if np.isfinite(itr[bs]).any() else -99.0
                        best.setdefault('if_path',[]).append(ifv); best.setdefault('ib_path',[]).append(ibv)
                    pf=float(np.nanmax(pen[fs])) if np.isfinite(pen[fs]).any() else -99.0
                    pb=float(np.nanmax(pen[bs])) if np.isfinite(pen[bs]).any() else -99.0
                    pf_path.append(pf); pb_path.append(pb)
                    if infl==0:
                        if pf>best['pen_f']:
                            best['pen_f']=pf
                            j=np.nanargmax(np.where(fs,pen,-np.inf)) if np.isfinite(pen[fs]).any() else None
                            if j is not None: best['h_f']=float(h[j]); best['comp_f']=int(comp[j])
                        best['pen_b']=max(best['pen_b'],pb)
                        unk=np.zeros(len(W),bool); unk[ok]=~np.isfinite(H.height[iy[ok],ix[ok]])
                        low=fs&(W[:,2]-cap.table_z<20)
                        if low.any(): best['unknown_f']=max(best['unknown_f'],float(unk[low].mean()))
                        if getattr(H,'mem',None) is not None:
                            memhit=np.zeros(len(W),bool); memhit[ok]=H.mem[iy[ok],ix[ok]]
                            best['mem_pen']=max(best.get('mem_pen',-99.0), float(np.nanmax(np.where(memhit,pen,np.nan))) if np.isfinite(np.where(memhit,pen,np.nan)).any() else -99.0)
                tag='' if infl==0 else '_s%g'%(-infl)
                best['pf0'+tag]=pf_path[0]; best['pb0'+tag]=pb_path[0]
                best['pfmax'+tag]=max(pf_path); best['pbmax'+tag]=max(pb_path)
            if 'if_path' in best:
                best['if0']=best['if_path'][0]; best['ifmax']=max(best['if_path']); best['ib0']=best['ib_path'][0]; best['ibmax']=max(best['ib_path'])
                del best['if_path'], best['ib_path']
            # pre-close geometry: what occupies the finger gap at the pose where the fingers close (turn-start depth)
            if kind=='close':
                best.update(close_features(H,cap,s0,excl,lab))
            row.update(best)
            # after a successful close: its object is held for the rest of the turn
            if kind=='close' and holding_after_close(e['note']):
                W=inner_region_cells(s1['position_cm'],s1['approach'],s1['finger_axis'],0.9)
                iy,ix,ok=cells(W); held_comps[arm]|=set(np.unique(lab[iy[ok],ix[ok]]))-{0}
            if kind=='open':
                held_comps[arm]=set()
            rows.append(row)
    return rows

if __name__=='__main__':
    ev=pickle.load(open('cmd_events.pkl','rb'))
    allrows=[]
    for (task,ep),E in sorted(ev.items()):
        if not E: continue
        rr=run(task,ep,E); allrows+=rr
        print(task,ep,len(rr),flush=True)
    pickle.dump(allrows,open(os.environ.get('OUT','sweep_rows.pkl'),'wb'))
