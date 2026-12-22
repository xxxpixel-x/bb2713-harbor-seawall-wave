"""Build independent ZIPs from an inventoried tree. Requires an empty output folder."""
from pathlib import Path
import time,sys,hashlib,shutil,json,zipfile,concurrent.futures as cf
root,dest,git=map(lambda x:Path(x).resolve(),sys.argv[1:4])
tot=2**30;limit=int(1.85*tot)
assert root.name=='BB2713_HarborSeawall_WaveHit'
for d in [dest,git]:
    d.mkdir(exist_ok=True,parents=True);assert not any(d.iterdir())
def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def asset(p,kind):return dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p),type=kind)
items=json.loads((root/'manifest.json').read_text(encoding='utf8'))['files']
paths=[root/r['path'] for r in items]+[root/'manifest.json']
by_name={r['path']:r['sha256'] for r in items}
assert sha(Path(__file__).with_name('restore.py'))==by_name['02_assets/source/restore.py']
assert set(paths)=={p for p in root.rglob('*') if p.is_file()}
space=shutil.disk_usage(dest).free/tot
print('PACK START','free_GiB',round(space,3),flush=True)
assert space>15+sum(p.stat().st_size for p in paths)*2.1/tot
prepared=[]
archived=set()
if len(sys.argv)>4:
    # Reuse cache volumes only after checking each input hash against the full fresh inventory.
    work=Path(sys.argv[4]).resolve()
    hashes={item['path']:item['sha256'] for item in items}
    for i,meta in enumerate(json.loads((work/'cache.json').read_text(encoding='utf8')),1):
        assert meta['name']=='BB2713_v1_%02d.zip'%i and meta['bytes']<=limit
        z=work/meta['name']
        assert all(k.startswith('03_cache/') and k not in archived and hashes[k]==v for k,v in meta['paths'].items())
        with zipfile.ZipFile(z,'r') as h:
            assert h.namelist()==[root.name+'/'+k for k in meta['paths']]
        q=dest/z.name
        shutil.copyfile(z,q)
        item=asset(q,'zip')
        assert item['sha256']==meta['hash'] and item['bytes']==meta['bytes']
        prepared.append(item)
        archived.update(meta['paths'])
        print('CACHED',i,len(meta['paths']),item['bytes'],item['sha256'],flush=True)
groups=[[]];used=0
for p in paths:
    if p.relative_to(root).as_posix() in archived:continue
    bound=int(p.stat().st_size*1.003)+1500
    if used+bound>limit:
        groups.append([]);used=0
    assert bound<limit
    groups[-1].append(p);used+=bound
def pack(pair):
    i,batch=pair
    final=dest/('BB2713_v1_%02d.zip'%i)
    tmp=final.with_suffix('.part')
    start=time.time()
    with zipfile.ZipFile(tmp,'x',allowZip64=False) as h:
        for path in batch:
            method=zipfile.ZIP_DEFLATED if path.suffix in ('.vdb','.gz','.csv','.json','.md','.py') else zipfile.ZIP_STORED
            h.write(path,path.relative_to(root.parent).as_posix(),compress_type=method,compresslevel=4 if method==zipfile.ZIP_DEFLATED else None)
    assert tmp.stat().st_size<=limit
    tmp.replace(final)
    result=asset(final,'zip')
    print('ZIP',i,len(batch),result['bytes'],result['sha256'],round(time.time()-start,2),flush=True)
    return result
with cf.ThreadPoolExecutor(6) as pool:assets=prepared+list(pool.map(pack,enumerate(groups,len(prepared)+1)))
count=len(prepared)+len(groups)
for p in [root/'07_output'/'BB2713_final_16s_24fps.mp4',root/'08_preview'/'BB2713_AB_Continuous.mp4',root/'manifest.json',Path(__file__).with_name('restore.py')]:
    q=dest/p.name;shutil.copyfile(p,q)
    a=asset(q,'standalone' if p.suffix=='.mp4' else 'metadata')
    assert a['bytes']<1.9*tot
    if p.suffix=='.mp4':assert a['sha256']==by_name[p.relative_to(root).as_posix()]
    if p.suffix=='.py':assert a['sha256']==by_name['02_assets/source/restore.py']
    assets.append(a)
index=dest/'release.json'
index.write_text(json.dumps(dict(root=root.name,version='1.0',assets=assets,zip_limit_bytes=limit,volumes=count,duration_seconds='16.000',requires='Python 3.10+ standard library including lzma. Keep the ZIPs, SHA256SUMS, release.json, manifest.json and restore.py together. Standalone MP4s duplicate packaged files.'),ensure_ascii=False,indent=2),encoding='utf8')
sums=dest/'SHA256SUMS'
sums.write_text(''.join(r['sha256']+'  '+r['name']+'\n' for r in assets+[asset(index,'metadata')]),encoding='utf8',newline='\n')
for p in paths:
    rel=p.relative_to(root)
    if len(rel.parts)==1 or rel.parts[0] in ['01_project','02_assets','05_edit','06_audio'] or (rel.parts[0]=='08_preview' and p.name!='BB2713_AB_Continuous.mp4') or (rel.parts[0] in ['03_cache','07_output'] and p.suffix in ['.md','.csv','.json','.txt']):
        assert p.stat().st_size<100*2**20
        target=git/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
for name in ['SHA256SUMS','restore.py','release.json']:shutil.copyfile(dest/name,git/name)
(git/'.gitattributes').write_bytes(b'* -text\n')
schedule=['# BB2713 · Release asset schedule','','The Git tree contains editable projects, scripts and review material. Restore the complete tree before opening the projects. Both independent solves and the RGB48 sequence are in the archives. Use Python with lzma support for ZIP method 14.','','| Asset | Bytes | SHA-256 |','|---|---:|---|']
for r in assets+[asset(index,'metadata'),asset(sums,'metadata')]:schedule.append('| '+r['name']+' | '+str(r['bytes'])+' | '+r['sha256']+' |')
(git/'FILE_SCHEDULE.md').write_text('\n'.join(schedule)+'\n',encoding='utf8')
(git/'README.md').write_text('# BB2713 · Harbour seawall\n\n16.000 s · 384 frames · 24 fps · silent · Blender 4.2.23 LTS\n\nDownload the ZIPs and four metadata files listed in FILE_SCHEDULE.md into one folder. Use Python 3.10 or newer.\n\n```sh\npython restore.py --verify-only\npython restore.py --dest restored\n```\n\nOpen DELIVERY.md in the restored folder. The standalone MP4s are optional.\n',encoding='utf8')
print('PACK DONE',count,'max_zip',max(a['bytes'] for a in assets if a['type']=='zip'),'release_bytes',sum(p.stat().st_size for p in dest.iterdir()),'SHA256SUMS',sha(sums))
