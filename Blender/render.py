"""Gambar taman. blender -b Blender/Garden.blend -P Blender/render.py -- A10 A11 A20 A21 ... D21
Huruf memilih nisan, angka pertama denah (1 asli, 2 pintu tengah), angka kedua latar (0 taman, 1 pegunungan).
Tambahan lain (misalnya A11x) menghasilkan pratinjau kecil di Blender/cache."""
import bpy as B,sys
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bersih import bersih
from denah import arrange,VIEW
root=Path(__file__).resolve().parents[1];s=B.context.scene;c=s.camera;strips=[t.nodes['Strip'] for t in (s.world.node_tree,B.data.materials['Lawn'].node_tree)]
for arg in sys.argv[sys.argv.index('--')+1:]:
 if arg[0]=='-':continue
 test=len(arg)>3;layout=int(arg[1]);arrange(arg[0],layout);eye,look=map(Vector,VIEW[layout]);c.location=eye;c.rotation_euler=(look-eye).to_track_quat('-Z','Y').to_euler()
 im=B.data.images.load(str(root/'Web/tex'/(('mountain' if arg[2]=='1' else 'garden')+'_day.jpg')),check_existing=True);im.colorspace_settings.name='sRGB'
 for n in strips:n.image=im
 s.cycles.samples=12 if test else 32;s.cycles.use_denoising=True;s.render.resolution_percentage=45 if test else 100
 s.render.filepath=str(root/('Blender/cache' if test else 'Web')/(arg+'.jpg'));B.ops.render.render(write_still=True);bersih(s.render.filepath);print('jadi',arg,flush=True)
