"""Decoded frame checks, with duplicates, stillness and jumps reported for review."""
from pathlib import Path
from PIL import Image
import numpy as np,sys,hashlib,csv,concurrent.futures as cf
root,control=map(Path,sys.argv[1:3])
out=root/'08_preview'/'render_frames.csv'
def read(p):
    with Image.open(p) as im:
        assert im.mode=='RGB'
        shape=im.size
        sig=hashlib.sha256(im.tobytes()).hexdigest()
        data=np.asarray(im.resize((480,270),Image.Resampling.BILINEAR),dtype=np.float32)
    return shape,sig,data
with out.open('w',newline='') as h:
    w=csv.writer(h);w.writerow(['side','frame','decoded_RGB8_sha256','mean_RGB8','std_RGB8','delta_full','delta_quay','delta_right'])
    for side,src in [('A',root/'04_render'/'shot_01'),('B',control)]:
        keys=set();dif=[];prev=None
        paths=sorted(src.glob('*.png'))
        assert [p.name for p in paths]==['%04d.png'%i for i in range(1,385)]
        with cf.ThreadPoolExecutor(5) as pool:
            for i,(size,sig,arr) in enumerate(pool.map(read,paths),1):
                assert size==((1920,1080) if side=='A' else (960,540))
                assert sig not in keys and arr.std()>5
                keys.add(sig)
                delta=np.abs(arr-prev) if prev is not None else np.zeros_like(arr)
                step=[float(delta.mean()),float(delta[82:250,65:291].mean()),float(delta[154:,302:].mean())]
                if prev is not None:dif.append(step)
                w.writerow([side,i,sig,float(arr.mean()),float(arr.std()),*step])
                prev=arr
        a=np.array(dif)
        print('DECODED',side,len(keys),'unique','min_delta',a.min(0).round(3).tolist(),'max_delta',a.max(0).round(3).tolist(),'max_at',(2+a.argmax(0)).tolist(),'late_right',round(float(a[240:,2].mean()),3),flush=True)
