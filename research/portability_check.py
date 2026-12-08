"""Preserve two Linux runs and report cross-environment native differences."""
from pathlib import Path
import hashlib,json,math,subprocess,sys,time
R=Path(__file__).resolve().parents[1]
def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*.json') if p.name!='execution.json'}
def differences(a,b,path=''):
 if isinstance(a,dict) and isinstance(b,dict):
  out=[]
  for k in sorted(a.keys()|b.keys()):out+=differences(a.get(k),b.get(k),path+'/'+k)
  return out
 if isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):return [{'path':path,'original_length':len(a),'new_length':len(b)}]
  return [d for i,(x,y) in enumerate(zip(a,b)) for d in differences(x,y,path+'/'+str(i))]
 if a==b:return []
 return [{'path':path,'original':a,'new':b}]
def same_control(a,b,path=''):
 if isinstance(a,dict):assert a.keys()==b.keys(),path;[same_control(a[k],b[k],path+'/'+k) for k in a]
 elif isinstance(a,list):assert len(a)==len(b),path;[same_control(x,y,path+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))]
 elif isinstance(a,float):assert isinstance(b,(float,int)) and math.isfinite(b) and abs(a-b)<=1e-9,(path,a,b)
 else:assert a==b,(path,a,b)
def main():
 start=time.monotonic();base=R/'analysis/portability';base.mkdir(parents=True,exist_ok=True);original=hashes(R/'results');reports=[];linuxhash=[]
 for i in [1,2]:
  folder=base/f'run-{i}';folder.mkdir(exist_ok=True);out=folder/'results';assert not out.exists(),'Never overwrite retained diagnostic output'
  p=subprocess.run([sys.executable,str(R/'research/study.py'),'--output',str(out)],capture_output=True,text=True,timeout=300);(folder/'study.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  p=subprocess.run([sys.executable,str(R/'research/check.py'),'--output',str(out),'--report',str(folder/'independent.json')],capture_output=True,text=True,timeout=300);(folder/'check.log').write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr
  deltas=[]
  for name in original:
   if name=='study.json':continue
   a=json.loads((R/'results'/name).read_text());b=json.loads((out/name).read_text())
   if name.startswith('cases/'):
    same_control(a['context'],b['context']);same_control(a['hard'],b['hard']);same_control(a['ward'],b['ward'])
   deltas+=differences(a,b,'/'+name)
  (folder/'cross-environment-differences.json').write_text(json.dumps(deltas,indent=2)+'\n');ind=json.loads((folder/'independent.json').read_text());summary=json.loads((out/'summary.json').read_text());report={'run':i,'all_original_scientific_bytes_match':hashes(out)==original,'changed_fields':len(deltas),'native_cross_environment_reproduction':not deltas,'exact_hard_and_ward_controls_match':True,'new_environment_summary':summary,'independent_numeric_mismatches':len(ind['numeric_mismatches']),'independent_finite_active_order_mismatches':len(ind['finite_active_priority_order_mismatches'])};reports.append(report);linuxhash.append(hashes(out))
 assert original==hashes(R/'results');within=linuxhash[0]==linuxhash[1];report={'completed_portability_diagnostic':True,'native_cross_environment_reproduction':all(r['native_cross_environment_reproduction'] for r in reports),'two_new_runs_scientific_bytes_equal':within,'originals_preserved':True,'runs':reports,'scope':'Post-hoc portability diagnostic; a completed diagnostic is not native cross-platform reproduction. Full raw outputs and differences retained.','seconds':time.monotonic()-start};(base/'summary.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert within,'New-environment runs differ; all outputs retained'
if __name__=='__main__':main()
