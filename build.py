"""Package saved geometry evidence; no scientific execution."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=R/'website';data=out/'data';data.mkdir(parents=True,exist_ok=True);manifest=json.loads((R/'results/study.json').read_text());seal=json.loads((R/'inputs/seal.json').read_text());rows=[]
 for meta in manifest['cases']:
  p=R/'results'/meta['file'];assert sha(p)==meta['sha256'];r=json.loads(p.read_text());c=r['context'];name=Path(meta['file']).name;w={'result':r,'provenance':{'raw_case_sha256':sha(p),'protocol_sha256':seal['files']['PROTOCOL.md'],'cohort_sha256':seal['files']['inputs/cohort.json'],'upstream_commit':seal['upstream_commit'],'paper_url':'https://aclanthology.org/2026.emnlp-main.2495/','study_manifest_sha256':sha(R/'results/study.json')}};(data/name).write_text(json.dumps(w,sort_keys=True,separators=(',',':'))+'\n');rows.append({'id':c['id'],'template':c['template'],'scale':c['scale'],'order':c['order'],'dtype_changed':sorted(m['members'] for m in r['native']['float32']['merges'])!=sorted(m['members'] for m in r['native']['float64']['merges']),'selected_unsupported64':any(m['selected_unsupported'] for m in r['native']['float64']['merges']),'auc32':r['native']['float32']['metrics']['auc'],'auc64':r['native']['float64']['metrics']['auc'],'hard_auc':r['hard']['metrics']['auc'],'file':name,'sha256':sha(data/name)})
 (data/'index.json').write_text(json.dumps({'schema':'join-domain-web-v1','cases':rows,'summary':json.loads((R/'results/summary.json').read_text())},sort_keys=True,separators=(',',':'))+'\n')
 for p in (R/'src').iterdir():shutil.copyfile(p,out/p.name)
 shutil.copyfile(R/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Case not found — Join Domain</title><main><h1>No saved case at this route.</h1><p><a href="/join-domain/">Return to Join Domain</a> and inspect72 authored geometry contexts.</p></main></html>');print('Packaged72 saved cases without native/scientific execution.')
if __name__=='__main__':main()
