import numpy as np,sys,subprocess as sp
from pathlib import Path
ff=sys.argv[1]
d=Path('work/storm/v3')
def img(f,g):
    return np.frombuffer(sp.check_output([ff,'-loglevel','error','-i',str(d/('B'+str(g))/('%04d.png'%f)),'-f','rawvideo','-pix_fmt','rgb48le','-']),'<u2').reshape(1080,1920,3).astype('f')/257
for f in (384,317):
    groups=[g for g in (32,64,256) if (d/('B'+str(g))/('%04d.png'%f)).exists()]
    ref=img(f,groups[-1])
    for g in groups[:-1]:
        test=img(f,g)
        diff=ref-test
        luma=diff.mean(2)
        print('DIFF',f,g,groups[-1],'mae',np.abs(diff).mean(),'peak_darkening',luma.max(),'over_8',np.count_nonzero(luma>8),'over_20',np.count_nonzero(luma>20),'near_black_new',np.count_nonzero((ref.mean(2)>30)&(test.mean(2)<10)),'where',np.unravel_index(luma.argmax(),luma.shape))
