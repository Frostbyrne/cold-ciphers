"""Compare two blind transcriptions of the McCormick notes; output aligned disagreements and agreement rates."""
import re,difflib,json
def load(fn):
    d={}
    for l in open(fn):
        p=l.rstrip('\n').split('\t')
        if len(p)>=2: d[p[0].strip()]=p[1].strip()
    return d
A=load('data/transcription_readerA.txt'); B=load('data/transcription_readerB.txt')
# map A ids -> B ids
amap={'n1.01':'n1.00','n1.02':'n1.01','n1.03':'n1.01m'}
for i in range(4,16): amap[f'n1.{i:02d}']=f'n1.{i-2:02d}'
for i in range(1,18): amap[f'n2.{i:02d}']=f'n2.{i:02d}'
amap['n2.18']='n2.19'; amap['n2.19']='n2.18'
def norm(s):  # first alternative, drop markup, drop spaces
    s=re.sub(r'\[([^|\]]*)\|[^\]]*\]',r'\1',s); s=re.sub(r'[{}]','',s)
    return s.replace(' ','')
tot=0;agree=0;rows=[]
for a,b in amap.items():
    x=norm(A.get(a,'')); y=norm(B.get(b,''))
    sm=difflib.SequenceMatcher(None,x,y,autojunk=False)
    m=sum(bl.size for bl in sm.get_matching_blocks()); n=max(len(x),len(y)); tot+=n; agree+=m
    diffs=[(op,x[i1:i2],y[j1:j2]) for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal']
    rows.append(dict(id=b,A=A.get(a,''),B=B.get(b,''),agree=m,len=n,diffs=diffs))
    print(b,f'{m}/{n}',diffs)
print('overall char agreement',agree,tot,agree/tot)
json.dump(rows,open('results/mccormick_reader_agreement.json','w'),indent=1)
