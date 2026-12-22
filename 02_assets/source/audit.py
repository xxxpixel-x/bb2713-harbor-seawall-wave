"""Validate PNG payload, scan files and generate the relative inventory. Use blend_paths.py as well."""
from pathlib import Path
import sys,os,re,concurrent.futures as cf,struct,zlib,hashlib,json,csv,datetime,platform,time
root=Path(sys.argv[1]).resolve()
mode=sys.argv[2]
me=set()
for v in [os.environ.get('USERNAME',''),os.environ.get('USER',''),Path.home().name]:
    if len(v)>3:me.add(v)
for x in Path(sys.executable).parents:
    if x.parent.name.lower()=='users':me.add(x.name)
terms=[v.lower().encode(e) for v in me for e in ('utf-8','utf-16-le')]
creds=re.compile(rb'(?:gh[pousr]_[a-zA-Z0-9]{32,}|github_pat_[A-Za-z0-9_]{32,}|AKIA[A-Z0-9]{16}|sk-[a-zA-Z0-9_-]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer [A-Za-z0-9._-]{24,})')
drive=re.compile(rb'[a-zA-Z]:[\\/][a-zA-Z0-9_. -]{2,}[\\/][a-zA-Z0-9_. -]{2,}')
wide=re.compile(rb'[a-zA-Z]\x00:\x00[\\/]\x00(?:[a-zA-Z0-9_. -]\x00){2,}[\\/]\x00')
fragments=[]
def scan(data,name,strict,base):
    low=data.lower()
    for term in terms:
        assert term not in low,('user',name)
    if b':\\' in data or b':/' in data:
        # Voxel floats can randomly resemble short paths. Also test the actual host roots in both encodings.
        for m in re.finditer(rb':[\\/]',data):
            hit=drive.match(data,max(0,m.start()-1))
            if hit and (strict or len(hit[0])>=18 or (data[hit.end():hit.end()+1]==b'\0' and len(hit[0])>=10)):
                if strict or re.search(rb'\.(?:png|jpg|blend|vdb|mp4|txt|bat|ps1|py|exe|dll|exr|zip)\b',hit[0],re.I) or (hit.start()>0 and data[hit.start()-1]==0 and data[hit.end():hit.end()+1]==b'\0'):
                    raise ValueError(('drive path',name,hit.start()))
                # Numeric payloads can produce non-text matches. Report separately for manual review.
                fragments.append((name,base+hit.start(),len(hit[0])))
            if low[m.end():m.end()+7].startswith((b'users\\',b'users/',b'program',b'windows',b'work sp',b'tools\\',b'tools/',b'codexda')):
                raise ValueError(('host path',name,m.start()))
        if strict:assert not re.search(rb'(?<![a-zA-Z])[A-Za-z]:[\\/]',data),('absolute',name)
    for m in re.finditer(rb':\x00[\\/]\x00',data):
        assert not wide.match(data,max(0,m.start()-2)),('wide path',name)
    if strict:
        assert not creds.search(data),('credential',name)
    else:
        for key in [b'ghp_',b'gho_',b'ghu_',b'ghs_',b'ghr_',b'github_pat_',b'AKIA',b'sk-',b'-----BEGIN ',b'Bearer ']:
            start=data.find(key)
            while start!=-1:
                hit=creds.match(data,start)
                if hit and key==b'AKIA':
                    # Access key IDs have an exact length. Reject a substring of a longer alphanumeric run.
                    if re.search(rb'[A-Z0-9]',data[max(0,start-1):start]+data[hit.end():hit.end()+1]):hit=None
                if hit:raise ValueError(('credential',name,start,len(hit[0])))
                start=data.find(key,start+1)
def png(data,name):
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack_from('>IIBBBBB',data,16)==(1920,1080,16,2,0,0,0),name
    i=8;raw=zlib.decompressobj();count=0
    while i<len(data):
        n,t=struct.unpack_from('>I4s',data,i);j=i+12+n
        assert (zlib.crc32(data[i+4:j-4])&0xffffffff)==struct.unpack_from('>I',data,j-4)[0],name
        assert t not in (b'tEXt',b'iTXt',b'zTXt',b'eXIf'),name
        if t==b'IDAT':count+=len(raw.decompress(data[i+8:j-4]))
        i=j
    assert count==1080*(1+1920*6) and raw.eof and t==b'IEND' and i==len(data),name
purposes={'01_project':'Editable Blender scenes','02_assets':'Asset and generation notes','03_cache':'Physical cache or field reconstruction','04_render':'RGB48 master frame','05_edit':'VSE edit and reconstruction','06_audio':'Silence declaration','07_output':'Master or quality evidence','08_preview':'Review video, contact sheet or measurements'}
def examine(p):
    name=p.relative_to(root).as_posix()
    assert '..' not in Path(name).parts and not p.is_symlink()
    assert 'reference/' not in name and 'ref_0' not in name and not name.endswith('.blend1')
    scan(name.encode('utf8'),name,True,0)
    h=hashlib.sha256();n=0;tail=b''
    strict=p.suffix.lower() in ['.md','.json','.csv','.py','.txt','.ps1','.log','']
    with p.open('rb') as f:
        while data:=f.read(16*1024**2):
            h.update(data);n+=len(data)
            scan(tail+data,name,strict,n-len(data)-len(tail))
            tail=data[-512:]
            if name.startswith('04_render/') and mode!='staging':png(data,name)
    assert n>0
    return dict(path=name,bytes=n,sha256=h.hexdigest(),purpose=purposes.get(name.split('/')[0],'Documentation or tooling'),rights='Original project material / generated data / factual production record. See RIGHTS_AND_BOM.md')
start=time.monotonic()
files=sorted(p for p in root.rglob('*') if p.is_file() and not (mode=='inventory' and p==root/'manifest.json'))
if mode=='inventory':
    assert sorted(p.name for p in (root/'04_render'/'shot_01').iterdir())==['%04d.png'%f for f in range(1,385)]
    assert sorted(p.name for p in root.iterdir() if p.is_dir())==['01_project','02_assets','03_cache','04_render','05_edit','06_audio','07_output','08_preview']
    assert sorted(p.name for p in root.iterdir() if p.is_file() and p.name!='manifest.json')==['DELIVERY.md','RIGHTS_AND_BOM.md','VERIFICATION.md','shotlist.csv']
    for note in root.rglob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',note.read_text(encoding='utf8')):
            assert (note.parent/link).exists(),(note.name,link)
    assert len([p for p in files if p.suffix=='.blend'])==3
    assert len([p for p in files if p.suffix=='.mp4'])==3
    assert len([p for p in files if p.is_relative_to(root/'03_cache')])==3843
    assert len(list((root/'08_preview').glob('*.jpg')))==4
    assert set(p.suffix for p in (root/'02_assets'/'source').iterdir())=={'.py'}
if mode=='staging':assert all(p.stat().st_size<100*2**20 for p in files)
with cf.ThreadPoolExecutor(5) as pool:
    rows=[]
    for i,row in enumerate(pool.map(examine,files)):
        rows.append(row)
        if (i+1)%500==0:print('CHECKED',i+1,round(time.monotonic()-start,1),flush=True)
if fragments:print('REVIEW_BINARY_OFFSETS',json.dumps(fragments),flush=True)
if mode=='inventory':
    index=dict(project='BB2713_HarborSeawall_WaveHit',version='1.0',software={'Blender':'4.2.23 LTS d0cbe84903e8','Python':'3.12.14','Blender Python':'3.11.7','FFmpeg':'9.0.2','OS':platform.platform(),'device':'NVIDIA GeForce RTX 5080 Laptop GPU / OptiX'},scene=dict(fps=24,frames=[1,384],duration_seconds='16.000',resolution=[1920,1080],pixel_format='RGB48',sound=False,metric_scale=1,rigs=[],camera='Camera | East pier (fixed, frame 1 marker)',keyframed_objects=[],drivers=[],simulation='Sea | FLIP, Initial | storm crest and Initial | basin. Initial velocities, no animated paddle.',creative_assets='All procedural. No third-party creative content.'),inventory_note='Every file except this self-referential manifest. The release index authenticates manifest.json.',files=rows)
    dest=root/'manifest.json'
    dest.write_text(json.dumps(index,ensure_ascii=False,indent=1),encoding='utf8')
    examine(dest)
print('AUDIT',mode,'files',len(rows),'bytes',sum(r['bytes'] for r in rows),'absolute=0 users=0 credential_patterns=0','elapsed',round(time.monotonic()-start,3),flush=True)
