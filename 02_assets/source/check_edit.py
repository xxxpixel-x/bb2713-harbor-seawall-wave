"""Compare 16-bit code values with FFmpeg raw RGB decode."""
import numpy as np,sys,subprocess
from pathlib import Path
ff,source,out,*frames=sys.argv[1:]
def decode(path):
    data=subprocess.check_output([ff,'-v','error','-i',str(path),'-pix_fmt','rgb48le','-f','rawvideo','-'])
    return np.frombuffer(data,'<u2').reshape(1080,1920,3).astype('i')
for f in frames:
    name='%04d.png'%int(f)
    v=np.abs(decode(Path(source)/name)-decode(Path(out)/name))
    print('RGB48',name,'max',v.max(axis=(0,1)).tolist(),'mean',float(v.mean()),'samples',v.size)
    assert v.max()<=1
