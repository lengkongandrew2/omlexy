from pathlib import Path
import struct
p=Path(__file__).resolve().parent
w=p/'Web'
b=(w/'Garden.bytes').read_bytes()
assert b==(p/'Unity/Assets/Resources/Garden.bytes').read_bytes()
assert b[:4]==b'OML1'
i=4
groups=set()
while i<len(b):
    group,material,*params,n,f=struct.unpack_from('<16s16s5fII',b,i)
    groups.add(group.rstrip(b'\0').decode())
    i+=60+n*12
    assert f%3==0 and max(struct.unpack_from('<%dI'%f,b,i))<n
    i+=f*4
print(groups)
assert i==len(b) and set(['Common','Gate','A','B','C','Plants','Ridges'])<=groups
for a in 'ABC':
    for k in '01PM':
        jpg=(w/(a+k+'.jpg')).read_bytes()
        assert jpg.startswith(b'\xff\xd8') and jpg.endswith(b'\xff\xd9')
print("Mesh data identical, indices valid, twelve JPEG files found.")
