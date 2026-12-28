"""Kemas hasil panorama.py: strip JPEG penuh dan ponsel, serta peta cahaya RGBE (gzip) untuk web.
blender -b -P Blender/pack.py"""
import sys,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
def jpeg(p,path,q):
    h,w,_=p.shape;i=B.data.images.new('o',w,h,float_buffer=False);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(np.dstack([p,np.ones((h,w),'f')])[::-1].astype('f').ravel())
    s=B.context.scene;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=q;s.render.image_settings.color_mode='RGB';i.save_render(str(path),scene=s);B.data.images.remove(i);print(path.name,w,h,path.stat().st_size,flush=True)
def srgb(p):
    l=(p@np.array([.2126,.7152,.0722],'f'))[...,None];p=np.clip((l+(p-l)*1.18)/STRIP_SCALE,0,1);return np.where(p<.0031308,p*12.92,1.055*np.maximum(p,1e-6)**(1/2.4)-.055)
for light in SUN:
    p=pixels(root/f'Blender/cache/env_{light}_512.exr')
    # three.js: baris pertama di bawah dan u=0,5 pada +X, sedangkan panorama berpusat pada +Y.
    p=np.maximum(np.roll(p,-128,1)[::-1],0);m=p.max(-1);e=np.where(m>1e-9,np.ceil(np.log2(np.maximum(m,1e-9))),-100)
    b=np.zeros((*m.shape,4),np.uint8);b[...,:3]=np.clip(p/2.**e[...,None]*256,0,255);b[...,3]=np.clip(e+128,0,255)
    f=tex/f'env_{light}.bin';f.write_bytes(gzip.compress(b.tobytes(),9,mtime=0));print(f.name,f.stat().st_size)
    for place in ('mountain','garden'):
        c=sorted((root/'Blender/cache').glob(f'{place}_{light}_*.exr'),key=lambda f:int(f.stem.split('_')[2]))
        if not c:print('belum ada',place,light);continue
        p=pixels(c[-1]);h,w,_=p.shape;jpeg(srgb(p),tex/f'{place}_{light}.jpg',84);k=max(1,round(w/4096));jpeg(srgb(p[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k,3).mean((1,3))),tex/f'{place}_{light}_s.jpg',80)
