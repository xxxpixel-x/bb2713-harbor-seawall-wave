"""Python 3.12 + NumPy, FFmpeg with libx264 and libvmaf. Run from any working directory."""
from pathlib import Path
import numpy as np, subprocess as sp,sys,os,json,struct,csv,time
ff,probe,root,work,control,mode=sys.argv[1:7]
root=Path(root).resolve();work=Path(work).resolve();control=Path(control).resolve()
src=root/'04_render'/'shot_01';out=root/'07_output';preview=root/'08_preview'
for p in (out,preview,work):p.mkdir(parents=True,exist_ok=True)
movie=out/'BB2713_final_16s_24fps.mp4'
ab=preview/'BB2713_AB_Continuous.mp4'
seq=['-framerate','24','-start_number','1','-i',str(src/'%04d.png')]
yuv='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
tags=['-an','-map_metadata','-1','-c:v','libx264','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart']
base=[ff,'-nostdin','-loglevel','error','-stats_period','15','-stats','-y']
def run(args):
    print('ENCODE',Path(args[-1]).name,flush=True)
    sp.run(base+args,cwd=work,check=True)
def inspect(path):
    data=json.loads(sp.check_output([probe,'-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
    data['format']['filename']=path.name
    assert len(data['streams'])==1
    v=data['streams'][0]
    atoms=[]
    with path.open('rb') as f:
        while f.tell()<path.stat().st_size:
            size,kind=struct.unpack('>I4s',f.read(8));atoms.append(kind.decode())
            if size==1:size=struct.unpack('>Q',f.read(8))[0];size-=8
            assert size>=8;f.seek(size-8,1)
    assert atoms.index('moov')<atoms.index('mdat')
    expected={'codec_name':'h264','profile':'High','level':41,'pix_fmt':'yuv420p','color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709','color_range':'tv','r_frame_rate':'24/1','avg_frame_rate':'24/1','nb_read_frames':'384','duration':'16.000000'}
    if path==movie:expected.update(width=1920,height=1080)
    elif path==ab:expected.update(width=1920,height=600)
    else:expected.update(width=960,height=540)
    for k,val in expected.items():assert v[k]==val,(k,v[k],val)
    print('PROBE',path.name,v['width'],v['height'],expected,atoms,flush=True)
    data['atom_order']=atoms
    return data
def mae():
    convert='scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24'
    def pipe(args):
        return sp.Popen([ff,'-v','error','-nostdin']+args+['-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    ref=pipe(seq);enc=pipe(['-i',str(movie),'-vf',convert])
    vals=[];size=1920*1080*3
    for i in range(384):
        u=ref.stdout.read(size);v=enc.stdout.read(size)
        assert len(u)==len(v)==size
        vals.append(float(np.abs(np.frombuffer(u,'u1').astype('i2')-np.frombuffer(v,'u1')).mean()))
    assert not ref.stdout.read(1) and not enc.stdout.read(1)
    assert ref.wait()==enc.wait()==0
    return vals
if mode=='main':
    crf=sys.argv[7] if len(sys.argv)>7 else '8'
    run(seq+['-vf',yuv]+tags+['-preset','slow','-tune','ssim','-crf',crf,'-refs','4','-maxrate','60M','-bufsize','62500k',str(movie)])
if mode in ('main','check'):
    report=inspect(movie)
    (out/'ffprobe.json').write_text(json.dumps(report,indent=2))
    run(['-i',str(movie)]+seq+['-lavfi','[1:v]'+yuv+'[ref];[0:v][ref]libvmaf=n_threads=10:log_fmt=json:log_path=vmaf.json','-f','null','-'])
    v=json.loads((work/'vmaf.json').read_text())
    scores=[f['metrics']['vmaf'] for f in v['frames']]
    assert len(scores)==384
    errors=mae()
    with (out/'quality_frames.csv').open('w',newline='') as h:
        writer=csv.writer(h);writer.writerow(['frame','VMAF','MAE_RGB8']);writer.writerows(zip(range(1,385),scores,errors))
    result=dict(frames=len(scores),vmaf_mean=float(np.mean(scores)),vmaf_min=min(scores),mae_rgb8_worst=max(errors),mae_worst_frame=1+int(np.argmax(errors)),mae_rgb8_mean=float(np.mean(errors)))
    print('QUALITY',result,flush=True)
    (out/'quality.json').write_text(json.dumps(result,indent=2))
    assert result['vmaf_mean']>=97 and max(errors)<=5
if mode=='preview':
    small=preview/'shot_01_preview.mp4'
    run(['-i',str(movie),'-vf','scale=960:540:flags=lanczos']+tags+['-preset','medium','-crf','22','-maxrate','2400k','-bufsize','4800k',str(small)])
    # Fixed ASCII labels via the locally generated raster sheet, aligned outside the full image.
    run(seq+['-framerate','24','-start_number','1','-i',str(control/'%04d.png'),'-i',str(work/'labels.png'),'-filter_complex','[0:v]scale=960:540:flags=lanczos,format=rgb24[a];[1:v]format=rgb24[b];[a][b]hstack=inputs=2:shortest=1,pad=1920:600:0:60[ab];[ab][2:v]overlay=0:0:format=rgb,'+yuv]+tags+['-frames:v','384','-preset','medium','-crf','15','-maxrate','34M','-bufsize','50M',str(ab)])
    for f in (small,ab):inspect(f)
