import re
import json,random
TS=json.load(open('data/tamam_shud.json'))
KMAX={6:0,9:1,11:2,12:2,13:3}
random.seed(19481201)
out=[]
for line in TS['lines']:
    for vi,v in enumerate(line['variants']):
        k=KMAX[len(v)]; out.append(f"{line['id']}v{vi}\t{v}\t{k}\t0")
        seen=set([v])
        for c in range(100):
            while True:
                p=''.join(random.sample(v,len(v)))
                if p not in seen: seen.add(p); break
            out.append(f"{line['id']}v{vi}c{c}\t{p}\t{k}\t1")
# positive controls (pipeline must find these): Pride and Prejudice opening; Moby-Dick opening with 2 letters altered
pc=[('POS_PP',"It is a truth universally acknowledged that a single man in"),('POS_MD2',"Call me Ishmael Some years ago never mind how long precisely")]
for qn,t in pc:
    ini=''.join(w[0].upper() for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?",t))[:13]
    if qn=='POS_MD2': ini=ini[:3]+'Q'+ini[4:8]+'Z'+ini[9:]
    out.append(f"{qn}\t{ini}\t3\t0")
open('data/ts_queries.txt','w').write('\n'.join(out)+'\n'); print(len(out))
