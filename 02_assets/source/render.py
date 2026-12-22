"""Blender background, open baked file then -P render.py -- mode directory frames"""
import sys,time,os,json,shutil,struct,zlib
def scrub_png(path):
    data=path.read_bytes()
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    clean=bytearray(data[:8]);i=8
    while i<len(data):
        n,k=struct.unpack_from('>I4s',data,i);j=i+12+n
        assert (zlib.crc32(data[i+4:j-4])&0xffffffff)==struct.unpack_from('>I',data,j-4)[0]
        if k not in (b'eXIf',b'tEXt',b'iTXt',b'zTXt',b'tIME'):clean.extend(data[i:j])
        i=j
    assert k==b'IEND' and i==len(data)
    path.write_bytes(clean)
from pathlib import Path
for module in ['scene','finish','port','rim']:
    exec(Path(__file__).with_name(module+'.py').read_text(encoding='utf8'))
mode,path,*args=sys.argv[sys.argv.index('--')+1:]
dest=Path(path).resolve()
if mode in ('dress','test','look'):
    assert not water.data.materials and not b.data.objects.get('Offing'), 'Use a fresh solve copy'
    assert Path(b.path.abspath(d.cache_directory)).resolve()==Path(b.data.filepath).parents[1]/'03_cache'/side
    outfit(True)
    mask_particles()
    if mode=="test" and os.getenv("TEST_TRANS"):s.cycles.transparent_max_bounces=int(os.environ["TEST_TRANS"])
    if mode=='dress':
        arrange_shaders()
        assert d.has_cache_baked_data and d.cache_frame_pause_data==384
        s.frame_set(1);b.context.preferences.filepaths.save_version=0
        b.data.orphans_purge(do_recursive=True)
        b.ops.wm.save_as_mainfile(filepath=b.data.filepath,compress=True)
        print('SAVED',side)
        sys.exit(0)
else:
    optix()
    assert d.has_cache_baked_data and d.use_foam_particles and d.use_spray_particles and not d.use_bubble_particles
if mode=='look':
    s.render.resolution_percentage=50;s.cycles.samples=10
if mode=='control':
    s.render.resolution_percentage=50;s.render.image_settings.color_depth='8'
dest.mkdir(parents=True,exist_ok=True)
t=time.time()
frames=range(1,385) if args==['all'] else map(int,args)
print('SETTINGS',side,'transparent',s.cycles.transparent_max_bounces,'samples',s.cycles.samples,s.cycles.adaptive_threshold,s.render.resolution_percentage,s.render.image_settings.color_depth,flush=True)
for f in frames:
    target=dest/('%04d.png'%f)
    if mode in ('control','master') and target.exists():
        with target.open('rb') as h:h.seek(-8,2);ok=h.read(4)==b'IEND'
        if ok:continue
    assert shutil.disk_usage(dest).free>15*2**30
    t0=time.time()
    s.frame_set(f)
    temp=dest/('_%04d.png'%f)
    s.render.filepath=str(temp)
    b.ops.render.render(write_still=True)
    scrub_png(temp)
    temp.replace(target)
    print('FRAME',side,f,round(time.time()-t0,3),target.stat().st_size,round(time.time()-t,3),time.ctime(),flush=True)
