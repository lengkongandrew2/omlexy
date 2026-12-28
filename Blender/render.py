"""Enam gambar taman. blender -b Blender/Garden.blend -P Blender/render.py -- A0 A1 B0 B1 C0 C1
Huruf memilih nisan; 0 taman, 1 pegunungan. Tambahan lain (misalnya A1x) menghasilkan pratinjau kecil."""
import bpy as B,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];s=B.context.scene;cols=B.data.collections;strips=[t.nodes['Strip'] for t in (s.world.node_tree,B.data.materials['Lawn'].node_tree)]
for arg in sys.argv[sys.argv.index('--')+1:]:
 test=len(arg)>2
 for a in 'ABC':cols[a].hide_render=cols[a].hide_viewport=a!=arg[0]
 im=B.data.images.load(str(root/'Web/tex'/(('mountain' if arg[1]=='1' else 'garden')+'_day.jpg')),check_existing=True);im.colorspace_settings.name='sRGB'
 for n in strips:n.image=im
 s.cycles.samples=12 if test else 32;s.cycles.use_denoising=True;s.render.resolution_percentage=45 if test else 100
 s.render.filepath=str(root/('Blender/cache' if test else 'Web')/(arg+'.jpg'));B.ops.render.render(write_still=True)
