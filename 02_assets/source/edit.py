"""Create an ungraded, code-value passing Blender VSE master and sample it."""
import bpy as b,sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
mode,path,check,*frames=args
if mode in ('build','trial'):
    b.ops.wm.read_factory_settings(use_empty=True)
    root=Path(path).resolve()
    edit=root/'05_edit';edit.mkdir(exist_ok=True)
    src=root/'04_render'/'shot_01' if mode=='build' else root
    images=sorted(src.glob('[0-9][0-9][0-9][0-9].png'))
    assert images and (mode=='trial' or len(images)==384)
    s=b.context.scene
    s.name='BB2713 | Shot 01'
    s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
    s.render.fps=24;s.frame_start=1;s.frame_end=len(images)
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16';s.render.dither_intensity=0;s.render.use_stamp=False
    s.render.filepath='//review/'
    s.render.use_sequencer=True;s.unit_settings.system='METRIC'
    s.view_settings.view_transform='Raw';s.view_settings.look='None'
    s.sequencer_colorspace_settings.name='Non-Color'
    se=s.sequence_editor_create()
    strip=se.sequences.new_image('01 | Quay · RGB48',str(images[0]),channel=1,frame_start=1)
    for p in images[1:]:strip.elements.append(p.name)
    strip.frame_final_duration=len(images);strip.use_float=True
    strip.colorspace_settings.name='Non-Color';strip.blend_type='REPLACE'
    strip.directory='//../04_render/shot_01/' if mode=='build' else '//../'
    s.timeline_markers.new('01 | East pier',frame=1)
    b.context.preferences.filepaths.save_version=0
    b.data.orphans_purge(do_recursive=True)
    b.ops.wm.save_as_mainfile(filepath=str(edit/'BB2713_Edit.blend'),relative_remap=False,compress=True)
    b.ops.wm.open_mainfile(filepath=str(edit/'BB2713_Edit.blend'),use_scripts=False)
s=b.context.scene
st=s.sequence_editor.sequences[0]
print('VSE',len(st.elements),st.directory,st.frame_final_duration,st.colorspace_settings.name,st.use_float,s.view_settings.view_transform,flush=True)
dest=Path(check).resolve();dest.mkdir(parents=True,exist_ok=True)
for f in map(int,frames):
    s.frame_set(f);s.render.filepath=str(dest/st.elements[f-1].filename)
    b.ops.render.render(write_still=True)
