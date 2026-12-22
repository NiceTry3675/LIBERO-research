import json,collections,math,hashlib
D=str(__import__('pathlib').Path(__file__).resolve().parents[4])+'/outputs/analysis/clef_vantage/'
items={}
for l in open(D+'items.jsonl'):
    i=json.loads(l); items[i['id']]=i
# half consistency per episode
eh=collections.defaultdict(set)
for i in items.values(): eh[i['ep']].add(i['half'])
bad=[e for e,h in eh.items() if len(h)>1]; print('eps',len(eh),'inconsistent halves',bad)
def thr(scores_correct):
    n=len(scores_correct); m=math.floor(0.05*n)
    s=sorted(scores_correct,reverse=True)
    return (s[m]+1e-4) if m<n else 0.0
def evalarm(rows):  # rows: (half,label,p)
    out={}
    for ch,te in (('A','B'),('B','A')):
        cc=[p for h,l,p in rows if h==ch and l=='left']
        t=thr(cc)
        tw=[p for h,l,p in rows if h==te and l in('right','up','down')]
        tc=[p for h,l,p in rows if h==te and l=='left']
        tn=[p for h,l,p in rows if h==te and l=='none']
        catch=sum(p>=t for p in tw); fa=sum(p>=t for p in tc)
        enough=len(tw)>=8 and len(tc)>=15
        ok=fa<=0.05*len(tc) and catch>=0.5*len(tw)
        v=('PASS' if ok else 'FAIL') if enough else 'INCONCLUSIVE'+('(num pass)' if ok else '(num fail)')
        out[ch]=dict(t=round(t,4),catch=f'{catch}/{len(tw)}',fa=f'{fa}/{len(tc)}',none=f'{sum(p>=t for p in tn)}/{len(tn)}',v=v)
    return out
def auc(rows,half=None):
    w=[p for h,l,p in rows if (half is None or h==half) and l in('right','up','down')]
    c=[p for h,l,p in rows if (half is None or h==half) and l=='left']
    if not w or not c: return None
    return round(sum((a>b)+0.5*(a==b) for a in w for b in c)/len(w)/len(c),3)
res=[]
# release views
for f,vk,ik in (('answers_release-views.jsonl','vantage','interface'),('answers_after-release.jsonl','vantage','interface')):
    g=collections.defaultdict(list)
    for l in open(D+f):
        a=json.loads(l)
        if a['id'] not in items: continue
        it=items[a['id']]
        g[(a[vk],a[ik])].append((it['half'],it['label'],a['p_not_left'],it))
    for k,rows in sorted(g.items()):
        if k[0].startswith('LIVE'): continue
        r3=[(h,l,p) for h,l,p,_ in rows]
        cnt=collections.Counter((h,l if l in('left','none') else 'wrong') for h,l,_ in r3)
        res.append((k,len(rows),dict(cnt),evalarm(r3),auc(r3),auc(r3,'A'),auc(r3,'B')))
# carried
g=collections.defaultdict(list)
for l in open(D+'answers_carried.jsonl'):
    a=json.loads(l); it=items[a['id']]
    if it['half'] not in('A','B') or not it.get('keep_event'): continue
    g[(a['view'],a['iface'],'all')].append((it['half'],it['label'],a['p_not_left']))
    g[(a['view'],a['iface'],it['source'])].append((it['half'],it['label'],a['p_not_left']))
for k,r3 in sorted(g.items()):
    cnt=collections.Counter((h,l if l in('left','none') else 'wrong') for h,l,_ in r3)
    res.append((('L1',)+k,len(r3),dict(cnt),evalarm(r3),auc(r3),auc(r3,'A'),auc(r3,'B')))
for r in res: print(r)
