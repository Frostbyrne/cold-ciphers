import random,math,sys
from collections import Counter
d=''.join(open('data/dagapeyeff.txt').read().split())
p=[d[i:i+2] for i in range(0,len(d)-1,2)][:-2]   # drop trailing 92 00 padding
N=len(p); print('N',N)
c=Counter(p)
heavy=[k for k,v in c.items() if v>=9]; print('heavy',sorted(heavy),len(heavy))
hv=[c[k] for k in heavy]; m=sum(hv)/len(hv)
chi=sum((x-m)**2/m for x in hv); print('chi2 heavy vs uniform',chi,'df',len(hv)-1)
def kap(x):
    cc=Counter(x);n=len(x);return sum(v*(v-1) for v in cc.values())/(n*(n-1)) if n>1 else 0
print('periodic IoC:')
for per in range(1,26):
    cols=[p[i::per] for i in range(per)]
    print(per,round(sum(kap(col) for col in cols)/per,4),end='; ')
print()
# coincidences at shift
def coinc(x,s): return sum(x[i]==x[i+s] for i in range(len(x)-s))/(len(x)-s)
print('shift coinc:',[ (s,round(coinc(p,s),3)) for s in range(1,31)])
# bigram mutual information vs shuffle
def mi(x):
    b=Counter(zip(x,x[1:]));u=Counter(x);n=len(x)-1
    return sum(v/n*math.log((v/n)/((u[a]/len(x))*(u[bb]/len(x)))) for (a,bb),v in b.items())
m0=mi(p);random.seed(0);sh=[]
for _ in range(5000):
    q=p[:];random.shuffle(q);sh.append(mi(q))
print('bigram MI',m0,'shuffle mean',sum(sh)/len(sh),'p(>=)',sum(s>=m0 for s in sh)/len(sh))
# doubles
dbl=sum(p[i]==p[i+1] for i in range(N-1));shd=[]
for _ in range(5000):
    q=p[:];random.shuffle(q);shd.append(sum(q[i]==q[i+1] for i in range(N-1)))
print('doubles',dbl,'shuffle mean',sum(shd)/len(shd),'p(<=)',sum(s<=dbl for s in shd)/len(shd),'p(>=)',sum(s>=dbl for s in shd)/len(shd))
# repeated ngrams
for n in (3,4,5):
    g=Counter(tuple(p[i:i+n]) for i in range(N-n+1)); r={k:v for k,v in g.items() if v>1}
    print(n,'grams repeated',len(r),list(r.items())[:12])
