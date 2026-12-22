"""Batch original modeled fixtures into editable meshes by material."""
from mathutils import Matrix
class Parts:
    def __init__(self,name):
        self.name=name;self.d={}
    def insert(self,m,v,faces):
        pts,polys=self.d.setdefault(m,([],[]));i=len(pts)
        pts.extend(v);polys.extend(tuple(j+i for j in f) for f in faces)
    def build(self,bev=0):
        for m,(v,f) in self.d.items():
            me=b.data.meshes.new(self.name+' | '+m.name)
            me.from_pydata(v,[],f);me.update();me.materials.append(m)
            o=b.data.objects.new(me.name,me);col.objects.link(o)
            if bev:
                t=o.modifiers.new('Edge wear','BEVEL');t.width=bev;t.segments=2;t.harden_normals=True
    def block(self,m,p,w,rz=0):
        v=[Vector(p)+Matrix.Rotation(rz,3,'Z')@Vector((i*w[0]/2,j*w[1]/2,k*w[2]/2)) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.insert(m,v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
    def beam(self,m,a,z,r,n=8):
        a=Vector(a);z=Vector(z);q=(z-a).to_track_quat('Z','Y')
        v=[u+q@Vector((r*cos(2*pi*i/n),r*sin(2*pi*i/n),0)) for u in [a,z] for i in range(n)]
        self.insert(m,v,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])

def breakwater(ctx,final):
    global col
    rng=random.Random(910)
    col=group('03 | Outer roadstead')
    far=mat('Breakwater | granite',(.182,.166,.133),.74)
    distant=mat('Distant coping',(.296,.275,.235),.66)
    metal=mat('Steel | oxide',(.077,.051,.036),.35,.62)
    orange=mat('Beacon | signal red',(.325,.042,.024),.42,.29)
    white=mat('Enamel | white',(.78,.745,.68),.34,.21)
    black=mat('EPDM',(.009,.011,.014),.36)
    brass=mat('Bronze',(.199,.106,.046),.34,.47)
    glass=mat('Lantern glass',(.093,.133,.124),.18,.47)
    if final:
        aged(far,(.045,.044,.043),(.237,.217,.158),2.27,.42,.037)
        aged(metal,(.016,.013,.014),(.184,.087,.036),9.4,.44,.011)
        aged(black,(.002,.003,.004),(.022,.026,.03),19,.32,.008)
        aged(orange,(.065,.016,.009),(.386,.039,.019),7,.4,.006)
        aged(white,(.238,.199,.16),(.753,.735,.689),6,.24,.003)
        t,p=shader(far)
        c=p.inputs['Base Color'].links[0].from_socket
        pos=geo(t)[0]
        tide=add(t,axis(t,pos,2,-1360,800),product(t,noise(t,pos,2.8,5,.64,-1220,1140),.84,-990,991),-785,892)
        wet=mapv(t,tide,.89,1.56,1,0,-498,810)
        wire(t,p,'Base Color',mix(t,wet,c,(.022,.025,.016),-190,398))
        wire(t,p,'Roughness',mapv(t,tide,.86,1.74,.18,.7,-187,796))
    p=Parts('Mole')
    for x,y,w,h in [(-26.6,43,31,2.32),(-4.2,44,13.88,2.32),(4.6,21,17.8,2.32)]:
        p.block(far,(x,y,-1),(w,5,2*h+2))
        p.block(distant,(x,y-2.11,h+.087),(w,.9,.206))
        p.block(far,(x,y+1.,h+.32),(w,1.48,.65))
        for j in range(int(w/2)):
            p.block(metal,(x-w*.5+1.5+j*2,y-2.505,h/2),(.021,.04,h+.01))
        for j in range(int(w/5)):
            p.block(metal,(x-w*.5+.52+j*5,y-1.91,h+.245),(.39,.4,.4))
    for x,y in [(-41.25,42.3),(-10.7,43.3),(-3.86,20.4)]:
        p.beam(metal,(x,y,2),(x,y,4.14),.07);p.beam(white,(x,y,3.12),(x,y,3.6),.081)
        p.beam(orange,(x,y,4.04),(x,y,4.28),.11)
    p.build(.022)
    if final:surround(ctx['sea'])
    else:box('Offing',(0,0,-.71),(300,300,.27),ctx['sea'])
    if not isA:return
    col=group('04 | East pier')
    stone=mat('Ashlar | intertidal',(.278,.247,.209))
    cap=mat('Wave wall | sandstone',(.38,.341,.282))
    deck=mat('Apron | wet',(.182,.175,.151),.234)
    seam=mat('Bed joint',(.042,.039,.033))
    if final:
        concrete(stone);concrete(cap)
        aged(deck,(.071,.069,.06),(.317,.291,.233),1.01,.31,.014)
        t,bs=shader(deck)
        wire(t,bs,'Roughness',mapv(t,noise(t,geo(t)[0],.82,6,.711,-1233,750),.36,.63,.066,.438,-427,740))
    p=Parts('Stretcher bond')
    p.block(seam,(-28.043,3.2,-.47),(60.006,6.32,7.075))
    for i in range(7):
        h=.677;z=3.04-(i+.5)*h
        for j in range(32):
            x=2-.93-(i%2)*.845-j*1.86
            p.block(stone,(x,.197+rng.uniform(-.009,.009),z),(1.853,.401,h-.009))
        a=.407
        while a<6.39:
            length=min(6.4-a,rng.uniform(1.21,1.79))
            if 6.4-a-length<.52:length=6.4-a
            p.block(stone,(1.766+rng.uniform(-.01,.01),a+length/2,z),(.468,length-.008,h-.009));a+=length
        p.block(stone,(-28,6.21,z),(59.35,.374,h-.009))
    p.build(.014)
    # Corner quoin continues the alternating courses to the outer face.
    p=Parts('Quoins and coping')
    for i in [1,3,5]:
        p.block(stone,(1.579,.196,3.04-(i+.5)*.677),(.842,.404,.668))
    for i in range(30):
        p.block(cap,(.98-i*2.04,.269,3.17),(2.032,.58,.265))
        p.block(cap,(.98-i*2.04,6.127,3.17),(2.032,.55,.265))
    for i in range(3):p.block(cap,(1.706,1.442+i*1.764,3.17),(.59,1.759,.265))
    for i in range(21):
        for j in range(2):p.block(deck,(-.05-2.92*i,1.887+2.645*j,3.158),(2.916,2.639,.277))
    p.build(.012)
    # Sloping toe to the crest. Same height and extent as the second collision solid.
    for j in range(22):
        x=-.65-j*2.62
        vs=[(x+u,y,z) for u in [-2.614,0] for y,z in [(-.049,3.25),(.952,3.25),(.777,3.90),(.021,3.90)]]
        me=b.data.meshes.new('Parapet')
        me.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)])
        me.materials.append(cap);o=b.data.objects.new('Parapet',me);col.objects.link(o)
        bevel=o.modifiers.new('Rounded arris','BEVEL');bevel.width=.023;bevel.segments=3
    col=group('05 | Berth fittings')
    p=Parts('Moorings')
    for x,y in [(1.224,.658),(1.227,5.763),(-2.46,1.33),(-7.33,1.33),(-12.1,1.33),(-16.91,1.33)]:
        for z,l,r,m in [(3.29,.062,.29,metal),(3.35,.057,.199,brass),(3.4,.26,.13,metal),(3.624,.089,.207,metal)]:
            p.beam(m,(x,y,z),(x,y,z+l),r,24)
        for i in range(6):
            u=x+.232*sin(i*pi/3);v=y+.232*cos(i*pi/3)
            p.beam(brass,(u,v,3.34),(u,v,3.382),.032,6)
    for y in [.73,3.59,5.85]:
        p.beam(black,(2.216,y,.035),(2.216,y,3.041),.193,28)
        p.beam(metal,(2.215,y,3.027),(2.215,y,3.044),.082,16)
        for z in (.15,2.938):
            p.beam(black,(2.211,y,z),(2.211,y,z+.048),.201,28)
        for i in [-1,1]:
            p.beam(metal,(2.22,y,3.045),(2.03,y+i*.1,3.343),.021)
            p.beam(metal,(2.03,y+i*.1,3.343),(1.864,y+i*.15,3.311),.021)
    for y in [2.04,2.58]:
        p.beam(metal,(2.236,y,-.68),(2.236,y,3.61),.033,12)
        p.beam(metal,(1.76,y,3.28),(1.76,y,3.61),.033,12)
        for j in range(12):
            def grip(i):return (1.998+.238*cos(i*pi/12),y,3.61+.238*sin(i*pi/12))
            p.beam(metal,grip(j),grip(j+1),.033,12)
        for z in (.37,1.57,2.78):p.beam(metal,(2,y,z),(2.236,y,z),.029)
    for j in range(14):p.beam(brass,(2.24,2.04,3.16-.282*j),(2.24,2.58,3.16-.282*j),.022)
    for j in range(8):
        x=.038-j*1.95
        p.beam(metal,(x,6.04,3.29),(x,6.04,4.27),.024)
        if j and j!=4:
            for z in (3.69,4.26):p.beam(metal,(x,6.04,z),(x+1.95,6.04,z),.021)
    p.build(.006)
    x,y=.342,4.051
    p=Parts('Port hand beacon')
    for z,h,r,m in [(3.28,.053,.364,metal),(3.33,.143,.24,orange),(3.46,.558,.164,orange),(4.01,.661,.144,white),(4.66,.595,.144,orange),(5.245,.112,.262,orange),(5.351,.063,.398,orange),(5.415,.148,.099,metal),(5.55,.24,.091,glass),(5.79,.058,.122,metal),(5.848,.075,.058,metal)]:
        p.beam(m,(x,y,z),(x,y,z+h),r,32)
    for i in range(8):
        co,si=cos(i*pi/4),sin(i*pi/4)
        p.beam(orange,(x+.302*co,y+.302*si,3.354),(x+.145*co,y+.145*si,3.827),.027)
        p.beam(orange,(x+.37*co,y+.37*si,5.39),(x+.37*co,y+.37*si,5.768),.013)
    p.build(.005)
    for z in [5.75,5.55]:
        b.ops.mesh.primitive_torus_add(major_radius=.37,minor_radius=.012,major_segments=48,minor_segments=8,location=(x,y,z))
        move(b.context.object,'Lantern | guard',orange)
