from pathlib import Path
import bpy as b,math
s=b.context.scene
s.camera.data.type='ORTHO';s.camera.data.ortho_scale=1.01;s.camera.rotation_euler=(math.pi/2,0,math.pi/2)
s.render.resolution_x=660;s.render.resolution_y=480;s.cycles.samples=6
for a in 'ABC':
 for i in 'ABC':b.data.collections[i].hide_render=i!=a
 for y,label in [(1.35,'M'),(-.08,'P')]:
  s.camera.location=(-.6,y,dict(A=.60,B=.67,C=.535)[a])
  s.render.filepath=str(Path(__file__).resolve().parents[1]/'Web'/(a+label+'.jpg'));b.ops.render.render(write_still=True)
