"""Jiplak ukiran.png (rancangan tulisan keluarga) menjadi garis vektor: python Blender/carving.py (perlu numpy, pillow)
Hasil ukiran.json: titik, sisi dan arah kemiringan pahatan untuk Papa (P) dan Mama (M). Satuan piksel gambar asli,
x dihitung dari sumbu nisan, y dari puncak huruf besar nama. Ejaan bulan pada gambar (December) diganti Desember
atas keputusan keluarga; huruf s diambil dari nama Jusop pada gambar yang sama."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parent;Z=4   # perbesaran sebelum dijiplak
im=Image.open(root/'ukiran.png').convert('L')
s=im.crop((1229,150,1278,214));s=s.resize((round(s.width*27/52),round(s.height*27/52)),Image.LANCZOS)
cover=Image.new('L',(25,34),255);im.paste(cover,(336,541))
im.paste(s,(round(348-s.width/2),round(572.5-58.5*27/52)))
def blur(a,r):
    x=np.arange(-int(3*r)-1,int(3*r)+2);k=np.exp(-x*x/(2*r*r));k/=k.sum()
    for ax in (0,1):a=np.apply_along_axis(lambda v:np.convolve(v,k,'same'),ax,a)
    return a
def contour(a,level):
    """Marching squares dengan letak sub-piksel. Mengembalikan daftar gelang tertutup."""
    b=a>level;seg={};h,w=a.shape
    code=b[:-1,:-1]*1+b[:-1,1:]*2+b[1:,1:]*4+b[1:,:-1]*8
    def edge(y,x,k):   # titik potong pada sisi sel, kunci unik antar sel
        (y0,x0),(y1,x1)={0:((y,x),(y,x+1)),1:((y,x+1),(y+1,x+1)),2:((y+1,x),(y+1,x+1)),3:((y,x),(y+1,x))}[k];return (y0,x0,y1,x1)
    T={1:[(3,0)],2:[(0,1)],3:[(3,1)],4:[(1,2)],5:[(3,0),(1,2)],6:[(0,2)],7:[(3,2)],8:[(2,3)],9:[(2,0)],10:[(0,1),(2,3)],11:[(2,1)],12:[(1,3)],13:[(1,0)],14:[(0,3)]}
    for y,x in zip(*np.nonzero((code>0)&(code<15))):
        for p,q in T[int(code[y,x])]:seg[edge(y,x,p)]=edge(y,x,q)
    rings=[]
    while seg:
        first,k=next(iter(seg.items()));ring=[first];del seg[first]
        while k!=first:ring.append(k);k=seg.pop(k)
        p=[]
        for y0,x0,y1,x1 in ring:
            u,v=a[y0,x0],a[y1,x1];t=(level-u)/(v-u);p.append((x0+t*(x1-x0),y0+t*(y1-y0)))
        rings.append(np.array(p))
    return rings
def simplify(p,tol):
    """Douglas-Peucker pada gelang tertutup."""
    far=int(np.argmax(((p-p[0])**2).sum(1)));keep={0,far}
    def cut(i,j):
        q=p[np.arange(i,j+1)%len(p)];d=q[-1]-q[0];n=np.hypot(*d)
        if len(q)<3:return
        e=np.abs(d[0]*(q[:,1]-q[0,1])-d[1]*(q[:,0]-q[0,0]))/n if n>1e-9 else np.hypot(*(q-q[0]).T)
        k=int(np.argmax(e))
        if e[k]>tol:keep.add((i+k)%len(p));cut(i,i+k);cut(i+k,j)
    cut(0,far);cut(far,len(p));return p[sorted(keep)]
def smooth(p):
    for _ in range(2):p=(np.roll(p,1,0)+2*p+np.roll(p,-1,0))/4
    return p
out={}
for who,(x0,x1) in dict(M=(0,900),P=(900,1800)).items():
    points=[];edges=[];slopes=[];inner=[]
    for y0,y1 in ((100,242),(242,300),(320,365),(375,440),(470,520),(525,585)):
        c=im.crop((x0,y0,x1,y1));a=1-np.asarray(c.resize((c.width*Z,c.height*Z),Image.BICUBIC),float)/255
        cols=np.flatnonzero((a>.5).any(0));mid=(cols[0]+cols[-1])/2
        soft=blur(a,1.35*Z);gy,gx=np.gradient(soft)
        for field,level in ((a,.5),(soft,.86)):
            for r in contour(field,level):
                if len(r)<8:continue
                r=simplify(smooth(r),(.12 if field is a else .2)*Z);n=len(points);xi=np.clip(r.round().astype(int),0,[a.shape[1]-1,a.shape[0]-1])
                g=np.stack([gx[xi[:,1],xi[:,0]],gy[xi[:,1],xi[:,0]]],1)*Z*2.2   # menuju tengah guratan
                points+=np.round(np.c_[(r[:,0]-mid)/Z,(r[:,1]+.5)/Z+y0-122-(5 if who=='P' and y0==100 else 0)],3).tolist()
                slopes+=np.round(g,3).tolist();edges+=[(n+i,n+(i+1)%len(r)) for i in range(len(r))];inner+=[int(field is soft)]*len(r)
    out[who]=dict(points=points,edges=edges,slopes=slopes,inner=inner);q=np.array(points);print(who,len(points),q.min(0),q.max(0))
(root/'ukiran.json').write_text(json.dumps(out,separators=(',',':')))
im.crop((190,470,690,590)).resize((1500,360)).save(root/'cache/ukiran_cek.png')
