"""Batch runner. Never overwrite a valid completed frame. Requeue incomplete frames."""
import time,sys,subprocess,struct,zlib,shutil,re,os,csv
from pathlib import Path
bl,root,side,output,logs=sys.argv[1:6]
root=Path(root).resolve();dest=Path(output).resolve();logs=Path(logs).resolve()
script=Path(__file__).with_name('render.py').resolve()
blend=root/'01_project'/('BB2713_harbor_seawall_'+side+'.blend')
mode='master' if side=='A' else 'control'
dest.mkdir(exist_ok=True,parents=True);logs.mkdir(exist_ok=True,parents=True)
def ok(file):
    if not file.exists():return False
    d=file.read_bytes()
    if len(d)<10000 or d[:8]!=b'\x89PNG\r\n\x1a\n':return False
    if struct.unpack_from('>IIBB',d,16)!=((1920,1080,16,2) if side=='A' else (960,540,8,2)):return False
    i=8
    while i+12<=len(d):
        n,k=struct.unpack_from('>I4s',d,i);j=i+12+n
        if j>len(d) or k in (b'tEXt',b'iTXt',b'zTXt',b'eXIf'):return False
        if zlib.crc32(d[i+4:j-4])&0xffffffff!=struct.unpack_from('>I',d,j-4)[0]:return False
        i=j
    return i==len(d) and k==b'IEND'
def inspect():
    missing=[]
    for f in range(1,385):
        p=dest/('%04d.png'%f)
        if not ok(p):
            missing.append(f)
            if p.exists():
                backup=logs/('invalid_%s_%04d_%d.png'%(side,f,time.time_ns()))
                p.rename(backup)
    return missing
key=logs/('sequence_'+side+'.sha256')
import hashlib
fingerprint=hashlib.sha256(blend.read_bytes()+script.read_bytes()).hexdigest()
if key.exists():assert key.read_text().strip()==fingerprint,'Different scene or render code'
else:
    assert not list(dest.glob('*.png')) and not list(logs.glob('render_'+side+'_*.txt')),'Start in clean folders'
    key.write_text(fingerprint+'\n')
print('SOURCE',side,fingerprint,flush=True)
t=time.time();missing=inspect()
for attempt in range(3):
    if not missing:break
    assert shutil.disk_usage(dest).free>15*2**30
    log=logs/('render_%s_%d.txt'%(side,int(time.time())))
    print('START',side,attempt,log.name,'remaining',len(missing),time.ctime(),flush=True)
    with log.open('wb') as h:
        proc=subprocess.run([bl,'-b','-t','12','--factory-startup','--disable-autoexec',str(blend),'--python-exit-code','11','-P',str(script),'--',mode,str(dest),'all'],stdout=h,stderr=subprocess.STDOUT)
    missing=inspect()
    print('CHECK',side,proc.returncode,len(missing),missing[:6],flush=True)
    if proc.returncode and len(missing)==384:break
assert not missing,missing[:10]
timings={}
for log in sorted(logs.glob('render_'+side+'_*.txt')):
    with log.open(encoding='utf8',errors='replace') as f:
        for line in f:
            if line.startswith('FRAME '+side+' '):
                _,_,frame,seconds,nbytes,*_=line.split()
                timings[int(frame)]=(float(seconds),int(nbytes))
assert set(timings)==set(range(1,385))
assert all(row[1]==(dest/('%04d.png'%f)).stat().st_size for f,row in timings.items())
with (logs/('frames_'+side+'.csv')).open('w',newline='') as h:
    w=csv.writer(h);w.writerow(['frame','elapsed_seconds','png_bytes'])
    for k in sorted(timings):w.writerow([k,*timings[k]])
print('COMPLETE',side,'frames',384,'timings',len(timings),'seconds',round(time.time()-t,3),'bytes',sum((dest/('%04d.png'%f)).stat().st_size for f in range(1,385)),time.ctime(),flush=True)
