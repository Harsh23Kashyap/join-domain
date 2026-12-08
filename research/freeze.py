"""Freeze authored geometry and source hashes before native execution."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,itertools
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=R/'inputs/cohort.json';assert not p.exists(),'Never replace a frozen cohort'
 unit=lambda x,y: [[x,y],[x+1,y+1]]
 templates={'nested':[[[-h,-h],[h,h]] for h in range(1,6)],'separated':[unit(x,y) for x,y in [(0,0),(3,0),(0,3),(3,3),(7,1)]],'touching':[unit(x,y) for x,y in [(0,0),(1,0),(0,1),(1,1),(3,0)]],'overlap-chain':[[[i,0],[i+2,2]] for i in range(5)],'crossing':[[[0,0],[8,1]],[[0,0],[1,8]],[[3,0],[4,8]],[[0,3],[8,4]],[[2,2],[6,6]]],'duplicate':[[[0,0],[2,2]],[[0,0],[2,2]],[[0,0],[4,4]],[[1,1],[3,3]],[[5,0],[7,2]]]}
 orders=['ABCDE','BCDEA','EDCBA','ACEBD'];rows=[]
 for template,boxes in templates.items():
  for scale in ['1/16','1','16']:
   for order in orders:
    rows.append({'id':len(rows)+1,'template':template,'scale':scale,'order':order,'scores':[0,1,2,3,4],'cutoff':'1','boxes':[{'id':chr(65+i),'lower':[str(F(x)*F(scale)) for x in b[0]],'upper':[str(F(x)*F(scale)) for x in b[1]]} for i,b in enumerate(boxes)]})
 assert len(rows)==72
 for row in rows:
  for b in row['boxes']:assert all(F(x)<F(y) for x,y in zip(b['lower'],b['upper']))
 p.write_text(json.dumps({'schema':'join-domain-input-v1','contexts':rows},sort_keys=True,separators=(',',':'))+'\n');sources={str(p.relative_to(R/'sources/upstream')):sha(p) for p in sorted((R/'sources/upstream').rglob('*')) if p.is_file()};seal={'files':{'PROTOCOL.md':sha(R/'PROTOCOL.md'),'inputs/cohort.json':sha(p)},'paper_sha256':sha(R/'sources/prompt2box-paper.pdf'),'upstream_commit':'44c5185bdc27d161b683f9bdf0da383b9362c7f2','upstream_files':sources,'native_executed':False,'evaluation_scored':False,'contexts':72};(R/'inputs/seal.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n');print('Sealed72 contexts before native/scientific evaluation.')
if __name__=='__main__':main()
