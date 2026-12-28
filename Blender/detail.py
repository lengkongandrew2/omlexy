"""Detail tulisan Papa (P) dan Mama (M) untuk empat nisan. blender -b Blender/Garden.blend -P Blender/detail.py -- [A B C D Dx]"""
from pathlib import Path
import bpy as b,math,sys
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bersih import bersih
from denah import arrange,ROW,STONE,ART,SX
s=b.context.scene;c=s.camera;root=Path(__file__).resolve().parents[1];pick=[a for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else 'ABCD') if a[0]!='-']
c.data.type='PERSP';c.data.sensor_fit='HORIZONTAL';c.data.angle=2*math.atan(.505/2.3)
s.render.resolution_x=1320;s.render.resolution_y=960
for a in pick:
 test=len(a)>1;s.render.resolution_percentage=50 if test else 100;s.cycles.samples=12 if test else 40;s.cycles.use_denoising=True
 arrange(a[0],1);w,h,d,base,wide,top,_=STONE[a[0]]
 for who,y in ROW.items():
  t=Vector((SX+d/2,y,base+top-225*wide/ART));c.location=t+Vector((2.3,0,.16));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(root/('Blender/cache' if test else 'Web')/(a[0]+who+a[1:]+'.jpg'));b.ops.render.render(write_still=True);bersih(s.render.filepath)
