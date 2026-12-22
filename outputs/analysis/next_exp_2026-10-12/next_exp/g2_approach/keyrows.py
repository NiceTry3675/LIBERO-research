import sys,pickle; sys.path.insert(0,'.')
R0={(r['task'],r['ep'],r['turn'],r['k']):r for r in pickle.load(open('sweep_rows.pkl','rb'))}
R1={(r['task'],r['ep'],r['turn'],r['k']):r for r in pickle.load(open('sweep_rows_mem.pkl','rb'))}
def nv(r,k):
    v0=r.get(k+'0',-99); vm=r.get(k+'max',-99); return vm if v0<=0 else vm-v0
Q=[('place_bread_basket',3,7),('place_bread_basket',5,9),('place_bread_basket',9,2),('place_dual_shoes',3,3),('place_dual_shoes',4,3),('place_dual_shoes',4,5),('place_dual_shoes',7,4),('place_dual_shoes',9,3),
   ('place_object_scale',9,3),('place_object_scale',9,6),('place_shoe',5,2),('put_bottles_dustbin',2,3),('put_bottles_dustbin',2,4),('put_bottles_dustbin',8,11),('put_bottles_dustbin',8,12),('put_bottles_dustbin',5,11),
   ('rotate_qrcode',7,3),('rotate_qrcode',7,4),('rotate_qrcode',7,5),('scan_object',0,6),('scan_object',9,6),('scan_object',6,1),('scan_object',6,3),('place_dual_shoes',6,3),('place_dual_shoes',6,4),('place_dual_shoes',6,5),('place_dual_shoes',5,3)]
for (t,e,tu) in Q:
    print('==',t,e,'turn',tu)
    for k in sorted(x for x in R0 if x[:3]==(t,e,tu)):
        r=R0[k]; m=R1.get(k,{})
        if r.get('kind')=='motion':
            print(f"   {r['command']:<24} hold={r['holding']} newpen_f={nv(r,'pf'):.1f} (mem {nv(m,'pf'):.1f}) newintr={nv(r,'if'):.1f} unk={r.get('unknown_f',0):.2f} z0={r['z0']:.1f} z1={r['z1']:.1f} {r['note'][:40]}")
        elif r.get('kind')=='close':
            ks=['gap_in','occ_n','occ_unknown','occ_fc','occ_fmin','occ_fmax','obj_cf','obj_cn','obj_ext_f','obj_ext_n','obj_h','tcp_z_rel','near_cell']
            print(f"   {r['command']:<24} CLOSE "+' '.join(f"{x}={r[x]:.1f}" if isinstance(r.get(x),float) else f"{x}={r.get(x)}" for x in ks if x in r)+f" | mem occ_n={m.get('occ_n')} | {r['note'][:50]}")
        else:
            print(f"   {r['command']:<24} {r.get('kind')}")
