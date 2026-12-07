import sys
from PIL import Image, ImageOps
import numpy as np
for note in (1,2):
    im=Image.open(f'data/mccormick_img/note{note}.jpg').convert('L')
    a=np.array(im)<128
    a[:, :110]=False; a[:, 1135:]=False   # margins/border lines
    prof=a.sum(1)
    rows=np.where(prof>12)[0]
    # group into bands
    bands=[];start=rows[0];prev=rows[0]
    for r in rows[1:]:
        if r-prev>4: bands.append((start,prev)); start=r
        prev=r
    bands.append((start,prev))
    bands=[b for b in bands if b[1]-b[0]>=12]
    print(note,len(bands),bands)
