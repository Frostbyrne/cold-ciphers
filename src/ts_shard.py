"""Process one Gutenberg parquet shard (or local .txt files): build initial-letter stream, run ts_search, extract hit contexts.
usage: ts_shard.py <outdir> <search_bin> (--parquet file | --txt files...)"""
import sys,re,os,json,bisect,subprocess
outdir,binp=sys.argv[1],sys.argv[2]; os.makedirs(outdir,exist_ok=True)
WRE=re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
docs=[]
if sys.argv[3]=='--parquet':
    import pyarrow.parquet as pq
    t=pq.read_table(sys.argv[4]); cols=t.column_names
    idc='id' if 'id' in cols else cols[0]
    seen=set()
    for i,(d,txt) in enumerate(zip(t.column(idc).to_pylist(),t.column('text').to_pylist())):
        if str(d) in seen: continue   # drop duplicate rows within shard
        seen.add(str(d)); docs.append((str(d),txt))
else:
    for f in sys.argv[4:]: docs.append((os.path.basename(f),open(f,errors='ignore').read()))
starts=[];buf=bytearray();pos=0
for d,txt in docs:
    starts.append(len(buf))
    buf+=bytes(m.group(0)[0].upper() for m in WRE.finditer(txt) for _ in [0]) if False else ''.join(m.group(0)[0] for m in WRE.finditer(txt)).upper().encode()
    buf+=b'#'
open(f'{outdir}/stream.bin','wb').write(buf)
subprocess.run([binp,f'{outdir}/stream.bin','data/ts_queries.txt',f'{outdir}/hits.tsv',f'{outdir}/counts.tsv'],check=True)
hits=[l.split('\t') for l in open(f'{outdir}/hits.tsv').read().splitlines()]
q={l.split('\t')[0]:l.split('\t')[1] for l in open('data/ts_queries.txt').read().splitlines()}
ctx=[];cache={}
for qid,p,m in hits[:400000]:
    p=int(p);m=int(m); b=bisect.bisect_right(starts,p)-1; wi=p-starts[b]
    if b not in cache: cache[b]=[(x.group(0),x.start()) for x in WRE.finditer(docs[b][1])]
    ws=cache[b]; L=len(q[qid])
    ctx.append(dict(control=('c' in qid[2:]),qid=qid,query=q[qid],mism=m,doc=docs[b][0],word_index=wi,
        match=' '.join(w for w,_ in ws[wi:wi+L]), context=' '.join(w for w,_ in ws[max(0,wi-6):wi+L+6])))
json.dump(dict(n_docs=len(docs),n_words=len(buf)-len(docs),doc_ids=[d for d,_ in docs],hits=ctx),open(f'{outdir}/hits.json','w'),indent=0)
os.remove(f'{outdir}/stream.bin'); print('docs',len(docs),'words',len(buf)-len(docs),'hits',len(hits))
