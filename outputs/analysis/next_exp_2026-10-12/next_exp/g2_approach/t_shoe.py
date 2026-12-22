import sys; sys.path.insert(0,'.')
from hm import *
H,cap=turn_hm('place_shoe',5,2)
print('table',cap.table_z, 'unknown share', np.isnan(H.height).mean(), 'robot cells', H.robot.sum())
# blobs near shoe
X,Y=H.world_xy(); m=(np.abs(X-19.5)<12)&(np.abs(Y+9.6)<12)
print('max h near shoe',np.nanmax(H.height[m]))
import json
m2=json.load(open(RPL+'place_shoe/episode_005/meta.json'))
for c in m2['command_log']:
    if c['turn']==2:
        st=c['arms']['right']
        W,part=gripper_points(st['position_cm'],st['approach'],st['finger_axis'],st['gripper_real'])
        pen,h=penetration(H,cap.table_z,W)
        print(c['command'], st['position_cm'], 'max pen finger',np.nanmax(np.where(part=='finger',pen,np.nan)) if np.isfinite(pen).any() else None, 'n>1cm',int(np.nansum(pen>1)))
