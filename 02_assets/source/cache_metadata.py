"""Check decoded metadata separately from the binary scan. Blender Python."""
import sys,pyopenvdb as vdb,os,re
from pathlib import Path
cache=Path(sys.argv[sys.argv.index('--')+1])/'03_cache'
terms={w.lower() for w in [os.getenv('USERNAME',''),os.getenv('USER',''),Path.home().name] if len(w)>3}
grids=0;files=0;fields=set();names=set()
def check(data):
    value=str(data)
    assert not any(w in value.lower() for w in terms)
    assert not re.search(r'[a-zA-Z]:[\\/]|gh[pousr]_[a-zA-Z0-9]{32,}|github_pat_[A-Za-z0-9_]{32,}|AKIA[A-Z0-9]{16}|sk-[a-zA-Z0-9_-]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer [A-Za-z0-9._-]{24,}',value)
for f in sorted(cache.rglob('*.vdb')):
    files+=1
    check(vdb.readMetadata(str(f)))
    meta=vdb.readAllGridMetadata(str(f))
    assert len(meta)>0
    for g in meta:
        check(g.name);check(g.metadata)
        grids+=1;names.add(g.name);fields.update(g.metadata)
assert files==2306
print('VDB METADATA',files,'files',grids,'grids','names',sorted(names),'keys',sorted(fields),'paths=0 users=0 credential_patterns=0')

