"""Shugborough OUOSVAVV: how constrained is an 8-letter Latin initialism?
(1) count corpus windows of 8 consecutive words matching the initials (U=V), exact and 1-mismatch;
(2) information argument: expansions ~ 2^(8*(H_word|ctx - H_initial|ctx)), entropies estimated with
    held-out cross-entropy of add-k smoothed unigram/bigram models."""
import re,glob,math,json,random
from collections import Counter
files=sorted(glob.glob('data/corpus_la/**/*.txt',recursive=True))
W=[]
for f in files:
    t=open(f,errors='ignore').read().lower().replace('j','i').replace('v','u')
    W+=re.findall(r"[a-z]+",t)
print('words',len(W))
ini=''.join(w[0] for w in W)
pat='ouosuauu'
exact=[i for i in range(len(ini)-8) if ini[i:i+8]==pat]
one=[i for i in range(len(ini)-8) if sum(a!=b for a,b in zip(ini[i:i+8],pat))==1]
f=Counter(ini); n=len(ini); pr=math.prod(f[c]/n for c in pat)
res=dict(n_words=len(W),exact=len(exact),expected_exact_indep=pr*n,one_mismatch=len(one),
         exact_examples=[' '.join(W[i:i+8]) for i in exact[:20]],
         one_mismatch_examples=[' '.join(W[i:i+8]) for i in one[:15]])
# entropies: split 90/10 by position
cut=int(len(W)*0.9); tr,te=W[:cut],W[cut:]
def xent_uni(seq_tr,seq_te,k=0.1):
    c=Counter(seq_tr);V=len(set(seq_tr))+1;N=len(seq_tr)
    return -sum(math.log2((c[x]+k)/(N+k*V)) for x in seq_te)/len(seq_te)
def xent_bi(seq_tr,seq_te,k=0.1):
    c=Counter(zip(seq_tr,seq_tr[1:]));u=Counter(seq_tr);V=len(u)+1
    lam=0.7;N=len(seq_tr)
    tot=0
    for a,b in zip(seq_te,seq_te[1:]):
        pb=(c[(a,b)]/u[a]) if u[a] else 0
        pu=(u[b]+k)/(N+k*V)
        tot+=-math.log2(lam*pb+(1-lam)*pu)
    return tot/(len(seq_te)-1)
Hw1=xent_uni(tr,te); Hw2=xent_bi(tr,te)
itr=[w[0] for w in tr]; ite=[w[0] for w in te]
Hi1=xent_uni(itr,ite); Hi2=xent_bi(itr,ite)
res.update(H_word_unigram=Hw1,H_word_bigram=Hw2,H_initial_unigram=Hi1,H_initial_bigram=Hi2,
  log10_expansions_unigram=8*(Hw1-Hi1)*math.log10(2), log10_expansions_bigram=8*(Hw2-Hi2)*math.log10(2))
print(json.dumps(res,indent=1))
json.dump(res,open('results/shugborough_initialism.json','w'),indent=1)
