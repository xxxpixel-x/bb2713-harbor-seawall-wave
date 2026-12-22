"""Blender 4.2.23, -b -t 12 --factory-startup -P bake.py -- ROOT RES A|B [END]"""
import bpy as b, math, time, sys, json, shutil, os
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
root=Path(a[0]).resolve()
res=int(a[1]); ab=a[2]; end=int(a[3]) if len(a)>3 else 384
assert b.app.version[:3]==(4,2,23) and ab in ('A','B')
project=root/'01_project';project.mkdir(parents=True,exist_ok=True)
cache=root/'03_cache'/ab
cache.mkdir(parents=True,exist_ok=False)
assert shutil.disk_usage(root).free>15*2**30
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='BB2713 | Breakwater '+ab
s.render.fps=24;s.frame_end=end;s.unit_settings.system='METRIC'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
b.context.preferences.filepaths.save_version=0
def collection(name):
    c=b.data.collections.new(name)
    s.collection.children.link(c)
    return c
sim=collection('01 | FLIP solve')
def solid(name,verts,faces,c=sim):
    me=b.data.meshes.new(name)
    me.from_pydata(verts,[],faces);me.update()
    ob=b.data.objects.new(name,me);c.objects.link(ob)
    return ob
def box(name,lo,hi):
    v=[(i,j,k) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    p=(Vector(hi)+Vector(lo))/2; r=(Vector(hi)-Vector(lo))/2
    o=solid(name,[Vector(t)*r for t in v],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    o.location=p
    return o
def physics(o,t):
    o.display_type='WIRE';o.hide_render=True
    m=o.modifiers.new('Mantaflow '+t,'FLUID');m.fluid_type=t
    b.context.view_layer.update()
    return getattr(m,t.lower()+'_settings')
def flow(o,u):
    f=physics(o,'FLOW')
    f.flow_type='LIQUID';f.flow_behavior='GEOMETRY';f.surface_distance=0.0
    f.use_initial_velocity=True;f.velocity_coord=u
def wave():
    # Closed initial liquid lobe, seaward back slope and a steep irregular leading face.
    v=[];faces=[]
    profile=[(-16.7,-0.65),(-7.6,-0.65),(-7.8,0.35),(-8.35,2.15),(-9.0,3.75),(-9.7,4.45),(-10.6,4.3),(-12.5,3.25),(-14.9,1.35),(-16.45,0.35)]
    n=len(profile)
    for i in range(93):
        x=-17.8+i*.247
        h=(1+.062*math.sin(1.37*x)+.043*math.sin(3.64*x)+.027*math.cos(5.17*x))*(.045+1.065*math.exp(-abs((x+6.56)/5.19)**2.65))
        for y,z in profile:
            v.append((x,.845*(y+9.7)-9.82+.175*math.sin(1.38*x)+.094*math.sin(x*3.3)+.25*math.cos(x*.51),z*h if z>0 else z*min(1,h*2.5)))
        if i:
            for j in range(n):
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    faces.extend([tuple(reversed(range(n))),tuple(range(92*n,93*n))])
    return solid('Initial | storm crest',v,faces)
flow(box('Initial | basin',(-25,-21,-6),(21,25,0)),(.65,.34,0))
flow(wave(),(1.68,12.75,.42))
if ab=='A':
    for name,lo,hi in [('quay and heel',(-25,0,-6),(2,6.4,3.3)),('wave return',(-25,0,2.75),(-.65,.93,3.9))]:
        eff=physics(box('Obstacle | '+name,lo,hi),'EFFECTOR')
        eff.surface_distance=0.0
domain=box('Sea | FLIP',(-21,-16,-3.1),(11,16,16.1))
d=physics(domain,'DOMAIN')
domain.hide_render=False;domain.display_type='SOLID'
d.domain_type='LIQUID'
d.resolution_max=res;d.time_scale=0.32;d.timesteps_max=6;d.cfl_condition=1.6
d.use_collision_border_top=False
d.delete_in_obstacle=True
d.cache_type='ALL';d.cache_frame_start=1;d.cache_frame_end=end
d.cache_resumable=False
d.mesh_scale=2;d.mesh_particle_radius=1.48 if res>100 else 1.72;d.mesh_smoothen_pos=2;d.mesh_smoothen_neg=1
d.particle_scale=1
d.sndparticle_life_min=12;d.sndparticle_life_max=32
d.sndparticle_sampling_wavecrest=36 if res>100 else 48;d.sndparticle_sampling_trappedair=8 if res>100 else 12
def check():
    flags=(d.use_spray_particles,d.use_foam_particles,d.use_bubble_particles)
    print('SECONDARY',ab,flags,[p.name for p in domain.particle_systems],flush=True)
    assert flags==(True,True,False)
for k,val in [('spray',True),('foam',True),('bubble',False)]:
    key='use_'+k+'_particles'
    if getattr(d,key)!=val:setattr(d,key,val)
b.context.view_layer.update()
check()
for p in domain.particle_systems:p.settings.render_type='NONE'
cam=b.data.objects.new('Camera | East pier',b.data.cameras.new('Pier lens'));s.collection.objects.link(cam)
cam.location=(14.8,-17.4,6.45);cam.rotation_euler=(Vector((-3.65,0,3.56))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43.5
s.camera=cam;s.timeline_markers.new('01 | East pier',frame=1).camera=cam
s.frame_set(1)
b.context.view_layer.objects.active=domain
domain.select_set(True)
file=project/('BB2713_harbor_seawall_'+ab+'.blend')
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
d.cache_directory='//../03_cache/'+ab
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
check()
start=time.time()
print('BEGIN BAKE',ab,res,end,d.cache_directory,d.cache_data_format,d.cache_mesh_format,time.ctime(),flush=True)
result=b.ops.fluid.bake_all()
print('END BAKE',ab,res,result,round(time.time()-start,3),time.ctime(),d.has_cache_baked_any,d.cache_frame_pause_data,flush=True)
check()
assert 'FINISHED' in result and d.has_cache_baked_any
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
print('BYTES',ab,sum(p.stat().st_size for p in cache.rglob('*') if p.is_file()),flush=True)
