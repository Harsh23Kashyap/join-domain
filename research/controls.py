"""Exercise analytic controls, malformed inputs and refreshed scientific corruptions."""
from pathlib import Path
from fractions import Fraction as F
import copy,hashlib,json,shutil,subprocess,sys,tempfile,time
import study
R=Path(__file__).resolve().parents[1]
def main():
 start=time.monotonic();c=json.loads((R/'inputs/cohort.json').read_text())['contexts'][0];first=json.loads((R/'results/cases/case-001.json').read_text());original={str(p.relative_to(R/'results')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'results').rglob('*.json')}
 assert study.hard_pair(c,'A','B')['gap']=='0'
 d=copy.deepcopy(c);d['boxes'][0].update(lower=['0','0'],upper=['1','1']);d['boxes'][1].update(lower=['3','0'],upper=['4','1']);assert study.hard_pair(d,'A','B')['gap']=='2'
 d['boxes'][1].update(lower=['1/2','1/2'],upper=['3/2','3/2']);p=study.hard_pair(d,'A','B');assert p['intersection']=='1/4' and p['union']=='7/4' and p['join']=='9/4' and p['gap']=='1/2'
 d=copy.deepcopy(c);d['order']='EDCBA';assert study.finish_hard(d)==study.finish_hard(c)
 assert study.metrics([],False) is None
 m=study.metrics([{'members':'AB'},{'members':'ABC'},{'members':'ABCD'},{'members':'ABCDE'}]);assert m['counts_min_sizes_2_to_5']==[2,1,0,0] and m['auc']==3
 assert study.gate(c,{'audit':[],'complete':False,'merges':[]})['first_switch_stage']==1
 # Seven independent mathematical contracts above precede malformed-input controls.
 bad=[]
 def invalid(name,change):
  x=copy.deepcopy(c);change(x)
  try:study.validate(x)
  except (ValueError,KeyError,TypeError,ZeroDivisionError):bad.append(name);return
  raise AssertionError('Invalid input accepted: '+name)
 invalid('boolean_id',lambda x:x.update(id=True));invalid('negative_id',lambda x:x.update(id=-1));invalid('zero_id',lambda x:x.update(id=0));invalid('box_count',lambda x:x['boxes'].pop());invalid('duplicate_stable_id',lambda x:x['boxes'][0].update(id='B'));invalid('negative_width',lambda x:x['boxes'][0].update(lower=['9','9']));invalid('zero_width',lambda x:x['boxes'][0].update(upper=x['boxes'][0]['lower']));invalid('dimensions',lambda x:x['boxes'][0].update(lower=['0']));invalid('order_duplicate',lambda x:x.update(order='AACDE'));invalid('cutoff',lambda x:x.update(cutoff='2'));invalid('score',lambda x:x.update(scores=[4,3,2,1,0]));invalid('nonrational',lambda x:x['boxes'][0].update(lower=['NaN','0']))
 mutations=[('hard_gap',lambda x:x['hard']['hard_audit'][0]['pairs'][0].update(gap='999')),('hard_selected_time',lambda x:x['hard']['merges'][0].update(gap='999')),('weakness_auc',lambda x:x['hard']['metrics'].update(auc=999)),('native_primitive_domain_flag',lambda x:x['native']['float32']['audit'][0]['pairs'][0].update(unsupported='invented')),('native_chosen_priority',lambda x:x['native']['float32']['merges'][0].update(priority=999)),('fallback_gate',lambda x:x['gate']['float32'].update(switched=False)),('fallback_partition',lambda x:x['gate']['float32']['hard_audit'][0].update(active=['AB','C','D','E'])),('ward_mean',lambda x:x['ward']['metrics']['nodes'][0].update(mean_score='999'))];out=[]
 for name,change in mutations:
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);target=root/'results';shutil.copytree(R/'results',target);case=copy.deepcopy(first);change(case);p=target/'cases/case-001.json';study.write(p,case);manifest=json.loads((target/'study.json').read_text());manifest['cases'][0]['sha256']=study.sha(p);study.write(target/'study.json',manifest);r=subprocess.run([sys.executable,str(R/'research/check.py'),'--output',str(target),'--report',str(root/'check.json')],capture_output=True,text=True,timeout=300);assert r.returncode!=0,name;out.append({'name':name,'rejected':True,'case_hash_refreshed':True})
 assert original=={str(p.relative_to(R/'results')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'results').rglob('*.json')};report={'analytic':{'count':7,'passed':True},'invalid_inputs_rejected':bad,'planted_corruptions':out,'originals_preserved':True,'seconds':time.monotonic()-start};(R/'analysis').mkdir(exist_ok=True);(R/'analysis/controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'analytic':7,'invalid':len(bad),'mutants_rejected':len(out),'originals_preserved':True}))
if __name__=='__main__':main()
