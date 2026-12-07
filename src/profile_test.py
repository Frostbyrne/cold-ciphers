"""Frequency-profile test: is the D'Agapeyeff symbol-count multiset consistent with ANY
one-to-one monoalphabetic substitution (with or without ANY transposition) of natural-language text?
Transposition and 1:1 substitution both leave the sorted count multiset invariant, so rejecting
the profile rejects the whole class Polybius(+keyword)(+any transposition)."""
import re,glob,random,math,json,sys,unicodedata
from collections import Counter
def clean(t):
    t=unicodedata.normalize('NFKD',t); t=''.join(ch for ch in t if not unicodedata.combining(ch))
    t=re.sub('[^A-Z]','',t.upper()); return t.replace('J','I')
def corpus(pat):
    s=''
    for f in sorted(glob.glob(pat)):
        t=open(f,errors='ignore').read()
        a=t.find('*** START');b=t.find('*** END')
        s+=clean(t[a:b] if a>=0 and b>a else t)
    return s
d=''.join(open('data/dagapeyeff.txt').read().split())
OFF=int(sys.argv[1]) if len(sys.argv)>1 else 0
p=[d[i:i+2] for i in range(OFF,len(d)-1,2)][:-2] if OFF==0 else [d[i:i+2] for i in range(1,len(d)-1,2)][:-2]
N=len(p); obs=sorted(Counter(p).values(),reverse=True)
def stats(counts,probs):
    counts=sorted(counts,reverse=True)
    top=counts[:13]; m=sum(top)/13
    ll=sum(c*math.log(probs[i]) for i,c in enumerate(counts))
    return dict(distinct=len(counts), tail=sum(c for c in counts if c<=8), maxc=counts[0],
                chi13=sum((x-m)**2/m for x in top), rankLL=ll)
out={}
random.seed(12345)
for lang,pat in [('en','data/corpus/*.txt'),('fr','data/corpus_fr/*.txt'),('de','data/corpus_de/*.txt')]:
    txt=corpus(pat); f=Counter(txt); tot=len(txt)
    probs=sorted([v/tot for v in f.values()],reverse=True)+[1e-6]*10
    o=stats(obs,probs); sims=[]
    for _ in range(100000):
        i=random.randrange(len(txt)-N); sims.append(stats(Counter(txt[i:i+N]).values(),probs))
    res={}
    for k,lower in [('distinct',True),('tail',True),('maxc',True),('chi13',True),('rankLL',True)]:
        res[k]=dict(obs=o[k],sim_mean=sum(s[k] for s in sims)/len(sims),
                    p_le=(1+sum(s[k]<=o[k] for s in sims))/(1+len(sims)))
    out[lang]=res; print(lang,json.dumps(res,indent=1))
json.dump(out,open('results/profile_test_off'+str(OFF)+'.json','w'),indent=1)
