"""Calibrated test: is the McCormick text a substitution cipher of English (several preprocessing variants)?
For each variant: solve real text; solve 10 shuffles of it (null: same symbols, no order); solve 10 held-out English
windows encrypted with random keys and the same preprocessing length (power). Statistic = best quadgram log10-score per quadgram."""
import re,random,subprocess,json,glob,statistics as st
BIN='/tmp/subsolve'; QG='data/quadgrams_en.f32'
rows=[l.rstrip('\n').split('\t') for l in open('data/mccormick_consensus.tsv') if not l.startswith('#')]
def first(s):
    s=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',s); s=re.sub(r'\{([^|}]*)(\|[^}]*)?\}',r'\1',s); return s
text=' '.join(first(r[1]) for r in rows if r[0]!='n1.00')
toks=[t for t in re.split(r"[^A-Z]+",text) if t]
V={'as_is':''.join(toks),
   'drop_all_E':''.join(toks).replace('E',''),
   'strip_token_final_SE_or_E':''.join(re.sub(r'S?E$','',t) for t in toks),
}
held=''.join(re.sub('[^A-Z]','',open(f,errors='ignore').read().upper()) for f in sorted(glob.glob('data/heldout/*.txt')))
def solve(s,mode,seed):
    open('/tmp/mc_ct.txt','w').write(s)
    out=subprocess.run(['nice','-n19',BIN,QG,'/tmp/mc_ct.txt','30','300000',str(seed)]+(['mono'] if mode=='mono' else []),capture_output=True,text=True).stdout.split('\t')
    return float(out[1]),out[2]
import sys
MODES=sys.argv[1].split(',') if len(sys.argv)>1 else ['mono']
random.seed(42); res={}
for name,s in V.items():
    for mode in MODES:
        real,pt=solve(s,mode,1)
        null=[solve(''.join(random.sample(s,len(s))),mode,i+2)[0] for i in range(10)]
        pw=[]
        for i in range(10):
            j=random.randrange(len(held)-len(s)); w=held[j:j+len(s)]
            k=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'); random.shuffle(k)
            pw.append(solve(''.join(k[ord(c)-65] for c in w),mode,100+i)[0])
        res[f'{name}/{mode}']=dict(n=len(s),real=real,plaintext_head=pt[:160],shuffle_null=null,heldout_english=pw,
            null_max=max(null),eng_min=min(pw))
        print(name,mode,len(s),'real',round(real,3),'null',round(st.mean(null),3),'±',round(st.pstdev(null),3),'max',round(max(null),3),'| english',round(st.mean(pw),3),'min',round(min(pw),3)); print('   ',pt[:120],flush=True)
json.dump(res,open('results/mccormick_substitution_test_'+'_'.join(MODES)+'.json','w'),indent=1)
