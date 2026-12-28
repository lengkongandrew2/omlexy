"""Detail tulisan Papa (P) dan Mama (M) untuk tiga nisan. blender -b Blender/Garden.blend -P Blender/detail.py -- [A B C]"""
from pathlib import Path
import bpy as b,math,sys
from mathutils import Vector
s=b.context.scene;c=s.camera;root=Path(__file__).resolve().parents[1];pick=[a for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else 'ABC')]
c.data.type='PERSP';c.data.sensor_fit='HORIZONTAL';c.data.angle=2*math.atan(.505/2.3)
s.render.resolution_x=1320;s.render.resolution_y=960;s.render.resolution_percentage=100;s.cycles.samples=40;s.cycles.use_denoising=True
for a in pick:
 for i in 'ABC':b.data.collections[i].hide_render=i!=a
 for y,label in [(1.35,'M'),(-.08,'P')]:
  t=Vector((-1.34,y,dict(A=.60,B=.67,C=.535)[a]));c.location=t+Vector((2.3,0,.16));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(root/'Web'/(a+label+'.jpg'));b.ops.render.render(write_still=True)
