"""Export measured track projections with the saved camera. Run on the A scene."""
import bpy,sys,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
s=bpy.context.scene
cam=s.camera
assert 'Obstacle | quay and heel' in s.objects and s.frame_current==1
root=Path(bpy.data.filepath).parents[1]
preview=root/'08_preview'
metrics=json.loads((preview/'causal_ab_metrics.json').read_text(encoding='utf8'))
t=next(t for t in metrics['A']['tracks'] if t['kind']=='corner' and (t['first'],t['last'])==(205,320))
coords={t['first']:t['start'],**{p[0]:p[1:4] for p in t['path']}}
assert list(coords)==list(range(205,321))
w,h=s.render.resolution_x,s.render.resolution_y
assert (w,h)==(1920,1080) and s.render.resolution_percentage==100
m=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h)@cam.matrix_world.inverted()
pts=[];err=[]
for f,point in coords.items():
    x,y,z=point
    u,v,d=world_to_camera_view(s,cam,Vector(point))
    px,py=u*w,(1-v)*h
    a,b,c,q=m@Vector((x,y,z,1.))
    err.append(math.hypot(px-(a/q+1)*w/2,py-(1-b/q)*h/2))
    radius=((x+5)**4+max(y,0)**4)**.25
    assert d>0 and 0<px<w and 0<py<h and radius<11.5
    pts.append([f,round(px,4),round(py,4),round(radius,6)])
assert max(err)<.01
data=dict(lens_mm=cam.data.lens,shift_xy=[cam.data.shift_x,cam.data.shift_y],sensor_mm=cam.data.sensor_width,
          matrix=[list(row) for row in m],image_wh=[w,h],columns=['frame','x_px','y_px','perimeter_m'],
          origin='upper left',max_reprojection_error_px=max(err),samples=pts)
out=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv and sys.argv[-1]!='--' else preview/'corner_projection.json'
out.write_text(json.dumps(data,indent=1),encoding='utf8')
print('PROJECTION',cam.name,cam.data.lens,cam.data.shift_y,'samples',len(pts),'max_error_px',max(err),'ranges',[(min(v),max(v)) for v in list(zip(*pts))[1:]])
