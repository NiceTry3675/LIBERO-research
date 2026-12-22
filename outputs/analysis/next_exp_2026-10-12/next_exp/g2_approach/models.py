import json,glob,collections,sys
sys.path.insert(0,'.')
from load import trace
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
root=_REPO+'/outputs/robodawn_colab/rt8d/replay/eval_baseline/'
have=collections.defaultdict(list)
for mp in glob.glob(root+'*/episode_*/meta.json'):
    m=json.load(open(mp))
    if not m['captures']: continue
    for r,o in m['captures'][0]['state']['objects'].items():
        have[o.get('model')].append((m['task'],m['episode'],r))
for task,ep in [('place_object_scale',5),('place_object_scale',8),('rotate_qrcode',8),('rotate_qrcode',9),('scan_object',4),('scan_object',1)]:
    st=trace(task,ep)[0]['state']['objects']
    for r,o in st.items():
        if r=='wall': continue
        print(task,ep,r,o.get('model'),'->',have.get(o.get('model'),[])[:3])
