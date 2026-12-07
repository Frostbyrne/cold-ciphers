"""Descriptive + hypothesis statistics on the McCormick consensus transcription (first-choice readings)."""
import re,json,random,glob,math
from collections import Counter
rows=[l.rstrip('\n').split('\t') for l in open('data/mccormick_consensus.tsv') if not l.startswith('#')]
def first(s):
    s=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',s); s=re.sub(r'\{([^|}]*)(\|[^}]*)?\}',r'\1',s); return s.replace('#','').replace('?','')
lines={r[0]:first(r[1]) for r in rows if r[0] not in ('n1.00',)}
text=' '.join(lines.values())
letters=re.sub('[^A-Z]','',text)
toks=[t for t in re.split(r"[\s\-\(\)<>]+",text) if t]
res={}
c=Counter(letters); N=len(letters)
res['n_letters']=N; res['letter_freq']=c.most_common()
res['distinct_letters']=len(c)
res['vowel_share']=sum(c[v] for v in 'AEIOU')/N
res['n_tokens']=len(toks)
alpha_toks=[t for t in toks if re.fullmatch(r"[A-Z']+",t)]
res['tokens_ending_E']=sum(t.endswith('E') for t in alpha_toks)/len(alpha_toks)
res['tokens_ending_SE']=sum(t.endswith('SE') for t in alpha_toks)/len(alpha_toks)
sub=Counter()
for k in ('NCBE','WLD','RCBRNSE','PRSE','RSE','MKSE','NSE','TSE','LSE'): sub[k]=text.count(k)
res['substring_counts']=dict(sub)
res['top_tokens']=Counter(alpha_toks).most_common(25)
# repeat structure vs shuffle: count of distinct 4-grams repeated
def rep(s,n=4):
    g=Counter(s[i:i+n] for i in range(len(s)-n+1)); return sum(v for v in g.values() if v>1)
r0=rep(letters); random.seed(1); sh=[]
for _ in range(2000):
    l=list(letters); random.shuffle(l); sh.append(rep(''.join(l)))
held=''.join(re.sub('[^A-Z]','',open(f,errors='ignore').read().upper()) for f in sorted(glob.glob('data/heldout/*.txt')))
ew=[]
for _ in range(2000):
    i=random.randrange(len(held)-N); ew.append(rep(held[i:i+N]))
res['repeated_4gram_positions']=dict(obs=r0,letter_shuffle_mean=sum(sh)/len(sh),
    english_window_mean=sum(ew)/len(ew),p_english_ge_obs=(1+sum(x>=r0 for x in ew))/2001,
    note='letter shuffles are not a fair null (English also far exceeds them); compare with English windows')
# English comparison: 1:1 substitution profile test (sorted counts) vs English windows of same length
def clean(t): return re.sub('[^A-Z]','',t.upper())
eng=''
for f in sorted(glob.glob('data/corpus/*.txt'))[:10]: eng+=clean(open(f,errors='ignore').read())
obs=sorted(c.values(),reverse=True)
def l1(a,b):
    a=a+[0]*(26-len(a)); b=b+[0]*(26-len(b)); return sum(abs(x-y) for x,y in zip(a,b))
sims=[]
for _ in range(3000):
    i=random.randrange(len(eng)-N); sims.append(sorted(Counter(eng[i:i+N]).values(),reverse=True))
mean=[sum((s+[0]*26)[k] for s in sims)/len(sims) for k in range(26)]
d0=l1(obs,mean); ds=[l1(s,mean) for s in sims]
res['profile_vs_english']=dict(obs_sorted=obs,eng_mean_sorted=[round(x,1) for x in mean],L1_obs=d0,L1_sim_mean=sum(ds)/len(ds),p=(1+sum(x>=d0 for x in ds))/(1+len(ds)))
# vowel share in English windows of same length
vs=[]
for _ in range(3000):
    i=random.randrange(len(eng)-N); w=eng[i:i+N]; vs.append(sum(w.count(v) for v in 'AEIOU')/N)
res['english_vowel_share_mean']=sum(vs)/len(vs); res['p_vowel_share_le_obs']=sum(v<=res['vowel_share'] for v in vs)/len(vs)
json.dump(res,open('results/mccormick_stats.json','w'),indent=1)
for k,v in res.items(): print(k,':',v)
