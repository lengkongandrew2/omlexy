"""Fungsi bersama untuk panorama.py dan nature.py (dijalankan di dalam Blender)."""
import bpy as B,math
import os
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1];web=root/'Web';tex=web/'tex'
# Arah menuju matahari dalam koordinat Blender. Sama dengan (4, y, -2) pada Web/world.js.
SUN={'day':(4,2,7),'evening':(4,2,1.75)}
SUN_POWER={'day':3.35,'evening':2.7}   # panorama; adegan taman memakai 4.0 dan 3.3
SUN_COLOR={'day':(1,.955,.87),'evening':(1,.66,.36)}
SKY_POWER={'day':.135,'evening':.16}
LAT=(-5.,40.)      # rentang elevasi strip panorama
STRIP_SCALE=1.8    # radiansi linear yang disimpan sebagai putih pada JPEG strip
def step(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
class Noise:
    def __init__(s,seed):
        r=np.random.default_rng(seed);s.p=np.tile(r.permutation(256),3);a=r.random(256)*2*np.pi;s.g=np.stack([np.cos(a),np.sin(a)],1)
    def __call__(s,x,y):
        xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);xf=x-xi;yf=y-yi;xi&=255;yi&=255
        def d(i,j):
            g=s.g[s.p[s.p[xi+i]+yi+j]];return g[...,0]*(xf-i)+g[...,1]*(yf-j)
        u=xf**3*(xf*(xf*6-15)+10);v=yf**3*(yf*(yf*6-15)+10)
        a=d(0,0)*(1-u)+d(1,0)*u;b=d(0,1)*(1-u)+d(1,1)*u
        return (a*(1-v)+b*v)*1.5
    def fbm(s,x,y,o=5,g=.5):
        t=0;a=1
        for i in range(o):t=t+a*s(x*2**i+17*i,y*2**i-9*i);a*=g
        return t
    def ridged(s,x,y,o=6,g=.5):
        t=0;a=1;w=1
        for i in range(o):
            n=(1-np.abs(s(x*2**i+31*i,y*2**i+11*i)))**2;t=t+a*n*w;w=np.clip(n*1.6,0,1);a*=g
        return t
class Nodes:
    """Pembantu singkat untuk menyusun node."""
    def __init__(s,tree):s.t=tree
    def n(s,kind,inputs=None,**kw):
        q=s.t.nodes.new(kind)
        for k,v in kw.items():setattr(q,k,v)
        for k,v in (inputs or {}).items():s.set(q.inputs[k],v)
        return q
    def set(s,sock,v):
        if isinstance(v,B.types.NodeSocket):s.t.links.new(v,sock)
        elif isinstance(v,B.types.Node):s.t.links.new(v.outputs[0],sock)
        else:sock.default_value=v
    def m(s,op,*a,clamp=False):
        q=s.t.nodes.new('ShaderNodeMath');q.operation=op;q.use_clamp=clamp
        for i,v in enumerate(a):s.set(q.inputs[i],v)
        return q.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        q=s.t.nodes.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type=blend
        s.set(q.inputs[0],f);s.set(q.inputs[6],a);s.set(q.inputs[7],b);return q.outputs[2]
    def ramp(s,f,stops):
        q=s.t.nodes.new('ShaderNodeValToRGB');e=q.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for i,(p,c) in enumerate(stops):e[i].position=p;e[i].color=(*c,1) if len(c)==3 else c
        s.set(q.inputs[0],f);return q.outputs[0]
def turned(N):
    """Arah pandang yang bisa diputar terhadap taman; sudutnya diatur denah.arrange()."""
    q=N.n('ShaderNodeVectorRotate',{0:N.n('ShaderNodeTexCoord').outputs['Generated']},rotation_type='Z_AXIS');q.name=q.label='Putar';return q.outputs[0]
def sky(tree,light,clouds=True,strength=None,way=None):
    """Langit Nishita dengan awan tipis. Mengembalikan soket warna radiansi."""
    N=Nodes(tree);x,y,z=SUN[light];e=math.atan2(z,math.hypot(x,y))
    q=N.n('ShaderNodeTexSky',sky_type='NISHITA',sun_disc=False,sun_elevation=e,sun_rotation=math.atan2(x,y),air_density=1.,dust_density=.55 if light=='day' else .5,ozone_density=1.6,altitude=700)
    if way is not None:N.set(q.inputs[0],way)
    k=SKY_POWER[light] if strength is None else strength
    col=N.mix(1.,q.outputs[0],(k,k,k,1),'MULTIPLY')
    if not clouds:return col
    d=N.n('ShaderNodeSeparateXYZ',{0:way or N.n('ShaderNodeTexCoord').outputs['Generated']})
    h=N.m('ADD',N.m('MAXIMUM',d.outputs[2],0.),.16)
    p=N.n('ShaderNodeCombineXYZ',{0:N.m('DIVIDE',d.outputs[0],h),1:N.m('DIVIDE',d.outputs[1],h)})
    big=N.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.62,'Detail':9.,'Roughness':.56,'Distortion':.35}).outputs[0]
    thin=N.n('ShaderNodeTexNoise',{'Vector':N.n('ShaderNodeMapping',{'Vector':p,'Scale':(.35,1.5,1),'Rotation':(0,0,.5)}),'Scale':1.1,'Detail':8.,'Roughness':.66}).outputs[0]
    a=N.ramp(big,[(.50,(0,0,0)),(.66,(1,1,1))]);b=N.ramp(thin,[(.47,(0,0,0)),(.80,(.42,.42,.42))])
    amount=N.m('MAXIMUM',N.m('MULTIPLY',a,.86),b)
    amount=N.m('MULTIPLY',amount,N.n('ShaderNodeMapRange',{0:d.outputs[2],1:.0,2:.12,3:.35,4:1.}).outputs[0])
    shade=N.ramp(big,[(.55,(1,1,1)),(.80,(.72,.75,.80))])
    lit=(.93,.94,.95,1) if light=='day' else (1.05,.72,.50,1)
    return N.mix(amount,col,N.mix(1.,shade,lit,'MULTIPLY'))
def lamp(light):
    from mathutils import Vector
    d=B.data.lights.new('Sun '+light,'SUN');d.energy=SUN_POWER[light];d.color=SUN_COLOR[light];d.angle=.012
    o=B.data.objects.new('Sun '+light,d);o.rotation_euler=Vector(SUN[light]).to_track_quat('Z','Y').to_euler();return o
def scatter(name,collection,pos,rot,scale,index,parent,tilt=None):
    """Instansi ringan: titik mesh + Geometry Nodes, bukan ribuan objek."""
    n=len(pos);d=B.data.meshes.new(name);d.vertices.add(n);d.vertices.foreach_set('co',np.asarray(pos,'f').ravel())
    r=np.zeros((n,3),'f');r[:,2]=rot
    if tilt is not None:r[:,:2]=tilt
    for k,t,v,f in (('rot','FLOAT_VECTOR',r,'vector'),('scl','FLOAT',np.asarray(scale,'f'),'value'),('idx','INT',np.asarray(index,'i'),'value')):
        d.attributes.new(k,t,'POINT').data.foreach_set(f,v.ravel())
    o=B.data.objects.new(name,d);parent.objects.link(o)
    g=B.data.node_groups.new(name,'GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=Nodes(g);i=N.n('NodeGroupInput');c=N.n('GeometryNodeCollectionInfo',{'Collection':collection,'Separate Children':True,'Reset Children':True})
    at=lambda k,t:N.n('GeometryNodeInputNamedAttribute',{'Name':k},data_type=t).outputs[0]
    q=N.n('GeometryNodeInstanceOnPoints',{'Points':i.outputs[0],'Instance':c.outputs[0],'Pick Instance':True,'Instance Index':at('idx','INT'),'Rotation':at('rot','FLOAT_VECTOR'),'Scale':at('scl','FLOAT')})
    N.n('NodeGroupOutput',{0:q.outputs[0]})
    o.modifiers.new('Scatter','NODES').node_group=g;return o
def cycles(s,samples,threads=int(os.environ.get('OMLEXY_THREADS',12))):
    s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.02
    c.use_light_tree=False;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.diffuse_bounces=3;c.transparent_max_bounces=8;c.sample_clamp_indirect=4;c.caustics_reflective=c.caustics_refractive=False
    s.render.threads_mode='FIXED';s.render.threads=threads;s.render.use_persistent_data=True
def pixels(path):
    """Baca EXR sebagai array linear, baris 0 di atas."""
    i=B.data.images.load(str(path));i.colorspace_settings.name='Non-Color';w,h=i.size;a=np.empty(w*h*4,'f');i.pixels.foreach_get(a);B.data.images.remove(i);return a.reshape(h,w,4)[::-1,:,:3]
