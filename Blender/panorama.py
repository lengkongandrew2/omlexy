"""Panorama lingkungan dari Cycles. Tidak memakai gambar pihak lain.
blender -b -P Blender/panorama.py -- mountain day 8192 48     (strip latar)
blender -b -P Blender/panorama.py -- env day                   (peta cahaya 512 x 256)
Hasil sementara berupa EXR di Blender/cache lalu dikemas oleh Blender/pack.py."""
import bpy as B,sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
a=sys.argv[sys.argv.index('--')+1:];place,light=a[0],a[1];W=int(a[2]) if len(a)>2 else 512;spp=int(a[3]) if len(a)>3 else 64
cache=root/'Blender/cache';cache.mkdir(exist_ok=True)
B.ops.wm.read_factory_settings(use_empty=True);s=B.context.scene;main=s.collection
rng=np.random.default_rng(77);nz=Noise(5);nz2=Noise(91);mountain=place!='garden'
def polar(r,deg):return r*math.sin(math.radians(deg)),r*math.cos(math.radians(deg))
def height(x,y):
    """Ketinggian medan (m). Azimut 0 = +Y, positif ke +X; kamera utama memandang sekitar -53 derajat."""
    r=np.hypot(x,y)
    h=step(45,260,r)*(2.2*nz.fbm(x/90,y/90,3)+1.5)
    hill=step(170,620,r)*(1-.75*step(900,1500,r))
    h=h+hill*(38+52*nz.fbm(x/310+4,y/310,5))
    if not mountain:return h*np.where(r>170,.62,1)
    wx=x+260*nz2.fbm(x/900,y/900,3);wy=y+260*nz2.fbm(x/900+7,y/900+3,3)
    far=step(1000,2700,r)
    range_=nz.ridged(wx/1700+2,wy/1700,7,.52)
    h=h+far*(-60+275*range_*(.72+.55*nz2(x/2600+1,y/2600)))
    for deg,R,H,k in ((-66,3300,900,1050),(-31,4300,760,1150),(48,4000,640,1200),(128,3600,700,1100),(-140,3900,760,1200),(-103,4700,820,1300)):
        cx,cy=polar(R,deg);dx,dy=x-cx,y-cy;d=np.hypot(dx,dy)+1;t=np.arctan2(dy,dx)
        gully=nz.ridged(np.cos(t)*3.2+deg,np.sin(t)*3.2+d/2300,5,.55)
        cone=H*np.exp(-(d/k)**1.12)*(1-.30*step(60,900,d)*(1.25-gully))
        cone=np.minimum(cone,H*.90+.1*cone-26*step(150,0,d))
        h=np.maximum(h,(cone+.32*h)*step(750,2000,r))
    return h
def ground():
    A,Rn=1500,430
    r=np.concatenate([[0],np.geomspace(4,6800,Rn-1)]);t=np.linspace(0,2*np.pi,A,endpoint=False)
    R,T=np.meshgrid(r,t,indexing='ij');x,y=R*np.sin(T),R*np.cos(T);z=height(x,y)
    i,j=np.meshgrid(np.arange(Rn-1),np.arange(A),indexing='ij');k=(j+1)%A
    f=np.stack([i*A+j,i*A+k,(i+1)*A+k,(i+1)*A+j],-1).reshape(-1,4)
    d=B.data.meshes.new('Terrain');d.vertices.add(x.size);d.vertices.foreach_set('co',np.stack([x,y,z],-1).astype('f').ravel())
    d.loops.add(f.size);d.loops.foreach_set('vertex_index',f.ravel().astype('i'));d.polygons.add(len(f));d.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'));d.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    d.update(calc_edges=True);o=B.data.objects.new('Terrain',d);main.objects.link(o);return o
HAZE={'day':((.50,.64,.82),4300.),'evening':((.86,.66,.58),4600.)}[light]
def haze(N,surface):
    """Perspektif udara: makin jauh makin menyatu dengan warna cakrawala, lebih pekat di lembah."""
    dist=N.n('ShaderNodeCameraData').outputs['View Distance']
    z=N.n('ShaderNodeSeparateXYZ',{0:N.n('ShaderNodeNewGeometry').outputs['Position']}).outputs[2]
    low=N.n('ShaderNodeMapRange',{0:z,1:0.,2:420.,3:1.55,4:.62}).outputs[0]
    f=N.m('SUBTRACT',1.,N.m('EXPONENT',N.m('MULTIPLY',N.m('MULTIPLY',N.m('MAXIMUM',N.m('SUBTRACT',dist,25.),0.),-1/HAZE[1]),low)))
    f=N.m('MULTIPLY',f,N.n('ShaderNodeLightPath').outputs['Is Camera Ray'])
    k=.74 if light=='day' else .62
    e=N.n('ShaderNodeEmission',{0:(*(c*k for c in HAZE[0]),1),1:1.})
    N.n('ShaderNodeOutputMaterial',{0:N.n('ShaderNodeMixShader',{0:f,1:surface,2:e})})
def material(name):
    m=B.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();m.cycles.emission_sampling='NONE';return m,Nodes(m.node_tree)
def terrain_material():
    m,N=material('Terrain');pos=N.n('ShaderNodeNewGeometry').outputs['Position']
    dist=N.n('ShaderNodeCameraData').outputs['View Distance']
    noise=lambda sc,det=5.,r=.6:N.n('ShaderNodeTexNoise',{'Vector':pos,'Scale':sc,'Detail':det,'Roughness':r}).outputs[0]
    grass=N.ramp(noise(.09,8.,.7),[(.30,(.058,.098,.022)),(.50,(.105,.150,.038)),(.70,(.190,.205,.072))])
    grass=N.mix(.55,grass,N.ramp(noise(2.6,6.,.75),[(.30,(.42,.42,.42)),(.70,(1.45,1.45,1.35))]),'MULTIPLY')
    v=N.n('ShaderNodeTexVoronoi',{'Vector':pos,'Scale':.115,'Randomness':1.})
    crown=N.ramp(v.outputs['Distance'],[(.0,(1.35,1.35,1.2)),(.65,(.30,.34,.34))])
    forest=N.ramp(noise(.010,8.,.72),[(.30,(.026,.066,.020)),(.52,(.048,.105,.027)),(.72,(.095,.150,.040))])
    forest=N.mix(1.,forest,crown,'MULTIPLY')
    r=N.n('ShaderNodeVectorMath',{0:pos},operation='LENGTH').outputs['Value']
    edge=N.m('ADD',r,N.m('MULTIPLY',N.m('SUBTRACT',noise(.012,4.),.5),240.))
    tomb=N.n('ShaderNodeMapRange',{0:edge,1:215.,2:250.}).outputs[0]
    normal=N.n('ShaderNodeNewGeometry').outputs['Normal'];up=N.n('ShaderNodeSeparateXYZ',{0:normal}).outputs[2]
    rock=N.ramp(noise(.02,9.,.7),[(.3,(.085,.080,.062)),(.7,(.22,.20,.155))])
    steep=N.m('MULTIPLY',N.ramp(up,[(.60,(1,1,1)),(.74,(0,0,0))]),N.ramp(noise(.006,6.),[(.50,(0,0,0)),(.60,(1,1,1))]))
    col=N.mix(tomb,grass,N.mix(steep,forest,rock))
    bump=N.n('ShaderNodeBump',{'Height':N.m('MULTIPLY',v.outputs['Distance'],-1.),'Distance':N.m('MULTIPLY',tomb,5.5),'Strength':.9})
    haze(N,N.n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Roughness':.92,'Specular IOR Level':.15,'Normal':bump}))
    return m
def trees():
    """Lima bentuk pohon dari kartu daun kecil di permukaan beberapa gugus tajuk."""
    lib=B.data.collections.new('Trees');leafs=[]
    for k,c in enumerate(((.050,.112,.024),(.086,.152,.032),(.034,.084,.026))):
        m,N=material('Crown%d'%k);info=N.n('ShaderNodeObjectInfo').outputs['Random'];isl=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']
        q=N.mix(1.,(*c,1),N.ramp(info,[(0,(.62,.72,.62)),(.5,(1,1,1)),(1,(1.55,1.35,1.05))]),'MULTIPLY')
        q=N.mix(1.,q,N.ramp(isl,[(0,(.62,.62,.62)),(1,(1.4,1.4,1.25))]),'MULTIPLY')
        sh=N.n('ShaderNodeMixShader',{0:.28,1:N.n('ShaderNodeBsdfDiffuse',{0:q}),2:N.n('ShaderNodeBsdfTranslucent',{0:N.mix(1.,q,(1.35,1.5,.6,1),'MULTIPLY')})});haze(N,sh.outputs[0]);leafs.append(m)
    bark,N=material('Bark');haze(N,N.n('ShaderNodeBsdfDiffuse',{0:(.075,.055,.040,1)}).outputs[0])
    for k in range(8):
        bush=k>5;conifer=k==5;tall=k==4;V=[];F=[];mi=[]
        blobs=[]
        if conifer:blobs=[((0,0,.24+.07*j),(.17*(1-j/10.5),.17*(1-j/10.5),.045)) for j in range(11)]
        elif bush:
            for j in range(12):
                t=rng.random()*6.28;q=rng.random()**.6*.42;w=.16+rng.random()*.12;blobs.append(((q*math.cos(t),q*math.sin(t),w*.55+rng.random()*(.34-q*.6)),(w,w,w*.8)))
        else:
            for j in range(9+k):
                t=rng.random()*6.28;q=rng.random()**.6*(.13 if tall else .24);z=(.70 if tall else .58)+rng.random()*(.22 if tall else .30)-q*.45
                w=(.09 if tall else .125)+rng.random()*.06;blobs.append(((q*math.cos(t),q*math.sin(t),z),(w,w,w*.74)))
        per=int(5200/len(blobs))
        for c,w in blobs:
            u=rng.normal(size=(per,3));u/=np.linalg.norm(u,axis=1)[:,None];p=np.array(c)+u*np.array(w)*rng.uniform(.72,1.05,(per,1))
            n=u+rng.normal(0,.55,(per,3));n/=np.linalg.norm(n,axis=1)[:,None]
            e=np.cross(n,rng.normal(size=(per,3)));e/=np.linalg.norm(e,axis=1)[:,None];g=np.cross(n,e);z=rng.uniform(.010,.021,(per,1))
            i=len(V)
            for q in np.stack([p-e*z,p-g*z*.55,p+e*z,p+g*z*.55],1).reshape(-1,3):V.append(tuple(q))
            F+=[(i+4*j,i+4*j+1,i+4*j+2,i+4*j+3) for j in range(per)]
        leaves=len(F);i=len(V);top=.2 if bush else .95 if conifer else .80
        for z,w in ((-.03,.020),(top*.31,.013),(top,.004)):
            for j in range(6):V.append((w*math.cos(j*1.047),w*math.sin(j*1.047),z))
        F+=[(i+l*6+j,i+l*6+(j+1)%6,i+l*6+6+(j+1)%6,i+l*6+6+j) for l in (0,1) for j in range(6)]
        d=B.data.meshes.new('Tree%d'%k);d.from_pydata(V,[],F);d.materials.append(leafs[2 if conifer else k%2]);d.materials.append(bark)
        d.polygons.foreach_set('material_index',[0]*leaves+[1]*(len(F)-leaves));lib.objects.link(B.data.objects.new('Tree%d'%k,d))
    return lib
def forest(lib):
    n=150000;r=np.sqrt(rng.uniform(150**2,1500**2,n));t=rng.uniform(0,2*np.pi,n);x,y=r*np.sin(t),r*np.cos(t)
    edge=r+110*nz2.fbm(x/70,y/70,4);keep=(edge>232)&(rng.random(n)<np.clip(1.25-r/2400,.4,1))
    x,y,r=x[keep],y[keep],r[keep];s_=rng.uniform(8,15.5,len(x))*(1+.35*nz.fbm(x/120,y/120,2))
    kind=rng.choice(6,len(x),p=[.24,.22,.21,.18,.11,.04])
    # Pohon tunggal di padang; sisi depan kamera utama tetap terbuka.
    m=34;tt=np.radians(rng.uniform(-180,180,m));rr=rng.uniform(62,205,m) if mountain else rng.uniform(48,190,m)
    x=np.append(x,rr*np.sin(tt));y=np.append(y,rr*np.cos(tt));s_=np.append(s_,rng.uniform(6.5,10.5,m));kind=np.append(kind,rng.integers(0,4,m))
    if not mountain:
        m=1500;tt=rng.uniform(0,2*np.pi,m);rr=125+38*nz.fbm(np.cos(tt)*2.2+3,np.sin(tt)*2.2,3)+rng.uniform(0,34,m)
        x=np.append(x,rr*np.sin(tt));y=np.append(y,rr*np.cos(tt));s_=np.append(s_,rng.uniform(6,11,m));kind=np.append(kind,rng.integers(0,5,m))
    scatter('Forest',lib,np.stack([x,y,height(x,y)-.1],1),rng.uniform(0,6.28,len(x)),s_,kind,main)
    # Semak dan rumput tinggi di tepi padang.
    m=7000;r=np.sqrt(rng.uniform(34**2,230**2,m));t=rng.uniform(0,2*np.pi,m);x,y=r*np.sin(t),r*np.cos(t);keep=nz.fbm(x/26,y/26,3)>.30;x,y=x[keep],y[keep]
    scatter('Brush',lib,np.stack([x,y,height(x,y)-.05],1),rng.uniform(0,6.28,len(x)),rng.uniform(.5,2.3,len(x)),rng.integers(6,8,len(x)),main)
w=B.data.worlds.new('Sky');s.world=w;w.use_nodes=True;w.node_tree.nodes.clear();N=Nodes(w.node_tree)
N.n('ShaderNodeOutputWorld',{0:N.n('ShaderNodeBackground',{0:sky(w.node_tree,light),1:1.})})
main.objects.link(lamp(light))
g=ground();g.data.materials.append(terrain_material())
if place!='env':forest(trees())
c=B.data.cameras.new('Pano');cam=B.data.objects.new('Pano',c);main.objects.link(cam);s.camera=cam;cam.location=(0,0,2.5);cam.rotation_euler=(math.pi/2,0,0);c.clip_end=20000;c.clip_start=.5
c.type='PANO';c.panorama_type='EQUIRECTANGULAR'
lat=(-90,90) if place=='env' else LAT;c.latitude_min,c.latitude_max=map(math.radians,lat);c.longitude_min,c.longitude_max=-math.pi,math.pi
cycles(s,spp);s.cycles.max_bounces=4
s.render.resolution_x=W;s.render.resolution_y=round(W*(lat[1]-lat[0])/360);s.render.resolution_percentage=100
s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16'
s.render.filepath=str(cache/f'{place}_{light}_{W}.exr');B.ops.render.render(write_still=True)
p=pixels(s.render.filepath);k=len(p)
print('RADIANCE top',p[:k//4].mean((0,1)).round(3),'mid',p[k//4:3*k//4].mean((0,1)).round(3),'max',p.max().round(2),flush=True)
if place=='env':
    i=np.unravel_index(p[:k//2].mean(-1).argmax(),(k//2,W));print('SUN azimuth',(i[1]/W-.5)*360,'elev',90-i[0]/k*180,'expected',math.degrees(math.atan2(*SUN[light][:2])))
