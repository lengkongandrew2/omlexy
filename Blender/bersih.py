"""Buang komentar dan EXIF dari JPEG tanpa mengubah gambarnya. Blender menulis alamat folder komputer di sana.
python Blender/bersih.py membersihkan semua JPEG di Web."""
from pathlib import Path
def bersih(path):
    b=Path(path).read_bytes();o=bytearray(b[:2]);i=2
    while b[i+1]!=0xDA:
        n=2+int.from_bytes(b[i+2:i+4],'big')
        if b[i+1]!=0xFE and not 0xE1<=b[i+1]<=0xEF:o+=b[i:i+n]
        i+=n
    o+=b[i:]
    if len(o)!=len(b):Path(path).write_bytes(o)
if __name__=='__main__':
    for f in sorted((Path(__file__).resolve().parents[1]/'Web').rglob('*.jpg')):
        if 'Player' not in f.parts:bersih(f)
