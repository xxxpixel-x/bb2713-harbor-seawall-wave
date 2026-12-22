"""Run inside Blender 4.2.23. Read raw cache on a saved solve. No mesh velocity attribute."""
import bpy as b,pyopenvdb as vdb,numpy as np,sys,time,json,csv,collections
from pathlib import Path
s=b.context.scene
o=b.data.objects['Sea | FLIP']
d=o.modifiers[0].domain_settings
cache=Path(b.path.abspath(d.cache_directory))
side=cache.name;res=d.resolution_max;dx=32/res
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
flags=[d.use_spray_particles,d.use_foam_particles,d.use_bubble_particles]
assert flags==[True,True,False] and d.has_cache_baked_data
assert (side=='A')==('Obstacle | quay and heel' in s.objects)
for k in ('config','data','mesh','particles'):
    assert len(list((cache/k).glob('*')))==384
s.frame_set(1)
start=time.monotonic()
def xyz(seq,key='location'):
    a=np.empty((len(seq),3),np.float32);seq.foreach_get(key,a.ravel());return a
def unique(q,u):
    # Particle IDs aren't exposed. Require unique matching stored velocity keys in both frames.
    k=np.ascontiguousarray(u).view('V'+str(u.shape[1]*4)).ravel()
    keys,idx,cnt=np.unique(k,return_index=True,return_counts=True)
    return keys[cnt==1],q[idx[cnt==1]]
def match(old,new):
    _,i,j=np.intersect1d(old[0],new[0],assume_unique=True,return_indices=True)
    p=old[1][i];q=new[1][j]
    delta=q-p
    ok=(np.linalg.norm(delta,axis=1)<.36)
    return p[ok],q[ok],delta[ok],old[0][i[ok]]
def field(f,p):
    g=vdb.read(str(cache/'data'/('fluid_data_%04d.vdb'%f)),'velocity')
    assert abs(g.transform.voxelSize()[0]-dx)<.001
    # Staggered MAC grid. Sample horizontal fluid components at previous particle position.
    u=(p+[21.,16.,3.1])/dx
    lo=np.floor(u.min(0)).astype(int)-2
    hi=np.ceil(u.max(0)).astype(int)+2
    a=np.empty(tuple(hi-lo)+(3,),np.float32)
    g.copyToArray(a,ijk=tuple(map(int,lo)))
    result=[]
    for c in range(2):
        r=u-lo-.5;r[:,c]+=.5
        l=np.floor(r).astype(int);w=r-l
        v=0
        for bits in np.ndindex(2,2,2):
            v=v+a[tuple((l+bits).T)+(c,)]*np.prod(np.where(bits,w,1-w),axis=1)
        result.append(v)
    return np.stack(result,axis=1)
def quant(a,r=95):
    return round(float(np.percentile(a,r)),5) if len(a) else 0.
def ceiling(p):
    return round(float(np.max(p)),5) if len(p) else 0.
def surface(p):
    ii=np.clip(((p[:,:2]+[21,16])/dx*2).astype(int),0,2*res-1)
    return ii[:,0]*2*res+ii[:,1]
steps=collections.defaultdict(list)
flight=collections.defaultdict(list)
rows=[]
prev=None;last=None
for f in range(1,385):
    s.frame_set(f)
    e=o.evaluated_get(b.context.evaluated_depsgraph_get())
    mesh=xyz(e.data.vertices,'co')+np.array(o.location)
    assert len(mesh)>5000
    x,y,z=mesh.T
    impact=(x>=-10)&(x<=2)&(y>=-2.5)&(y<=.8)&(z>-1.5)
    internal=(x<2-dx)&(y>dx)&(z<3.3-dx)&(z>-2.65)&(y<6.4-dx)&(x>-19)
    foam=e.particle_systems['Foam'].particles
    spray=e.particle_systems['Spray'].particles
    row=dict(frame=f,vertices=len(x),impact_p95_m=quant(z[impact]),impact_max_m=ceiling(z[impact]),internal_vertices=int(internal.sum()) if side=='A' else 0,
             spray_all=len(spray),foam_all=len(foam),high_spray=0,clear_spray=0,spray_top_m=0.,rising=0,falling=0,up_p95_mps=0.,down_p95_mps=0.,
             foam_links=0,cos_mean=0.,around_links=0,offshore_links=0,mean_dx=0.,mean_dy=0.)
    row.update(crown_core=0,fender_overlap=0,bollard_overlap=0,deck_skin=0)
    if side=='A':
        row['crown_core']=int(((x<-.65-dx)&(y>dx)&(y<.93-dx)&(z>=3.3-dx)&(z<3.9-dx)).sum())
        row['deck_skin']=int(((x<2)&(y>0)&(y<6.4)&(z>3.3)&(z<3.58)).sum())
        for y0 in [.73,3.59,5.85]:
            row['fender_overlap']+=int((((x-2.216)**2+(y-y0)**2<.193**2)&(z>.035)&(z<3.041)).sum())
        for x0,y0 in [(1.224,.658),(1.227,5.763),(-2.46,1.33),(-7.33,1.33),(-12.1,1.33),(-16.91,1.33)]:
            row['bollard_overlap']+=int((((x-x0)**2+(y-y0)**2<.13**2)&(z>3.4)&(z<3.624)).sum())
    q=xyz(spray);w=xyz(spray,'velocity')
    high=(q[:,0]>-10)&(q[:,0]<2.6)&(q[:,1]>-4)&(q[:,1]<4)&(q[:,2]>4.9)
    q=q[high];w=w[high]
    row.update(high_spray=len(q),spray_top_m=ceiling(q[:,2]))
    if len(q):
        top=np.full((2*res)**2,-50.)
        np.maximum.at(top,surface(mesh),z)
        top=top.reshape(2*res,2*res)
        roof=np.maximum.reduce([np.roll(top,(i,j),axis=(0,1)) for i in (-1,0,1) for j in (-1,0,1)]).ravel()[surface(q)]
        good=(roof>-10)&(q[:,2]>roof+.18)
        row.update(clear_spray=int(good.sum()))
        cur=unique(q[good],w[good,:2])
        if last is not None:
            prevpos,nextpos,ds,keys=match(last,cur)
            for j in np.where((keys.view('u4').reshape(-1,2)[:,0]%13)==0)[0]:
                flight[keys[j].tobytes()].append((f,*nextpos[j].tolist()))
            speed=ds[:,2]*24
            row.update(rising=int((speed>.25).sum()),falling=int((speed<-.25).sum()),up_p95_mps=quant(speed[speed>.25]),down_p95_mps=quant(-speed[speed<-.25]))
        last=cur
    else:last=None
    a=xyz(foam);u=xyz(foam,'velocity')
    mask=(a[:,0]>-10)&(a[:,0]<8)&(a[:,1]>-8)&(a[:,1]<8)&(a[:,2]>-1.45)&(a[:,2]<2.75)
    cur=unique(a[mask],u[mask])
    if prev is not None and f>=120:
        p,q,m,k=match(prev,cur)
        length=np.linalg.norm(m[:,:2],axis=1)
        sel=np.where((length>.006)&(length<.28))[0]
        if len(sel):
            vel=field(f,p[sel])
            mag=np.linalg.norm(vel,axis=1)
            cos=(vel*m[sel,:2]).sum(1)/(length[sel]*np.maximum(mag,1e-9))
            ok=mag>0.03
            idx=sel[ok];cos=cos[ok]
            if len(idx):
                off=(q[idx,0]<2)&(q[idx,1]<0)&(m[idx,1]<-.012)
                around=(q[idx,0]>2)&(q[idx,0]<7)&(q[idx,1]>-2)&(m[idx,1]>.012)
                row.update(foam_links=len(idx),cos_mean=round(float(cos.mean()),6),around_links=int(around.sum()),offshore_links=int(off.sum()),mean_dx=float(m[idx,0].mean()),mean_dy=float(m[idx,1].mean()))
                # Deterministic sub-sample for continuous tracks. All valid links contribute to counts.
                pick=(np.ascontiguousarray(k[idx]).view('u4').reshape(-1,3)[:,0] % 37)==0
                for j,c in zip(idx[pick],cos[pick]):
                    steps[k[j].tobytes()].append((f,p[j].copy(),q[j].copy(),float(c)))
    prev=cur;rows.append(row)
    if f%48==0:print('READ',side,f,round(time.monotonic()-start,2),row,flush=True)
tracks=[]
for series in steps.values():
    begin=0
    for i in range(1,len(series)+1):
        if i<len(series) and series[i][0]==series[i-1][0]+1:continue
        if i-begin>=24:
            a=series[begin][1];z=series[i-1][2];delta=z-a
            kind='other'
            if a[0]<2 and a[1]<0 and z[1]<0 and delta[1]<-1:kind='return'
            if a[0]<6.5 and a[1]<1 and z[0]>2 and z[1]>0 and delta[1]>1:kind='corner'
            if kind!='other':
                tracks.append(dict(kind=kind,first=series[begin][0]-1,last=series[i-1][0],start=a.tolist(),end=z.tolist(),distance_m=float(np.linalg.norm(delta[:2])),cos_mean=float(np.mean([r[3] for r in series[begin:i]])),path=[[r[0],*r[2].tolist(),r[3]] for r in series[begin:i]]))
        begin=i
tracks.sort(key=lambda a:-a['distance_m'])
chosen=[]
for kind in ['return','corner']:
    subset=[t for t in tracks if t['kind']==kind]
    if kind=='corner':
        subset.sort(key=lambda t:(t['start'][0]>2.2 or t['start'][1]>0,t['start'][1]>0,t['start'][0]>3.6,-t['distance_m']))
    chosen.extend(subset[:4])
arcs=[]
for series in flight.values():
    begin=0
    for i in range(1,len(series)+1):
        if i<len(series) and series[i][0]==series[i-1][0]+1:continue
        if i-begin>=28:
            path=series[begin:i];h=np.array(path)[:,3]
            if h.max()-max(h[0],h[-1])>.28:
                t=np.arange(len(h))/24.
                coef=np.polyfit(t,h,2)
                rms=float(np.sqrt(np.mean((h-np.polyval(coef,t))**2)))
                if rms<.03:
                    arcs.append(dict(frames=len(h),top_m=float(h.max()),v_first_mps=float(coef[1]),v_last_mps=float(coef[1]+2*coef[0]*t[-1]),accel_mps2=float(2*coef[0]),rms_m=rms,path=path))
        begin=i
arcs.sort(key=lambda t:-t['frames'])
with (out/(side+'.csv')).open('w',newline='') as h:
    w=csv.DictWriter(h,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
data=dict(side=side,res=res,voxel_m=dx,flags=flags,tracks=chosen,track_counts={k:sum(t['kind']==k for t in tracks) for k in ('return','corner')},cache_bytes=sum(p.stat().st_size for p in cache.rglob('*') if p.is_file()))
data.update(ballistic_tracks=arcs[:4],diagnostics={k:max(i[k] for i in rows) for k in ('crown_core','fender_overlap','bollard_overlap','deck_skin')})
(out/(side+'.json')).write_text(json.dumps(data,indent=1))
print('READ DONE',side,round(time.monotonic()-start,2),data['track_counts'],flush=True)
