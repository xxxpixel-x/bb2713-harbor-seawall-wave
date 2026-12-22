"""Blender-bundled zstandard. Clear inactive absolute UI paths, keeping SDNA sizes intact."""
import pathlib,sys,re,zstandard as z,os
args=sys.argv[sys.argv.index('--')+1:]
rx=re.compile(rb'[A-Za-z]:[\\/](?:[\x20-\x7e\x80-\xff]{2,})')
def read(p):
    with p.open('rb') as h:
        magic=h.read(7);h.seek(0)
        if magic==b'BLENDER':return h.read()
        with z.ZstdDecompressor().stream_reader(h,read_across_frames=True) as stream:return stream.read()
def paths(raw):
    # Blender 4.2.23 / 64-bit BHead. Only exclude invalid UTF-8 matches
    # entirely inside the byte-identical, reviewed Offing float3 array.
    import struct,hashlib
    floats=[];i=12
    while i<len(raw):
        kind,size,ptr,sdna,count=struct.unpack_from('<4sIQII',raw,i)
        j=i+24+size
        if (kind,sdna,count,size)==(b'DATA',868,118272,1419264):
            if hashlib.sha256(raw[i+24:j]).hexdigest()=='4419cda957d3c603dd3c5cb4ab2656795e79c073c27bb079694c3ef3c1b05917':
                floats.append((i+24,j))
        i=j
    assert i==len(raw)
    for m in rx.finditer(raw):
        if any(a<=m.start() and m.end()<=b for a,b in floats):
            try:m[0].decode('utf8')
            except UnicodeDecodeError:continue
        yield m
def check(p):
    raw=read(p)
    assert raw.startswith(b'BLENDER') and raw[-24:-20]==b'ENDB'
    spans=[]
    for m in paths(raw):
        if raw[m.end():m.end()+1]==b'\0' and len(m[0])>6:spans.append(m.span())
    if args[0]=='clean' and spans:
        buf=bytearray(raw)
        for lo,hi in spans:
            old=bytes(buf[lo:hi]).lower()
            if not (old.endswith((b'documents',b'.blend',b'.png',b'.vdb')) or b'users' in old or b'\\' in old[3:]):
                raise ValueError('unrecognized field at '+str(lo))
            buf[lo:hi]=b'//'+b'\0'*(hi-lo-2)
        q=p.with_suffix('.tmp')
        q.write_bytes(z.ZstdCompressor(level=5).compress(bytes(buf)))
        assert read(q)==buf
        q.replace(p);raw=read(p)
    for kw in [os.getenv('USERNAME',''),os.getenv('USERPROFILE',''),os.getenv('USER',''),os.getenv('CHECK_LOCAL_ACCOUNT',''),pathlib.Path.home().name]:
        if len(kw)>3:
            for enc in ('utf8','utf-16-le'):assert kw.lower().encode(enc) not in raw.lower(),p.name
    assert not any(m for m in paths(raw) if len(m[0])>=7),p.name
    assert not re.search(rb'[A-Za-z]\x00:\x00[\\/]\x00(?:[a-zA-Z0-9_. -]\x00){2,}',raw)
    assert not re.search(rb'gh[pousr]_[a-zA-Z0-9]{32,}|github_pat_[A-Za-z0-9_]{32,}|AKIA[A-Z0-9]{16}|sk-[a-zA-Z0-9_-]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer [A-Za-z0-9._-]{24,}',raw)
    print('ZSTD',p.name,'raw',len(raw),'cleared',len(spans) if args[0]=='clean' else 0,'paths=0 local_users=0',flush=True)
for item in args[1:]:
    p=pathlib.Path(item)
    if p.is_dir():
        for f in sorted(p.rglob('*.blend')):check(f)
    else:check(p)
