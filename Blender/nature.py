"""Vegetasi, material dan cahaya untuk Garden.blend, lalu ekspor Web/Taman.bin.
blender -b Blender/Garden.blend -P Blender/nature.py            (simpan .blend dan ekspor)
Nisan, pagar, jalur dan bangku dari garden.py dipakai apa adanya; ukiran, makam rumput D dan denah 2 dari denah.py. Aman dijalankan ulang."""
import bpy as B,sys,math,json,struct,gzip
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *
import denah
from denah import arrange,spot,ROW,HEAD,STONE,BED,SX
s=B.context.scene;rng=np.random.default_rng(1925);cols=B.data.collections
GARDEN_SUN={'day':4.,'evening':3.3};AMBIENT=.82;EYE,LOOK=denah.VIEW[1]
ARCH=['Common','Gate','Common2','Gravel2','A','B','C','D']
for g in ARCH:
    if g not in cols:s.collection.children.link(cols.new(g))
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
wipe();carve=denah.build();lib=new('Pustaka tanaman');lib.hide_render=True;nature=new('Tanaman')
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
def diamonds(m,c,d,side,L,W,col,ao):
    """Kelopak atau batu kecil berupa belah ketupat: dua segitiga."""
    n=len(c);d=unit(d);side=unit(side);L,W,ao=[np.broadcast_to(np.asarray(a,'f'),(n,)) for a in (L,W,ao)];nor=unit(np.cross(side,d))
    P=np.stack([c,c+d*(L*.55)[:,None]+side*(W*.5)[:,None],c+d*L[:,None]+nor*(L*.10)[:,None],c+d*(L*.55)[:,None]-side*(W*.5)[:,None]],1)
    m.add(P.reshape(-1,3),np.repeat(nor[:,None],4,1).reshape(-1,3),np.concatenate([np.repeat(np.asarray(col)[:,None],4,1),np.repeat(ao[:,None],4,1)[...,None]],-1).reshape(-1,4),np.tile([[.5,.1],[.8,.5],[.5,.9],[.2,.5]],(n,1)),(np.array([(0,1,2),(0,2,3)])[None]+np.arange(n)[:,None,None]*4).reshape(-1,3))
def petals(m,c,d,side,L,W,col,ao):
    """Kelopak membulat: enam titik, empat segitiga, pangkal lebih gelap."""
    n=len(c);d=unit(d);side=unit(side);nor=unit(np.cross(side,d));t=np.array([0,.38,.38,.80,.80,1.]);w=np.array([0,-.42,.42,-.40,.40,0]);b=np.array([0,.05,.05,.02,.02,-.06])
    P=c[:,None]+d[:,None]*(L[:,None]*t)[...,None]+side[:,None]*(W[:,None]*w)[...,None]+nor[:,None]*(L[:,None]*b)[...,None];N=unit(nor[:,None]+side[:,None]*(w*.5)[None,:,None]+d[:,None]*((t-.4)*.4)[None,:,None])
    C=np.concatenate([np.asarray(col)[:,None]*(.70+.30*np.minimum(t*1.8,1))[None,:,None],(ao[:,None]*(.72+.28*t))[...,None]],-1)
    m.add(P.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,4),np.full((n*6,2),.5),(np.array([(0,2,1),(1,2,4),(1,4,3),(3,4,5)])[None]+np.arange(n)[:,None,None]*6).reshape(-1,3))
def hydrangea(k,heads=7):
    """Hortensia putih setinggi 1 satuan: daun lebar dan bola bunga dari kuntum empat kelopak."""
    leaf,pet=Mesh(),Mesh();n=84;u=unit(rng.normal(size=(n,3))+[0,0,.55]);u[:,2]=np.abs(u[:,2]);p=u*[.40,.40,.62]*rng.uniform(.55,1.,(n,1))+[0,0,.10]
    d=unit(u*[1,1,.35]+rng.normal(0,.3,(n,3)));up=unit(u*.5+[0,0,1.]);blades(leaf,p,d,up,rng.uniform(.19,.30,n),rng.uniform(.11,.17,n),rng.uniform(.3,1.,n),rng.uniform(.12,.28,n),tones(n,GREEN['deep'],GREEN['fresh'],.15),np.clip(.25+.85*p[:,2],.2,1))
    a=k+np.arange(heads)*2.4;rr=.40*np.sqrt((np.arange(heads)+.15)/heads);top=np.stack([rr*np.cos(a),rr*np.sin(a),.86-.95*rr**1.5+rng.uniform(-.05,.05,heads)],1);stems(leaf,top*[.25,.25,0],top,.018,(.085,.12,.045))
    for c in top:
        R=rng.uniform(.125,.165);f=50;z=1-1.62*(np.arange(f)+.5)/f;t=np.arange(f)*2.39996;q=np.stack([np.sqrt(1-z*z)*np.cos(t),np.sqrt(1-z*z)*np.sin(t),z],1);q=unit(q+rng.normal(0,.06,(f,3)));x=unit(np.cross(q,[.31,.2,.93]));y=np.cross(q,x);roll=rng.random(f)*1.57;s=R*rng.uniform(.30,.39,f);lift=rng.uniform(.0,.55,(f,1));g=np.clip(.62+.38*z,.4,1)
        col=tones(f,(.80,.82,.70),(.93,.92,.87),.04)
        for j in range(4):
            v=x*np.cos(roll+j*1.5708)[:,None]+y*np.sin(roll+j*1.5708)[:,None];petals(pet,c+q*R*rng.uniform(.93,1.05,(f,1)),v+q*lift,np.cross(q,v),s,s*.86,col,g)
    return leaf,pet
def lavender(k):
    leaf,pet=Mesh(),Mesh();n=70;q=around(n,k);r=rng.random((n,1));blades(leaf,q*r*.13,q*(.25+.6*r)+[0,0,1.],np.tile([0,0,1.],(n,1))+q*.02,rng.uniform(.28,.52,n),rng.uniform(.018,.030,n),rng.uniform(.1,.6,n),.3,tones(n,(.105,.165,.085),(.17,.235,.125),.12),.45+.4*r[:,0],LANCE)
    n=30;q=around(n,k+1);r=np.sqrt(rng.random((n,1)));a=q*r*.10;d=unit(q*(.05+.40*r)+[0,0,1.]);L=rng.uniform(.68,1.,n);tip=a+d*L[:,None];stems(leaf,a,tip,.010,(.12,.19,.09))
    m=9;t=np.linspace(.70,1.,m)
    for j in range(5):
        c=(a[:,None]+d[:,None]*(L[:,None]*t)[...,None]).reshape(-1,3);v=rng.normal(size=(n*m,3));D=np.repeat(d,m,0);v=unit(v-(v*D).sum(1,keepdims=True)*D);s=.050*np.tile(np.interp(t,[.70,.78,1.],[.7,1.,.55]),n)
        diamonds(pet,c,v+D*.75,np.cross(D,v),s,s*.70,tones(n*m,(.115,.060,.300),(.300,.190,.560),.15),.9)
    return leaf,pet
def lily(k):
    """Lili putih setinggi 1 satuan."""
    leaf,pet=Mesh(),Mesh();n=5
    for v in around(n,k):
        r=rng.uniform(.03,.15);top=np.array([v[0]*r*1.9,v[1]*r*1.9,rng.uniform(.72,.92)]);a=np.array([v[0]*r*.5,v[1]*r*.5,0]);stems(leaf,a[None],top[None],.018,(.075,.15,.04))
        m=22;t=rng.uniform(.05,.88,m);q=around(m,rng.random()*6);blades(leaf,a+(top-a)*t[:,None],q+[0,0,.75],np.tile([0,0,1.],(m,1)),rng.uniform(.18,.30,m)*(1.1-.5*t),rng.uniform(.030,.045,m),rng.uniform(.6,1.3,m),.3,tones(m,GREEN['mid'],GREEN['fresh'],.1),.45+.5*t,LANCE)
        for e in around(3,rng.random()*6):
            ax=unit(e*.95+[0,0,.75]);c=top+ax*.05;stems(leaf,top[None],c[None]+ax*.02,.012);x=unit(np.cross(ax,[.3,.9,.1]));y=np.cross(ax,x)
            for h,w in ((0,.066),(.5236,.050)):
                g=np.arange(3)*2.0944+h;o=np.cos(g)[:,None]*x+np.sin(g)[:,None]*y;blades(pet,np.repeat(c[None],3,0),o*.62+ax,np.repeat(ax[None],3,0)-o*.2,rng.uniform(.165,.185,3),w,-1.05,.22,tones(3,(.92,.91,.84),(.95,.95,.90),.02),.95,((0,.25),(.35,.85),(.68,1.),(1.,.12)))
            g=np.arange(6)*1.047;o=np.cos(g)[:,None]*x+np.sin(g)[:,None]*y;diamonds(pet,c+ax*.10+o*.026,o+ax*.4,np.cross(ax,o),.022,.012,np.tile([.46,.17,.022],(6,1)),.95)
    return leaf,pet
def twig(k,bloom=8,n=30):
    """Ujung ranting sepanjang 1 satuan: daun muda dan bunga putih lima kelopak."""
    leaf,pet=Mesh(),Mesh();v=around(1,k)[0];t=rng.random(n)**.8;c=np.stack([v[0]*t*.62,v[1]*t*.62,.18*np.sin(t*2.2)],1)+rng.normal(0,.11,(n,3));stems(leaf,np.array([[0,0,0.]]),np.array([[v[0]*.62,v[1]*.62,.16]]),.030,(.060,.042,.028))
    q=unit(rng.normal(size=(n,3))+v*.6+[0,0,.15]);blades(leaf,c,q,np.tile([0,0,1.],(n,1))+rng.normal(0,.3,(n,3)),rng.uniform(.17,.27,n),rng.uniform(.075,.115,n),rng.uniform(.2,.9,n),.25,tones(n,GREEN['mid'],GREEN['lime'],.12),.62+.3*rng.random(n))
    for i in range(bloom):
        s=rng.random();c=np.array([v[0]*s*.66,v[1]*s*.66,.18*np.sin(s*2.2)])+rng.normal(0,.12,3);flower(pet,c,rng.normal(size=3)*.6+[.45,-.35,.35],rng.uniform(.095,.13),5,0,PETAL3)
    return leaf,pet if bloom else None
def pebble(k):
    m=Mesh();g=(1+5**.5)/2;v=unit(np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],float));f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    p=v*rng.uniform(.75,1.15,(12,1))*[1.,rng.uniform(.65,.95),rng.uniform(.5,.75)];tone=(.62,.85,1.05,.72)[k%4];m.add(p,v,np.tile([tone,tone,tone*1.01,.9],(12,1)),np.zeros((12,2)),f);return m,None
def tube(path,rad,n,V,F):
    """Batang bulat mengikuti jalur titik."""
    path=np.asarray(path);t=unit(np.gradient(path,axis=0));x=np.zeros_like(t);v=np.cross(t[0],[.21,.93,.08])
    for i,q in enumerate(t):v=unit(v-q*(v@q));x[i]=v   # rangka tanpa puntiran
    y=np.cross(t,x);path=np.concatenate([path,path[-1:]+t[-1:]*rad[-1]*.6]);x,y=[np.concatenate([a,a[-1:]]) for a in (x,y)];rad=np.append(rad,rad[-1]*.05);a=np.arange(n)*2*np.pi/n;o=sum(map(len,V));V.append((path[:,None]+(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None])*np.asarray(rad)[:,None,None]).reshape(-1,3))
    i,j=np.meshgrid(np.arange(len(path)-1),np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel();k=(j+1)%n;F.append(np.stack([i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j],-1)+o)
def tree(name,base,height,lean,seed,levels=4,radius=.15):
    """Pohon bercabang; mengembalikan titik ranting (posisi, arah)."""
    g=np.random.default_rng(seed);V=[];F=[];tips=[]
    def grow(p,d,L,r0,lv):
        m=9 if lv else 13;q=[np.array(p,float)];d=unit(np.array(d,float));b=g.normal(0,.10+.04*lv,3)
        for i in range(m-1):d=unit(d+b/m*2+g.normal(0,.055,3)+[0,0,.035 if lv else .0]);q.append(q[-1]+d*L/(m-1))
        q=np.array(q);t=np.linspace(0,1,m);rad=r0*(1-.42*t)*(1+(.55*np.exp(-t*9) if lv==0 else 0))*(1+.05*g.normal(size=m));tube(q,rad,(14,9,7,5,4)[min(lv,4)],V,F)
        if lv>=levels-1:
            for s in ((.5,1.) if lv>=levels else (1.,)):tips.append((q[int(s*(m-1))],d))
        if lv>=levels:return
        for i in range(3 if lv else 4):
            s=1. if i==0 else g.uniform(.55,.95);a=g.random()*6.28 if lv else i*1.57+.4;side=np.array([math.cos(a),math.sin(a),0]);nd=unit(d*(1.0 if i==0 else .55)+side*(.22 if i==0 else .85)+np.array(lean)*(.32 if lv<2 else .10)+[0,0,.10]);j=int(s*(m-1));grow(q[j]-nd*rad[j]*(.5 if i else .0),nd,L*g.uniform(.62,.80),rad[j]*(.98 if i==0 else .62),lv+1)
    grow(np.array(base,float)-[0,0,.12],np.array(lean)*.30+[0,0,1.],height*.34,radius,0)
    d=B.data.meshes.new(name);d.from_pydata(np.concatenate(V).tolist(),[],np.concatenate(F).tolist());d.materials.append(B.data.materials['Bark']);d.polygons.foreach_set('use_smooth',[True]*len(d.polygons));o=B.data.objects.new(name,d);nature.objects.link(o);statics.append(('Pohon',o));return tips
def boulder(pos,size,seed):
    import bmesh
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=5,radius=1.);v=np.array([tuple(a.co) for a in b.verts]);d=B.data.meshes.new('Batu alam');g=np.random.default_rng(seed)
    for _ in range(11):   # bidang patahan
        n=unit(g.normal(size=3)+[0,0,.25]);h=g.uniform(.62,.92);k=v@n;v=v-np.maximum(k-h,0)[:,None]*n*.93
    q=Noise(seed);v=v*(1+.045*q.fbm(v[:,0]*2.2+v[:,2],v[:,1]*2.2-v[:,2],5))[:,None]*np.array(size)
    for a,p in zip(b.verts,v):a.co=p
    b.to_mesh(d);b.free();d.materials.append(B.data.materials['Boulder']);d.polygons.foreach_set('use_smooth',[True]*len(d.polygons));o=B.data.objects.new('Batu alam',d);o.location=pos;o.rotation_euler[2]=g.random()*6;nature.objects.link(o);statics.append(('Batu',o))
def soilbed():
    """Permukaan tanah gembur setinggi 8 cm, ukuran bedengan tetap 2,20 x 0,80 m."""
    nx,ny=111,41;x=np.linspace(-1.1,1.1,nx);y=np.linspace(-.4,.4,ny);X,Y=np.meshgrid(x,y,indexing='ij');q=Noise(8);e=step(0,.05,np.minimum(1.1-np.abs(X),.4-np.abs(Y)))
    Z=.072+e*(.010+.012*q.fbm(X*9,Y*9,3)+.006*np.abs(q(X*31,Y*31)))
    i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij');a=i*ny+j;return np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([a,a+ny,a+ny+1,a+1],-1).reshape(-1,4)
# ---------------------------------------------------------------- material Cycles
TILE=dict(Granite=.45,Basalt=.45,Ivory=.6,Concrete=1.1,Paver=.62,Soil=.55,Wood=.8,Lawn=1.15,Gravel=.40,Bark=.6,Slab=.62,Slate=.45,Boulder=1.1,Pebble=.45)
# Turunan: bahan dasar dan warna pengali, sama di Blender dan ekspor.
TINT={'Slab':('Paver',(.56,.59,.63)),'Slate':('Granite',(.60,.62,.64)),'Boulder':('Concrete',(.62,.62,.60)),'Pebble':('Granite',(1.,1.,1.))}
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
    m,N=surface(name);p=N.n('ShaderNodeNewGeometry').outputs['Position'];file=file or TINT.get(name,(name,))[0].lower()
    if name=='Lawn':file='turf'
    # Proyeksi BOX memakai arah objek, jadi posisi ikut diputar. Tanpa ini tekstur nisan tertarik di denah 2.
    q=N.n('ShaderNodeVectorTransform',{0:p},vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT').outputs[0]
    v=N.n('ShaderNodeVectorMath',{0:q,3:1/TILE[name]},operation='SCALE').outputs[0]
    c=N.n('ShaderNodeTexImage',{0:v},image=image(tex/f'{file}_c.jpg'),projection='BOX',projection_blend=.05).outputs[0]
    n=N.n('ShaderNodeSeparateColor',{0:N.n('ShaderNodeTexImage',{0:v},image=image(tex/f'{file}_n.jpg',True),projection='BOX',projection_blend=.05)})
    info=N.n('ShaderNodeObjectInfo').outputs['Random']
    if name in TINT:c=N.mix(1.,c,(*TINT[name][1],1),'MULTIPLY')
    if name=='Pebble':c=N.mix(1.,c,N.n('ShaderNodeVertexColor',layer_name='Col').outputs[0],'MULTIPLY')
    if name in('Paver','Concrete','Wood','Slab'):c=N.mix(1.,c,N.ramp(info,[(0,(.86,.86,.87)),(1,(1.10,1.09,1.07))]),'MULTIPLY')
    if name=='Lawn':
        big=N.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.45,'Detail':4.}).outputs[0];c=N.mix(1.,c,N.ramp(big,[(.3,(.80,.86,.80)),(.7,(1.22,1.14,1.05))]),'MULTIPLY')
    h=N.n('ShaderNodeRGBToBW',{0:c}).outputs[0]
    bump=N.n('ShaderNodeBump',{'Height':h,'Distance':.0012 if name in('Granite','Paver','Concrete','Slab','Slate','Pebble') else .010 if name in('Gravel','Bark') else .0002 if name=='Basalt' else .004,'Strength':.35*strength})
    b=N.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':N.m('ADD',n.outputs[2],rough),'Normal':bump})
    if name=='Lawn':
        # Padang jauh melebur ke panorama menurut arah pandang, sama dengan Web/garden.js.
        d=N.n('ShaderNodeVectorMath',{0:N.n('ShaderNodeNewGeometry').outputs['Incoming'],3:-1.},operation='SCALE').outputs[0];q=N.n('ShaderNodeVectorRotate',{0:d},rotation_type='Z_AXIS');q.name=q.label='Putar';t,e=panorama_node(N,q.outputs[0])
        near=pixels(tex/'mountain_day.jpg')[-14:].mean((0,1));near=np.where(near<.04045,near/12.92,((near+.055)/1.055)**2.4)*STRIP_SCALE
        patch=N.ramp(N.n('ShaderNodeTexNoise',{'Vector':p,'Scale':.9,'Detail':6.,'Roughness':.65}).outputs[0],[(.3,(.72,.74,.70)),(.7,(1.22,1.2,1.15))])
        band=N.n('ShaderNodeMapRange',{0:e,1:-4.75,2:-4.2}).outputs[0];far=N.mix(band,N.mix(1.,(*map(float,near),1),patch,'MULTIPLY'),t)
        k=N.m('MULTIPLY',N.n('ShaderNodeMapRange',{0:e,1:-10.,2:-4.6},interpolation_type='SMOOTHSTEP').outputs[0],N.n('ShaderNodeLightPath').outputs['Is Camera Ray'])
        b=N.n('ShaderNodeMixShader',{0:k,1:b,2:N.n('ShaderNodeEmission',{0:far,1:1.})});m.cycles.emission_sampling='NONE'
    N.n('ShaderNodeOutputMaterial',{0:b});return m
def plain(name,c,rough,metal=0.):
    m,N=surface(name);c=(*c,1) if name=='Iron' else N.mix(1.,(*c,1),N.n('ShaderNodeVertexColor',layer_name='Col').outputs[0],'MULTIPLY');N.n('ShaderNodeOutputMaterial',{0:N.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':rough,'Metallic':metal})});return m
def green(name,trans,textured):
    k=1.45 if name=='Blade' else 1.   # rumput rapat saling membayangi di Cycles
    m,N=surface(name);c=N.n('ShaderNodeVertexColor',layer_name='Col').outputs[0]
    if textured:c=N.mix(1.,c,N.n('ShaderNodeTexImage',image=image(tex/'leaf_c.jpg')).outputs[0],'MULTIPLY')
    c=N.mix(1.,c,N.ramp(N.n('ShaderNodeObjectInfo').outputs['Random'],[(0,tuple(v*k for v in (.84,.88,.84))),(1,tuple(v*k for v in (1.16,1.12,1.06)))]),'MULTIPLY') if name!='Petal' else c
    t=N.mix(1.,c,(1.45,1.55,.75,1) if name!='Petal' else (1,.98,.92,1),'MULTIPLY')
    b=N.n('ShaderNodeBsdfPrincipled',{'Base Color':c,'Roughness':.42 if textured else .62,'Specular IOR Level':.45 if textured else .25})
    N.n('ShaderNodeOutputMaterial',{0:N.n('ShaderNodeMixShader',{0:trans,1:b,2:N.n('ShaderNodeBsdfTranslucent',{0:t})})});return m
for k in ('Granite','Basalt','Ivory','Concrete','Paver','Soil','Wood','Lawn','Gravel','Bark','Slab','Slate','Boulder','Pebble'):stone(k)
plain('White',(.90,.89,.84),.5);plain('Gold',(.95,.66,.27),.34,.55);plain('Iron',(.016,.019,.019),.38,.35)
MAT={'Leaf':green('Leaf',.30,True),'Petal':green('Petal',.32,False),'Blade':green('Blade',.30,False),'Pebble':B.data.materials['Pebble']}
# ---------------------------------------------------------------- pustaka dan penempatan
statics=[];kinds={};order=[]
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
def place(name,pos,scale,rot=None,share=1.,l=0,d=''):
    """l: denah tempat tanaman tampil (0 = keduanya). d: huruf nisan (kosong = semua)."""
    pos=np.asarray(pos,float).reshape(-1,3);n=len(pos);scale=np.broadcast_to(scale,(n,));rot=rng.random(n)*6.28 if rot is None else rot;idx=np.arange(n)%len(kinds[name]) if n<60 else rng.integers(0,len(kinds[name]),n)
    o=scatter('Sebar '+name+(' %d'%len(placed)),B.data.collections['Tanaman '+name],pos,rot,scale,idx,nature);o['l']=l;o['d']=d;placed.append((name,pos,scale,rot,idx,share,l,d))
def grave(name,pos,scale,rot=None,d=''):
    """Tanaman makam, koordinat setempat; ikut pindah utuh pada denah 2."""
    pos=np.asarray(pos,float).reshape(-1,3);rot=rng.random(len(pos))*6.28 if rot is None else rot
    for who in ROW:
        for l in (1,2):place(name,spot(who,l,pos),scale,rot-(math.pi/2 if l==2 else 0),l=l,d=d)
proto('Rumpun',clump,4);proto('Penutup',cover,2);proto('Semak',shrub,4);proto('Pakis',fern,2);proto('Ilalang',reed,2);proto('Rumput',tuft,4,'Blade');proto('Hortensia',hydrangea,3);proto('Lavender',lavender,3);proto('Lili',lily,3);proto('Ranting',twig,5);proto('Daun',lambda k:twig(k,0,38),4);proto('Kerikil',pebble,4,'Pebble')
u=lambda a,b,n:rng.uniform(a,b,n)
i,l=np.meshgrid(np.arange(8),np.arange(3),indexing='ij');i,l=i.ravel(),l.ravel();n=len(i)
grave('Rumpun',np.stack([.305+i*.232+u(-.03,.03,n),(l-1)*.237+u(-.03,.03,n),np.full(n,.076)],1),np.where(i==0,.82,u(.92,1.10,n)),d='ABC')
n=46;grave('Penutup',np.stack([u(.03,2.03,n),u(-.33,.33,n),np.full(n,.074)],1),u(.8,1.25,n),d='ABC')
# Nisan D: bunga tepat di kaki nisan, tengah rendah supaya tulisan terbaca.
def bed(name,rows):
    q=np.array(rows,float);grave(name,np.c_[q[:,0],q[:,1],np.full(len(q),.030)],q[:,2],d='D')
bed('Hortensia',[(.43,-.33,.27),(.25,-.03,.27),(.40,.42,.29)])
bed('Lavender',[(.17,.40,.44),(.14,.49,.48),(.31,.36,.30),(.16,-.36,.38),(.15,-.45,.42),(.52,-.48,.24),(.53,.52,.25),(.53,-.16,.19),(.55,.24,.20),(.31,-.49,.30)])
bed('Pakis',[(.46,.12,.24),(.33,.13,.20),(.36,-.19,.20)])
n=60;grave('Penutup',np.stack([u(.12,BED[1]-.06,n),u(-BED[2]+.06,BED[2]-.06,n),np.full(n,.030)],1),u(.55,.95,n),d='D')
n=14;i=np.arange(n);place('Semak',np.stack([-1.64+i*.18,np.full(n,2.125)+u(-.02,.02,n),np.zeros(n)],1),u(.27,.40,n),l=1)
# Denah 2: semak rendah di belakang nisan, hortensia di ujung jalur, lili di sudut.
i=np.arange(12);place('Semak',np.stack([np.where(i<6,-1.56+i*.185,.63+(i-6)*.185),2.14+u(-.02,.02,12),np.zeros(12)],1),u(.26,.36,12),l=2)
place('Hortensia',[(-.24,2.02,.03),(.20,2.10,.03),(.02,1.90,.03)],[.42,.46,.34],l=2);place('Lili',[(-1.74,2.12,0),(1.74,2.12,0),(-1.73,1.90,0),(1.73,1.92,0)],[.62,.66,.5,.52],l=2)
n=16;place('Penutup',np.stack([u(-.36,.36,n),u(1.82,2.26,n),np.full(n,.036)],1),u(.6,1.,n),l=2)
j=np.arange(62);bx=np.where(j<30,-3.34+.24*np.sin(j),-4+(j-30)*.26);by=np.where(j<30,-4+j*.29,3.51+.23*np.cos(j));h=u(.50,1.12,62)
side=np.where(j<30,1.,0.)
place('Semak',np.stack([bx,by,np.full(62,-.03)],1),h*1.02)
k=j[::2];place('Semak',np.stack([bx-side*u(.35,.6,62)+(1-side)*u(-.2,.2,62),by+(1-side)*u(.35,.6,62),np.full(62,-.03)],1)[k],(h*u(.9,1.25,62))[k])
k=j[::3];place('Pakis',np.stack([bx[k]+side[k]*u(.36,.5,len(k)),by[k]-(1-side[k])*u(.36,.5,len(k)),np.full(len(k),-.015)],1),u(.30,.46,len(k)))
k=j[1::4];place('Ilalang',np.stack([bx[k]+side[k]*.30,by[k]-(1-side[k])*.30,np.full(len(k),-.015)],1),u(.42,.72,len(k)))
# Rumput tinggi menyebar di padang belakang; sisi kamera tetap terbuka.
p=rng.uniform(-15,15,(900,2));ok=(p[:,0]-p[:,1]<-1.5)&((p[:,0]<-4.9)|(p[:,1]>4.9));p=p[ok][:110]
place('Ilalang',np.c_[p,np.full(len(p),-.02)],u(.22,.58,len(p)))
# Di luar pagar: hortensia, batu alam dan dua pohon sebagai bingkai pemandangan.
place('Hortensia',[(-2.62,-1.25,-.015),(-2.70,.35,-.015),(-2.62,2.55,-.015),(-1.55,3.02,-.015),(.35,3.05,-.015),(1.75,3.00,-.015),(2.95,3.05,-.015),(2.85,.85,-.015),(3.75,2.05,-.015),(-3.05,-2.3,-.015)],[.92,.80,.88,.78,.72,.80,1.02,.62,.85,.98])
place('Lili',[(2.62,2.35,-.015),(2.55,1.25,-.015),(-2.45,1.75,-.015),(-2.42,-.35,-.015)],[.74,.62,.70,.62])
boulder((-2.92,1.38,.10),(.50,.38,.40),3);boulder((3.18,1.95,.13),(.60,.46,.46),8);boulder((2.72,2.78,.03),(.24,.20,.18),12);boulder((3.35,1.20,.02),(.26,.32,.20),21)
tips=tree('Pohon bunga',(-3.05,-.55,0),4.3,(.62,.10,0),1928,radius=.150);p=np.array([a for a,_ in tips]);place('Ranting',p,u(.42,.66,len(p)))
tips=tree('Pohon hijau',(4.15,2.75,0),3.5,(-.10,.12,0),1925,levels=3,radius=.085);p=np.array([a for a,_ in tips]);place('Daun',p,u(.55,.85,len(p)))
def inside(p,who,layout,x0,x1,half):
    """Titik di dalam persegi setempat satu makam."""
    q=p[:,:2]-([SX,ROW[who]] if layout==1 else HEAD[who]);f,l=(q[:,0],q[:,1]) if layout==1 else (-q[:,1],q[:,0]);return (f>x0)&(f<x1)&(np.abs(l)<half)
def lawn(n):
    """Rumput mengisi halaman, kecuali batu jalur, area doa, bedengan, kerb dan pondasi pagar."""
    r=np.where(rng.random(n)<.72,1,1.5)[:,None];p=rng.uniform(-5.6,5.6,(n,2))*r;x,y=p.T;ins=(np.abs(x)<2.03)&(np.abs(y)<2.53);far=p[~ins];sets=[(np.c_[far,np.full(len(far),-.0155)],0,'')]
    p=np.c_[p[ins],np.zeros(ins.sum())];x,y=p[:,0],p[:,1]
    yard=lambda q,l:np.any([inside(q,w,l,BED[0]-.10,BED[1]+.10,BED[2]+.10) for w in ROW],0)
    path=(x>.81)|(np.abs(x)>1.79)|(np.abs(y)>2.29)|((x>-1.63)&(y<-.83)&(y>-2.03));abc=~path&~np.any([inside(p,w,1,-.22,2.25,.53) for w in ROW],0);d=~path&~yard(p,1)
    sets+=[(p[abc&d],1,''),(p[abc&~d],1,'ABC'),(p[d&~abc],1,'D'),(p[(np.abs(x)>.475)&(np.abs(x)<1.80)&(y>-.60)&(y<2.29)&~yard(p,2)],2,'D')];return sets
sets=lawn(90000);share=13500/sum(len(p) for p,l,d in sets if l!=2 and d!='D')
for p,l,d in sets:place('Rumput',p,u(.034,.066,len(p)),share=share,l=l,d=d)
p=np.c_[rng.uniform(-1.81,1.81,15000),rng.uniform(-.61,2.31,15000),np.full(15000,.011)];ok=(np.abs(p[:,0])>.462)|(p[:,1]>1.75)&(np.abs(p[:,0])>.45);ok&=~np.any([inside(p,w,2,-.185,2.225,.505) for w in ROW],0);p=p[ok][:4600];place('Kerikil',p,u(.0055,.0105,len(p)),l=2,d='ABC')
# ---------------------------------------------------------------- tanah
for o in list(cols['Common'].objects)+list(cols['Common2'].objects):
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
        if 'carving' not in o and o.modifiers:o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
# ---------------------------------------------------------------- cahaya dan latar
for l in SUN:
    o=lamp(l);o.data.energy=GARDEN_SUN[l];o.data.angle=.024;nature.objects.link(o);o.hide_render=o.hide_viewport=l!='day'
w=s.world;w.use_nodes=True;w.node_tree.nodes.clear();N=Nodes(w.node_tree)
lit,_=panorama_node(N,turned(N))
N.n('ShaderNodeOutputWorld',{0:N.n('ShaderNodeBackground',{0:N.mix(N.n('ShaderNodeLightPath').outputs['Is Camera Ray'],sky(w.node_tree,'day',strength=SKY_POWER['day']*AMBIENT,way=turned(N)),lit),1:1.})})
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
    B.context.view_layer.update();dg=B.context.evaluated_depsgraph_get();out={}
    for o in [o for n,o in statics if n==group] if group in('Pohon','Batu') else cols[group].objects:
        if 'carving' in o:continue
        ev=o.evaluated_get(dg);d=ev.to_mesh();d.calc_loop_triangles();name=(o.data.materials[0]).name
        co=np.empty(len(d.vertices)*3,'f');d.vertices.foreach_get('co',co);M=np.array(o.matrix_world);co=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        cn=np.empty(len(d.loops)*3,'f');d.corner_normals.foreach_get('vector',cn);cn=unit(cn.reshape(-1,3)@M[:3,:3].T)
        vi=np.empty(len(d.loops),'i');d.loops.foreach_get('vertex_index',vi);lt=np.empty(len(d.loop_triangles)*3,'i');d.loop_triangles.foreach_get('loops',lt)
        t=rng.uniform(.87,1.08) if name in('Paver','Concrete','Wood','Slab') or name=='Slate' and max(o.dimensions)<.2 else 1.
        c=np.ones((len(lt),3))*t*(rng.uniform(.985,1.015,3) if t!=1 else 1)
        if name in TINT:c=c*TINT[name][1];name=TINT[name][0]
        ev.to_mesh_clear();P,Q=co[vi[lt]],cn[lt];T=P.reshape(-1,3,3)
        # Pastikan arah muka ke luar; volume negatif berarti urutan titik terbalik.
        if name not in('Soil','Gravel') and np.einsum('ij,ij->',T[:,0]-T.mean((0,1)),np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))<0:print('balik',o.name);P=T[:,::-1].reshape(-1,3);Q=-Q.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        out.setdefault((name,o.get('who','')),[]).append((P,Q,c))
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
    def part(group,mat,p,n,c,uv,f,insts=(None,),**more):
        p=np.stack([p[:,0],p[:,2],-p[:,1]],1);n=np.stack([n[:,0],n[:,2],-n[:,1]],1);lo=p.min(0);k=float(max((p.max(0)-lo).max(),1e-6))
        rows=np.concatenate([np.round((p-lo)/k*65535),np.round(np.clip(n,-1,1)*127)+128,np.round(np.clip(np.where(np.arange(4)<3,np.sqrt(np.clip(c/1.21,0,1)),c),0,1)*255)]+([np.round(np.clip(uv,0,1)*255)] if uv is not None else []),1).astype(np.uint16)
        q,inv=np.unique(rows,axis=0,return_inverse=True);inv=inv.ravel()[f.ravel()];
        first=np.full(len(q),len(inv));np.minimum.at(first,inv,np.arange(len(inv)));rank=np.argsort(first);back=np.empty_like(rank);back[rank]=np.arange(len(rank));q=q[rank];ix=back[inv]
        e=dict(g=group,m=mat,n=len(q),i=len(ix),lo=[round(float(v),6) for v in lo],k=k,p=put(q[:,:3]),nr=put((q[:,3:6].astype(int)-128).astype(np.int8)),c=put(q[:,6:10].astype(np.uint8)),ix=put(ix.astype(np.uint32 if len(q)>65535 else np.uint16)))
        if uv is not None:e['u']=put(q[:,10:12].astype(np.uint8))
        # Beberapa susunan memakai bentuk yang sama: berkas tetap kecil.
        for i in insts:meta.append(dict(e,**more,**(i or {})))
        return e
    where={'Common':dict(l=1),'Common2':dict(l=2),'Gravel2':dict(l=2,d='ABC'),**{g:dict(d=g) for g in 'ABCD'}};groups=ARCH+['Pohon','Batu']
    A={g:arch(g) for g in groups};flat={g:np.concatenate([t[0] for m in A[g].values() for t in m]).reshape(-1,3,3) for g in groups}
    def trees(l,g):
        out=[]
        for name,pos,sc,rot,idx,share,pl,pd in placed:
            if name in('Rumput','Penutup','Ilalang','Pakis','Kerikil','Ranting','Daun') or pl not in(0,l) or pd and g not in pd:continue
            for v,(oi,both) in enumerate(kinds[name]):
                tri=np.concatenate([d[0][d[4]] for _,d in both])
                for i in np.nonzero(idx==v)[0]:
                    if np.abs(pos[i]).max()<5:
                        c,q=math.cos(rot[i]),math.sin(rot[i]);out.append(tri@np.array([[c,q,0],[-q,c,0],[0,0,1]])*sc[i]+pos[i])
        return bvh(np.concatenate(out))
    floor=bvh(np.array([[[-9,-9,-.02],[9,-9,-.02],[0,14,-.02]]]));shift=np.array([denah.GATE,0,0]);wild=np.concatenate([flat['Pohon'],flat['Batu']])
    frame={1:bvh(np.concatenate([flat['Common'],flat['Gate'],wild])),2:bvh(np.concatenate([flat['Common2'],flat['Gate']-shift,wild]))};green={(l,g):trees(l,g) for l,g in ((1,'A'),(2,'A'),(1,'D'))}
    each={g:bvh(flat[g]) for g in 'ABCD'}
    for g in groups:
        for (mat,who),it in A[g].items():
            p,n,c=[np.concatenate([t[i] for t in it]) for i in range(3)];f=np.arange(len(p)).reshape(-1,3);l=where.get(g,{}).get('l',1)
            if mat=='Lawn':a=np.ones(len(p))
            else:
                if mat not in('Iron','Soil') and g not in('Pohon','Batu'):
                    v=split(p,n,c,f,.17);p,n,c=v[:,:3],unit(v[:,3:6]),v[:,6:9]
                around=[frame[l],green[l,'D' if g=='D' else 'A'],floor]+([each[g if g in each else 'A']] if l==1 else [])
                key=np.round(np.c_[p*2000,n*50]).astype(int);q,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);a=occlusion(p[first],n[first],around)[inv.ravel()]
            print(g,mat,who,len(p)//3,'segitiga, AO',a.mean().round(2),flush=True);part(g,mat,p,n,np.c_[c,a],None,np.arange(len(p)),**where.get(g,{}),**({'w':who} if who else {}))
    for who,(p,n,f,tone) in carve.items():
        first=len(meta);e=part('Ukiran','White',p,n,np.c_[np.repeat(tone[:,None],3,1),np.ones(len(p))],None,f);del meta[first:]
        for g,(w,h,d,base,wide,top,ink) in STONE.items():
            k=wide/denah.ART;at=[SX+d/2+.0006,base+top,-ROW[who]];meta.append(dict(e,g='Ukiran',m=ink,d=g,w=who,k=e['k']*k,lo=[round(a*k+b,6) for a,b in zip(e['lo'],at)]))
    d=meadow.data;p=np.array([v.co for v in d.vertices]);f=np.array([[a,b,c,a,c,e] for a,b,c,e in (q.vertices for q in d.polygons)]).reshape(-1,3);part('Meadow','Lawn',p,np.tile([0,0,1.],(len(p),1)),np.ones((len(p),4)),None,f)
    for name in kinds:
        for v,(oi,both) in enumerate(kinds[name]):
            sets={}
            for nm,pos,sc,rot,idx,share,l,d in placed:
                if nm!=name:continue
                q=np.nonzero(idx==v)[0];q=q[:max(1,round(len(q)*share))]
                if len(q):sets.setdefault((l,d),[]).append(np.c_[pos[q,0]*1000,pos[q,2]*1000,-pos[q,1]*1000,(rot[q]%(2*math.pi))*5000,sc[q]*10000])
            insts=[]
            for (l,d),rows in sets.items():
                r=np.round(np.concatenate(rows)).astype(np.int16);insts.append(dict(inst=dict(o=put(r),n=len(r)),**({'l':l} if l else {}),**({'d':d} if d else {})))
            for mm,(p,n,c,uu,f) in both:part(name,'Granite' if mm=='Pebble' else mm,p,n,c,uu,f,insts)
    head=json.dumps(dict(move={w:[HEAD[w][0],-HEAD[w][1],-SX,ROW[w]] for w in ROW},gate=denah.GATE,turn=round(denah.TURN,6),parts=meta),separators=(',',':')).encode();head+=b' '*(-len(head)%4);raw=b'TMN1'+struct.pack('<I',len(head))+head+bytes(data);(web/'Taman.bin').write_bytes(gzip.compress(raw,9,mtime=0))
    total=sum(e['i']//3*(e['inst']['n'] if 'inst' in e else 1) for e in meta if e.get('l',1)==1 and 'A' in e.get('d','A'));print('Taman.bin',len(raw),'->',(web/'Taman.bin').stat().st_size,'byte;',total,'segitiga untuk model A',flush=True)
    for e in meta:
        if 'inst' in e:print(e['g'],e['m'],e['i']//3,'x',e['inst']['n'],flush=True)
def ground_ao(design,layout,name):
    """Oklusi ambien permukaan tanah 13 x 13 m dari Cycles. Pakai (x+6.5)/13 dan (y+6.5)/13."""
    arrange(design,layout);off=[o for o in nature.objects if o.name.startswith(('Sebar Rumput','Sebar Kerikil')) or o.name=='Padang']+[o for g in ('Common','Common2','Gravel2') for o in cols[g].objects if o.name.startswith(('Lawn','Gravel'))];hidden=[(o,o.hide_render) for o in off]
    for o in off:o.hide_render=True
    d=B.data.meshes.new('AO');d.from_pydata([(-6.5,-6.5,.003),(6.5,-6.5,.003),(6.5,6.5,.003),(-6.5,6.5,.003)],[],[(0,1,2,3)]);d.uv_layers.new().data.foreach_set('uv',[0,0,1,0,1,1,0,1]);o=B.data.objects.new('AO',d);nature.objects.link(o)
    m=B.data.materials.new('AO');m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=B.data.images.new('AO',1024,1024);t.image.colorspace_settings.name='Non-Color';m.node_tree.nodes.active=t;d.materials.append(m)
    cycles(s,48);s.cycles.use_denoising=False;s.world.light_settings.distance=1.;B.context.view_layer.objects.active=o
    for q in B.context.selected_objects:q.select_set(False)
    o.select_set(True);B.ops.object.bake(type='AO',margin=0);a=np.empty(1024*1024*4,'f');t.image.pixels.foreach_get(a);a=a.reshape(1024,1024,4)[...,0]
    for x in (0,1):a=(np.roll(a,1,x)+2*a+np.roll(a,-1,x))/4
    a=np.clip(a,0,1);i=B.data.images.new('g',1024,1024);i.colorspace_settings.name='Non-Color';i.pixels.foreach_set(np.dstack([a,a,a,np.ones_like(a)]).astype('f').ravel());s.view_settings.view_transform='Raw';s.view_settings.look='None';s.view_settings.exposure=0;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.image_settings.color_mode='BW';i.save_render(str(tex/(name+'.jpg')),scene=s);s.render.image_settings.color_mode='RGB';print(name,a.mean(),flush=True)
    for q,h in hidden:q.hide_render=h
    B.data.objects.remove(o,do_unlink=True)
if '--noweb' not in sys.argv:
    write()
    for l in (1,2):
        for g in 'AD':ground_ao(g,l,f'ground_{l}'+('d' if g=='D' else ''))
arrange('A',1)
cycles(s,32);s.cycles.adaptive_threshold=.03;s.cycles.max_bounces=5;s.render.resolution_x,s.render.resolution_y=1600,1000;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - High Contrast';s.view_settings.exposure=.36
cam=s.camera;cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(40);cam.location=EYE;cam.rotation_euler=(Vector(LOOK)-Vector(EYE)).to_track_quat('-Z','Y').to_euler()
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
B.data.orphans_purge(do_recursive=True);B.ops.file.make_paths_relative() if B.data.filepath else None
if '--nosave' not in sys.argv:
    for im in B.data.images:
        if im.packed_file and im.filepath:im.unpack(method='REMOVE')
    B.ops.wm.save_as_mainfile(filepath=str(root/'Blender/Garden.blend'),compress=True)
print('SELESAI',flush=True)
