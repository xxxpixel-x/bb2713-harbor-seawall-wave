"""Independent raw surface check for the BB2713 fixed domain. Run after compare.py."""
from pathlib import Path
import numpy as np,sys,gzip,struct,json,csv,time,concurrent.futures as cf
root=Path(sys.argv[1])
prev=root/'08_preview'
metrics=json.loads((prev/'causal_ab_metrics.json').read_text())
arc=metrics['A']['ballistic_tracks'][0]
sample={row[0]:row[1:] for row in arc['path']}
with (prev/'causal_ab_frames.csv').open() as h:rows=list(csv.DictReader(h))
def raw(row):
    side=row['group'];f=int(row['frame'])
    path=root/'03_cache'/side/'mesh'/('fluid_mesh_%04d.bobj.gz'%f)
    with gzip.open(path,'rb') as h:
        n=struct.unpack('<i',h.read(4))[0];assert n==int(row['vertices'])
        xyz=np.frombuffer(h.read(12*n),dtype='<f4').reshape(n,3)*32+np.array([-5.,0.,6.5])
    x,y,z=xyz.T
    zone=(x>=-10)&(x<=2)&(y>=-2.5)&(y<=.8)&(z>-1.5)
    assert abs(float(np.percentile(z[zone],95))-float(row['impact_p95_m']))<=.00002
    assert abs(float(z[zone].max())-float(row['impact_max_m']))<=.00002
    top=xyz[np.where(zone)[0][np.argmax(z[zone])]]
    mask=(x>=-10)&(x<-.65)
    crown=mask&(y>0)&(y<.93)
    deck=mask&(y>.93)&(y<6.4)
    def peak(mask):return round(float(z[mask].max()),5) if np.any(mask) else None
    z1=peak(crown);z2=peak(deck)
    d=dict(group=side,frame=f,impact_top_x=round(float(top[0]),5),impact_top_y=round(float(top[1]),5),impact_top_z=round(float(top[2]),5),
           crown_projection_max_m=z1,crown_vertices_above_3_9=int(np.count_nonzero(crown&(z>3.9))),
           behind_max_m=z2,behind_vertices_above_3_9=int(np.count_nonzero(deck&(z>3.9))),
           arc_z_m=None,local_surface_m=None,clearance_m=None)
    if side=='A' and f in sample:
        px,py,pz=sample[f]
        X=int((px+21)*10);Y=int((py+16)*10)
        roof=z[(x>=(X-1)*.1-21)&(x<(X+2)*.1-21)&(y>=(Y-1)*.1-16)&(y<(Y+2)*.1-16)]
        assert len(roof)>0 and pz-float(roof.max())>.1799,(f,len(roof))
        d.update(arc_z_m=round(pz,5),local_surface_m=round(float(roof.max()),5),clearance_m=round(pz-float(roof.max()),5))
    return d
start=time.monotonic()
with cf.ThreadPoolExecutor(max_workers=3) as pool:result=list(pool.map(raw,rows))
assert len(result)==768
with (Path(sys.argv[2]) if len(sys.argv)>2 else prev/'surface_clearance.csv').open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=result[0].keys());w.writeheader();w.writerows(result)
for side in 'AB':
    r=[i for i in result if i['group']==side]
    assert [i['frame'] for i in r]==list(range(1,385))
    peak=max(r,key=lambda i:i['crown_projection_max_m'] or -99)
    above=[i for i in r if i['crown_vertices_above_3_9']>0]
    print('PROJECTION',side,'frame',peak['frame'],'max_m',peak['crown_projection_max_m'],'frames_above',len(above),flush=True)
    print('IMPACT',r[156],flush=True)
    if side=='A':
        print('ARC APEX',max(r,key=lambda i:i['arc_z_m'] or -99))
        assert r[156]['crown_projection_max_m']>5 and r[156]['behind_vertices_above_3_9']>0
    else:assert not above
print('RAW SURFACES',len(result),'CLEAR SAMPLES',len(sample),'seconds',round(time.monotonic()-start,2),flush=True)
