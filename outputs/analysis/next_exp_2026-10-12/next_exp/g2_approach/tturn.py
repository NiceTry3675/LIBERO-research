import sys, math, numpy as np; sys.path.insert(0,'.')
from load import *
def show(task,ep,turns):
    T={r['turn']:r for r in trace(task,ep)}
    for t in turns:
        r=T.get(t)
        if r is None: continue
        st=r['state']; tz=st.get('table_z_cm',73.3)
        print(f'--- {task} e{ep} t{t} table {tz}')
        for a in ('left','right'):
            s=st[a]; print(f"   {a}: tcp {[round(v,1) for v in s['position_cm']]} app {[round(v,2) for v in s['approach']]} fing {[round(v,2) for v in s['finger_axis']]} open {s.get('gripper_real',0):.2f}")
        for o,v in st['objects'].items():
            if o=='wall': continue
            R=quat_matrix(v['quat_wxyz']); yaw=math.degrees(math.atan2(R[1,0],R[0,0])); tilt=math.degrees(math.acos(max(-1,min(1,R[2,2]))))
            print(f"   obj {o:<14} {v.get('model','')[:14]:<14} pos {[round(x,1) for x in v['position_cm']]} yaw {yaw:.0f} tilt {tilt:.0f}")
        for c,x in zip(r.get('commands') or [],r.get('results') or []):
            print(f"   cmd {c:<26} ok={x.get('ok')} {x.get('note','')[:90]}")
if __name__=='__main__':
    show(sys.argv[1],int(sys.argv[2]),[int(x) for x in sys.argv[3].split(',')])
