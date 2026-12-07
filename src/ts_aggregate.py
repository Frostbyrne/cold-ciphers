"""Aggregate shard outputs of the Tamam Shud initial-letter search, with global de-duplication.
All hits (real queries and permutation controls) are recorded with their matched text and context;
duplicates (same query, same matched words + context) arising from duplicate editions/rows are counted once.
Counts are recomputed from de-duplicated hits. p-values: (1 + #controls >= real)/(1 + #controls),
for primary statistic (hits with <= k-1 mismatches) and secondary (<= k); Bonferroni over the real line variants."""
import json,glob,collections,sys
root=sys.argv[1]
q={}; 
for l in open('data/ts_queries.txt').read().splitlines():
    a=l.split('\t'); q[a[0]]=(a[1],int(a[2]),int(a[3]))
dirs=sorted(glob.glob(f'{root}/ts-shard-*'))
words=0; docs=0; raw=0; seen=set(); hits=collections.defaultdict(list); docids=set(); dupdocs=0
for d in dirs:
    h=json.load(open(f'{d}/hits.json'))
    assert 'doc_ids' in h, f'{d} is old format (no control hits); rerun it'
    for x in h['doc_ids']:
        if x in docids: dupdocs+=1
        docids.add(x)
    words+=h['n_words']; docs+=h['n_docs']
    for x in h['hits']:
        raw+=1; key=(x['qid'],x['match'],x['context'])
        if key in seen: continue
        seen.add(key); hits[x['qid']].append(x)
def counts(qid):
    k=q[qid][1]; v=[0]*(k+1)
    for x in hits[qid]: v[x['mism']]+=1
    return v
reals=[x for x,(s,k,c) in q.items() if not c and not x.startswith('POS')]
out=dict(n_shards=len(dirs),n_docs=docs,n_words=words,doc_ids_seen_in_more_than_one_shard=dupdocs,raw_hits=raw,dedup_hits=len(seen),lines={})
for qid in reals:
    s,k,_=q[qid]; real=counts(qid); ctrls=[counts(x) for x in q if x.startswith(qid+'c')]
    cum=lambda v,m: sum(v[:m+1]); prim=max(k-1,0)
    p1=(1+sum(cum(c,prim)>=cum(real,prim) for c in ctrls))/(1+len(ctrls))
    p2=(1+sum(cum(c,k)>=cum(real,k) for c in ctrls))/(1+len(ctrls))
    out['lines'][qid]=dict(query=s,kmax=k,hits_by_mismatch=real,
        control_mean_by_mismatch=[sum(c[m] for c in ctrls)/len(ctrls) for m in range(k+1)],
        p_primary=p1,p_secondary=p2,p_primary_bonferroni=min(1,p1*len(reals)),p_secondary_bonferroni=min(1,p2*len(reals)),
        hits=sorted(hits[qid],key=lambda h:h['mism'])[:40])
out['positive_controls']={x:dict(query=q[x][0],hits_by_mismatch=counts(x),examples=hits[x][:5]) for x in q if x.startswith('POS')}
json.dump(out,open('results/tamam_gutenberg_search.json','w'),indent=1)
print('shards',len(dirs),'docs',docs,'words',words,'dup doc ids across shards',dupdocs,'raw hits',raw,'dedup',len(seen))
for qid,r in out['lines'].items(): print(qid,r['query'],r['hits_by_mismatch'],[round(x,2) for x in r['control_mean_by_mismatch']],'p1',round(r['p_primary'],3),'p2',round(r['p_secondary'],3),'bonf',round(r['p_primary_bonferroni'],2),round(r['p_secondary_bonferroni'],2))
for x,r in out['positive_controls'].items(): print(x,r['hits_by_mismatch'],[e['match'] for e in r['examples'][:2]])
