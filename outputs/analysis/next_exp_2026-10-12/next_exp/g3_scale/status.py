import sys, glob, datetime as dt
for f in sys.argv[1:]:
    ev=[]
    for line in open(f):
        p=line.rstrip('\n').split('\t')
        if len(p)<3: continue
        t=dt.datetime.strptime(p[0],'%Y-%m-%d %H:%M:%S'); ev.append((t,p[1],p[2]))
    ev.sort()
    cur=0; mx=0; starts=0; dones=0; other={}
    for t,k,s in ev:
        if s=='start': cur+=1; starts+=1
        elif s=='done': cur-=1; dones+=1
        else: other[s]=other.get(s,0)+1; cur-=1
        mx=max(mx,cur)
    span=(ev[-1][0]-ev[0][0]).total_seconds()/3600
    print(f, 'starts',starts,'dones',dones,'other',other,'maxconc',mx,'span_h',round(span,2), ev[0][0], ev[-1][0])
