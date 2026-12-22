"""Cold open report for one delivered Blender file. Invoke after --factory-startup --disable-autoexec."""
import bpy as b,sys,hashlib,json,os
from pathlib import Path
import numpy as np
s=b.context.scene
src=Path(b.data.filepath);root=src.parents[1]
assert b.app.version==(4,2,23)
assert s.render.fps==24 and s.render.fps_base==1 and s.frame_start==1 and s.frame_end==384
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
assert s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1
assert not b.data.libraries
assert not b.app.autoexec_fail
orphans=[x.name for x in b.data.user_map() if not x.users and not x.use_fake_user]
missing=[]
for p in b.utils.blend_paths(absolute=False,packed=False):
    if not p:continue
    if not p.startswith('//') or not Path(b.path.abspath(p)).exists():missing.append(p)
print('OPEN',src.name,'objects',len(s.objects),'orphans',orphans,'missing',missing,'linked',len(b.data.libraries),flush=True)
assert not missing and not orphans
if s.sequence_editor and len(s.sequence_editor.sequences):
    strip=s.sequence_editor.sequences[0]
    assert len(s.sequence_editor.sequences)==1 and len(strip.elements)==384 and strip.frame_final_duration==384
    for f,elem in enumerate(strip.elements,1):
        assert elem.filename==('%04d.png'%f)
        path=Path(b.path.abspath(strip.directory))/elem.filename
        assert path.is_file() and path.resolve().parent==root/'04_render'/'shot_01'
    print('VSE SOURCES OK',len(strip.elements),strip.directory)
else:
    side=src.stem[-1]
    assert s.timeline_markers[0].frame==1 and s.timeline_markers[0].camera==s.camera
    assert s.render.engine=='CYCLES' and s.cycles.device=='GPU'
    o=s.objects['Sea | FLIP']
    d=o.modifiers[0].domain_settings
    cache=Path(b.path.abspath(d.cache_directory)).resolve()
    assert cache==root/'03_cache'/side
    flags=(d.use_spray_particles,d.use_foam_particles,d.use_bubble_particles)
    print('FLIP',side,d.resolution_max,d.simulation_method,d.time_scale,'SPRAY FOAM BUBBLE',flags,'baked',d.has_cache_baked_data,d.cache_frame_pause_data)
    assert flags==(True,True,False) and d.cache_frame_pause_data==384 and d.has_cache_baked_data and d.simulation_method=='FLIP'
    eff=[obj.name for obj in s.objects for m in obj.modifiers if m.type=='FLUID' and m.fluid_type=='EFFECTOR']
    assert len(eff)==(2 if side=='A' else 0)
    srcs=[]
    for ob in sorted(s.objects,key=lambda x:x.name):
        for m in ob.modifiers:
            if m.type=='FLUID' and m.fluid_type=='FLOW':
                fs=m.flow_settings
                srcs.append([ob.name,[list(v.co) for v in ob.data.vertices],list(ob.location),list(fs.velocity_coord),fs.flow_behavior])
    def mat4(ob):return [list(a) for a in ob.matrix_world]
    sun=b.data.objects['Late sun']
    settings={prop.identifier:getattr(d,prop.identifier) for prop in d.bl_rna.properties if not prop.is_readonly and prop.type in ['FLOAT','INT','BOOLEAN','ENUM'] and not getattr(prop,'is_array',False) and not prop.identifier.startswith(('cache','is_cache','has_cache','openvdb_data_depth'))}
    core=[srcs,mat4(s.camera),s.camera.data.lens,mat4(sun),sun.data.energy,list(sun.data.color),settings,mat4(o),[list(v.co) for v in o.data.vertices],[p.settings.particle_size for p in o.particle_systems]]
    digest=hashlib.sha256(json.dumps(core,sort_keys=True).encode()).hexdigest()
    print('PAIR-SIGNATURE',digest,'EFFECTORS',eff,flush=True)
    assert not any(obj.animation_data and (obj.animation_data.action or obj.animation_data.drivers) for obj in s.objects)
    assert all(o.name not in s.objects or not o.hide_render for o in [s.camera,sun])
    assert d.resolution_max==160 and abs(d.time_scale-.32)<1e-6
    assert len(srcs)==2 and all(v[4]=='GEOMETRY' for v in srcs)
    def sock(v):
        if not hasattr(v,'default_value'):return None
        a=v.default_value
        if isinstance(a,(int,float,str,bool)) or a is None:return a
        return list(a) if hasattr(a,'__iter__') or hasattr(a,'__len__') else a.name
    def look(nt):
        nodes=[]
        for n in sorted(nt.nodes,key=lambda x:x.name):
            cfg={k:getattr(n,k) for k in ['operation','attribute_name','blend_type','noise_dimensions','normalize','gradient_type'] if hasattr(n,k)}
            if hasattr(n,'color_ramp'):cfg['ramp']=[(e.position,list(e.color)) for e in n.color_ramp.elements]
            nodes.append([n.name,n.type,cfg,[sock(a) for a in n.inputs]])
        links=sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier] for l in nt.links)
        return [nodes,links]
    effects=[look(s.world.node_tree),s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.cycles.samples,s.cycles.adaptive_threshold]
    for obj in [o,s.objects['Spray | prototype'],s.objects['Foam | prototype'],s.objects['Spray | optical density'],s.objects['Offing']]:
        effects.append([obj.name,mat4(obj),[look(m.node_tree) for m in obj.data.materials]])
        if obj!=o and obj.type=='MESH':effects.append([list(v.co) for v in obj.data.vertices])
    cam=s.camera.data
    assert cam.lens==35 and abs(cam.shift_y-65/1920)<1e-7 and cam.shift_x==0 and cam.sensor_width==36
    assert s.cycles.samples==36 and abs(s.cycles.adaptive_threshold-.036)<1e-6
    assert s.cycles.transparent_max_bounces==64
    effects.extend([cam.shift_y,cam.shift_x,cam.sensor_width,sun.data.angle])
    print('OPTICS',cam.lens,cam.shift_y,'samples',s.cycles.samples,'transparent',s.cycles.transparent_max_bounces,flush=True)
    for typ,size in [('Spray',.012),('Foam',.021)]:
        ps=o.particle_systems[typ].settings
        assert abs(ps.size_random-.52)<1e-6 and abs(ps.particle_size-size)<1e-6
        assert ps.instance_object==s.objects[typ+' | prototype']
        effects.append([typ,ps.size_random,ps.instance_object.visible_shadow])
    effects.append(s.cycles.transparent_max_bounces)
    signature=hashlib.sha256(json.dumps(effects,sort_keys=True).encode()).hexdigest()
    print('LOOK-SIGNATURE',signature,'GRAINS',[(p.name,round(p.settings.particle_size,4)) for p in o.particle_systems],flush=True)
    volume=b.data.volumes[0]
    print('MIST',volume.filepath,volume.frame_duration)
    assert volume.filepath.startswith('//') and volume.is_sequence and volume.frame_duration==384
    assert Path(b.path.abspath(volume.filepath)).resolve()==cache.parent/('mist_'+side)/'mist_0001.vdb'
    for f in range(1,385):
        for sub,fmt in [('config','config_%04d.uni'),('mesh','fluid_mesh_%04d.bobj.gz'),('data','fluid_data_%04d.vdb'),('particles','fluid_particles_%04d.vdb')]:
            assert (cache/sub/(fmt%f)).stat().st_size>0
        assert (cache.parent/('mist_'+side)/('mist_%04d.vdb'%f)).stat().st_size>0
    for f in [1,96,151,220,320,384]:
        s.frame_set(f)
        e=o.evaluated_get(b.context.evaluated_depsgraph_get())
        if f==151:
            for typ in ('Spray','Foam'):
                particles=e.particle_systems[typ].particles
                sizes=np.empty(len(particles),'f');particles.foreach_get('size',sizes)
                lo,mid,hi=np.percentile(sizes,[0,50,100])
                r=o.particle_systems[typ].settings.particle_size
                assert .47*r<lo<.51*r and .68*r<mid<.80*r and .98*r<hi<=1.001*r
                print('SIZES',side,f,typ,len(particles),lo,mid,hi)
        counts=[len(ps.particles) for ps in e.particle_systems]
        assert len(e.data.vertices)>10000 and (f==1 or min(counts)>0)
        v=b.data.objects['Spray | optical density'].evaluated_get(b.context.evaluated_depsgraph_get()).data
        assert v.grids.load() and v.grids.get('density') is not None and v.grids.frame==f
        print('CACHE',side,f,len(e.data.vertices),counts,'VOLUME',v.grids.frame,flush=True)
    print('CACHE FILES OK',side,384*5)
print('VERIFIED',src.name)
