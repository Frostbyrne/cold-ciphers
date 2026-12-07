"""Order-aware test of the initial-letter hypothesis for the Tamam Shud code.
Train word-initial bigram/trigram models on corpus half A; check calibration on held-out half B;
score each code line vs. all distinct permutations (Monte Carlo) of its own letters.
Single-letter frequency is identical under permutation, so any excess is due to ORDER alone."""
import re,glob,json,math,random,sys
from collections import Counter
files=sorted(glob.glob('data/corpus/*.txt'))
def words(f):
    t=open(f,errors='ignore').read(); a=t.find('*** START'); b=t.find('*** END')
    t=t[a:b] if a>=0 and b>a else t
    return re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",t)
A=[];B=[]
for i,f in enumerate(files): (A if i%2==0 else B).append(''.join(w[0].upper() for w in words(f)))
def model(streams,n):
    c=Counter();ctx=Counter()
    for s in streams:
        for i in range(len(s)-n+1): c[s[i:i+n]]+=1; ctx[s[i:i+n-1]]+=1
    return c,ctx
def scorer(c,ctx,n,alpha=0.5):
    def lp(s):
        t=0.0
        for i in range(n-1,len(s)):
            g=s[i-n+1:i+1]; t+=math.log((c[g]+alpha)/(ctx[g[:-1]]+26*alpha))
        return t
    return lp
random.seed(2026)
out={}
TS=json.load(open('data/tamam_shud.json'))
for n in (2,3):
    c,ctx=model(A,n); lp=scorer(c,ctx,n)
    # calibration on held-out B: real windows of length L vs their permutations
    cal={}
    for L in (9,11,13):
        wins=0;tot=0;ps=[]
        s=''.join(B)
        for _ in range(300):
            i=random.randrange(len(s)-L); w=s[i:i+L]; r=lp(w)
            perm=[lp(''.join(random.sample(w,L))) for _ in range(200)]
            ps.append((1+sum(x>=r for x in perm))/201)
        cal[L]=dict(median_p=sorted(ps)[len(ps)//2], frac_p_lt_05=sum(p<0.05 for p in ps)/len(ps))
    res={}
    for line in TS['lines']:
        for v in line['variants']:
            r=lp(v); perm=[lp(''.join(random.sample(v,len(v)))) for _ in range(20000)]
            res[v]=dict(logp=r, perm_mean=sum(perm)/len(perm), p=(1+sum(x>=r for x in perm))/20001)
    allcode=''.join(l['text'] for l in TS['lines'] if not l.get('struck'))
    out[f'n{n}']=dict(calibration_heldout_english=cal,lines=res)
    print(n,json.dumps(out[f'n{n}'],indent=1))
json.dump(out,open('results/tamam_ngram_order_test.json','w'),indent=1)
