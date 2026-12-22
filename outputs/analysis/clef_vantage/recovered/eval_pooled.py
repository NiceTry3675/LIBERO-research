import json,collections,sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from verify_vantage import evalarm, auc, items, thr
D=str(__import__('pathlib').Path(__file__).resolve().parents[4])+'/outputs/analysis/clef_vantage/'
g=collections.defaultdict(list); pil=collections.defaultdict(list)
for f in ('answers_after-release.jsonl','answers_after-release-dev.jsonl'):
    for l in open(D+f):
        a=json.loads(l)
        if a['id'] not in items: continue
        it=items[a['id']]; fam={'R1':'R1','T_R1':'R1','R3':'R3','T_R3':'R3'}.get(a['vantage'])
        if not fam: continue
        if it['half']=='pilot': pil[(fam,a['interface'])].append((it['label'],a['p_not_left'],a.get('pred4'),it['pic'][0])); continue
        r=(it['half'],it['label'],a['p_not_left'])
        g[(fam,a['interface'],'pooled')].append(r); g[(fam,a['interface'],it['source'])].append(r)
print('---- results')
for k,r in sorted(g.items()):
    cnt=collections.Counter((h,l if l in('left','none') else 'wrong') for h,l,_ in r)
    e=evalarm(r)
    print(k,dict(sorted(cnt.items())),e,'AUC',auc(r),auc(r,'A'),auc(r,'B'))
    if k[2]=='pooled':
        tA=e['A']['t']; P=pil[k[:2]]
        w=[p for l,p,_,_ in P if l in('right','up','down')]; c=[p for l,p,_,_ in P if l=='left']
        print('   pilot at tA: catch %d/%d fa %d/%d'%(sum(p>=tA for p in w),len(w),sum(p>=tA for p in c),len(c)), 'pilot p wrong',w,'correct',c)
