import bpy as B,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];s=B.context.scene;cols=B.data.collections;s.cycles.use_denoising=False
for arg in sys.argv[sys.argv.index('--')+1:]:
 for a in 'ABC':cols[a].hide_render=cols[a].hide_viewport=a!=arg[0]
 cols['Ridges'].hide_render=arg[1]=='0'
 s.cycles.samples=2 if len(arg)>2 else 24
 s.render.resolution_percentage=45 if len(arg)>2 else 100
 s.render.filepath=str(root/'Web'/(arg+'.jpg'));B.ops.render.render(write_still=True)
