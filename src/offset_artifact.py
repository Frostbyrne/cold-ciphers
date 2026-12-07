"""Null test: is the English-like profile of the offset-1 pairing an artifact?
Shuffle the offset-0 pair sequence (destroying any order), re-read with offset 1,
and compare profile statistics to the real offset-1 reading."""
import random
from collections import Counter
d=''.join(open('data/dagapeyeff.txt').read().split())
p=[d[i:i+2] for i in range(0,len(d)-1,2)][:-2]
def off1(pairs):
    s=''.join(pairs); return [s[i:i+2] for i in range(1,len(s)-1,2)]
def st(x):
    c=sorted(Counter(x).values(),reverse=True); top=c[:13]; m=sum(top)/13
    return len(c), sum(v for v in c if v<=8), c[0], sum((a-m)**2/m for a in top)
o=st(off1(p)); print('real offset1 (distinct,tail,max,chi13):',o)
random.seed(3); S=[]
for _ in range(20000):
    q=p[:]; random.shuffle(q); S.append(st(off1(q)))
for k,name in enumerate(['distinct','tail','max','chi13']):
    v=[s[k] for s in S]; print(name,'shuffled mean',round(sum(v)/len(v),2),'P(shuf<=real)',sum(x<=o[k] for x in v)/len(v),'P(shuf>=real)',sum(x>=o[k] for x in v)/len(v))
