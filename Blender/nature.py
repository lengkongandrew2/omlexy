"""Vegetasi, material dan cahaya untuk Garden.blend, lalu ekspor Web/Taman.bin.
blender -b Blender/Garden.blend -P Blender/nature.py            (simpan .blend dan ekspor)
Nisan, tulisan, pagar, jalur dan bangku dari garden.py dipakai apa adanya. Aman dijalankan ulang."""
import bpy as B,sys,math,json,struct,gzip
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
s=B.context.scene;rng=np.random.default_rng(1925);cols=B.data.collections
GARDEN_SUN={'day':4.,'evening':3.3};AMBIENT=.82;EYE=(6.55,-4.85,2.5);LOOK=(0,0,1.2)   # sama dengan Web/garden.js dan world.js
ARCH=['Common','Gate','A','B','C']
def wipe():
    for c in list(cols):
        if c.name in ARCH:continue
        for o in list(c.objects):B.data.objects.remove(o,do_unlink=True)
        cols.remove(c)
    for o in list(s.objects):
        if o.type=='LIGHT':B.data.objects.remove(o,do_unlink=True)
    for g in list(B.data.node_groups):B.data.node_groups.remove(g)
    B.data.orphans_purge(do_recursive=True)
def new(name):
    c=cols.new(name);s.collection.children.link(c);return c
# Koleksi tersembunyi tidak dievaluasi Blender; tampilkan semua supaya posisi model B dan C benar.
for g in ARCH:
    cols[g].hide_render=cols[g].hide_viewport=False;s.view_layers[0].layer_collection.children[g].exclude=False;s.view_layers[0].layer_collection.children[g].hide_viewport=False
B.context.view_layer.update()
wipe();lib=new('Pustaka tanaman');lib.hide_render=True;nature=new('Tanaman')
# ---------------------------------------------------------------- bentuk daun, kelopak, bilah
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Mesh:
    def __init__(m):m.p=[];m.n=[];m.c=[];m.u=[];m.f=[];m.k=0
    def add(m,p,n,c,u,f):
        q=len(p);m.p.append(p);m.n.append(n);m.c.append(c);m.u.append(u);m.f.append(np.asarray(f)+m.k);m.k+=q
    def done(m):return [np.concatenate(a).astype('f') if a is not m.f else np.concatenate(a) for a in (m.p,m.n,m.c,m.u,m.f)]
LEAF=((0,.06),(.20,.74),(.46,1.),(.76,.64),(1,.0));PETAL=((0,.16),(.42,.80),(.80,1.),(1.,.52));PETAL3=((0,.16),(.62,1.),(1.,.55));LANCE=((0,.35),(.30,1.),(.68,.72),(1,.0))
def blades(m,base,d,up,L,W,curl,fold,col,ao,rows=LEAF):
    """N daun sekaligus: 4 baris x 3 titik, tulang tengah dilipat, ujung melengkung."""
    n=len(base);d=unit(d);side=unit(np.cross(d,up));nor=np.cross(side,d);L,W,curl,fold,ao=[np.broadcast_to(np.asarray(a,'f'),(n,)) for a in (L,W,curl,fold,ao)]
    K=len(rows)*3;P=np.zeros((n,K,3));U=np.zeros((n,K,2));A=np.zeros((n,K))
    for r,(t,w) in enumerate(rows):
        a=curl*t;k=np.where(np.abs(curl)<1e-3,t,np.sin(a)/np.where(np.abs(curl)<1e-3,1,curl));h=np.where(np.abs(curl)<1e-3,0,(1-np.cos(a))/np.where(np.abs(curl)<1e-3,1,curl))
        c=base+d*(L*k)[:,None]-nor*(L*h)[:,None]
        for j,e in enumerate((-1,0,1)):
            tip=d*(L*.075)[:,None] if r==len(rows)-1 and w and not e else 0
            P[:,r*3+j]=c+tip+side*(e*W*w*.5)[:,None]+nor*(abs(e)*fold*W*w*.5)[:,None];U[:,r*3+j]=(.5+.5*e,t);A[:,r*3+j]=ao*(.72+.28*t)
    q=[(r*3+j,r*3+j+1,r*3+j+4,r*3+j+3) for r in range(len(rows)-1) for j in range(2)]
    tri=np.array([t for a,b,c,e in q for t in ((a,b,c),(a,c,e))]);tri=tri[[*range(len(tri)-3),len(tri)-2]] if rows[-1][1]==0 else tri
    N=np.zeros_like(P)
    for a,b,c in tri:
        g=np.cross(P[:,b]-P[:,a],P[:,c]-P[:,a])
        for i in (a,b,c):N[:,i]+=g
    N=unit(N);C=np.concatenate([np.repeat(np.asarray(col)[:,None],K,1),A[...,None]],-1)
    F=(tri[None]+np.arange(n)[:,None,None]*K).reshape(-1,3)
    m.add(P.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,4),U.reshape(-1,2),F)
def around(n,a0=0):
    t=a0+np.arange(n)*2*np.pi/n+rng.normal(0,.12,n);return np.stack([np.cos(t),np.sin(t),np.zeros(n)],1)
def tones(n,a,b,var=.18):
    t=rng.random((n,1));return (np.array(a)*(1-t)+np.array(b)*t)*np.exp(rng.normal(0,var,(n,1)))
def flower(m,c,axis,r,outer=9,inner=6,rows=PETAL):
    """Bunga putih dua lapis dengan benang sari kuning."""
    axis=unit(np.asarray(axis,float));x=unit(np.cross(axis,[.3,.9,.1]));y=np.cross(axis,x)
    for cnt,L,lift,w,tint in ((outer,1.,.16,.50,(.90,.885,.82)),(inner,.62,.62,.44,(.95,.94,.87))):
        if not cnt:continue
        q=around(cnt,rng.random()*6);d=q[:,:1]*x+q[:,1:2]*y+axis*(lift+rng.normal(0,.07,(cnt,1)))
        blades(m,np.repeat(c[None],cnt,0)+unit(d)*r*.10,d,np.repeat(axis[None],cnt,0),r*L*rng.uniform(.9,1.08,cnt),r*w,rng.uniform(.35,.75,cnt)*(1 if lift<.4 else -.5),.16,tones(cnt,tint,tint,.03),1. if lift<.4 else .93,rows)
    k=8;t=np.arange(k)*2*np.pi/k;ring=c+(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y)*r*.19+axis*r*.07;p=np.concatenate([[c+axis*r*.24],ring])
    m.add(p,unit(p-c),np.tile([.80,.47,.055,.95],(k+1,1)),np.full((k+1,2),.5),[(0,1+i,1+(i+1)%k) for i in range(k)])
def stems(m,a,b,w,col=(.10,.19,.045)):
    n=len(a);d=b-a;blades(m,a,d,np.tile([.31,.17,.9],(n,1))+0,np.linalg.norm(d,axis=1),w,0.,.5,np.tile(col,(n,1)),.8,((0,1.),(.4,.9),(.8,.8),(1,.7)))
GREEN=dict(deep=(.030,.092,.020),mid=(.058,.150,.030),lime=(.135,.235,.040),fresh=(.095,.205,.036))
def clump(k):
    """Rumpun bunga putih setinggi 14-25 cm di atas tanah."""
    leaf,pet=Mesh(),Mesh();n=44;q=around(n,k);r=rng.random((n,1))**.6
    d=q*(.35+1.0*r)+[0,0,1.]*(1.25-.75*r)
    blades(leaf,q*r*.055,d,np.tile([0,0,1.],(n,1))+q*.01,rng.uniform(.085,.17,n),rng.uniform(.016,.029,n),rng.uniform(.4,1.2,n),.30,tones(n,GREEN['mid'],GREEN['fresh']),.42+.5*r[:,0],LANCE)
    n=7+k%3;a=k+np.arange(n)*2.4;rr=.115*np.sqrt((np.arange(n)+.5)/n);top=np.stack([rr*np.cos(a),rr*np.sin(a),rng.uniform(.145,.235,n)],1)
    stems(leaf,top*[.35,.35,0],top,.0042)
    # Bunga rendah di tepi rumpun supaya bedengan penuh juga dari samping.
    a=k*.7+np.arange(4)*1.571+rng.normal(0,.3,4);low=np.stack([.125*np.cos(a),.125*np.sin(a),rng.uniform(.075,.125,4)],1);stems(leaf,low*[.3,.3,0],low,.0042)
    for c in low:flower(pet,c,[c[0]*7,c[1]*7,1.],rng.uniform(.025,.034),8,5)
    for c in top:flower(pet,c,[c[0]*2.6+rng.normal(0,.12)+.10,c[1]*2.6+rng.normal(0,.12),1.],rng.uniform(.027,.040))
    return leaf,pet
def cover(k):
    leaf=Mesh();n=64;t=rng.random(n)*6.28;r=.15*np.sqrt(rng.random(n));p=np.stack([r*np.cos(t),r*np.sin(t),rng.uniform(.012,.045,n)],1);d=np.stack([np.cos(t*3+k),np.sin(t*3+k),rng.uniform(-.1,.5,n)],1)
    blades(leaf,p,d,np.tile([0,0,1.],(n,1)),rng.uniform(.024,.045,n),rng.uniform(.015,.024,n),rng.uniform(.2,.9,n),.25,tones(n,GREEN['deep'],GREEN['fresh']),.45+p[:,2]*11);return leaf,None
def shrub(k,flowers=11,n=255):
    """Semak setinggi 1 satuan: tajuk beberapa gugus, daun menghadap cahaya, ranting di dalam."""
    leaf,pet=Mesh(),Mesh();g=7;a=np.arange(g)*2.4+k;rr=.30*np.sqrt(np.arange(g)/g);c=np.stack([rr*np.cos(a),rr*np.sin(a),np.where(np.arange(g)%2,rng.uniform(.20,.34,g),rng.uniform(.50,.68,g))],1);w=rng.uniform(.23,.32,g)
    i=rng.integers(0,g,n);u=unit(rng.normal(size=(n,3))+[0,0,.25]);p=c[i]+u*(w[i]*rng.uniform(.55,1.03,n))[:,None];p[:,2]=np.where(p[:,2]<.04,rng.uniform(.04,.2,n),p[:,2])
    depth=np.min(np.linalg.norm(p[:,None]-c[None],axis=2)/w,axis=1);out=unit(p-[0,0,.35])
    d=unit(u*.9+rng.normal(0,.55,(n,3))+[0,0,.12]);up=unit(out*.8+[0,0,.9]+rng.normal(0,.25,(n,3)))
    ao=np.clip(.16+.62*np.clip(depth-.35,0,1)**1.2+.36*p[:,2],.12,1)
    col=tones(n,GREEN['deep'],GREEN['mid'],.2);young=(p[:,2]>.62)&(rng.random(n)<.42);col[young]=tones(young.sum(),GREEN['fresh'],GREEN['lime'],.12)
    blades(leaf,p,d,up,rng.uniform(.115,.20,n),rng.uniform(.056,.092,n),rng.uniform(.25,1.0,n),rng.uniform(.14,.34,n),col,ao)
    a=np.zeros((g,3));a[:,:2]=c[:,:2]*.2;stems(leaf,a,c,.020,(.075,.052,.030))
    q=unit(rng.normal(size=(flowers,3))+[.25,0,.75]);j=rng.integers(0,g,flowers)
    for t,o in zip(q,j):
        f=c[o]+t*w[o]*1.04
        if f[2]>.3:flower(pet,f,t+[0,0,.45],rng.uniform(.050,.068),7,0,PETAL3)
    return leaf,pet
def fern(k):
    leaf=Mesh();n=10
    for v in around(n,k):
        L=rng.uniform(.7,1.);m=15;t=np.linspace(.12,1,m);rise=rng.uniform(1.0,1.5);mid=np.stack([v[0]*L*t,v[1]*L*t,L*(rise*t-1.15*t*t)*.72+.02],1);tan=unit(np.gradient(mid,axis=0));side=np.cross(tan,[0,0,1.]);w=.21*L*np.sin(np.pi*np.clip(t*.86+.10,0,1))
        for e in (-1,1):blades(leaf,mid,side*e+tan*.45,np.tile([0,0,1.],(m,1)),w,w*.27+.008,.6,.2,tones(m,GREEN['mid'],GREEN['fresh'],.08),.38+.6*t)
    return leaf,None
def reed(k):
    leaf=Mesh();n=34;q=around(n,k);r=rng.random((n,1));blades(leaf,q*r*.07,q*(.15+.55*r)+[0,0,1.],np.tile([0,0,1.],(n,1))+q*.02,rng.uniform(.6,1.05,n),rng.uniform(.020,.034,n),rng.uniform(.5,1.5,n),.35,tones(n,GREEN['fresh'],(.21,.27,.075),.12),.5+.4*r[:,0],LANCE);return leaf,None
def tuft(k):
    """Rumput halaman setinggi 1 satuan. Bilah tiga segitiga agar ringan."""
    m=Mesh();n=15;t=rng.random(n)*6.28;r=1.25*np.sqrt(rng.random(n));p=np.stack([r*np.cos(t),r*np.sin(t),np.zeros(n)],1);a=rng.random(n)*6.28;lean=rng.uniform(.15,.95,n);h=rng.uniform(.55,1.08,n);v=np.stack([np.cos(a),np.sin(a),np.zeros(n)],1);sd=np.stack([-np.sin(a),np.cos(a),np.zeros(n)],1);w=rng.uniform(.045,.080,n)
    P=np.zeros((n,5,3));up=np.array([0,0,1.])
    for i,(b,e) in enumerate(((0,-1),(0,1),(.55,-.75),(.55,.75),(1,0))):P[:,i]=p+v*(lean*b*b)[:,None]*h[:,None]+up*(h*b*(1-.16*b*lean))[:,None]+sd*(e*w)[:,None]
    # Normal condong ke atas supaya halaman terbaca sebagai satu permukaan lembut.
    N=np.repeat(unit(np.cross(sd,v*.45+up)*-1*.55+up)[:,None],5,1);T=np.array([0,0,.55,.55,1.])[None,:,None]
    c=tones(n,(.070,.150,.024),(.185,.270,.055),.20)[:,None]*(.38+.85*T);dry=rng.random(n)<.05;c[dry]=np.array([.29,.25,.115])*(.55+.5*T);C=np.concatenate([c,np.repeat(.42+.58*T,n,0)],-1)
    U=np.zeros((n,5,2));U[...,0]=.3;U[...,1]=T[...,0]
    m.add(P.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,4),U.reshape(-1,2),(np.array([(0,1,2),(1,3,2),(2,3,4)])[None]+np.arange(n)[:,None,None]*5).reshape(-1,3));return m,None
def soilbed():
    """Permukaan tanah gembur setinggi 8 cm, ukuran bedengan tetap 2,20 x 0,80 m."""
    nx,ny=111,41;x=np.linspace(-1.1,1.1,nx);y=np.linspace(-.4,.4,ny);X,Y=np.meshgrid(x,y,indexing='ij');q=Noise(8);e=step(0,.05,np.minimum(1.1-np.abs(X),.4-np.abs(Y)))
    Z=.072+e*(.010+.012*q.fbm(X*9,Y*9,3)+.006*np.abs(q(X*31,Y*31)))
    i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij');a=i*ny+j;return np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([a,a+ny,a+ny+1,a+1],-1).reshape(-1,4)
# ---------------------------------------------------------------- material Cycles
TILE=dict(Granite=.45,Basalt=.45,Ivory=.6,Concrete=1.1,Paver=.62,Soil=.55,Wood=.8,Lawn=1.15)
def image(path,data=False):
    i=B.data.images.load(str(path),check_existing=True);i.colorspace_settings.name='Non-Color' if data else 'sRGB';return i
def surface(name):
    m=B.data.materials.get(name) or B.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();return m,Nodes(m.node_tree)
def panorama_node(N,d):
    """Strip panorama menurut arah; mengembalikan radiansi dan elevasi dalam derajat."""
    q=N.n('ShaderNodeSeparateXYZ',{0:d});az=N.m('ADD',N.m('DIVIDE',N.m('ARCTAN2',q.outputs[0],q.outputs[1]),2*math.pi),.5);e=N.m('MULTIPLY',N.m('ARCSINE',q.outputs[2]),180/math.pi)
    v=N.m('DIVIDE',N.m('SUBTRACT',e,LAT[0]),LAT[1]-LAT[0]);t=N.n('ShaderNodeTexImage',{0:N.n('ShaderNodeCombineXYZ',{0:az,1:N.m('MINIMUM',N.m('MAXIMUM',v,.012),.996)})},interpolation='Cubic',image=image(tex/'mountain_day.jpg'));t.name=t.label='Strip'
    return N.mix(1.,t.outputs[0],(STRIP_SCALE,)*3+(1,),'MULTIPLY'),e
def stone(name,file=None,rough=0.,strength=1.):
    m,N=surface(name);p=N.n('ShaderNodeNewGeometry').outputs['Position'];file=file or name.lower()
    if name=='Lawn':file='turf'
    v=N.n('ShaderNodeVectorMath',{0:p,3:1/TILE[name]},operation='SCALE').outputs[0]
    c=N.n('ShaderNodeTexImage',{0:v},image=image(tex/f'{file}_c.jpg'),projection='BOX',projection_blend=.05).outputs[0]
    n=N.n('ShaderNodeSeparateColor',{0:N.n('ShaderNodeTexImage',{0:v},image=image(tex/f'{file}_n.jpg',True),projection='BOX',projection_blend=.05)})
    info=N.n('ShaderNodeObjectInfo').outputs['Random']
    if name in('Paver','Concrete','Wood'):c=N.mix(1.,c,N.ramp(info,[(0,(.86,.86,.87)),(1,(1.10,1.09,1.07))]),'MULTIPLY')
    if name=='Lawn':
        big=N.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.45,'Detail':4.}).outputs[0];c=N.mix(1.,c,N.ramp(big,[(.3,(.80,.86,.80)),(.7,(1.22,1.14,1.05))]),'MULTIPLY')
    h=N.n('ShaderNodeRGBToBW',{0:c}).outputs[0]
    bump=N.n('ShaderNodeBump',{'Height':h,'Distance':.0012 if name in('Granite','Paver','Concrete') else .0002 if name=='Basalt' else .004,'Strength':.35*strength})
    b=N.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.m('ADD',n.outputs[2],rough),'Normal':bump})
    if name=='Lawn':
        # Padang jauh melebur ke panorama menurut arah pandang, sama dengan Web/garden.js.
        d=N.n('ShaderNodeVectorMath',{0:N.n('ShaderNodeNewGeometry').outputs['Incoming'],3:-1.},operation='SCALE').outputs[0];t,e=panorama_node(N,d)
        near=pixels(tex/'mountain_day.jpg')[-14:].mean((0,1));near=np.where(near<.04045,near/12.92,((near+.055)/1.055)**2.4)*STRIP_SCALE
        patch=N.ramp(N.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.9,'Detail':6.,'Roughness':.65}).outputs[0],[(.3,(.72,.74,.70)),(.7,(1.22,1.2,1.15))])
        band=N.n('ShaderNodeMapRange',{0:e,1:-4.75,2:-4.2}).outputs[0];far=N.mix(band,N.mix(1.,(*map(float,near),1),patch,'MULTIPLY'),t)
        k=N.m('MULTIPLY',N.n('ShaderNodeMapRange',{0:e,1:-10.,2:-4.6},interpolation_type='SMOOTHSTEP').outputs[0],N.n('ShaderNodeLightPath').outputs['Is Camera Ray'])
        b=N.n('ShaderNodeMixShader',{0:k,1:b,2:N.n('ShaderNodeEmission',{0:far,1:1.})});m.cycles.emission_sampling='NONE'
    N.n('ShaderNodeOutputMaterial',{0:b});return m
def plain(name,c,rough,metal=0.):
    m,N=surface(name);N.n('ShaderNodeOutputMaterial',{0:N.n('ShaderNodeBsdfPrincipled',{'Base Color':(*c,1),'Roughness':rough,'Metallic':metal})});return m
def green(name,trans,textured):
    k=1.45 if name=='Blade' else 1.   # rumput rapat saling membayangi di Cycles
    m,N=surface(name);c=N.n('ShaderNodeVertexColor',layer_name='Col').outputs[0]
    if textured:c=N.mix(1.,c,N.n('ShaderNodeTexImage',image=image(tex/'leaf_c.jpg')).outputs[0],'MULTIPLY')
    c=N.mix(1.,c,N.ramp(N.n('ShaderNodeObjectInfo').outputs['Random'],[(0,tuple(v*k for v in (.84,.88,.84))),(1,tuple(v*k for v in (1.16,1.12,1.06)))]),'MULTIPLY') if name!='Petal' else c
    t=N.mix(1.,c,(1.45,1.55,.75,1) if name!='Petal' else (1,.98,.92,1),'MULTIPLY')
    b=N.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.42 if textured else .62,'Specular IOR Level':.45 if textured else .25})
    N.n('ShaderNodeOutputMaterial',{0:N.n('ShaderNodeMixShader',{0:trans,1:b,2:N.n('ShaderNodeBsdfTranslucent',{0:t})})});return m
for k in ('Granite','Basalt','Ivory','Concrete','Paver','Soil','Wood','Lawn'):stone(k)
plain('White',(.90,.89,.84),.5);plain('Gold',(.95,.66,.27),.34,.55);plain('Iron',(.016,.019,.019),.38,.35)
MAT={'Leaf':green('Leaf',.30,True),'Petal':green('Petal',.32,False),'Blade':green('Blade',.30,False)}
# ---------------------------------------------------------------- pustaka dan penempatan
parts=[];kinds={};order=[]
def proto(name,maker,variants,mat='Leaf'):
    kinds[name]=[]
    for k in range(variants):
        a,b=maker(k);both=[(mat,a.done())]+([('Petal',b.done())] if b and b.p else [])
        verts=np.concatenate([d[0] for _,d in both]);d=B.data.meshes.new(f'{name} {k}');off=0;F=[];mi=[]
        for i,(mm,(p,n,c,u,f)) in enumerate(both):F.append(f+off);mi+=[i]*len(f);off+=len(p);d.materials.append(MAT[mm])
        F=np.concatenate(F);d.from_pydata(verts.tolist(),[],F.tolist());d.polygons.foreach_set('material_index',mi);d.polygons.foreach_set('use_smooth',[True]*len(F))
        ca=d.color_attributes.new('Col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.concatenate([d2[2] for _,d2 in both]).ravel())
        uv=d.uv_layers.new(name='UVMap');uu=np.concatenate([d2[3] for _,d2 in both]);uv.data.foreach_set('uv',uu[F.ravel()].astype('f').ravel());d.update()
        o=B.data.objects.new(f'{name} {k}',d);order.append(o);kinds[name].append((len(order)-1,both))
        c=B.data.collections.new(f'Tanaman {name}') if k==0 else B.data.collections[f'Tanaman {name}']
        if k==0:lib.children.link(c)
        c.objects.link(o)
    B.context.view_layer.update()
    for k,_ in kinds[name]:order[k].hide_set(True)
placed=[]
def place(name,pos,scale,rot=None,share=1.):
    pos=np.asarray(pos,float).reshape(-1,3);n=len(pos);scale=np.broadcast_to(scale,(n,));rot=rng.random(n)*6.28 if rot is None else rot;idx=np.arange(n)%len(kinds[name]) if n<60 else rng.integers(0,len(kinds[name]),n)
    scatter('Sebar '+name+(' %d'%len(placed)),B.data.collections['Tanaman '+name],pos,rot,scale,idx,nature);placed.append((name,pos,scale,rot,idx,share))
proto('Rumpun',clump,4);proto('Penutup',cover,2);proto('Semak',shrub,4);proto('Pakis',fern,2);proto('Ilalang',reed,2);proto('Rumput',tuft,4,'Blade')
u=lambda a,b,n:rng.uniform(a,b,n)
for y in (1.35,-.08):
    i,l=np.meshgrid(np.arange(8),np.arange(3),indexing='ij');i,l=i.ravel(),l.ravel();n=len(i)
    place('Rumpun',np.stack([-1.105+i*.232+u(-.03,.03,n),y+(l-1)*.237+u(-.03,.03,n),np.full(n,.076)],1),np.where(i==0,.82,u(.92,1.10,n)))
    n=46;place('Penutup',np.stack([u(-1.38,.62,n),y+u(-.33,.33,n),np.full(n,.074)],1),u(.8,1.25,n))
n=14;i=np.arange(n);place('Semak',np.stack([-1.64+i*.18,np.full(n,2.125)+u(-.02,.02,n),np.zeros(n)],1),u(.27,.40,n))
j=np.arange(62);bx=np.where(j<30,-3.34+.24*np.sin(j),-4+(j-30)*.26);by=np.where(j<30,-4+j*.29,3.51+.23*np.cos(j));h=u(.50,1.12,62)
side=np.where(j<30,1.,0.)
place('Semak',np.stack([bx,by,np.full(62,-.03)],1),h*1.02)
k=j[::2];place('Semak',np.stack([bx-side*u(.35,.6,62)+(1-side)*u(-.2,.2,62),by+(1-side)*u(.35,.6,62),np.full(62,-.03)],1)[k],(h*u(.9,1.25,62))[k])
k=j[::3];place('Pakis',np.stack([bx[k]+side[k]*u(.36,.5,len(k)),by[k]-(1-side[k])*u(.36,.5,len(k)),np.full(len(k),-.015)],1),u(.30,.46,len(k)))
k=j[1::4];place('Ilalang',np.stack([bx[k]+side[k]*.30,by[k]-(1-side[k])*.30,np.full(len(k),-.015)],1),u(.42,.72,len(k)))
# Rumput tinggi menyebar di padang belakang; sisi kamera tetap terbuka.
p=rng.uniform(-15,15,(900,2));ok=(p[:,0]-p[:,1]<-1.5)&((p[:,0]<-4.9)|(p[:,1]>4.9));p=p[ok][:110]
place('Ilalang',np.c_[p,np.full(len(p),-.02)],u(.22,.58,len(p)))
def lawn(n):
    """Rumput mengisi halaman, kecuali batu jalur, area doa, bedengan, kerb dan pondasi pagar."""
    r=np.where(rng.random(n)<.72,1,1.5)[:,None];p=rng.uniform(-5.6,5.6,(n,2))*r;x,y=p.T;ins=(np.abs(x)<2.0)&(np.abs(y)<2.5)
    bad=ins&((x>.81)|(np.abs(x)>1.79)|(np.abs(y)>2.29)|((x>-1.63)&((np.abs(y-1.35)<.53)|(np.abs(y+.08)<.53)|((y<-.83)&(y>-2.03)))))
    bad|=(np.abs(x)<2.03)&(np.abs(y)<2.53)&~ins;p=p[~bad];return np.c_[p,np.where(ins[~bad],0,-.0155)]
p=lawn(90000);place('Rumput',p,u(.034,.066,len(p)),share=13500/len(p))
# ---------------------------------------------------------------- tanah
for name in list(cols['Common'].objects.keys()):
    o=cols['Common'].objects[name]
    if o.name.startswith('Lawn'):o.data.materials.clear();o.data.materials.append(B.data.materials['Lawn'])
P,F=soilbed()
for g in 'ABC':
    for o in cols[g].objects:
        if o.name.startswith('Soil'):
            y=o.location.y;d=B.data.meshes.new('Soil');d.from_pydata(P.tolist(),[],F.tolist());d.materials.append(B.data.materials['Soil']);d.polygons.foreach_set('use_smooth',[True]*len(F));o.modifiers.clear();o.data=d;o.location=(-.39,y,0)
r=np.concatenate([[0],np.geomspace(1.2,420,46)]);t=np.linspace(0,2*np.pi,96,endpoint=False);R,T=np.meshgrid(r,t,indexing='ij')
i,j=np.meshgrid(np.arange(len(r)-1),np.arange(96),indexing='ij');k=(j+1)%96;f=np.stack([i*96+j,(i+1)*96+j,(i+1)*96+k,i*96+k],-1).reshape(-1,4)
d=B.data.meshes.new('Padang');d.from_pydata(np.stack([R*np.cos(T),R*np.sin(T),np.full(R.shape,-.016)],-1).reshape(-1,3).tolist(),[],f.tolist());d.materials.append(B.data.materials['Lawn']);meadow=B.data.objects.new('Padang',d);nature.objects.link(meadow)
# Tepi bevel halus: permukaan datar tetap datar karena modifier memakai harden normals.
for g in ARCH:
    for o in cols[g].objects:
        if o.type=='MESH' and o.modifiers:o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
# ---------------------------------------------------------------- cahaya dan latar
for l in SUN:
    o=lamp(l);o.data.energy=GARDEN_SUN[l];o.data.angle=.024;nature.objects.link(o);o.hide_render=o.hide_viewport=l!='day'
w=s.world;w.use_nodes=True;w.node_tree.nodes.clear();N=Nodes(w.node_tree)
lit,_=panorama_node(N,N.n('ShaderNodeTexCoord').outputs['Generated'])
N.n('ShaderNodeOutputWorld',{0:N.n('ShaderNodeBackground',{0:N.mix(N.n('ShaderNodeLightPath').outputs['Is Camera Ray'],sky(w.node_tree,'day',strength=SKY_POWER['day']*AMBIENT),lit),1:1.})})
# ---------------------------------------------------------------- ekspor web
def split(p,n,c,f,L):
    """Pecah sisi panjang agar oklusi per titik punya resolusi cukup; pola konsisten antar segitiga."""
    v=np.concatenate([p,n,c],1)[f]
    for _ in range(7):
        e=np.linalg.norm(v[:,[1,2,0],:3]-v[:,:,:3],axis=2)>L
        if not e.any():break
        out=[v[~e.any(1)]];mid=(v+v[:,[1,2,0]])/2
        for code in range(1,8):
            q=(e@[1,2,4])==code
            if not q.any():continue
            a,m=v[q],mid[q];V=lambda i:a[:,i];M=lambda i:m[:,i]
            if code==7:T=[(V(0),M(0),M(2)),(M(0),V(1),M(1)),(M(2),M(1),V(2)),(M(0),M(1),M(2))]
            elif code in(1,2,4):
                i={1:0,2:1,4:2}[code];T=[(V(i),M(i),V((i+2)%3)),(M(i),V((i+1)%3),V((i+2)%3))]
            else:
                i={6:0,5:1,3:2}[code];j,k=(i+1)%3,(i+2)%3;T=[(V(k),M(k),M(j)),(M(k),V(i),V(j)),(M(k),V(j),M(j))]
            out+=[np.stack(t,1) for t in T]
        v=np.concatenate(out)
    return v.reshape(-1,v.shape[2])
def arch(group):
    """Kumpulkan segitiga per material beserta normal sudut dan warna acak per bagian."""
    B.context.view_layer.update();dg=B.context.evaluated_depsgraph_get();out={};saved=[]
    for o in cols[group].objects:
        if o.type=='FONT':
            c=o.data;saved.append((c,c.resolution_u,c.bevel_depth,c.offset));c.offset=c.bevel_depth;c.bevel_depth=0;c.resolution_u=4
    dg=B.context.evaluated_depsgraph_get()
    for q,o in enumerate(cols[group].objects):
        ev=o.evaluated_get(dg);d=ev.to_mesh();d.calc_loop_triangles();name=(o.data.materials[0]).name
        co=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        cn=np.empty(len(d.loops)*3,'f');d.corner_normals.foreach_get('vector',cn);cn=unit(cn.reshape(-1,3)@M[:3,:3].T)
        vi=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',vi);lt=np.empty(len(d.loop_triangles)*3,'i');d.loop_triangles.foreach_get('loops',lt)
        t=1.
        if name in('Paver','Concrete','Wood'):t=rng.uniform(.87,1.08)
        c=np.ones((len(lt),3))*t*(rng.uniform(.985,1.015,3) if t!=1 else 1)
        text=o.type=='FONT';ev.to_mesh_clear();P,Q=co[vi[lt]],cn[lt];T=P.reshape(-1,3,3)
        # Pastikan arah muka ke luar; volume negatif berarti urutan titik terbalik.
        if name!='Soil' and np.einsum('ij,ij->',T[:,0]-T.mean((0,1)),np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))<0:print('balik',o.name);P=T[:,::-1].reshape(-1,3);Q=-Q.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        out.setdefault(name,[]).append((P,Q,c,text))
    for c,a,b,e in saved:c.resolution_u,c.bevel_depth,c.offset=a,b,e
    return out
def bvh(tris):return BVHTree.FromPolygons(tris.reshape(-1,3).tolist(),np.arange(len(tris)*3).reshape(-1,3).tolist())
fib=np.arange(40)+.5;DIR=np.stack([np.cos(fib*2.399963)*np.sqrt(fib/40),np.sin(fib*2.399963)*np.sqrt(fib/40),np.sqrt(1-fib/40)],1)
def occlusion(p,n,trees,reach=.9):
    """Oklusi ambien berbobot kosinus, 40 arah per titik."""
    t=unit(np.cross(n,np.where(np.abs(n[:,2:])<.9,[[0,0,1.]],[[1.,0,0]])));b=np.cross(n,t);a=np.ones(len(p))
    for i in range(len(p)):
        o=p[i]+n[i]*.004;hit=0
        for v in DIR@np.stack([t[i],b[i],n[i]]):
            for q in trees:
                z=q.ray_cast(o,v,reach)[3]
                if z is not None:hit+=1-.55*z/reach;break
        a[i]=1-hit/40
    return a
def write():
    data=bytearray();meta=[]
    def put(a):
        while len(data)%4:data.append(0)
        o=len(data);data.extend(a.tobytes());return o
    def part(group,mat,p,n,c,uv,f,inst=None):
        p=np.stack([p[:,0],p[:,2],-p[:,1]],1);n=np.stack([n[:,0],n[:,2],-n[:,1]],1);lo=p.min(0);k=float(max((p.max(0)-lo).max(),1e-6))
        rows=np.concatenate([np.round((p-lo)/k*65535),np.round(np.clip(n,-1,1)*127)+128,np.round(np.clip(np.where(np.arange(4)<3,np.sqrt(np.clip(c/1.21,0,1)),c),0,1)*255)]+([np.round(np.clip(uv,0,1)*255)] if uv is not None else []),1).astype(np.uint16)
        q,inv=np.unique(rows,axis=0,return_inverse=True);inv=inv.ravel()[f.ravel()];
        first=np.full(len(q),len(inv));np.minimum.at(first,inv,np.arange(len(inv)));rank=np.argsort(first);back=np.empty_like(rank);back[rank]=np.arange(len(rank));q=q[rank];ix=back[inv]
        e=dict(g=group,m=mat,n=len(q),i=len(ix),lo=[round(float(v),6) for v in lo],k=k,p=put(q[:,:3]),nr=put((q[:,3:6].astype(int)-128).astype(np.int8)),c=put(q[:,6:10].astype(np.uint8)),ix=put(ix.astype(np.uint32 if len(q)>65535 else np.uint16)))
        if uv is not None:e['u']=put(q[:,10:12].astype(np.uint8))
        if inst is not None:e['inst']=inst
        meta.append(e)
    A={g:arch(g) for g in ARCH};flat={g:np.concatenate([t[0] for m in A[g].values() for t in m if not t[3]]).reshape(-1,3,3) for g in ARCH}
    plants=[]
    for name,pos,sc,rot,idx,share in placed:
        if name in('Rumput','Penutup','Ilalang','Pakis'):continue
        for v,(oi,both) in enumerate(kinds[name]):
            tri=np.concatenate([d[0][d[4]] for _,d in both])
            for i in np.nonzero(idx==v)[0]:
                if np.abs(pos[i]).max()<5:
                    c,q=math.cos(rot[i]),math.sin(rot[i]);plants.append(tri@np.array([[c,q,0],[-q,c,0],[0,0,1]])*sc[i]+pos[i])
    shared=[bvh(np.concatenate([flat['Common'],flat['Gate']])),bvh(np.concatenate(plants)),bvh(np.array([[[-9,-9,-.02],[9,-9,-.02],[0,14,-.02]]]))]
    each={g:bvh(flat[g]) for g in 'ABC'}
    for g in ARCH:
        for mat,items in A[g].items():
            for text in (False,True):
                it=[t for t in items if t[3]==text]
                if not it:continue
                p,n,c=[np.concatenate([t[i] for t in it]) for i in range(3)];f=np.arange(len(p)).reshape(-1,3)
                if text or mat in('White','Gold','Lawn') or (g=='C' and mat=='Iron'):a=np.ones(len(p))
                else:
                    if mat not in('Iron','Soil'):
                        v=split(p,n,c,f,.17);p,n,c=v[:,:3],unit(v[:,3:6]),v[:,6:9]
                    key=np.round(np.c_[p*2000,n*50]).astype(int);q,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);a=occlusion(p[first],n[first],shared+[each[g if g in each else 'A']])[inv.ravel()]
                print(g,mat,'teks' if text else '',len(p)//3,'segitiga, AO',a.mean().round(2),flush=True);part(g,mat,p,n,np.c_[c,a],None,np.arange(len(p)))
    d=meadow.data;p=np.array([v.co for v in d.vertices]);f=np.array([[a,b,c,a,c,e] for a,b,c,e in (q.vertices for q in d.polygons)]).reshape(-1,3);part('Meadow','Lawn',p,np.tile([0,0,1.],(len(p),1)),np.ones((len(p),4)),None,f)
    for name in kinds:
        for v,(oi,both) in enumerate(kinds[name]):
            rows=[]
            for nm,pos,sc,rot,idx,share in placed:
                if nm!=name:continue
                q=np.nonzero(idx==v)[0];q=q[:max(1,round(len(q)*share))]
                if len(q):rows.append(np.c_[pos[q,0]*1000,pos[q,2]*1000,-pos[q,1]*1000,(rot[q]%(2*math.pi))*5000,sc[q]*10000])
            r=np.round(np.concatenate(rows)).astype(np.int16);inst=dict(o=put(r),n=len(r))
            for mm,(p,n,c,uu,f) in both:part(name,mm,p,n,c,uu,f,inst)
    head=json.dumps(dict(parts=meta),separators=(',',':')).encode();head+=b' '*(-len(head)%4);raw=b'TMN1'+struct.pack('<I',len(head))+head+bytes(data);(web/'Taman.bin').write_bytes(gzip.compress(raw,9,mtime=0))
    total=sum(e['i']//3*(e['inst']['n'] if 'inst' in e else 1) for e in meta if e['g'] not in 'BC');print('Taman.bin',len(raw),'->',(web/'Taman.bin').stat().st_size,'byte;',total,'segitiga untuk model A',flush=True)
    for e in meta:
        if 'inst' in e:print(e['g'],e['m'],e['i']//3,'x',e['inst']['n'],flush=True)
def ground_ao():
    """Oklusi ambien permukaan tanah 13 x 13 m dari Cycles. Pakai (x+6.5)/13 dan (y+6.5)/13."""
    for g in 'ABC':cols[g].hide_render=g!='A'
    hidden=[o for o in nature.objects if o.name.startswith('Sebar Rumput') or o.name=='Padang'];lawnbox=[o for o in cols['Common'].objects if o.name.startswith('Lawn')]
    for o in hidden+lawnbox:o.hide_render=True
    d=B.data.meshes.new('AO');d.from_pydata([(-6.5,-6.5,.003),(6.5,-6.5,.003),(6.5,6.5,.003),(-6.5,6.5,.003)],[],[(0,1,2,3)]);d.uv_layers.new().data.foreach_set('uv',[0,0,1,0,1,1,0,1]);o=B.data.objects.new('AO',d);nature.objects.link(o)
    m=B.data.materials.new('AO');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=B.data.images.new('AO',1024,1024);t.image.colorspace_settings.name='Non-Color';m.node_tree.nodes.active=t;d.materials.append(m)
    cycles(s,48);s.cycles.use_denoising=False;s.world.light_settings.distance=1.;B.context.view_layer.objects.active=o
    for q in B.context.selected_objects:q.select_set(False)
    o.select_set(True);B.ops.object.bake(type='AO',margin=0);a=np.empty(1024*1024*4,'f');t.image.pixels.foreach_get(a);a=a.reshape(1024,1024,4)[...,0]
    for x in (0,1):a=(np.roll(a,1,x)+2*a+np.roll(a,-1,x))/4
    a=np.clip(a,0,1);i=B.data.images.new('g',1024,1024);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(np.dstack([a,a,a,np.ones_like(a)]).astype('f').ravel());s.view_settings.view_transform='Raw';s.view_settings.look='None';s.view_settings.exposure=0;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.image_settings.color_mode='BW';i.save_render(str(tex/'ground.jpg'),scene=s);s.render.image_settings.color_mode='RGB';print('ground.jpg',a.mean(),flush=True)
    for q in hidden+lawnbox:q.hide_render=False
    B.data.objects.remove(o,do_unlink=True)
if '--noweb' not in sys.argv:write();ground_ao()
for g in 'ABC':cols[g].hide_render=cols[g].hide_viewport=g!='A'
cycles(s,32);s.cycles.adaptive_threshold=.03;s.cycles.max_bounces=5;s.render.resolution_x,s.render.resolution_y=1600,1000;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - High Contrast';s.view_settings.exposure=.36
cam=s.camera;cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(40);cam.location=EYE;cam.rotation_euler=(Vector(LOOK)-Vector(EYE)).to_track_quat('-Z','Y').to_euler()
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
B.data.orphans_purge(do_recursive=True);B.ops.file.make_paths_relative() if B.data.filepath else None
if '--nosave' not in sys.argv:
    for im in B.data.images:
        if im.packed_file and im.filepath:im.unpack(method='REMOVE')
    B.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Garden.blend'),compress=True)
print('SELESAI',flush=True)
