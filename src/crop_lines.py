from PIL import Image
import json
C={1:[232,270,322,373,427,480,532,582,635,686,736,786,836],
   2:[175,222,262,305,355,490,538,592,650,700,745,795,840,884,922,955,1002,1030,1047]}
for note,cs in C.items():
    im=Image.open(f'data/mccormick_img/note{note}.jpg').convert('L')
    for i,c in enumerate(cs,1):
        h=36 if note==1 else 42
        box=(100,max(0,c-h),1215,c+h)
        s=im.crop(box); s=s.resize((s.width*2,s.height*2),Image.LANCZOS)
        s.save(f'data/mccormick_lines/n{note}_L{i:02d}.png')
print('ok')
