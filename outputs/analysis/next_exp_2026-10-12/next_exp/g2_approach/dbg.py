import sys; sys.path.insert(0,'.')
from sweep import *
task,ep,t='place_dual_shoes',7,4
H,cap=turn_hm(task,ep,t)
lab=comp_labels(H)
m=replay_meta(task,ep)
print('arms at turn start', {a:(cap.arms[a]['position_cm'],cap.arms[a]['gripper_real']) for a in ('left','right')})
c0=[c for c in m['captures'] if c['kind']=='turn' and c['turn']==t][0]
for r,o in c0['state']['objects'].items(): print(r,o['position_cm'])
X,Y=H.world_xy()
for r in ('left_shoe','right_shoe','shoe_box'):
    p=c0['state']['objects'][r]['position_cm']
    sel=(np.abs(X-p[0])<8)&(np.abs(Y-p[1])<8)
    print(r,'max h',np.nanmax(H.height[sel]) if np.isfinite(H.height[sel]).any() else None,'unknown',np.isnan(H.height[sel]).mean(),'robot',H.robot[sel].mean(),'comps',np.unique(lab[sel]))
for c in m['command_log']:
    if c['turn']==t: print(c['cmd_index'],c['command'],c['arms']['right']['position_cm'],c['arms']['right']['approach'],c['arms']['right']['finger_axis'],c['arms']['right']['gripper_real'])
