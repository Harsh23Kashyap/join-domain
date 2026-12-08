"""Compare two clean runs with original exact fields and scoped native tolerances."""
from pathlib import Path
import hashlib,json,math,subprocess,sys,tempfile,time
R=Path(__file__).resolve().parents[1]
def hashes(p):return {str(x.relative_to(p)):hashlib.sha256(x.read_bytes()).hexdigest() for x in p.rglob('*.json') if x.name!='execution.json'}
def compare(a,b,path='',stats=None):
 stats=stats if stats is not None else {'floats':0,'max_absolute_error':0.0}
 if isinstance(a,float):
  assert isinstance(b,(float,int)) and math.isfinite(b),path;tol=1e-3 if '/native/float32/' in path else 1e-7 if '/native/float64/' in path else 1e-9;error=abs(a-b);assert error<=tol,(path,a,b,error,tol);stats['floats']+=1;stats['max_absolute_error']=max(stats['max_absolute_error'],error)
 elif isinstance(a,dict):
  assert a.keys()==b.keys(),path
  for k in a:compare(a[k],b[k],path+'/'+k,stats)
 elif isinstance(a,list):
  assert isinstance(b,list) and len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i),stats)
 else:assert a==b,(path,a,b)
 return stats
def main():
 start=time.monotonic();original=hashes(R/'results');runs=[]
 for _ in range(2):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);out=d/'results';p=subprocess.run([sys.executable,str(R/'research/study.py'),'--output',str(out)],capture_output=True,text=True,timeout=300);assert p.returncode==0,p.stderr
   stat={'floats':0,'max_absolute_error':0.0}
   for name in original:
    if name=='study.json':continue
    compare(json.loads((R/'results'/name).read_text()),json.loads((out/name).read_text()),'/'+name,stat)
   check=d/'check.json';p=subprocess.run([sys.executable,str(R/'research/check.py'),'--output',str(out),'--report',str(check)],capture_output=True,text=True,timeout=300);assert p.returncode==0,p.stderr;ind=json.loads(check.read_text());runs.append({'exact_trees_flags_and_hard_fields_match':True,'native_numeric_tolerances_match':True,'all_scientific_bytes_match':hashes(out)==original,**stat,'independent_finite_primitive_mismatches':len(ind['numeric_mismatches']),'independent_finite_active_order_mismatches':len(ind['finite_active_priority_order_mismatches'])})
 assert hashes(R/'results')==original;report={'clean_runs':2,'scientific_files':len(original),'all_scientific_bytes_match':all(r['all_scientific_bytes_match'] for r in runs),'originals_preserved':True,'exact_and_tolerant_checks_passed':True,'runs':runs,'seconds':time.monotonic()-start};(R/'analysis').mkdir(exist_ok=True);(R/'analysis/fresh-environment.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
