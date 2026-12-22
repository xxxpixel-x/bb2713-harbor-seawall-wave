"""Kernel reconstruction for shading of native secondaries only. No transport, offsets or additional sources."""
import bpy as b,pyopenvdb as vdb,numpy as np,sys,time,os
from pathlib import Path
s=b.context.scene
root,*args=sys.argv[sys.argv.index('--')+1:]
dest=Path(root);dest.mkdir(parents=True,exist_ok=True)
domain=b.data.objects['Sea | FLIP'];res=domain.modifiers[0].domain_settings.resolution_max
t=time.time()
dx=.10
lo=np.array([-194,-136,-20],int);hi=np.array([94,140,146],int)
def positions(parts):
    a=np.empty((len(parts),3),np.float32)
    parts.foreach_get('location',a.ravel())
    return a
def splat(buf,xyz,k):
    pos=xyz/dx-lo
    pos=pos[np.all((pos>=1)&(pos<np.array(buf.shape)-2),axis=1)]
    ijk=np.floor(pos).astype(np.int32)
    w=(pos-ijk).astype('f')
    for offset in np.ndindex(2,2,2):
        weight=np.prod(np.where(offset,w,1-w),axis=1)
        np.add.at(buf,tuple((ijk+offset).T),k*weight)
def smooth(buf):
    for ax in range(3):
        buf*=.50
        a=buf.swapaxes(0,ax)
        add=(a[2:]+a[:-2])*.5
        a[1:-1]+=add
frames=range(1,385) if args==['all'] else map(int,args)
for f in frames:
    path=dest/('mist_%04d.vdb'%f)
    if path.is_file():continue
    s.frame_set(f)
    e=domain.evaluated_get(b.context.evaluated_depsgraph_get())
    ps=e.particle_systems
    spray=positions(ps['Spray'].particles)
    foam=positions(ps['Foam'].particles)
    a=np.zeros(tuple(hi-lo),'f')
    scale=(160/res)**2
    splat(a,spray,2.5*scale);splat(a,foam,1.7*scale)
    smooth(a)
    g=vdb.FloatGrid();g.name='density';g.gridClass=vdb.GridClass.FOG_VOLUME
    g.transform=vdb.createLinearTransform(voxelSize=dx)
    g.copyFromArray(a,ijk=tuple(map(int,lo)),tolerance=.012)
    g.saveFloatAsHalf=True
    tmp=path.with_suffix('.tmp.vdb')
    vdb.write(str(tmp),grids=[g]);tmp.replace(path)
    if f==1:
        # Blender's volume initialization can request index 0 before evaluating frame 1.
        (dest/'mist_0000.vdb').write_bytes(path.read_bytes())
    print('SPLAT',f,len(spray),len(foam),g.activeVoxelCount(),path.stat().st_size,round(time.time()-t,2),flush=True)
