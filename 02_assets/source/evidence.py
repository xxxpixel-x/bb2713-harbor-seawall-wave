"""Review figures only. Input: project directory, control directory, temporary directory, optional 'charts'."""
from sheets import *
import csv,math
metrics=json.loads((preview/'causal_ab_metrics.json').read_text(encoding='utf8'))
with (preview/'causal_ab_frames.csv').open() as h:
    rows=list(csv.DictReader(h))
data={j:[i for i in rows if i['group']==j] for j in 'AB'}
def curves():
    w=1920
    img=Image.new('RGB',(w,1310),dark)
    img.paste(header(w,'WAVE RESPONSE   /   384 FRAMES'),(0,0))
    d=ImageDraw.Draw(img)
    rec=metrics['A']
    t=rec['ballistic_tracks'][0]
    def panel(top,name,legend,limit,step,lines,crest=0):
        img.paste(label(1850,52,[(80,11,name,21,paper),*legend]),(0,top))
        def xy(f,v):return (round(125+(f-1)*1680/383),round(top+302-v*238/limit))
        for j in [1,48,96,144,192,240,288,336,384]:
            d.line([xy(j,0),xy(j,limit)],fill='#253b46',width=1)
            x,y=xy(j,0)
            text(d,x-21,y+16,'F%03d'%j,13,faint)
        for u in range(0,limit+1,step):
            d.line([xy(1,u),xy(384,u)],fill='#2b4753',width=1)
            x,y=xy(1,u)
            text(d,35,y-7,str(u),14,faint)
        if crest:
            for f in range(1,382,5):
                d.line([xy(f,crest),xy(f+3,crest)],fill='#c9b3b2',width=2)
            x,y=xy(306,crest)
            text(d,x,y-26,'CROWN 3.90 M',15,paper)
        for pts,c in lines:
            line=[xy(f,v) for f,v in pts]
            d.line(line,fill=c,width=4,joint='curve')
            x,y=xy(*max(pts,key=lambda q:q[1]))
            d.ellipse((x-7,y-7,x+7,y+7),fill=c,outline=paper,width=2)
    ab=[(1050,13,'A   QUAY',18,gold),(1420,13,'B   NO QUAY',18,blue)]
    def values(key):
        return [([(int(a['frame']),float(a[key])) for a in data[g]],c) for g,c in [('B',blue),('A',gold)]]
    panel(112,'IMPACT Z   /   P95   /   M',ab,6,2,values('impact_p95_m'),3.90)
    panel(512,'SPRAY   /   COUNT ABOVE 4.90 M',ab,6000,2000,values('high_spray'))
    panel(912,'CLEAR SPRAY   /   TRACK Z   /   M',[(1050,13,'A   F%04d - F%04d'%(t['path'][0][0],t['path'][-1][0]),18,gold)],15,5,[([(i[0],i[3]) for i in t['path']],gold)],3.90)
    img.save(preview/'impact_curves.png')
def corner():
    # Use pixels exported by Blender and cross-checked against the saved projection matrix.
    t=next(i for i in metrics['A']['tracks'] if i['kind']=='corner' and i['start'][0]<2 and i['start'][1]<0)
    a=t['first'];b=t['last'];assert (a,b)==(205,320)
    coords={a:t['start'],**{q[0]:q[1:4] for q in t['path']}}
    projection=json.loads((preview/'corner_projection.json').read_text(encoding='utf8'))
    assert projection['image_wh']==[1920,1080] and projection['max_reprojection_error_px']<.01
    points={f:(x,y) for f,x,y,r in projection['samples'] if r<11.5}
    assert list(points)==list(coords)==list(range(a,b+1))
    for f,xyz in coords.items():
        u,v,_,q=(sum(i*j for i,j in zip(row,[*xyz,1.])) for row in projection['matrix'])
        assert math.dist((960*(1+u/q),540*(1-v/q)),points[f])<.01
    left=round((min(x for x,y in points.values())+max(x for x,y in points.values()))/2-420)
    left=max(0,min(1080,left))
    top=632
    img=Image.new('RGB',(1920,1310),dark)
    img.paste(header(1920,'A    /    CORNER FOAM TRACK'),(0,0))
    for i,f in enumerate([a,240,280,b]):
        xx=960*(i%2);yy=86+565*(i//2)
        x,y,z=coords[f]
        img.paste(label(960,53,[(25,16,'F%04d'%f,19,gold),(245,17,'X %+.2f M     Y %+.2f M     Z %+.2f M'%(x,y,z),16,paper)]),(xx,yy))
        with Image.open(master/('%04d.png'%f)) as im:
            im=im.convert('RGB').crop((left,top,left+840,top+448)).resize((960,512),Image.Resampling.LANCZOS)
        d=ImageDraw.Draw(im)
        def crop(k):
            u,v=points[k];return (round((u-left)*8/7),round((v-top)*8/7))
        path=[crop(k) for k in range(a,f+1)]
        x,y=path[-1];assert 19<x<941 and 19<y<493
        for c,r,width in [(dark,16,6),(gold,16,3)]:
            if f>a:d.line(path,fill=c,width=width)
            d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=width)
        img.paste(im,(xx,yy+53))
    img.paste(label(1920,94,[(25,33,'PROJECTED CACHE POSITIONS   /   INFERRED TRACK',18,faint),(1250,33,'XY   %.3f M'%t['distance_m'],18,gold),(1580,33,'COS %.5f'%t['cos_mean'],18,blue)]),(0,1216))
    img.save(preview/'corner_closeup.jpg',quality=96,subsampling=0)
curves()
trajectories()
if 'charts' not in sys.argv[4:]:corner()
print('EVIDENCE',len(rows),'samples',flush=True)
