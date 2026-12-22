import json, collections, random, math, sys
_R=__import__('pathlib').Path(__file__).resolve().parents[4]; sys.path[:0]=[str(_R/p) for p in ('scripts','src','third_party/robodawn')]
import claw_retest_offline as c
items=json.load(open(c.OUT/'empty_items.json'))
ans=collections.defaultdict(dict)
for r in c.read_jsonl(c.OUT/'empty_clef.jsonl'): ans[r['id']][r['interface']]=r
held=[i for i in items if i['kind']=='held']
emp=[i for i in items if i['kind']!='held']
miss=[i for i in emp if i['dist']>1.5]
print(f"held {len(held)} ({len({i['approach'] for i in held})} approaches); empty {len(emp)}, x/y misses >1.5cm {len(miss)} ({len({i['approach'] for i in miss})} approaches); empty within 1.5cm {len(emp)-len(miss)}")
def auc(pos, neg):  # P(score_pos > score_neg)
    if not pos or not neg: return float('nan')
    s=0
    for a in pos:
        for b in neg: s+= 1 if a>b else 0.5 if a==b else 0
    return s/(len(pos)*len(neg))
def boot_auc(f, reps=1000):
    rng=random.Random(0); hg=collections.defaultdict(list); mg=collections.defaultdict(list)
    for i in held: hg[i['approach']].append(ans[i['id']][f]['p']['stay'])
    for i in miss: mg[i['approach']].append(ans[i['id']][f]['p']['stay'])
    H=list(hg.values()); M=list(mg.values()); v=[]
    for _ in range(reps):
        h=[x for g in (rng.choice(H) for _ in H) for x in g]; m=[x for g in (rng.choice(M) for _ in M) for x in g]
        v.append(auc(h,m))
    v.sort(); return v[25], v[974]
for f in ('img_table','img_tip'):
    ph=[ans[i['id']][f]['p']['stay'] for i in held]; pm=[ans[i['id']][f]['p']['stay'] for i in miss]
    a=auc(ph,pm); lo,hi=boot_auc(f)
    print(f"\n== {f}: AUC P(stay) held vs x/y misses = {a:.2f} [{lo:.2f},{hi:.2f}]; mean P(stay) held {sum(ph)/len(ph):.2f}, misses {sum(pm)/len(pm):.2f}")
    for rule in ('choice','p0.5'):
        sh=sum(c.apply_rule(ans[i['id']][f],rule)=='stay' for i in held)/len(held)
        sm=sum(c.apply_rule(ans[i['id']][f],rule)=='stay' for i in miss)/len(miss)
        print(f"   rule {rule}: says stay at held {sh:.0%}, at misses {sm:.0%}")
    for rule in ('forced','choice'):
        r,n=c.weighted(miss, lambda i: c.score_step(i, c.apply_rule(ans[i['id']][f],rule)))
        print(f"   steps at misses ({rule}): " + ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v) + f" ({n} approaches)")
        for kind in ('empty_grasp','empty_mid'):
            sub=[i for i in miss if i['kind']==kind]
            r,n=c.weighted(sub, lambda i: c.score_step(i, c.apply_rule(ans[i['id']][f],rule)))
            print(f"      {kind}: " + ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v) + f" ({n})")
r,n=c.weighted(miss, lambda i: c.score_move(i, i['gemini_next']))
print("\nGemini's own next move after the empty close, at misses:", ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v), f"({n})")
for b in ('1.5-3','3-8','8-15'):
    sub=[i for i in miss if c.bin_of(i['dist'])==b]
    for f in ('img_table','img_tip'):
        r,n=c.weighted(sub, lambda i: c.score_step(i, c.apply_rule(ans[i['id']][f],'forced')))
        print(f"   {b} {f} forced: " + ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v) + f" ({n})")

print("\n==== checks")
meta_cache={}
def table_z(i):
    if i['key'] not in meta_cache:
        meta_cache[i['key']]=json.load(open(c.REPLAY/'eval_baseline'/i['task']/f"episode_{i['episode']:03d}"/'meta.json'))
    return meta_cache[i['key']]['captures'][i['cap']]['state']['table_z_cm']
# 1) AUC by miss distance bin
for b in ('1.5-3','3-8','8-15'):
    sub=[i for i in miss if c.bin_of(i['dist'])==b]
    for f in ('img_table','img_tip'):
        print(f"AUC held vs misses {b} ({len(sub)}), {f}: {auc([ans[i['id']][f]['p']['stay'] for i in held],[ans[i['id']][f]['p']['stay'] for i in sub]):.2f}")
# 2) proprioception-only baseline: fingertip height above the table (lower -> held)
hh=[-(i['tip'][2]-table_z(i)) for i in held]; hm=[-(i['tip'][2]-table_z(i)) for i in miss]
print(f"AUC of -height (no image) held vs misses: {auc(hh,hm):.2f}; median height held {sorted(-x for x in hh)[len(hh)//2]:.1f}, misses {sorted(-x for x in hm)[len(hm)//2]:.1f} cm")
for b in ('1.5-3','3-8','8-15'):
    sub=[i for i in miss if c.bin_of(i['dist'])==b]
    print(f"   height AUC vs misses {b}: {auc(hh,[-(i['tip'][2]-table_z(i)) for i in sub]):.2f}")
# combined: Clef P(stay) and height, simple product rank
# 3) no-image step baselines: toward a fixed point (the mean target of all miss items, leaky) and toward the episode's
#    first-capture objects' mean position (run-time unknown) -- here the fixed point
mx=sum(i['grasp'][0] for i in miss)/len(miss); my=sum(i['grasp'][1] for i in miss)/len(miss)
def toward(i, px, py):
    gx,gy=px-i['tip'][0],py-i['tip'][1]
    return max(c.DIRS, key=lambda k: gx*c.DIRS[k][0]+gy*c.DIRS[k][1])
r,n=c.weighted(miss, lambda i: c.score_step(i, toward(i,mx,my)))
print(f"no-image step toward a fixed point ({mx:.1f},{my:.1f}) at misses:", ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v))
for b in ('1.5-3','3-8','8-15'):
    sub=[i for i in miss if c.bin_of(i['dist'])==b]
    r,n=c.weighted(sub, lambda i: c.score_step(i, toward(i,mx,my)))
    print(f"   {b}:", ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v))
# 4) Gemini's actual correction: this arm's x/y moves after the empty close until its next close (across turns)
traces={}
def correction(i):
    if i['key'] not in traces: traces[i['key']]=c.trace_for(i['task'], i['episode'])
    tr=traces[i['key']]; dx=dy=0.0
    for t in sorted(k for k in tr if k>i['turn']):
        for cmd in tr[t].get('commands') or []:
            p=cmd.lower().split()
            if len(p)<3 or p[0]!=i['arm']: continue
            if p[1]=='gripper':
                v=c.gripper_value(cmd.lower())
                if v is not None and v<0.5: return [dx,dy]
                continue
            if p[1]=='move' and p[2] in ('x','y') and len(p)>3:
                if p[2]=='x': dx+=float(p[3])
                else: dy+=float(p[3])
    return [dx,dy]
r,n=c.weighted(miss, lambda i: c.score_move(i, correction(i)))
print("Gemini's correction after reopening (until its next close):", ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v), f"({n})")
for b in ('1.5-3','3-8','8-15'):
    sub=[i for i in miss if c.bin_of(i['dist'])==b]
    r,n=c.weighted(sub, lambda i: c.score_move(i, correction(i)))
    print(f"   {b}:", ' '.join(f'{k} {v:.0%}' for k,v in r.items() if v))
