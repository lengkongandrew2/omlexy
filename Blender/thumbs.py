"""Gambar mini pilihan model dari enam render taman: python Blender/thumbs.py (perlu pillow)"""
from pathlib import Path
from PIL import Image
w=Path(__file__).resolve().parents[1]/'Web'
for a in 'ABC':
    for k in '01':
        i=Image.open(w/f'{a}{k}.jpg').convert('RGB');W,H=i.size
        i.crop((round(W*.17),round(H*.26),round(W*.83),round(H*.96))).resize((360,239),Image.LANCZOS).save(w/f'{a}{k}_t.jpg',quality=84,optimize=True)
