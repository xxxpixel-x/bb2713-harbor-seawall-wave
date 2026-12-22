"""Optional lossless preparation of finalized physical caches. Standard ZIP method 14, Python lzma."""
from pathlib import Path
import sys,hashlib,time,zipfile,shutil,json,concurrent.futures
root,out=map(lambda x:Path(x).resolve(),sys.argv[1:3])
assert root.name=='BB2713_HarborSeawall_WaveHit'
out.mkdir(exist_ok=True,parents=True)
limit=int(1.85*2**30)
def digest(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
paths=[p for p in sorted((root/'03_cache').rglob('*')) if p.is_file() and p.suffix in {'.vdb','.gz','.uni'}]
assert len(paths)==3842
free=shutil.disk_usage(out).free
print('CACHE ZIP START',len(paths),'free_GiB',round(free/2**30,3),flush=True)
assert free>15*2**30+sum(p.stat().st_size for p in paths)*3
groups=[[]];used=0
for p in paths:
    bound=int(p.stat().st_size*1.016)+2500
    if used+bound>limit:
        groups.append([]);used=0
    assert bound<limit
    groups[-1].append(p);used+=bound
t=time.monotonic()
def compress(task):
    i,batch=task
    p=out/('BB2713_v1_%02d.zip'%i)
    index=p.with_suffix('.json')
    todo=[(q.relative_to(root).as_posix(),digest(q)) for q in batch]
    if p.exists():
        meta=json.loads(index.read_text(encoding='utf8'))
        assert meta['hash']==digest(p) and meta['paths']==dict(todo)
        return meta
    tmp=p.with_suffix('.part')
    with zipfile.ZipFile(tmp,'w',allowZip64=False,compression=zipfile.ZIP_LZMA) as h:
        for j,q in enumerate(batch,1):
            h.write(q,q.relative_to(root.parent).as_posix())
            if j%60==0:print('PROGRESS',i,j,len(batch),round(time.monotonic()-t,2),flush=True)
    assert tmp.stat().st_size<=limit
    meta={'name':p.name,'paths':dict(todo),'hash':digest(tmp),'bytes':tmp.stat().st_size}
    index.write_text(json.dumps(meta),encoding='utf8')
    tmp.replace(p)
    print('CACHE ZIP',i,len(batch),meta['bytes'],round(time.monotonic()-t,2),flush=True)
    return meta
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    meta=list(pool.map(compress,enumerate(groups,1)))
(out/'cache.json').write_text(json.dumps(meta),encoding='utf8')
print('CACHE ZIP DONE',len(meta),sum(a['bytes'] for a in meta),round(time.monotonic()-t,2),flush=True)
