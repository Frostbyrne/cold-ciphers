"""Is the McCormick text literal disemvoweled English (consonant skeleton, letters NOT substituted)?
Compare its consonant counts (vowels incl. E removed) with consonant counts of disemvoweled English windows
of the same consonant length: L1 distance of the (unsorted) frequency vectors, Monte Carlo p-value."""
import re,glob,random,json
from collections import Counter
rows=[l.rstrip('\n').split('\t') for l in open('data/mccormick_consensus.tsv') if not l.startswith('#')]
def first(s):
    s=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',s); return re.sub(r'\{([^|}]*)(\|[^}]*)?\}',r'\1',s)
txt=re.sub('[^A-Z]','',''.join(first(r[1]) for r in rows if r[0]!='n1.00'))
V=set('AEIOU'); cons=[c for c in txt if c not in V]; n=len(cons)
eng=''.join(re.sub('[^A-Z]','',open(f,errors='ignore').read().upper()) for f in sorted(glob.glob('data/heldout/*.txt')))
engc=''.join(c for c in eng if c not in V)
P=Counter(engc); T=len(engc); L=[chr(65+i) for i in range(26) if chr(65+i) not in V]
def l1(cnt,m): return sum(abs(cnt[x]/m-P[x]/T) for x in L)
o=l1(Counter(cons),n); random.seed(9); sims=[]
for _ in range(5000):
    i=random.randrange(len(engc)-n); sims.append(l1(Counter(engc[i:i+n]),n))
res=dict(n_consonants=n, notes_share={x:round(Counter(cons)[x]/n,4) for x in L}, english_share={x:round(P[x]/T,4) for x in L},
         L1_obs=o, L1_sim_mean=sum(sims)/len(sims), L1_sim_max=max(sims), p=(1+sum(s>=o for s in sims))/(1+len(sims)))
print(json.dumps(res,indent=1)); json.dump(res,open('results/mccormick_skeleton_test.json','w'),indent=1)
