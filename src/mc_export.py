"""Export consensus TSV to structured JSON: per line a list of glyph slots, each with alternatives and flags."""
import re,json
out=dict(title="Ricky McCormick encrypted notes - consensus transcription v1 (cold-ciphers)",
  images=["https://commons.wikimedia.org/wiki/File:Ricky_McCormick_note_1.jpg","https://commons.wikimedia.org/wiki/File:Ricky_McCormick_note_2.jpg"],
  license="CC0-1.0 for the transcription; images are US-government public domain (FBI)",
  method="Two independent blind readers (no access to prior transcriptions), adjudicated by a third pass on 2x-6x crops. Agreement column = matching characters between the two blind readers' first-choice readings.",
  notation={"[X|Y]":"uncertain glyph, X preferred","{X}":"struck/overwritten glyph","#":"blot","?":"illegible"},
  lines=[])
for l in open('data/mccormick_consensus.tsv'):
    if l.startswith('#'): continue
    p=l.rstrip('\n').split('\t'); p+=['']*(5-len(p))
    lid,text,region,agr,notes=p[:5]; slots=[]
    for m in re.finditer(r'\[([^\]]+)\]|\{([^}]+)\}|(.)',text):
        if m.group(1): slots.append(dict(alts=m.group(1).split('|'),uncertain=True))
        elif m.group(2): slots.append(dict(alts=m.group(2).split('|'),struck=True,uncertain='|' in m.group(2)))
        else: slots.append(dict(alts=[m.group(3)]))
    a,b=(agr.split('/')+['0'])[:2] if agr else ('0','0')
    out['lines'].append(dict(id=lid,text=text,region=region,reader_agreement=dict(matching=int(a),length=int(b)),notes=notes,
        first_choice=''.join(s['alts'][0] for s in slots),slots=slots))
json.dump(out,open('data/mccormick_consensus.json','w'),indent=1)
u=sum(1 for L in out['lines'] for s in L['slots'] if s.get('uncertain')); t=sum(1 for L in out['lines'] for s in L['slots'] if s['alts'][0]!=' ')
print('slots',t,'uncertain',u, u/t)
