"""Variasi keluarga: ukiran nisan, makam rumput (D) dan denah pintu tengah (2). Dipanggil nature.py; aman dijalankan ulang.
Denah 1 = tata letak asli dari garden.py. Denah 2 memakai nisan dan bedengan yang sama, dipindahkan utuh oleh arrange()."""
import json
from mathutils import Vector,Matrix
from mathutils.geometry import delaunay_2d_cdt
from shared import *
cols=B.data.collections
SX=-1.41                                 # sumbu nisan denah 1
ROW={'M':1.35,'P':-.08}                  # Mama dan Papa pada denah 1 (y)
HEAD={'M':(1.14,1.75),'P':(-1.14,1.75)}  # letak nisan denah 2 (x,y); menghadap pintu di y negatif
TURN=math.radians(72)                    # denah 2: langit dan matahari diputar supaya muka nisan tetap terkena cahaya
GATE=1.29                                # denah 2: pintu bergeser sejauh ini ke tengah
DESIGN='ABCD'
VIEW={1:((6.6,-4.9,2.1),(0,0,1.32)),2:((0,-7.4,2.05),(0,0,.98))}   # sama dengan Web/world.js
# nama: lebar, tinggi, tebal, dasar batu, lebar tulisan Mama, tinggi puncak tulisan dari dasar, tinta
STONE=dict(A=(.78,.72,.14,.246,.665,.585,'White'),B=(.83,.85,.16,.266,.70,.655,'Gold'),C=(.82,.61,.16,.216,.70,.505,'Iron'),D=(1.,.80,.14,.0,.70,.690,'White'))
ART=809.36                               # lebar nama Mama pada rancangan, piksel
BED=(-.13,.60,.56)                       # bedeng bunga D: belakang, depan, setengah lebar (dari sumbu nisan)
def moved(who):
    """Matriks denah 1 ke denah 2 untuk satu makam."""
    x,y=HEAD[who];return Matrix.Translation((x,y,0))@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation((-SX,-ROW[who],0))
def spot(who,layout,p):
    """Koordinat setempat (maju dari nisan, samping, tinggi) ke taman."""
    p=np.asarray(p,float).reshape(-1,3);q=p+[SX,ROW[who],0]
    if layout==2:q=np.stack([HEAD[who][0]+p[:,1],HEAD[who][1]-p[:,0],p[:,2]],1)
    return q
def collection(name):
    c=cols.get(name)
    if c:
        for o in list(c.objects):B.data.objects.remove(o,do_unlink=True)
    else:c=cols.new(name);B.context.scene.collection.children.link(c)
    return c
def material(name):return B.data.materials.get(name) or B.data.materials.new(name)
def geo(c,v,f,m,name=None):
    d=B.data.meshes.new(name or m);d.from_pydata(v,[],f);d.update();d.materials.append(material(m));o=B.data.objects.new(name or m,d);c.objects.link(o);return o
def bevel(o,w,n=3):
    if w:q=o.modifiers.new('Edge','BEVEL');q.width=w;q.segments=n;q.harden_normals=True;o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def box(c,x,y,z,w,d,h,m,b=.004,turn=0.):
    v=[(i*w/2,j*d/2,k*h/2) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    o=geo(c,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m);o.location=x,y,z;o.rotation_euler[2]=turn;return bevel(o,b,3 if b>=.004 else 1)
# ---------------------------------------------------------------- ukiran
def carving():
    """Jaring segitiga satuan piksel gambar beserta normal lereng pahatan V."""
    data=json.loads((root/'Blender/ukiran.json').read_text());out={}
    for who,q in data.items():
        P=np.array(q['points']);E=np.array(q['edges']);I=np.array(q['inner'],bool)
        v,_,f,vo,_,_=delaunay_2d_cdt([Vector(p) for p in P.tolist()],q['edges'],[],0,1e-5)
        v=np.array([tuple(a) for a in v]);f=np.array(f);src=np.array([o[0] if o else -1 for o in vo]);c=v[f].mean(1)
        # Titik tengah segitiga di dalam huruf: aturan genap-ganjil terhadap garis tepi.
        a,b=P[E[~I[E[:,0]],0]],P[E[~I[E[:,0]],1]];hit=np.zeros(len(c),int)
        for k in range(0,len(c),2000):
            x,y=c[k:k+2000,0][:,None],c[k:k+2000,1][:,None];cross=(a[:,1]>y)!=(b[:,1]>y)
            with np.errstate(divide='ignore',invalid='ignore'):hit[k:k+2000]=(cross&(x<(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])+a[:,0])).sum(1)
        f=f[hit%2==1];g=np.array(q['slopes'])[np.maximum(src,0)];g[src<0]=0
        # y gambar ke bawah menjadi z ke atas. Lereng ditujukan ke tengah guratan sehingga terbaca terpahat ke dalam.
        n=np.c_[np.full(len(v),1.),g[:,0]*1.3,-g[:,1]*1.3];n/=np.linalg.norm(n,axis=1,keepdims=True)
        p=np.c_[np.zeros(len(v)),v[:,0],-v[:,1]];t=p[f];flip=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,0]<0;f[flip]=f[flip][:,::-1]
        used,inv=np.unique(f,return_inverse=True);tone=np.clip(1-.40*np.maximum(-n[:,2],0)-.08*np.abs(n[:,1]),.5,1);out[who]=(p[used],n[used],inv.reshape(-1,3),tone[used]);print('ukiran',who,len(used),'titik',len(f),'segitiga',flush=True)
    return out
def inscribe(design,who,mesh):
    w,h,d,base,wide,top,ink=STONE[design];k=wide/ART;p,n,f,tone=mesh;o=geo(cols[design],(p*[1,k,k]).tolist(),f.tolist(),ink,f'Ukiran {design} {who}')
    o.data.polygons.foreach_set('use_smooth',[True]*len(f));o.data.normals_split_custom_set_from_vertices(n.tolist());o.location=(SX+d/2+.0006,ROW[who],base+top);o['who']=who;o['carving']=k;o.data.color_attributes.new('Col','FLOAT_COLOR','POINT').data.foreach_set('color',np.repeat(tone[:,None],4,1).ravel());return o
# ---------------------------------------------------------------- makam rumput
def lawn_grave(who,r):
    c=cols['D'];w,h,d,_,_,_,_=STONE['D'];y=ROW[who];made=[]
    prof=[(-w/2,-.05),(w/2,-.05),(w/2,h-.062),(0,h),(-w/2,h-.062)];n=5   # atap landai seperti foto acuan
    v=[(a*d/2,b,z) for a in (-1,1) for b,z in prof];f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,j+n) for j in range(n)]
    o=bevel(geo(c,v,f,'Slate','Nisan D '+who),.006);o.location=(SX,y,0);made.append(o)
    a,b,s=BED;nx,ny=45,65;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(-s,s,ny),indexing='ij');q=Noise(18);e=step(0,.10,np.minimum(np.minimum(X-a,b-X),s-np.abs(Y)))
    Z=.012+e*(.028+.014*q.fbm(X*9,Y*9+y,3)+.006*np.abs(q(X*31,Y*31)));i,j=np.meshgrid(np.arange(nx-1),np.arange(ny-1),indexing='ij');i=i*ny+j
    o=geo(c,np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4).tolist(),'Soil');o.location=(SX,y,0);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));made.append(o)
    # Batu tepi kecil mengelilingi bedeng.
    L=.098
    def sett(x,t,turn):
        o=box(c,SX+x+r.normal(0,.0015),y+t+r.normal(0,.0015),.0+r.normal(0,.0015),L-.010+r.normal(0,.002),.084+r.normal(0,.002),.052,'Slate',.006,turn+r.normal(0,.02));o.modifiers[0].segments=2;made.append(o)
    n=round((2*s+.17)/L)
    for i in range(n):
        for x in (a-.045,b+.045):sett(x,(i-(n-1)/2)*L,math.pi/2)
    n=int((b-a)/L)
    for i in range(n):
        for t in (-1,1):sett(a+(i+.5)*(b-a)/n,t*(s+.045),0.)
    for o in made:o['who']=who
# ---------------------------------------------------------------- denah 2
def centre(r):
    c=collection('Common2');g=collection('Gravel2')
    box(c,0,0,-.045,4,5,.09,'Lawn')
    # Jalur 90 cm dari pintu sampai ujung makam, lalu halaman doa di kiri dan kanan.
    n=10
    for i in range(n):box(c,0,-2.488+.4225*(i+.5),.018,.9,.4105,.05,'Slab',.005)
    for side in (-1,1):
        for i in range(3):
            for j in range(4):box(c,side*(.462+.4525*(i+.5)),-2.30+.4225*(j+.5),.018,.441,.4105,.05,'Slab',.005)
        # Bangku tanpa sandaran supaya makam tetap terlihat dari pintu.
        for t in (-.45,.45):box(c,side*1.14+t,-2.06,.205,.11,.27,.41,'Concrete',.009)
        for j in range(4):box(c,side*1.14,-1.935-j*.083,.429,1.2,.074,.046,'Wood',.008)
    q=Noise(5);X,Y=np.meshgrid(np.linspace(-.44,.44,30),np.linspace(1.755,2.31,20),indexing='ij');e=step(0,.06,np.minimum(.44-np.abs(X),np.minimum(Y-1.755,2.31-Y)))
    i,j=np.meshgrid(np.arange(29),np.arange(19),indexing='ij');i=i*20+j
    o=geo(c,np.stack([X,Y,.010+e*(.035+.016*q.fbm(X*9,Y*9,3))],-1).reshape(-1,3).tolist(),np.stack([i,i+20,i+21,i+1],-1).reshape(-1,4).tolist(),'Soil');o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    geo(g,[(-1.83,-.62,.006),(1.83,-.62,.006),(1.83,2.33,.006),(-1.83,2.33,.006)],[(0,1,2,3)],'Gravel')
    def rails(x,y,L,side=False):
        def bar(t,z,w,h,d,m):box(c,x+(0 if side else t),y+(t if side else 0),z,d if side else w,w if side else d,h,m,.002 if w>.025 else 0)
        bar(0,.08,L,.16,.17,'Concrete');bar(0,.174,L,.028,.194,'Paver')
        for z in (.245,.665):bar(0,z,L,.024,.028,'Iron')
        n=math.ceil(L/.125)
        for i in range(1,n):bar(L*(i/n-.5),.455,.016,.42,.016,'Iron')
    p=.4825;rails(0,2.4,3.8)
    for a in (-1,1):rails(a*1.9,0,4.8,True);rails(a*(1.9+p)/2,-2.4,1.9-p)
    for x,y in [(a*p,-2.4) for a in (-1,1)]+[(.6,2.4),(-.6,2.4)]+[(x,y) for x in (-1.9,1.9) for y in (-2.4,-.8,.8,2.4)]:
        box(c,x,y,.345,.065,.065,.69,'Iron');box(c,x,y,.705,.079,.079,.03,'Iron')
def build():
    r=np.random.default_rng(1996);collection('D');mesh=carving()
    for a in 'ABC':
        for o in list(cols[a].objects):
            ink=o.type=='FONT' or 'carving' in o or (o.type=='MESH' and len(o.data.vertices)==8 and max(o.dimensions)<.17 and min(o.dimensions)<.004)
            if ink:B.data.objects.remove(o,do_unlink=True)
            else:o['who']='M' if o.location.y>.62 else 'P'
    for who in ROW:lawn_grave(who,r)
    for a in DESIGN:
        for who in ROW:inscribe(a,who,mesh[who])
    centre(r);return mesh
# ---------------------------------------------------------------- pilihan tampilan di Blender
def arrange(design,layout):
    """Tampilkan satu nisan pada satu denah; semua objek kembali ke denah 1 bila layout=1."""
    s=B.context.scene;old=s.get('denah',1)
    if old!=layout:
        for a in DESIGN:
            for o in cols[a].objects:
                m=moved(o['who']);o.matrix_basis=(m if layout==2 else m.inverted())@o.matrix_basis
        for o in cols['Gate'].objects:o.location.x+=-GATE if layout==2 else GATE
        s['denah']=layout
    for name,on in [(a,a==design) for a in DESIGN]+[('Common',layout==1),('Common2',layout==2),('Gravel2',layout==2 and design!='D')]:cols[name].hide_render=cols[name].hide_viewport=not on
    for o in cols['Tanaman'].objects:
        if 'l' in o:o.hide_render=o.hide_viewport=not(o['l'] in(0,layout) and (not o['d'] or design in o['d']))
    a=TURN if layout==2 else 0.
    for t in (s.world.node_tree,material('Lawn').node_tree):
        for n in t.nodes:
            if n.name.startswith('Putar'):n.inputs['Angle'].default_value=a
    for o in s.objects:
        if o.type=='LIGHT':x,y,z=SUN[o.name.split()[1]];o.rotation_euler=(Matrix.Rotation(-a,3,'Z')@Vector((x,y,z))).to_track_quat('Z','Y').to_euler()
    B.context.view_layer.update()
