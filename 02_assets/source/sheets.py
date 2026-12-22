"""Original stroke glyphs and annotations on review copies only. No fonts to install."""
from PIL import Image,ImageDraw
from pathlib import Path
from math import sin,cos,pi
import sys,json
root,control,work=map(Path,sys.argv[1:4])
preview=root/'08_preview';preview.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
master=root/'04_render'/'shot_01'
dark='#0e1d25';faint='#8ca9b6';paper='#eaf2f1';gold='#ffba67';blue='#60d4d6'
# Each pair is an x,y point on a six by eight drafting grid.
glyphs={'A':'08126068 1525','B':'08005061635203 535465675808','C':'6150100107185867','D':'08004061674808',
'E':'60000868 0434','F':'080060 0444','G':'61501001071858676434','H':'0008 6068 0464','I':'1050 3038 1858','J':'10606758180705',
'K':'0008 600468','L':'000868','M':'0800346068','N':'08006860','O':'105061675818070110','P':'08005061635404',
'Q':'105061675818070110 4568','R':'08005061635404 3468','S':'615010010314546567581807','T':'0060 3038','U':'000718586760',
'V':'003860','W':'00071634566760','X':'0068 0860','Y':'003460 3438','Z':'00600868','0':'105061675818070110 1662','1':'123038 1858',
'2':'011050616354056568','3':'005061635434 5465675808','4':'5058 400565','5':'600004546567581807','6':'605021010718586765541404',
'7':'006018','8':'105061635414030110 1405071858676554','9':'085867611001031464','/':'0860','-':'1464','.':'3738','+':'1464 3236','|':'3038'}
glyphs.update(A='080220406268 0565',B='08005061635404 5465675808',W='0018355860',**{'2':'01105061630868','6':'6150100107185867655404'})
def text(draw,x,y,words,h=20,fill=paper):
    step=h/8
    for letter in words:
        for segment in glyphs.get(letter,'').split():
            points=[(round(x+int(a)*step),round(y+int(b)*step)) for a,b in zip(segment[::2],segment[1::2])]
            draw.line(points,fill=fill,width=max(1,round(h*.125)),joint='curve')
        x+=step*(5 if letter==' ' else 9)
def label(w,h,items):
    img=Image.new('RGB',(w*3,h*3),dark);d=ImageDraw.Draw(img)
    for x,y,words,k,c in items:text(d,x*3,y*3,words,k*3,c)
    return img.resize((w,h),Image.Resampling.LANCZOS)
def frame(side,num,width):
    with Image.open((master if side=='A' else control)/('%04d.png'%num)) as im:
        return im.convert('RGB').resize((width,width*9//16),Image.Resampling.LANCZOS)
def header(w,title):
    return label(w,86,[(28,29,'BB2713',25,gold),(236,29,title,25,paper),(w-428,33,'24 FPS    /    16.000 S',18,faint)])
def panels():
    label(1920,60,[(28,19,'A    /    QUAY IN PLACE',21,gold),(989,19,'B    /    QUAY REMOVED',21,blue)]).save(work/'labels.png')
def mosaic(nums,ncol,width,filename,title):
    h=width*9//16;w=width*ncol
    img=Image.new('RGB',(w,86+len(nums)//ncol*(h+51)),dark)
    img.paste(header(w,title),(0,0))
    for i,f in enumerate(nums):
        x=i%ncol*width;y=86+i//ncol*(h+51)
        img.paste(frame('A',f,width),(x,y))
        stage='APPROACH' if f<=65 else 'IMPACT' if f<=109 else 'RUNUP' if f<=165 else 'FALLBACK' if f<=239 else 'RETURN FLOW'
        img.paste(label(width,51,[(18,16,'F%04d'%f,18,gold),(153,16,stage,18,paper),(width-160,18,'%05.2f S'%((f-1)/24),15,faint)]),(x,y+h))
    img.save(preview/filename,quality=96,subsampling=0)
def compare():
    w=960;h=540
    events=[(77,'IMPACT'),(151,'RUNUP'),(207,'FALLBACK'),(321,'RETURN FLOW')]
    img=Image.new('RGB',(1920,86+len(events)*(h+57)),dark)
    img.paste(header(1920,'SAME FRAME   /   INCIDENT DIRECTION'),(0,0))
    d=ImageDraw.Draw(img)
    for i,(f,name) in enumerate(events):
        y=86+i*(h+57)
        for x,side,role,c in [(0,'A','QUAY',gold),(w,'B','NO QUAY',blue)]:
            img.paste(label(w,57,[(21,18,side+'  /  '+role,20,c),(405,18,'F%04d'%f,20,paper),(594,18,name,20,paper)]),(x,y))
            img.paste(frame(side,f,960),(x,y+57))
            # The projected incident +Y axis points up and right from the foreground.
            a=(x+86,y+557);b=(x+188,y+501)
            for colour,k in [(dark,9),(gold,5)]:
                d.line((a,b),fill=colour,width=k)
                d.line([(b[0]-28,b[1]+1),b,(b[0]-15,b[1]+24)],fill=colour,width=k)
            img.paste(label(105,28,[(9,7,'+Y IN',14,gold)]),(x+46,y+563))
    img.save(preview/'AB_same_frame.jpg',quality=96,subsampling=0)
def trajectories():
    rec=json.loads((preview/'causal_ab_metrics.json').read_text(encoding='utf8'))['A']
    img=Image.new('RGB',(1760,1190),dark);d=ImageDraw.Draw(img)
    img.paste(header(1760,'FOAM   /   PLAN VIEW'),(0,0))
    def p(x,y):return (round(804+68*x),round(630-64*y))
    for j in range(-10,9):d.line([p(j,-8),p(j,8)],fill='#1a3641',width=1)
    for j in range(-8,9):d.line([p(-10,j),p(8,j)],fill='#1a3641',width=1)
    d.rectangle([p(-10,6.4),p(2,0)],fill='#465357',outline='#9aa8a8',width=3)
    d.rectangle([p(-10,.93),p(-.65,0)],fill='#717879')
    text(d,191,286,'QUAY A',24,paper)
    text(d,191,349,'TIP   X +2 M   /   Y 0 M',15,faint)
    for i,(kind,col) in enumerate([('return',gold),('corner',blue)]):
        t=next(a for a in rec['tracks'] if a['kind']==kind and (kind!='corner' or a['start'][0]<2 and a['start'][1]<0))
        points=[p(*t['start'][:2])]+[p(*row[1:3]) for row in t['path']]
        d.line(points,fill=col,width=5,joint='curve')
        for x,y in points[::12]:d.ellipse((x-5,y-5,x+5,y+5),fill=paper)
        for j in [0,-1]:
            x,y=points[j];d.ellipse((x-8,y-8,x+8,y+8),fill=col)
            text(d,x-92 if i==1 and j==0 else x+13,y-20,'F%04d'%[t['first'],t['last']][j],14,paper)
        y=267+i*290
        text(d,1393,y,kind.upper(),22,col);text(d,1393,y+63,'%.2f M'%t['distance_m'],20,paper)
        text(d,1393,y+120,'COS %.5f'%t['cos_mean'],17,faint)
    text(d,1393,956,'+Y   INBOUND',18,paper);text(d,1393,1016,'GRID   1 M',16,faint)
    text(d,1393,1068,'DOT   12 FRAMES',16,faint)
    img.save(preview/'foam_tracks.png')
panels()
if __name__=='__main__' and 'labels' not in sys.argv[4:]:
    mosaic([1,192,384],3,960,'first_middle_last.jpg','FIRST   /   MIDDLE   /   LAST')
    mosaic([1,38,58,77,100,119,138,151,170,192,207,236,277,321,384],3,768,'contact_15.jpg','SHOT 01   /   CONTACT SHEET')
    compare();trajectories()
