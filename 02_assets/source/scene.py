"""Quay dressing shared between diagnostic and final camera renders."""
import bpy as b, math, random, sys, os
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
s=b.context.scene
water=b.data.objects['Sea | FLIP']
d=water.modifiers[0].domain_settings
isA='Obstacle | quay and heel' in s.objects
side='A' if isA else 'B'
def group(name):
    c=b.data.collections.new(name)
    s.collection.children.link(c)
    return c
def move(o,name,material):
    for a in list(o.users_collection):a.objects.unlink(o)
    col.objects.link(o)
    o.name=name;o.data.name=o.name
    if material:o.data.materials.append(material)
    return o
def box(name,pos,dim,m,bevel=0,rot=(0,0,0)):
    b.ops.mesh.primitive_cube_add(size=1,location=pos)
    o=move(b.context.object,name,m);o.dimensions=dim
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler=rot
    if bevel:
        t=o.modifiers.new('Rounded arris','BEVEL');t.width=bevel;t.segments=3;t.harden_normals=True
    return o
def rod(name,start,end,r,m,bev=0,n=16):
    v=Vector(end)-Vector(start)
    b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length,location=Vector(start)+v/2)
    o=move(b.context.object,name,m);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    if bev:
        t=o.modifiers.new('Casting','BEVEL');t.width=bev;t.segments=3;t.harden_normals=True
    return o
def node(nt,t,x=0,y=0,**props):
    n=nt.nodes.new('ShaderNode'+t);n.location=(x,y)
    for k,v in props.items():setattr(n,k,v)
    return n
def mat(name,c,r=.52,metal=0):
    m=b.data.materials.new(name)
    m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    p.inputs['Metallic'].default_value=metal
    return m
def optix():
    p=b.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX';p.refresh_devices()
    for dev in p.devices:dev.use=dev.type=='OPTIX'
    names=[dev.name for dev in p.devices if dev.use]
    print('OPTIX ONLY',names,flush=True)
    assert names
    s.render.engine='CYCLES';s.cycles.device='GPU'
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def outfit(final=False):
    global col
    s.frame_set(1)
    s.camera.location=(15.4,-17.0,6.6)
    point(s.camera,(-3.8,0,4.1));s.camera.data.lens=35 if final else 38.5
    s.camera.data.shift_y=65/1920 if final else 0
    s.world=b.data.worlds.new('North channel')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.41,.53,.66,1)
    b.ops.object.light_add(type='SUN',location=(-8,4,10))
    sun=b.context.object;sun.name='Late sun';sun.data.energy=4;sun.data.angle=math.radians(6);point(sun,(0,0,0))
    col=group('02 | Water optics')
    sea=mat('Channel | blue green',(.022,.128,.155),.16,0)
    spindrift=mat('Spindrift',(.95,1,1),.28)
    froth=mat('Aerated water',(.88,.96,1),.4)
    water.data.materials.append(sea)
    for f in water.data.polygons:f.use_smooth=True
    for typ,r,m in [('Spray',.031,spindrift),('Foam',.083,froth)]:
        b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-40))
        o=move(b.context.object,typ+' | prototype',m)
        for f in o.data.polygons:f.use_smooth=True
        p=water.particle_systems[typ].settings
        p.render_type='OBJECT';p.instance_object=o;p.particle_size=r
    breakwater(locals(),final)
    if final:finish(locals())
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.use_persistent_data=True
    s.render.use_stamp=False
    s.render.film_transparent=False
    s.render.dither_intensity=0
    s.render.image_settings.color_depth='16' if final else '8'
    s.render.image_settings.compression=18
    s.render.filepath='//../04_render/shot_01/' if isA else '//../08_preview/control/'
    b.context.view_layer.update()
    print('DRESS',side,d.use_spray_particles,d.use_foam_particles,d.use_bubble_particles,len(s.objects),flush=True)
    assert d.use_spray_particles and d.use_foam_particles and not d.use_bubble_particles

def arrange_shaders():
    """Arrange editable node networks by distance from the material output."""
    for data in [s.world,*b.data.materials]:
        if not data.use_nodes:continue
        tree=data.node_tree
        levels={}
        def visit(n,d):
            if levels.get(n,-1)>=d:return
            levels[n]=d
            for slot in n.inputs:
                for link in slot.links:visit(link.from_node,d+1)
        for n in tree.nodes:
            if n.type in ('OUTPUT_MATERIAL','OUTPUT_WORLD'):visit(n,0)
        for i in sorted(set(levels.values())):
            nodes=[n for n in levels if levels[n]==i]
            def height(n):
                return {'BSDF_PRINCIPLED':820,'TEX_NOISE':515,'NEW_GEOMETRY':390,'VALTORGB':340,
                    'VECT_MATH':365,'MAP_RANGE':375,'TEX_COORD':330,'ATTRIBUTE':320}.get(n.type,300)
            y=sum(map(height,nodes))*.5
            for n in nodes:
                n.select=False
                n.location=(1050-352*i,y)
                y-=height(n)
    for area in b.context.screen.areas if b.context.screen else []:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'

