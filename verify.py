"""Periksa data model tanpa pustaka tambahan: python verify.py"""
from pathlib import Path
from array import array
import gzip,hashlib,json,struct
p=Path(__file__).resolve().parent
w=p/'Web'
old=json.loads((p/'Blender/ukuran.json').read_text())   # kotak batas model asli
t=gzip.decompress((w/'Taman.bin').read_bytes());assert t[:4]==b'TMN1'
size=struct.unpack_from('<I',t,4)[0];head=json.loads(t[8:8+size]);base=8+size;new={};seen={};text={}
def grow(box,lo,hi):
    return (lo,hi) if box is None else ([min(a,c) for a,c in zip(box[0],lo)],[max(a,c) for a,c in zip(box[1],hi)])
for e in head['parts']:
    if e['ix'] not in seen:
        ix=array('I' if e['n']>65535 else 'H',t[base+e['ix']:base+e['ix']+e['i']*(4 if e['n']>65535 else 2)])
        assert e['i']%3==0 and len(ix)==e['i'] and max(ix)<e['n'],(e['g'],e['m'])
        q=array('H',t[base+e['p']:base+e['p']+e['n']*6]);seen[e['ix']]=[min(q[a::3]) for a in range(3)],[max(q[a::3]) for a in range(3)]
    lo,hi=[[v*e['k']/65535+c for v,c in zip(s,e['lo'])] for s in seen[e['ix']]]
    if e['g']=='Ukiran':text[e['d'],e['w']]=(lo,hi,e['m'])
    elif 'inst' not in e:new[e['g'],e['m']]=grow(new.get((e['g'],e['m'])),lo,hi)
# Tiga nisan asli, pagar, jalur dan bangku harus tetap pada ukuran semula (toleransi 1 mm).
for key,box in old.items():
    d=max(abs(x-y) for s in (0,1) for x,y in zip(box[s],new[tuple(key.split())][s]));assert d<.001,(key,d)
# Ukiran sama pada keempat nisan: di dalam muka batu, rasio sama dengan rancangan keluarga.
stone=dict(A=(.78,.72),B=(.83,.85),C=(.82,.61),D=(1.,.80));foot=dict(A=.246,B=.266,C=.216,D=0.)
for g,(width,height) in stone.items():
    for who,mid in (('P',.08),('M',-1.35)):
        lo,hi,ink=text[g,who];assert abs((lo[2]+hi[2])/2-mid)<.002 and hi[2]-lo[2]<width*.9 and lo[1]>foot[g]+.05 and hi[1]<foot[g]+height-.03,(g,who)
    assert abs((text[g,'M'][1][2]-text[g,'M'][0][2])/(text[g,'M'][1][1]-text[g,'M'][0][1])-809.36/450.96)<.01
# Denah 2: makam sejajar, simetris, di dalam lahan 4 x 5 m.
m=head['move'];assert m['P'][0]==-m['M'][0] and m['P'][1]==m['M'][1] and head['gate']==1.29
assert {e.get('l') for e in head['parts']}=={None,1,2} and {e.get('d') for e in head['parts']}>=set('ABCD')
ui=(w/'ui.js').read_text(encoding='utf8')
for s in ("'Jusop Pojoh','9 Februari 1925','29 Maret 1996'","'Carolin Warouw','17 September 1928','10 Desember 2026'"):assert s in ui
# Tulisan disetujui keluarga; perubahan garis ukiran harus disengaja.
assert hashlib.sha256((p/'Blender/ukiran.json').read_bytes().replace(b'\r',b'')).hexdigest()[:16]=='a2f9fae166cf2863',"ukiran.json berubah"
for a in 'ABCD':
    for k in ('10','11','20','21','P','M'):
        jpg=(w/(a+k+'.jpg')).read_bytes();assert jpg.startswith(b'\xff\xd8') and jpg.endswith(b'\xff\xd9');assert b'Blender:File' not in jpg and b':\\Users' not in jpg,a+k
names=[f'{m}_{k}.jpg' for m in ('granite','basalt','ivory','concrete','paver','soil','wood','turf','gravel','bark') for k in 'cn']+['leaf_c.jpg']+[f'ground_{k}.jpg' for k in ('1','1d','2','2d')]+[f'{a}_{l}{s}.jpg' for a in ('mountain','garden') for l in ('day','evening') for s in ('','_s')]
for n in names:assert (w/'tex'/n).read_bytes()[:2]==b'\xff\xd8',n
for l in ('day','evening'):assert len(gzip.decompress((w/f'tex/env_{l}.bin').read_bytes()))==512*256*4
print('Ukuran tiga nisan asli tetap, ukiran dan denah sah, 24 render dan %d tekstur lengkap.'%len(names))
