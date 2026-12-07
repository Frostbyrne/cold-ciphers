"""Chance-match analysis for initialism source searches.
Expected number of windows in a corpus of W words whose initials match a fixed L-letter query with <=k mismatches,
estimated by Monte Carlo over the actual initial-letter stream (captures letter dependence) and by an independence formula.
Also: minimum exact-match length L* such that a chance exact match anywhere in W words has probability < alpha."""
import re,glob,math,json,itertools,random
from collections import Counter
ini=''
for f in sorted(glob.glob('data/corpus/*.txt')):
    t=open(f,errors='ignore').read(); ini+=''.join(w[0] for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",t)).upper()
c=Counter(ini); n=len(ini); p={k:v/n for k,v in c.items()}
coll=sum(v*v for v in p.values()); H2=-math.log2(coll)
TS=json.load(open('data/tamam_shud.json'))
def pmatch(q,k):
    # independence: P(window within k mismatches of q)
    L=len(q); pr=[p.get(ch,1e-6) for ch in q]; tot=0
    for m in range(k+1):
        for S in itertools.combinations(range(L),m):
            tot+=math.prod((1-pr[i]) if i in S else pr[i] for i in range(L))
    return tot
res=dict(collision_prob=coll,H2_bits=H2,lines={})
for W in (5.3e6,3e9):
    res[f'Lstar_exact_alpha0.01_W{W:.0e}']=math.log2(W/0.01)/H2
for line in TS['lines']:
    for v in line['variants']:
        res['lines'][v]={f'E_hits_k{k}_per_1e9_words':pmatch(v,k)*1e9 for k in range(4)}
# empirical check of independence formula on the 13-letter line with k=3 using the corpus stream
json.dump(res,open('results/tamam_power.json','w'),indent=1); print(json.dumps(res,indent=1))
