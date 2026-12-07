import re,glob,math,struct
from collections import Counter
c=Counter()
for f in sorted(glob.glob('data/corpus/*.txt')):
    t=open(f,errors='ignore').read(); a=t.find('*** START'); b=t.find('*** END'); t=t[a:b] if a>=0 and b>a else t
    s=re.sub('[^A-Z]','',t.upper())
    for i in range(len(s)-3): c[s[i:i+4]]+=1
tot=sum(c.values()); floor=math.log10(0.01/tot)
import array
arr=array.array('f',[floor]*(26**4))
for g,v in c.items():
    idx=0
    for ch in g: idx=idx*26+ord(ch)-65
    arr[idx]=math.log10(v/tot)
open('data/quadgrams_en.f32','wb').write(arr.tobytes()); print(len(c),tot)
