"""Python 3.10+ standard library only. Run next to the downloaded release assets."""
import argparse,hashlib,json,os,sys,time,zipfile,shutil,stat
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path,PurePosixPath
def require(ok,msg):
    if not ok:raise SystemExit('FAILED '+msg)
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as fd:
        for chunk in iter(lambda:fd.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def safe(name):
    p=PurePosixPath(name)
    require(not p.is_absolute() and '..' not in p.parts and str(p)==name and ':' not in name and '\\' not in name and all(i.rstrip('. ')==i for i in p.parts),'unsafe path')
    return p
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--jobs',type=int,choices=range(1,9),default=min(os.cpu_count() or 1,4),help='Parallel ZIP readers, default up to four')
    opts=parser.add_mutually_exclusive_group(required=True)
    opts.add_argument('--verify-only',action='store_true')
    opts.add_argument('--dest',type=Path,help='New empty parent directory')
    a=parser.parse_args();start=time.monotonic();src=a.source.resolve()
    sums={}
    for line in (src/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        sha,name=line.split('  ',1);safe(name)
        require(name not in sums and len(sha)==64,'duplicate checksum')
        sums[name]=sha
    for name in ['release.json','manifest.json','restore.py']:
        require(name in sums and digest(src/name)==sums[name],'metadata '+name)
    index=json.loads((src/'release.json').read_text(encoding='utf8'))
    root=index['root'];safe(root)
    require(root=='BB2713_HarborSeawall_WaveHit','root')
    rows=json.loads((src/'manifest.json').read_text(encoding='utf8'))['files']
    items={r['path']:r for r in rows}
    require(len(items)==len(rows) and 'manifest.json' not in items,'duplicate manifest paths')
    names=[r['name'] for r in index['assets']]
    require(len(set(names))==len(names) and set(names)|{'release.json'}==set(sums),'asset list')
    require(sum(r['type']=='zip' for r in index['assets'])==index['volumes'],'volume count')
    items['manifest.json']=dict(bytes=(src/'manifest.json').stat().st_size,sha256=sums['manifest.json'])
    for rel in items:safe(rel)
    require(len({k.casefold() for k in items})==len(items),'case collision')
    for r in index['assets']:
        name=r['name'];safe(name);file=src/name
        if r['type']=='standalone' and not file.exists():continue
        require(file.exists() and file.stat().st_size==r['bytes'] and digest(file)==sums.get(name)==r['sha256'],'asset '+name)
        print('SHA256 OK',name,r['bytes'],flush=True)
    # Check complete membership before making a directory or launching parallel work.
    zips=[src/r['name'] for r in index['assets'] if r['type']=='zip']
    seen=set();size=0;parts=len(zips)
    for path in zips:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                rel=str(safe(info.filename).relative_to(root))
                require(rel in items and rel not in seen and not info.is_dir() and info.file_size==items[rel]['bytes'],'member '+rel)
                seen.add(rel);size+=info.file_size
    require(seen==set(items),'incomplete set')
    dest=None
    def regular_folder(path):
        st=path.lstat()
        require(stat.S_ISDIR(st.st_mode) and not (getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400)),'link or reparse point in output tree')
    if a.dest:
        parent=a.dest.resolve()
        require(not parent.exists() or (parent.is_dir() and not any(parent.iterdir())),'destination is not empty')
        parent.mkdir(parents=True,exist_ok=True)
        require(shutil.disk_usage(parent).free>size,'insufficient space')
        parent=parent.resolve(strict=True)
        dest=parent/root;dest.mkdir(exist_ok=False)
        regular_folder(dest)
        require(dest.resolve(strict=True)==dest,'unexpected destination')
        # Create and check the exact directories once, before workers start.
        # Avoid resolving a not-yet-existing file via Windows path fallback.
        children=set()
        for name in seen:
            target=dest/name
            require(target.is_relative_to(dest) and target!=dest,'outside destination '+name)
            children.update(q for q in target.parents if q!=dest and q.is_relative_to(dest))
        for folder in sorted(children,key=lambda q:(len(q.parts),str(q))):
            regular_folder(folder.parent)
            folder.mkdir(exist_ok=False)
            regular_folder(folder)
            require(folder.resolve(strict=True)==folder,'unexpected output folder '+folder.name)
        print('DIRECTORIES OK',len(children)+1,flush=True)
    def verify_members(path):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                rel=str(safe(info.filename).relative_to(root))
                require(rel in items and info.file_size==items[rel]['bytes'],'member '+rel)
                if dest:
                    target=dest/rel
                    require(target.is_relative_to(dest) and target!=dest,'outside destination '+rel)
                    for folder in target.parents:
                        regular_folder(folder)
                        if folder==dest:break
                    with archive.open(info) as source,target.open('xb') as fp:
                        for chunk in iter(lambda:source.read(2**20),b''):fp.write(chunk)
                    require(target.stat().st_size==info.file_size and digest(target)==items[rel]['sha256'],'restored '+rel)
                else:
                    h=hashlib.sha256()
                    with archive.open(info) as source:
                        for chunk in iter(lambda:source.read(2**20),b''):h.update(chunk)
                    require(h.hexdigest()==items[rel]['sha256'],'member '+rel)
            return path.name,len(archive.infolist())
    checked=0
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        for name,count in pool.map(verify_members,zips):
            checked+=count
            print('MEMBERS OK',name,count,flush=True)
    require(checked==len(seen),'incomplete verification')
    print('RESTORED' if dest else 'VERIFIED',root,'parts',parts,'files',len(seen),'bytes',size,'sha256_mismatches 0','seconds',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':main()
