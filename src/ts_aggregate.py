"""Aggregate shard outputs of the Tamam Shud initial-letter search."""
import json,glob,os,collections,sys
root=sys.argv[1]
cnt=collections.defaultdict(lambda: None); meta={}; words=0; docs=0; hits=[]
for d in sorted(glob.glob(f'{root}/ts-shard-*')):
    for l in open(f'{d}/counts.tsv'):
        p=l.rstrip('\n').split('\t'); qid,q,k,c=p[0],p[1],int(p[2]),int(p[3]); v=list(map(int,p[4:]))
        meta[qid]=(q,k,c); cnt[qid]=v if cnt[qid] is None else [a+b for a,b in zip(cnt[qid],v)]
    h=json.load(open(f'{d}/hits.json')); words+=h['n_words']; docs+=h['n_docs']; hits+=h['hits']
out=dict(n_shards=len(glob.glob(f'{root}/ts-shard-*')),n_docs=docs,n_words=words,lines={})
for qid,(q,k,c) in meta.items():
    if c or qid.startswith('POS'): continue
    real=cnt[qid]; ctrls=[cnt[x] for x,(qq,kk,cc) in meta.items() if cc and x.startswith(qid+'c')]
    def cum(v,m): return sum(v[:m+1])
    prim=max(k-1,0)
    r=dict(query=q,kmax=k,hits_by_mismatch=real,
           control_mean_by_mismatch=[sum(c_[m] for c_ in ctrls)/len(ctrls) for m in range(k+1)],
           p_primary=(1+sum(cum(c_,prim)>=cum(real,prim) for c_ in ctrls))/(1+len(ctrls)),
           p_secondary=(1+sum(cum(c_,k)>=cum(real,k) for c_ in ctrls))/(1+len(ctrls)),
           best_hits=sorted([h for h in hits if h['qid']==qid],key=lambda h:h['mism'])[:25])
    out['lines'][qid]=r
out['positive_controls']={qid:dict(query=meta[qid][0],hits_by_mismatch=cnt[qid],examples=[h for h in hits if h['qid']==qid][:5]) for qid in meta if qid.startswith('POS')}
json.dump(out,open('results/tamam_gutenberg_search.json','w'),indent=1)
print('docs',docs,'words',words)
for qid,r in out['lines'].items(): print(qid,r['query'],r['hits_by_mismatch'],[round(x,2) for x in r['control_mean_by_mismatch']],'p1',round(r['p_primary'],3),'p2',round(r['p_secondary'],3))
for qid,r in out['positive_controls'].items(): print(qid,r['hits_by_mismatch'],[e['match'] for e in r['examples'][:2]])
