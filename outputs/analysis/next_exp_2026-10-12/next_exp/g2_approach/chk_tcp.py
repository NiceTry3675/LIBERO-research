import json, glob, numpy as np
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
root=_REPO+'/outputs/robodawn_colab/rt8d/replay/eval_baseline/'
lows=[]
for mp in glob.glob(root+'*/episode_*/meta.json'):
    m=json.load(open(mp))
    tz=m['captures'][0]['state']['table_z_cm'] if m['captures'] else 73.3
    for c in m['command_log']:
        for arm in ('left','right'):
            st=c['arms'][arm]
            if st['approach'][2]<-0.9:
                lows.append((st['position_cm'][2]-tz, m['task'], m['episode'], c['turn'], c['command'], c['note'][:60]))
lows.sort()
for l in lows[:15]: print(l)
print(np.percentile([l[0] for l in lows],[0,1,5,50]))
