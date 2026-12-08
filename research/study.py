"""Run the prospectively frozen authored geometry audit on CPU."""
from pathlib import Path
from fractions import Fraction as F
import argparse,hashlib,itertools,json,math,platform,sys,time
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def validate(c):
 if type(c.get('id')) is not int or c['id']<1:raise ValueError('Invalid context ID')
 if len(c['boxes'])!=5 or {b['id'] for b in c['boxes']}!=set('ABCDE'):raise ValueError('Five unique stable IDs required')
 if sorted(c['order'])!=list('ABCDE') or len(c['order'])!=5:raise ValueError('Order must permute five IDs')
 if c['scores']!=[0,1,2,3,4] or c['cutoff']!='1':raise ValueError('Unexpected score contract')
 for b in c['boxes']:
  if len(b['lower'])!=2 or len(b['upper'])!=2:raise ValueError('Two dimensions required')
  for lo,hi in zip(b['lower'],b['upper']):
   if not isinstance(lo,str) or not isinstance(hi,str) or F(lo)>=F(hi):raise ValueError('Positive rational widths required')
def bounds(c,members):
 b=[b for b in c['boxes'] if b['id'] in members];return tuple(min(F(bi['lower'][d]) for bi in b) for d in range(2)),tuple(max(F(bi['upper'][d]) for bi in b) for d in range(2))
def volume(b):return math.prod(hi-lo for lo,hi in zip(*b))
def hard_pair(c,a,b):
 x,y=bounds(c,a),bounds(c,b);lo=tuple(min(l,m) for l,m in zip(x[0],y[0]));hi=tuple(max(l,m) for l,m in zip(x[1],y[1]));intersection=math.prod(max(F(0),min(u,v)-max(l,m)) for l,u,m,v in zip(x[0],x[1],y[0],y[1]));union=volume(x)+volume(y)-intersection;join=volume((lo,hi));gap=join-union;assert gap>=0;return {'children':[a,b],'intersection':str(intersection),'union':str(union),'join':str(join),'gap':str(gap)}
def finish_hard(c,prefix=None):
 prefix=prefix or [];active=set('ABCDE');merges=[dict(m) for m in prefix];audits=[]
 for m in prefix:
  a,b=m['children'];assert a in active and b in active;active.difference_update([a,b]);active.add(m['members'])
 while len(active)>1:
  pairs=[hard_pair(c,a,b) for a,b in itertools.combinations(sorted(active),2)];best=min(pairs,key=lambda p:(F(p['gap']),p['children']));a,b=best['children'];m=''.join(sorted(a+b));audits.append({'stage':len(merges)+1,'active':sorted(active),'pairs':pairs});merges.append({'stage':len(merges)+1,'children':[a,b],'members':m,'gap':best['gap'],'kernel':'exact-hard'});active.difference_update([a,b]);active.add(m)
 return {'merges':merges,'hard_audit':audits}
def metrics(merges,complete=True):
 if not complete:return None
 nodes=[]
 for m in merges:
  members=m['members'];score=sum(ord(x)-65 for x in members);nodes.append({'members':members,'sum_score':score,'mean_score':str(F(score,len(members))),'weak':score<=len(members),'size':len(members)})
 counts=[sum(n['weak'] and n['size']>=t for n in nodes) for t in range(2,6)];return {'nodes':nodes,'counts_min_sizes_2_to_5':counts,'all_size':counts[0],'auc':sum(counts)}
def gate(c,native):
 bad=next((s for s in native['audit'] if any(p['unsupported'] for p in s['pairs'])),None)
 if bad:
  prefix=native['merges'][:bad['stage']-1];out=finish_hard(c,prefix);out.update(switched=True,first_switch_stage=bad['stage'],reasons=sorted({p['unsupported'] for p in bad['pairs'] if p['unsupported']}),native_prefix_merges=len(prefix))
 elif not native['complete']:
  out=finish_hard(c);out.update(switched=True,first_switch_stage=1,reasons=['native incomplete or exception'],native_prefix_merges=0)
 else:out={'merges':native['merges'],'hard_audit':[],'switched':False,'first_switch_stage':None,'reasons':[],'native_prefix_merges':4}
 out['metrics']=metrics(out['merges']);return out
def signature(merges):return sorted(m['members'] for m in merges)
def summary(rows):
 runs=[r['native'][dtype] for r in rows for dtype in ['float32','float64']];gates=[r['gate'][dtype] for r in rows for dtype in ['float32','float64']];pairs=[p for r in runs for s in r['audit'] for p in s['pairs']];hardinv=all(len({json.dumps(signature(r['hard']['merges'])) for r in rows if r['context']['template']==t})==1 for t in {r['context']['template'] for r in rows});assert hardinv
 return {'contexts':len(rows),'native_runs':len(runs),'native_complete':sum(r['complete'] for r in runs),'native_exceptions':sum(r['exception'] is not None for r in runs),'runs_with_unsupported_candidate':sum(any(p['unsupported'] for s in r['audit'] for p in s['pairs']) for r in runs),'runs_with_selected_unsupported_merge':sum(any(m['selected_unsupported'] for m in r['merges']) for r in runs),'active_candidate_records':len(pairs),'unsupported_candidates':sum(p['unsupported'] is not None for p in pairs),'dtype_tree_differences':sum(signature(r['native']['float32']['merges'])!=signature(r['native']['float64']['merges']) for r in rows),'gate_switches':sum(g['switched'] for g in gates),'hard_fallback_merges':sum(len(g['hard_audit']) for g in gates),'hard_order_scale_invariance':hardinv,'order_variable_groups':{dtype:sum(len({json.dumps(signature(r['native'][dtype]['merges'])) for r in rows if r['context']['template']==t and r['context']['scale']==s})>1 for t,s in itertools.product(sorted({r['context']['template'] for r in rows}),['1/16','1','16'])) for dtype in ['float32','float64']}}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'results');a=parser.parse_args();start=time.monotonic();seal=json.loads((ROOT/'inputs/seal.json').read_text())
 for n,h in seal['files'].items():assert sha(ROOT/n)==h,n
 for n,h in seal['upstream_files'].items():assert sha(ROOT/'vendor'/n)==h,n
 from native import run_native,run_ward
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text())['contexts'];rows=[];manifest=[]
 for c in cohort:
  if time.monotonic()-start>300:raise TimeoutError('Prospective study budget exceeded; partial files retained')
  validate(c);native={dtype:run_native(c,dtype) for dtype in ['float32','float64']};ward=run_ward(c);hard=finish_hard(c);hard['metrics']=metrics(hard['merges']);row={'context':c,'native':native,'hard':hard,'ward':{'merges':ward,'metrics':metrics(ward)},'gate':{d:gate(c,r) for d,r in native.items()}}
  for r in native.values():r['metrics']=metrics(r['merges'],r['complete'])
  name=f'cases/case-{c["id"]:03}.json';write(a.output/name,row);manifest.append({'id':c['id'],'file':name,'sha256':sha(a.output/name)});rows.append(row)
 report=summary(rows);write(a.output/'summary.json',report);write(a.output/'study.json',{'schema':'join-domain-study-v1','cases':manifest,'summary_sha256':sha(a.output/'summary.json')});write(a.output/'execution.json',{'seconds':time.monotonic()-start,'python':sys.version,'platform':platform.platform(),'originals':'retained by distinct output directory'});print(json.dumps(report))
if __name__=='__main__':main()
