"""Independently validate exact geometry, saved queues, gates and metrics."""
from pathlib import Path
from fractions import Fraction as Q
import argparse,hashlib,itertools,json,math,time,heapq
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def geometry(c,m):
 boxes=[b for b in c['boxes'] if b['id'] in m];return [[min(Q(b['lower'][d]) for b in boxes) for d in range(2)],[max(Q(b['upper'][d]) for b in boxes) for d in range(2)]]
def area(b):return (b[1][0]-b[0][0])*(b[1][1]-b[0][1])
def pair(c,a,b):
 x,y=geometry(c,a),geometry(c,b);inside=math.prod(max(Q(0),min(x[1][d],y[1][d])-max(x[0][d],y[0][d])) for d in range(2));joined=[[min(x[0][d],y[0][d]) for d in range(2)],[max(x[1][d],y[1][d]) for d in range(2)]];united=area(x)+area(y)-inside;gap=area(joined)-united;assert gap>=0;return {'children':[a,b],'intersection':str(inside),'union':str(united),'join':str(area(joined)),'gap':str(gap)}
def expected_reason(v):
 if any(type(x) not in (float,int) or not math.isfinite(x) for x in v.values()):return 'nonfinite primitive or priority'
 if v['intersection']>min(v['individual_a'],v['individual_b']):return 'intersection exceeds individual volume'
 if v['intersection']>=v['sum']:return 'union subtraction unsupported'
 if v['union']>=v['join']:return 'final subtraction unresolved' if v['union']==v['join'] else 'final subtraction negative'
 return None
def score_metrics(merges,complete=True):
 if not complete:return None
 nodes=[]
 for m in merges:
  ids=m['members'];total=sum('ABCDE'.index(x) for x in ids);n=len(ids);nodes.append({'members':ids,'sum_score':total,'mean_score':str(Q(total,n)),'weak':total<=n,'size':n})
 curve=[len([x for x in nodes if x['weak'] and x['size']>=t]) for t in [2,3,4,5]];assert sum(curve)==sum(x['size']-1 for x in nodes if x['weak']);return {'nodes':nodes,'counts_min_sizes_2_to_5':curve,'all_size':curve[0],'auc':sum(curve)}
def lae(a,b):return max(a,b)+math.log1p(math.exp(-abs(a-b)))
def lv(lo,hi):
 def sp(x):return x if x>20 else max(x,0)+math.log1p(math.exp(-abs(x)))
 return sum(math.log(sp(u-l)+1e-23) for l,u in zip(lo,hi))
def reference(a,b):
 lo1,hi1=a['lower'],a['upper'];lo2,hi2=b['lower'],b['upper'];li=[.001*lae(x/.001,y/.001) for x,y in zip(lo1,lo2)];ui=[-.001*lae(-x/.001,-y/.001) for x,y in zip(hi1,hi2)];lj=[-.001*lae(-x/.001,-y/.001) for x,y in zip(lo1,lo2)];uj=[.001*lae(x/.001,y/.001) for x,y in zip(hi1,hi2)];v={'individual_a':lv(lo1,hi1),'individual_b':lv(lo2,hi2),'intersection':lv(li,ui),'join':lv(lj,uj)};v['sum']=lae(v['individual_a'],v['individual_b'])
 if v['intersection']<v['sum']:
  v['union']=v['sum']+math.log(-math.expm1(v['intersection']-v['sum']))
  if v['union']<v['join']:v['priority']=v['join']+math.log(-math.expm1(v['union']-v['join']))
 return v

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=R/'results');ap.add_argument('--report',type=Path,default=R/'analysis/independent-validation.json');args=ap.parse_args();start=time.monotonic();seal=json.loads((R/'inputs/seal.json').read_text())
 for n,h in seal['files'].items():assert sha(R/n)==h
 manifest=json.loads((args.output/'study.json').read_text());assert sha(args.output/'summary.json')==manifest['summary_sha256'];cohort=json.loads((R/'inputs/cohort.json').read_text())['contexts'];assert len(manifest['cases'])==len(cohort)==72
 hardpairs=nativepairs=metricrecords=0;primitive_comparisons=0;numeric_findings=[];ward_findings=[];ordering_findings=[];unsupported=selected_bad=switched=complete=exceptions=0;native_trees={};hard_trees={};fallbackmerges=0
 for meta,c in zip(manifest['cases'],cohort):
  assert sha(args.output/meta['file'])==meta['sha256'];row=json.loads((args.output/meta['file']).read_text());assert row['context']==c and meta['id']==c['id'];hard_trees[c['id']]=sorted(m['members'] for m in row['hard']['merges'])
  for record in [row['hard'],row['ward'],*row['native'].values(),*row['gate'].values()]:assert record['metrics']==score_metrics(record['merges'],record.get('complete',True));metricrecords+=1
  # Exact hard controls and explicitly switched suffixes.
  for method,record in [('hard',row['hard']),*[(d,row['gate'][d]) for d in ['float32','float64']]]:
   active=set('ABCDE');by_stage={x['stage']:x for x in record.get('hard_audit',[])}
   for m in record['merges']:
    a,b=m['children'];assert a in active and b in active and m['members']==''.join(sorted(a+b))
    if m['stage'] in by_stage:
     audit=by_stage[m['stage']];assert audit['active']==sorted(active);expected=[pair(c,a,b) for a,b in itertools.combinations(sorted(active),2)];assert audit['pairs']==expected;best=min(expected,key=lambda p:(Q(p['gap']),p['children']));assert m['children']==best['children'] and m['gap']==best['gap'] and m['kernel']=='exact-hard';hardpairs+=len(expected)
    active.difference_update([a,b]);active.add(m['members'])
   assert active=={'ABCDE'}
  for dtype,n in row['native'].items():
   q=[]
   def f(x):return float('nan') if x=='NaN' else float('inf') if x=='+Infinity' else -float('inf') if x=='-Infinity' else x
   for p in n['audit'][0]['pairs']:heapq.heappush(q,(f(p['logs']['priority']),*p['ids']))
   active_ids=set(range(5))
   for stage,m in enumerate(n['merges']):
    audit=n['audit'][stage];objects={x['id']:x['members'] for x in audit['active']}
    while q:
     value,i,j=heapq.heappop(q)
     if i in active_ids and j in active_ids:break
    assert m['children']==[objects[i],objects[j]],('Native heap replay mismatch',c['id'],dtype,stage)
    active_ids.difference_update([i,j]);new_id=5+stage;active_ids.add(new_id)
    if stage+1<len(n['audit']):
     next_pairs=n['audit'][stage+1]['pairs']
     for other in sorted(active_ids-{new_id}):
      p=next(p for p in next_pairs if set(p['ids'])=={new_id,other});heapq.heappush(q,(f(p['logs']['priority']),new_id,other))
   native_trees[c['id'],dtype]=sorted(m['members'] for m in n['merges']);complete+=n['complete'];exceptions+=n['exception'] is not None;unsupported+=any(p['unsupported'] for a in n['audit'] for p in a['pairs']);selected_bad+=any(m['selected_unsupported'] for m in n['merges']);active=set('ABCDE')
   for audit in n['audit']:
    assert {x['members'] for x in audit['active']}==active;assert len(audit['pairs'])==len(active)*(len(active)-1)//2;nativepairs+=len(audit['pairs']);objects={x['id']:x for x in audit['active']}
    for p in audit['pairs']:
     assert p['unsupported']==expected_reason(p['logs']);a,b=[objects[x] for x in p['ids']];assert p['members']==[a['members'],b['members']];ref=reference(a,b)
     for key,want in ref.items():
      actual=p['logs'][key]
      if type(actual) not in (int,float) or not math.isfinite(actual):continue
      tol=(1e-3 if dtype=='float32' else 1e-7) if key=='priority' else (1e-4 if dtype=='float32' else 1e-9);error=abs(actual-want);primitive_comparisons+=1
      if error>tol:numeric_findings.append({'context':c['id'],'dtype':dtype,'stage':audit['stage'],'pair':p['members'],'field':key,'native':actual,'independent':want,'absolute_error':error,'tolerance':tol})
    if audit['stage']<=len(n['merges']):
     m=n['merges'][audit['stage']-1];p=next(x for x in audit['pairs'] if set(x['members'])==set(m['children']));assert m['priority']==p['logs']['priority'] and m['selected_unsupported']==p['unsupported'];finite=all(type(x['logs']['priority']) in (float,int) and math.isfinite(x['logs']['priority']) for x in audit['pairs'])
     if finite and m['priority']!=min(x['logs']['priority'] for x in audit['pairs']):ordering_findings.append({'context':c['id'],'dtype':dtype,'stage':audit['stage'],'selected':m['priority'],'minimum_active_priority':min(x['logs']['priority'] for x in audit['pairs']),'note':'Native heap may retain effects of earlier NaN entries, including inactive candidates; finite active entries do not restore heap ordering.'})
     active.difference_update(m['children']);active.add(m['members'])
   assert n['complete']==(len(n['merges'])==4);g=row['gate'][dtype];bad=next((a for a in n['audit'] if any(p['unsupported'] for p in a['pairs'])),None);expected_switch=bad is not None or not n['complete'];assert g['switched']==expected_switch;switched+=g['switched'];fallbackmerges+=len(g['hard_audit'])
   if bad:
    cut=bad['stage']-1;assert g['first_switch_stage']==cut+1 and g['native_prefix_merges']==cut and g['merges'][:cut]==n['merges'][:cut] and g['reasons']==sorted({p['unsupported'] for p in bad['pairs'] if p['unsupported']})
   elif n['complete']:assert g['merges']==n['merges']
  # Ward minimum increase in rational within-cluster SSE, all exact ties accepted.
  active=set('ABCDE');centers={b['id']:[(Q(x)+Q(y))/2 for x,y in zip(b['lower'],b['upper'])] for b in c['boxes']}
  def sse(ids):return sum(sum((centers[x][d]-sum(centers[y][d] for y in ids)/len(ids))**2 for x in ids) for d in range(2))
  for m in row['ward']['merges']:
   choices={(a,b):sse(a+b)-sse(a)-sse(b) for a,b in itertools.combinations(sorted(active),2)};a,b=m['children'];selected=choices[tuple(sorted((a,b)))];minimum=min(choices.values())
   if selected!=minimum:ward_findings.append({'context':c['id'],'stage':m['stage'],'selected':str(selected),'minimum':str(minimum)})
   active.difference_update([a,b]);active.add(m['members'])
 summary=json.loads((args.output/'summary.json').read_text());expected={'contexts':72,'native_runs':144,'native_complete':complete,'native_exceptions':exceptions,'runs_with_unsupported_candidate':unsupported,'runs_with_selected_unsupported_merge':selected_bad,'active_candidate_records':nativepairs,'unsupported_candidates':sum(p['unsupported'] is not None for meta in manifest['cases'] for n in json.loads((args.output/meta['file']).read_text())['native'].values() for a in n['audit'] for p in a['pairs']),'dtype_tree_differences':sum(native_trees[c['id'],'float32']!=native_trees[c['id'],'float64'] for c in cohort),'gate_switches':switched,'hard_fallback_merges':fallbackmerges,'hard_order_scale_invariance':all(len({json.dumps(hard_trees[c['id']]) for c in cohort if c['template']==t})==1 for t in {c['template'] for c in cohort}),'order_variable_groups':{d:sum(len({json.dumps(native_trees[c['id'],d]) for c in cohort if c['template']==t and c['scale']==s})>1 for t,s in itertools.product({c['template'] for c in cohort},['1/16','1','16'])) for d in ['float32','float64']}};assert summary==expected,(summary,expected)
 report={'passed_saved_record_integrity_and_exact_checks':True,'contexts':72,'native_runs':144,'independent_native_heap_replays':144,'exact_hard_candidate_records':hardpairs,'native_candidate_records':nativepairs,'complete_metric_records':metricrecords,'finite_primitive_comparisons':primitive_comparisons,'numeric_mismatches':numeric_findings,'ward_exact_minimum_mismatches':ward_findings,'finite_active_priority_order_mismatches':ordering_findings,'scope':'Mismatch observations are retained scientific findings, not passing primitive numerical comparisons. Native unsupported values are flagged, never declared valid.','seconds':time.monotonic()-start};args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v if not isinstance(v,list) else len(v) for k,v in report.items()}))
if __name__=='__main__':main()
