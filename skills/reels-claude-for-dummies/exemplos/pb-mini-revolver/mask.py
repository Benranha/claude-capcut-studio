from rembg import new_session, remove
from PIL import Image
import os
s=new_session('isnet-general-use')
for i in range(1,167):
    o=f'ma/{i:03d}.png'
    if os.path.exists(o): continue
    remove(Image.open(f'fa/{i:03d}.jpg'),session=s,only_mask=True).save(o+'.tmp.png'); os.rename(o+'.tmp.png',o)
