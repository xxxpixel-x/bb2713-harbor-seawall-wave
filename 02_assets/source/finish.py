"""Original procedural materials, fixtures and port skyline, no external assets."""
from mathutils import Matrix
def shader(m):
    t=m.node_tree
    return t,t.nodes.get('Principled BSDF')
def wire(t,n,k,x):
    if isinstance(x,b.types.NodeSocket):t.links.new(x,n.inputs[k])
    else:n.inputs[k].default_value=x
    return n
def mathnode(t,op,a,bv,x=-500,y=0):
    n=node(t,'Math',x,y,operation=op)
    wire(t,n,0,a);wire(t,n,1,bv)
    return n.outputs[0]
def product(t,a,bv,x=-500,y=0):return mathnode(t,'MULTIPLY',a,bv,x,y)
def add(t,a,bv,x=-500,y=0):return mathnode(t,'ADD',a,bv,x,y)
def mapv(t,a,lo,hi,low=0.,high=1.,x=-350,y=200):
    n=node(t,'MapRange',x,y);n.clamp=True
    for j,w in enumerate([a,lo,hi,low,high]):wire(t,n,j,w)
    return n.outputs[0]
def mix(t,f,a,bv,x=-260,y=140,op='MIX'):
    n=node(t,'MixRGB',x,y,blend_type=op)
    for i,w in enumerate([f,a,bv]):wire(t,n,i,(*w,1.) if isinstance(w,tuple) and len(w)==3 else w)
    return n.outputs[0]
def ramp(t,a,colors,x=-310,y=0):
    n=node(t,'ValToRGB',x,y);wire(t,n,0,a)
    r=n.color_ramp;r.elements.remove(r.elements[1])
    for i,(pos,c) in enumerate(colors):
        e=r.elements.new(pos) if i else r.elements[0]
        e.position=pos;e.color=(*c,1)
    return n.outputs[0]
def axis(t,p,i=2,x=-1200,y=360):
    return wire(t,node(t,'SeparateXYZ',x,y),0,p).outputs[i]
def stretch(t,p,ratios,x=-1420,y=-100):
    n=node(t,'VectorMath',x,y,operation='MULTIPLY')
    wire(t,n,0,p);wire(t,n,1,ratios)
    return n.outputs[0]
def noise(t,p,k,detail=5,rough=.62,x=-980,y=0,dist=.12):
    n=node(t,'TexNoise',x,y)
    for a,w in [('Vector',p),('Scale',k),('Detail',detail),('Roughness',rough),('Distortion',dist)]:wire(t,n,a,w)
    return n.outputs[0]
def bump(t,p,height,strength,distance,pos=(-280,-290),base=None):
    n=node(t,'Bump',*pos)
    for a,w in [('Height',height),('Strength',strength),('Distance',distance)]:wire(t,n,a,w)
    if base:wire(t,n,'Normal',base)
    wire(t,p,'Normal',n.outputs[0])
    return n.outputs[0]
def geo(t):return node(t,'NewGeometry',-1770,250).outputs
def aged(m,c1,c2,scale=4,amount=.34,depth=.016):
    t,p=shader(m);g=geo(t)
    n=noise(t,g[0],scale,6,.72,-1080,200)
    fine=noise(t,g[0],82,3,.65,-1050,-250)
    wire(t,p,'Base Color',ramp(t,n,[(.295,c1),(.65,c2)],-550,220))
    bump(t,p,add(t,fine,product(t,n,1.8,-770,-70),-545,-150),amount,depth)
def concrete(m):
    t,p=shader(m);g=geo(t);pos=g[0]
    z=axis(t,pos,2,-1380,680)
    coarse=noise(t,pos,1.75,7,.71,-1350,180)
    streaks=noise(t,stretch(t,pos,(6,6,.57)),1.9,6,.69,-1190,-165)
    grains=noise(t,pos,68,3,.68,-1200,-540)
    mottling=add(t,product(t,coarse,.55,-1020,240),product(t,streaks,.45,-980,10),-810,110)
    patina=ramp(t,mottling,[(.29,(.038,.035,.033)),(.44,(.16,.15,.13)),(.546,(.33,.31,.262)),(.74,(.53,.51,.47))],-595,90)
    level=add(t,z,product(t,mottling,1.7,-800,495),-600,510)
    wet=mapv(t,level,1.74,2.01,1.,.0,-410,540)
    kelp=ramp(t,coarse,[(.3,(.005,.007,.005)),(.53,(.027,.044,.018)),(.76,(.151,.134,.046))],-530,-240)
    shades=ramp(t,g['Random Per Island'],[(.04,(.41,.367,.31)),(.565,(.835,.744,.644)),(.97,(1.32,1.175,.967))],-845,963)
    tint=mix(t,.78,patina,shades,-553,844,'MULTIPLY')
    wire(t,p,'Base Color',mix(t,wet,tint,kelp,-212,210))
    wire(t,p,'Roughness',mapv(t,level,1.3,2.92,.21,.67,-185,480))
    bump(t,p,add(t,grains,product(t,mottling,2.5,-675,-565),-496,-586),.58,.034)
def swell(t,p,pos,off=False,edge=None):
    # Common world-space wave slope for the FLIP surface and distant water.
    v=stretch(t,pos,(.73,1.6,.88),-2260,178)
    swell=noise(t,v,.71,4,.56,-1960,90,.08)
    rip=noise(t,v,3.95,4,.54,-1960,-313,.09)
    fine=noise(t,v,21.,2,.54,-1960,-718,.05)
    reach=node(t,'CameraData',-2170,882).outputs['View Distance']
    a=mapv(t,reach,34,140,1.,.09,-1410,-710)
    b1=mapv(t,reach,134,620,1.,.4,-1430,-330)
    h=add(t,product(t,swell,.175,-1090,121),product(t,product(t,rip,.039,-1110,-216),b1,-884,-267),-660,-15)
    h=add(t,h,product(t,product(t,fine,.004,-1110,-613),a,-878,-582),-462,-125)
    n=node(t,'Bump',-236,-208)
    wire(t,n,'Height',h);wire(t,n,'Strength',.82);wire(t,n,'Distance',1.)
    if edge is not None:wire(t,n,'Normal',mix(t,edge,geo(t)['Normal'],(0,0,1),-982,642))
    wire(t,p,'Normal',n.outputs[0])
    wire(t,p,'IOR',1.333)
    wire(t,p,'Roughness',mapv(t,reach,30.,730.,.084,.233,-612,893))
    return n.outputs[0]
def sky(sun):
    sun.location=(16.5,-1.67,11.6);point(sun,(0,0,0))
    sun.data.energy=4.63;sun.data.angle=.155;sun.data.color=(1,.871,.74)
    t=s.world.node_tree;n=t.nodes.get('Background')
    n.inputs['Strength'].default_value=.92
    v=node(t,'TexCoord',-1810,128).outputs['Generated']
    z=axis(t,v,2,-1530,580)
    alt=mapv(t,mathnode(t,'ABSOLUTE',z,0,-1452,646),.0,.41,0.,1.,-1220,585)
    base=ramp(t,alt,[(0,(.236,.324,.42)),(.18,(.117,.181,.252)),(.6,(.168,.262,.383)),(1,(.38,.49,.61))],-980,570)
    n1=noise(t,stretch(t,v,(1,1,3.69)),4.02,8,.596,-1180,160,.055)
    cloud=ramp(t,n1,[(.22,(1.1,1.11,1.13)),(.37,(.493,.555,.63)),(.517,(.109,.158,.223)),(.67,(.045,.066,.1))],-833,57)
    blend=mapv(t,alt,.012,.287,.06,.96,-838,-266)
    overcast=mix(t,blend,base,cloud,-535,230)
    vec=node(t,'VectorMath',-1240,-480,operation='DOT_PRODUCT')
    wire(t,vec,0,v);wire(t,vec,1,tuple(-sun.location.normalized()))
    sunfield=mapv(t,vec.outputs['Value'],.55,1.,0.,1.,-886,-543)
    glow=ramp(t,sunfield,[(0,(0,0,0)),(.72,(.12,.083,.043)),(.932,(.72,.49,.25)),(.99,(3,2.3,1.35)),(1,(25,18,11))],-555,-344)
    wire(t,n,'Color',mix(t,1.,overcast,glow,-250,178,'ADD'))
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.25
    s.camera.data.clip_end=3000
def finish(ctx):
    global col
    sky(ctx['sun'])
    atmosphere()
    for k in ('froth','spindrift'):
        t,p=shader(ctx[k])
        wire(t,p,'Base Color',(.72,.787,.799,1) if k=='froth' else (.86,.91,.96,1))
        wire(t,p,'Emission Color',(.799,.918,1.,1.))
        wire(t,p,'Emission Strength',.047 if k=='froth' else .09)
        wire(t,p,'Roughness',.39 if k=='froth' else .17)
        wire(t,p,'Transmission Weight',.13 if k=='froth' else .2)
        wire(t,p,'IOR',1.333)
    for typ,size in [('Spray',.012),('Foam',.021)]:
        ps=water.particle_systems[typ].settings
        ps.particle_size=size;ps.size_random=.52
        obj=ps.instance_object
        obj.visible_shadow=False
        # A single smooth icosahedron per secondary, plus two tiny satellite beads on foam.
        import bmesh
        bm=bmesh.new()
        beads=[(0,0,0,1),(-1.22,.98,.1,.51),(1.04,-1.21,.32,.44)] if typ=='Foam' else [(0,0,0,1)]
        for x,y,z,r in beads:
            bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r,matrix=Matrix.Translation((x,y,z)))
        for v in bm.verts:v.co.z*=.59 if typ=='Foam' else 1.18
        for f in bm.faces:f.smooth=True
        bm.to_mesh(obj.data);bm.free()
    s.cycles.samples=36;s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.036;s.cycles.adaptive_min_samples=8
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3
    s.cycles.transmission_bounces=4;s.cycles.volume_bounces=1
    s.cycles.sample_clamp_indirect=3.
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.use_motion_blur=False
    optix()

def atmosphere():
    v=b.data.volumes.new('Native secondary density')
    v.filepath='//../03_cache/mist_'+side+'/mist_0001.vdb'
    v.is_sequence=True;v.frame_start=1;v.frame_duration=384;v.sequence_mode='EXTEND'
    o=b.data.objects.new('Spray | optical density',v);col.objects.link(o)
    m=mat('Salt haze | particle kernel',(.85,.91,.92))
    t=m.node_tree;t.nodes.clear()
    out=node(t,'OutputMaterial',530,0)
    density=node(t,'Attribute',-800,80);density.attribute_name='density'
    gain=product(t,density.outputs['Fac'],mapv(t,axis(t,geo(t)[0],2),2.8,6.9,.198,.87,-921,502),-530,230)
    scatter=node(t,'VolumeScatter',-170,155)
    wire(t,scatter,'Density',gain);wire(t,scatter,'Color',(.865,.925,.956,1));wire(t,scatter,'Anisotropy',.18)
    light=node(t,'Emission',-170,-200)
    wire(t,light,'Color',(.841,.927,1.,1.))
    wire(t,light,'Strength',product(t,gain,.148,-380,-192))
    combined=node(t,'AddShader',144,55)
    wire(t,combined,0,scatter.outputs[0]);wire(t,combined,1,light.outputs[0])
    wire(t,out,'Volume',combined.outputs[0]);v.materials.append(m)

def perimeter(t,pos):
    x=mathnode(t,'ABSOLUTE',add(t,axis(t,pos,0,-1496,-911),5,-1263,-865),0,-1044,-858)
    y=mathnode(t,'MAXIMUM',axis(t,pos,1,-1510,-1162),0,-1133,-1130)
    # Soft fourth-norm distance, preserving the foreground and the complete collision zone.
    x4=mathnode(t,'POWER',x,4,-881,-874);y4=mathnode(t,'POWER',y,4,-865,-1131)
    return mathnode(t,'POWER',add(t,x4,y4,-663,-986),.25,-447,-1008)
def surround(sea):
    m=mat('Open sea | beyond solve',(.026,.071,.082),.182)
    t,p=shader(m)
    swell(t,p,geo(t)[0],True)
    wire(t,p,'Base Color',(.027,.065,.067,1))
    # Nested static rings beyond the transition, de-correlated long waves.
    v=[];f=[];steps=384
    radii=[7,10,12,13,14,15,16]+[16.2*1.012**i for i in range(300)]+[1800]
    for i,r in enumerate(radii):
        for j in range(steps):
            theta=j*2*pi/steps
            u,w=cos(theta),sin(theta)
            scale=r/(u**4+w**4)**.25 if r<1600 else r
            x,y=u*scale-5,w*scale
            z=[-3.6,-3.6,-2.,-.73,-.19,-.14,-.11][i] if i<7 else -.11
            h=sin(.58*x+1.47*y+.77*sin(x*.59))*.095+sin(1.29*x-1.78*y)*.065+sin(2.41*x+2.86*y)*.034+sin(.39*x+.52*y)*.157
            v.append((x,y,z+max(0,min(1,(r-16)*.14))*.65*h))
            if i:
                a=i*steps+j;c=i*steps+(j+1)%steps
                f.append((a-steps,a,c,c-steps))
    f.append(tuple(range(steps)))
    me=b.data.meshes.new('Far water')
    me.from_pydata(v,[],f);me.materials.append(m);me.update()
    for poly in me.polygons:poly.use_smooth=True
    obj=b.data.objects.new('Offing',me);col.objects.link(obj)
    t,p=shader(sea);pos=geo(t)[0]
    dist=perimeter(t,pos)
    edge=mapv(t,dist,9.8,14.23,0.,1.,-1302,601)
    norm=swell(t,p,pos,edge=edge)
    wire(t,p,'Base Color',(.914,.989,.985,1))
    wire(t,p,'Transmission Weight',1.)
    near=node(t,'BsdfPrincipled',8,-957)
    wire(t,near,'Normal',norm);wire(t,near,'IOR',1.333);wire(t,near,'Roughness',.084)
    z=axis(t,pos,2,-1770,1340)
    aeration=mapv(t,z,.2,5.4,0.,1.,-1500,1340)
    tint=mix(t,aeration,(.043,.112,.112),(.175,.296,.27),-1190,1390)
    wire(t,near,'Base Color',mix(t,edge,tint,(.027,.065,.067),-416,1325))
    total=node(t,'MixShader',290,373)
    air=mapv(t,z,3.9,6.9,.30,.52,-750,866)
    wire(t,total,0,mapv(t,edge,0.,1.,air,1.,-423,521))
    wire(t,total,1,p.outputs[0]);wire(t,total,2,near.outputs[0])
    absorb=node(t,'VolumeAbsorption',287,-598)
    wire(t,absorb,'Color',(.13,.565,.633,1))
    wire(t,absorb,'Density',mapv(t,dist,10.2,14.1,.32,0.,-144,-740))
    out=t.nodes.get('Material Output');out.location=(858,245)
    wire(t,out,'Volume',absorb.outputs[0])
    fade=node(t,'MixShader',531,212)
    wire(t,fade,0,mapv(t,dist,14.,15.46,0.,1.,-140,-1033))
    wire(t,fade,1,total.outputs[0])
    wire(t,fade,2,node(t,'BsdfTransparent',242,-205).outputs[0])
    wire(t,out,'Surface',fade.outputs[0])
