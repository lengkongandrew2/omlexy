"""Periksa data model tanpa pustaka tambahan: python verify.py"""
from pathlib import Path
from array import array
import gzip,json,struct,re
p=Path(__file__).resolve().parent
w=p/'Web'
# Garden.bytes (OML1): Unity dan cadangan CPU.
b=(w/'Garden.bytes').read_bytes()
assert b==(p/'Unity/Assets/Resources/Garden.bytes').read_bytes()
assert b[:4]==b'OML1'
i=4
groups=set();old={}
def grow(box,lo,hi):
    return (lo,hi) if box is None else ([min(a,c) for a,c in zip(box[0],lo)],[max(a,c) for a,c in zip(box[1],hi)])
while i<len(b):
    group,material,*params,n,f=struct.unpack_from('<16s16s5fII',b,i)
    group,material=[x.rstrip(b'\0').decode() for x in (group,material)];groups.add(group)
    v=array('f',b[i+60:i+60+n*12]);old[group,material]=([min(v[a::3]) for a in range(3)],[max(v[a::3]) for a in range(3)])
    i+=60+n*12
    assert f%3==0 and max(struct.unpack_from('<%dI'%f,b,i))<n
    i+=f*4
assert i==len(b) and set(['Common','Gate','A','B','C','Plants','Ridges'])<=groups
# Taman.bin (TMN1, gzip): tampilan WebGL.
t=gzip.decompress((w/'Taman.bin').read_bytes());assert t[:4]==b'TMN1'
size=struct.unpack_from('<I',t,4)[0];parts=json.loads(t[8:8+size]);base=8+size;new={}
for e in parts['parts']:
    ix=array('I' if e['n']>65535 else 'H',t[base+e['ix']:base+e['ix']+e['i']*(4 if e['n']>65535 else 2)])
    assert e['i']%3==0 and len(ix)==e['i'] and max(ix)<e['n'],(e['g'],e['m'])
    q=array('H',t[base+e['p']:base+e['p']+e['n']*6]);lo=[min(q[a::3])*e['k']/65535+e['lo'][a] for a in range(3)];hi=[max(q[a::3])*e['k']/65535+e['lo'][a] for a in range(3)]
    if 'inst' not in e:new[e['g'],e['m']]=grow(new.get((e['g'],e['m'])),lo,hi)
# Ukuran desain dan bidang tulisan harus sama dengan model asli (toleransi 1 mm).
for g in ('Common','Gate','A','B','C'):
    for (k,m),box in old.items():
        if k!=g or m=='Soil':continue
        d=max(abs(x-y) for s in (0,1) for x,y in zip(box[s],new[k,m][s]));assert d<.001,(k,m,d)
ui=(w/'ui.js').read_text(encoding='utf8')
for text in ("'Jusop Pojoh','9 February 1925','29 March 1996'","'Carolin Warouw','17 September 1928','10 December 2026'"):assert text in ui
for a in 'ABC':
    for k in '01PM':
        jpg=(w/(a+k+'.jpg')).read_bytes()
        assert jpg.startswith(b'\xff\xd8') and jpg.endswith(b'\xff\xd9')
for a in 'ABC':assert all((w/f'{a}{k}_t.jpg').exists() for k in '01'),a
names=[f'{m}_{k}.jpg' for m in ('granite','basalt','ivory','concrete','paver','soil','wood','turf') for k in 'cn']+['leaf_c.jpg','ground.jpg']+[f'{a}_{l}{s}.jpg' for a in ('mountain','garden') for l in ('day','evening') for s in ('','_s')]
for n in names:assert (w/'tex'/n).read_bytes()[:2]==b'\xff\xd8',n
for l in ('day','evening'):assert len(gzip.decompress((w/f'tex/env_{l}.bin').read_bytes()))==512*256*4
print('Ukuran desain sama dengan model asli, indeks sah, dua belas render dan %d tekstur lengkap.'%len(names))
