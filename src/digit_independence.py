"""Are first (row) and second (column) digits of each pair independent?
Any cipher that transposes/fractionates row and column coordinate streams separately
(bifid-like, digit-level columnar preserving parity) predicts independence."""
import random
from collections import Counter
d=''.join(open('data/dagapeyeff.txt').read().split())
p=[d[i:i+2] for i in range(0,len(d)-1,2)][:-2]
R=[x[0] for x in p]; C=[x[1] for x in p]
def chi(R,C):
    j=Counter(zip(R,C)); r=Counter(R); c=Counter(C); n=len(R)
    return sum(((j[(a,b)]-r[a]*c[b]/n)**2)/(r[a]*c[b]/n) for a in r for b in c)
x0=chi(R,C); random.seed(7); sims=[]
for _ in range(20000):
    C2=C[:]; random.shuffle(C2); sims.append(chi(R,C2))
print('chi2 obs',round(x0,1),'perm mean',round(sum(sims)/len(sims),1),'p',(1+sum(s>=x0 for s in sims))/(1+len(sims)))
rows=sorted(set(R)); cols=sorted(set(C)); j=Counter(zip(R,C))
print('   '+'  '.join(cols))
for a in rows: print(a,' '.join(f'{j[(a,b)]:2d}' for b in cols))
