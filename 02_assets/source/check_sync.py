"""Compare every encoded A/B panel to unlabelled source frames at equal display scale."""
from pathlib import Path
import numpy as np,sys,subprocess as sp
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ff,root,control=sys.argv[1:4]
root=Path(root)
def readpair(f):
    pair=[]
    for path in (root/'04_render/shot_01',Path(control)):
        with Image.open(path/('%04d.png'%f)) as im:
            pair.append(np.array(im.convert('RGB').resize((320,180),Image.Resampling.LANCZOS),dtype='f'))
    return np.stack(pair)
p=sp.Popen([ff,'-nostdin','-loglevel','error','-i',str(root/'08_preview/BB2713_AB_Continuous.mp4'),'-vf',
    'crop=1920:540:0:60,scale=640:180:flags=lanczos:in_range=tv:in_color_matrix=bt709:out_range=full,format=rgb24',
    '-f','rawvideo','-'],stdout=sp.PIPE)
def diff(x,y):return np.abs(x-y).mean(axis=(1,2,3))
errors=[];back=[];forward=[]
with ThreadPoolExecutor(5) as pool:
    for f,ref in enumerate(pool.map(readpair,range(1,385)),1):
        raw=p.stdout.read(640*180*3)
        decoded=np.stack(np.split(np.frombuffer(raw,'u1').reshape(180,640,3),2,axis=1))
        errors.append(diff(ref,decoded))
        if f>1:
            back.append(diff(prev_ref,decoded));forward.append(diff(ref,prev_decoded))
        prev_ref=ref;prev_decoded=decoded
assert p.stdout.read(1)==b'' and p.wait()==0
for i,g in enumerate('AB'):
    e=np.asarray(errors)[:,i]
    strict=(np.asarray(back)[:,i]>e[1:]).sum()+(np.asarray(forward)[:,i]>e[:-1]).sum()
    print('PANEL',g,'frames',len(e),'mean_MAE',round(float(e.mean()),5),'worst_MAE',round(float(e.max()),5),'better_than_neighbors',int(strict),'of',2*(len(e)-1))
    assert e.max()<5 and strict==766

