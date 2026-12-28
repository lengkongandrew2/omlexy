"""Tekstur PBR prosedural yang dapat diulang (tileable). Jalankan: python Blender/textures.py
Membutuhkan numpy dan pillow. Hasil: Web/tex/<nama>_c.jpg (warna) dan <nama>_n.jpg (RG normal, B kekasaran)."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
out=Path(__file__).resolve().parents[1]/'Web/tex';out.mkdir(exist_ok=True)
S=1024
rng=np.random.default_rng(1928)
yy,xx=np.mgrid[0:S,0:S]/S
fx=np.fft.fftfreq(S,1/S);FX,FY=np.meshgrid(fx,fx);FR=np.hypot(FX,FY);FR[0,0]=1
def norm(a):
    a=a-a.mean();return a/(a.std()+1e-9)
def spec(beta=2.,lo=1,hi=512,ax=1.,ay=1.):
    """Noise berspektrum pangkat, otomatis tileable. ax/ay meregangkan arah."""
    r=np.hypot(FX*ax,FY*ay);r[0,0]=1
    amp=r**(-beta/2)*(r>=lo)*(r<=hi);amp[0,0]=0
    return norm(np.fft.ifft2(np.fft.fft2(rng.standard_normal((S,S)))*amp).real)
def smooth(a,s):
    return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(np.pi*s*FR/S)**2)).real
def step(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def voronoi(n,warp=0.):
    """Jarak F1, F2 dan nilai acak tiap sel untuk grid n x n."""
    px=rng.random((n,n));py=rng.random((n,n));ids=rng.random((n,n))
    u=xx*n+warp*spec(2.4,4,200);v=yy*n+warp*spec(2.4,4,200)
    iu=np.floor(u).astype(int);iv=np.floor(v).astype(int)
    f1=np.full((S,S),9.);f2=f1.copy();cid=np.zeros((S,S))
    for a in (-1,0,1):
        for b in (-1,0,1):
            c,d=(iu+a)%n,(iv+b)%n
            D=np.hypot(iu+a+px[d,c]-u,iv+b+py[d,c]-v)
            near=D<f1
            f2=np.where(near,f1,np.minimum(f2,D));cid=np.where(near,ids[d,c],cid);f1=np.where(near,D,f1)
    return f1,f2,cid
def mix(a,b,t):
    return a+(b-a)*t[...,None]
def flat(c):
    return np.ones((S,S,3))*np.array(c)
def save(name,col,height,rough,bump,target=None,size=S):
    if target is not None:col=col*(np.array(target)/col.reshape(-1,3).mean(0))
    col=np.clip(col,0,1);srgb=np.where(col<=.0031308,col*12.92,1.055*np.maximum(col,1e-6)**(1/2.4)-.055)
    gx=(np.roll(height,1,1)-np.roll(height,-1,1))*bump;gy=(np.roll(height,1,0)-np.roll(height,-1,0))*bump
    l=np.sqrt(gx*gx+gy*gy+1)
    n=np.dstack([gx/l*.5+.5,-gy/l*.5+.5,np.clip(rough,0,1)])
    for suffix,a,q in (('c',srgb,84),('n',n,76)):
        # Baris 0 gambar adalah v=1, jadi v ke atas sesuai konvensi WebGL dan Blender.
        im=Image.fromarray((a*255+.5).astype(np.uint8))
        if size!=S:im=im.resize((size,size),Image.LANCZOS)
        im.save(out/f'{name}_{suffix}.jpg',quality=q,subsampling=0 if suffix=='n' else 2,optimize=True)
def granite():
    # Satu petak = 45 cm, butir mineral 2-5 mm: feldspar, kuarsa dan biotit.
    f1,f2,a=voronoi(150,.45);_,g2,b=voronoi(300,.4);_,_,c=voronoi(92,.6)
    col=flat((.135,.155,.153))
    col=mix(col,flat((.29,.30,.29)),step(.60,.63,a)*.85)
    col=mix(col,flat((.20,.205,.20)),step(.52,.56,c)*.45)
    col=mix(col,flat((.022,.026,.028)),step(.76,.79,b)*.9)
    col=mix(col,flat((.05,.058,.06)),(1-step(.17,.20,a))*.75)
    edge=1-step(.0,.10,f2-f1);col=col*(1-.18*edge)[...,None]
    col=col*(1+.05*spec(2.6,1,12)+.05*spec(.6,60,512))[...,None]
    h=.3*spec(1,50,512)-edge*.7
    save('granite',col,h,.42+.12*step(.76,.79,b)-.08*step(.6,.63,a)+.03*spec(2,1,40),.05,(.140,.158,.155))
def basalt():
    # Granit hitam poles: kristal halus, kilau kecil, permukaan nyaris rata.
    _,_,a=voronoi(210,.5);_,_,b=voronoi(380,.4)
    col=flat((.017,.019,.022))
    col=mix(col,flat((.040,.045,.050)),step(.70,.74,a)*.7)
    col=mix(col,flat((.105,.11,.115)),step(.965,.975,b)*.8)
    col=col*(1+.08*spec(2.4,1,16))[...,None]
    save('basalt',col,.25*spec(1.2,40,512),.17+.05*step(.70,.74,a)+.025*spec(2.2,1,30),.012,(.0235,.026,.029))
def ivory():
    # Batu abu muda: urat lembut, pori kecil dan endapan halus.
    base=spec(2.7,1,90);vein=np.abs(spec(2.5,2,60,1,2.2))
    _,_,a=voronoi(240,.6);f1,_,p=voronoi(70,.7)
    pore=(p>.90)*(1-step(.10,.24,f1))
    col=flat((.66,.63,.55))*(1+.045*base+.035*spec(.8,60,512))[...,None]
    col=mix(col,flat((.52,.49,.42)),(1-step(.02,.16,vein))*.28)
    col=mix(col,flat((.78,.76,.70)),step(.80,.84,a)*.30);col=mix(col,flat((.45,.42,.36)),pore*.5)
    save('ivory',col,.35*spec(1.2,30,512)-pore*2,.55+.05*base+.2*pore,.05,(.64,.61,.53))
def concrete():
    f1,_,p=voronoi(56,.4);pore=(p>.86)*(1-step(.08,.20,f1))
    blot=spec(2.9,1,50);grain=spec(.5,90,512)
    col=flat((.41,.40,.37))*(1+.085*blot+.045*grain)[...,None]
    col=mix(col,flat((.25,.25,.20)),step(.9,2.4,spec(3,1,30))*.35);col=mix(col,flat((.2,.2,.18)),pore*.7)
    save('concrete',col,.45*spec(1.3,20,512)+.25*grain-3*pore,.83+.04*blot,.09,(.40,.395,.365))
def paver():
    # Batu andesit terang bakar: butir kasar dan warna pasir.
    _,_,a=voronoi(170,.5);_,_,b=voronoi(300,.4);blot=spec(2.8,1,40)
    col=flat((.50,.475,.42))
    col=mix(col,flat((.66,.64,.58)),step(.66,.7,a)*.55);col=mix(col,flat((.26,.25,.23)),step(.80,.83,b)*.6)
    col=col*(1+.07*blot+.04*spec(.5,80,512))[...,None]
    save('paver',col,.7*spec(1.4,24,512)+.35*(a-.5),.80+.05*blot,.10,(.50,.478,.425))
def soil():
    h=np.zeros((S,S))
    for n,w in ((22,1.),(48,.55),(100,.3)):
        f1,f2,c=voronoi(n,.8);h+=w*(1-np.minimum(f1,1)**1.5)*(.5+.5*c)
    h=norm(h)+.35*spec(1.6,10,400)
    col=mix(flat((.026,.015,.009)),flat((.115,.068,.038)),step(-1.6,2.,h))
    # Serpihan daun kering dan akar halus.
    chip=np.zeros((S,S));strokes(chip,2600,(6,26),lambda n:rng.uniform(.3,1,n),width=2)
    col=mix(col,flat((.21,.135,.07)),(chip>0)*chip*.65);h=h+chip*.8
    save('soil',col,h,.95-.04*step(0,2,h),.45,(.062,.037,.022),size=768)
def strokes(dst,n,length,value,width=1,angle=None,curve=.02):
    """Goresan melengkung paralel: tiap langkah digambar serentak agar cepat dan tetap tileable."""
    x=rng.random(n)*S;y=rng.random(n)*S;a=rng.random(n)*2*np.pi if angle is None else rng.normal(angle[0],angle[1],n)
    L=rng.uniform(*length,n);v=value(n);bend=rng.normal(0,curve,n)
    for t in range(int(length[1])):
        k=t<L;a=a+bend;x=x+np.cos(a);y=y+np.sin(a)
        w=np.maximum(1,np.round(width*(1-t/np.maximum(L,1))+.4)).astype(int)
        for o in range(width):
            m=k&(o<w);dst[(y+o*np.cos(a))[m].astype(int)%S,(x-o*np.sin(a))[m].astype(int)%S]=v[m]*(.62+.38*t/L[m])
def turf():
    # Satu petak = 1 m rumput lebat dilihat dari atas.
    lum=np.zeros((S,S));hue=np.zeros((S,S))
    state=rng.bit_generator.state
    for i in range(5):
        lo=.25+.15*i;state=rng.bit_generator.state
        strokes(lum,26000,(12,46),lambda n:rng.uniform(lo,lo+.3,n),width=2)
        rng.bit_generator.state=state
        strokes(hue,26000,(12,46),lambda n:rng.random(n),width=2)
    lum=.12+lum
    col=mix(flat((.055,.125,.022)),flat((.205,.29,.062)),np.clip(hue,0,1))
    col=mix(col,flat((.30,.27,.12)),(hue>.93)*.55)
    col=col*(lum*1.5)[...,None]*(1+.10*spec(3,1,14))[...,None]
    save('turf',col,smooth(lum,1.)*4,.86-.12*lum,.55,(.088,.150,.034))
def wood():
    # Serat sejajar sumbu u. Satu petak = 80 cm.
    warp=.018*spec(3,1,10,1,.3)
    rings=np.sin(2*np.pi*(yy*13+7*warp*8+.55*spec(3.4,1,16,3.5,.5)))
    fine=spec(1.,20,512,14,.8);pores=np.clip(spec(.6,60,512,22,.8)-1.5,0,2)
    t=np.clip(.5+.26*rings+.14*fine,0,1)
    col=mix(flat((.155,.068,.026)),flat((.40,.205,.088)),t)
    col=col*(1-.30*pores)[...,None]*(1+.06*spec(3,1,8,3,.5))[...,None]
    save('wood',col,.35*rings+.5*fine-1.3*pores,.52+.07*fine+.12*pores,.05,(.265,.128,.052))
def leaf():
    # u melintang daun, v dari pangkal ke ujung. Alfa tidak diperlukan karena bentuk daun adalah geometri.
    u=np.abs(xx-.5)*2;v=1-yy
    mid=np.exp(-(u/.045)**2);w=(v*9-u*1.7)
    d=np.abs(w-np.round(w));side=np.exp(-(d/.055)**2)*step(.0,.08,u)*(1-.5*u)
    cell=spec(.8,50,300)
    l=.80+.10*np.cos(2*np.pi*d)*u+.03*cell-.10*side
    col=flat((1,1,1))*l[...,None]
    col=mix(col,flat((1.,1.,.62)),mid*.42);col=mix(col,flat((.95,1.,.70)),side*.18)
    h=-1.3*mid-.7*side+.25*np.cos(2*np.pi*d)
    save('leaf',col,h*2,.46+.10*mid+.04*cell,.8,size=512);(out/'leaf_n.jpg').unlink()
def gravel():
    # Kerikil andesit gelap, butir 8-18 mm. Satu petak = 40 cm.
    f1,f2,a=voronoi(30,.10);g1,g2,b=voronoi(46,.10)
    big=step(.02,.20,f2-f1);dome=np.sqrt(np.clip(1-(f1/.75)**2,0,1))*big
    tone=.55+.75*a+.05*spec(1.6,20,400)
    col=mix(flat((.105,.112,.118)),flat((.235,.232,.222)),step(.35,1.,a))*(tone*(.22+.78*dome))[...,None]
    save('gravel',col,dome*7,.80-.10*a,.55,(.118,.120,.122))
def bark():
    # Kulit pohon: retakan memanjang sejajar v. Satu petak = 60 cm.
    r=spec(1.7,8,200,1,5.5);crack=step(.15,1.25,r);f=spec(1.2,20,512,1,2.2);b=spec(2.8,1,20)
    col=mix(flat((.215,.170,.125)),flat((.052,.038,.028)),np.clip(crack*.85+.12*f,0,1))*(1+.10*b+.07*f)[...,None]
    col=mix(col,flat((.20,.215,.165)),step(.7,2.2,b)*.35)
    save('bark',col,-4.5*crack+.6*f,.88+.05*crack,.35,(.128,.103,.080),512)
if __name__=='__main__':
    for f in (granite,basalt,ivory,concrete,paver,soil,turf,wood,leaf,gravel,bark):
        if len(sys.argv)<2 or f.__name__ in sys.argv[1:]:
            rng=np.random.default_rng(1928+len(f.__name__));f();print(f.__name__,flush=True)
