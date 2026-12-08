"""Load unchanged reviewed source definitions without model/dataset entry points."""
from pathlib import Path
import ast,contextlib,heapq,io,json,math,pickle,typing
import numpy as np
from scipy.cluster.hierarchy import linkage
import torch
from tqdm import tqdm
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'vendor'
def selected(path,names,scope):
 text=path.read_text();tree=ast.parse(text)
 for node in tree.body:
  if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in names:
   exec(compile(ast.get_source_segment(text,node),str(path),'exec'),scope)
 return scope
B={'__name__':'reviewed_box_wrapper'};exec(compile((SOURCE/'box/box_wrapper.py').read_text(),str(SOURCE/'box/box_wrapper.py'),'exec'),B)
U={'__name__':'reviewed_box_utils'};exec(compile((SOURCE/'box/utils.py').read_text(),str(SOURCE/'box/utils.py'),'exec'),U)
K={'torch':torch,'F':torch.nn.functional,'CenterDeltaBoxTensor':B['CenterDeltaBoxTensor']};selected(SOURCE/'box_similarity.py',{'join_volume_batched','similarity_function_log_soft_volume'},K)
H={**vars(typing),'torch':torch,'heapq':heapq,'pickle':pickle,'tqdm':tqdm,'BoxTensor':B['BoxTensor'],'log1mexp':U['log1mexp'],**K};selected(SOURCE/'hierarchical_clustering/hierarchical_clustering.py',{'Cluster','HierarchicalClustering'},H)
V={**vars(typing),'np':np,'pickle':pickle,'linkage':linkage};selected(SOURCE/'hierarchical_clustering/hierarchical_clustering_vector.py',{'Cluster','VectorHierarchicalClustering'},V)
def number(t):
 x=float(t);return x if math.isfinite(x) else 'NaN' if math.isnan(x) else '+Infinity' if x>0 else '-Infinity'
def primitive_reason(v):
 if any(not isinstance(x,(float,int)) or not math.isfinite(x) for x in v.values()):return 'nonfinite primitive or priority'
 if v['intersection']>min(v['individual_a'],v['individual_b']):return 'intersection exceeds individual volume'
 if v['intersection']>=v['sum']:return 'union subtraction unsupported'
 if v['union']>=v['join']:return 'final subtraction unresolved' if v['union']==v['join'] else 'final subtraction negative'
 return None
class Observed(H['HierarchicalClustering']):
 def __init__(self,boxes,order):super().__init__(boxes);self.order=order;self.audit=[]
 def members(self,c):return ''.join(sorted(self.order[i] for i in c.members))
 def snapshot(self,q):
  active=sorted((c for c in self.clusters.values() if c.is_active),key=lambda c:c.cluster_id)
  if len(active)<2:return
  a=torch.stack([c.unsplit for c in active]);ints=K['similarity_function_log_soft_volume'](a,a);joins=K['join_volume_batched'](a,a);entries={frozenset((i,j)):value for value,i,j in q if self.clusters[i].is_active and self.clusters[j].is_active};pairs=[]
  for i,ca in enumerate(active):
   for j in range(i+1,len(active)):
    cb=active[j];summ=torch.logaddexp(ca.volume,cb.volume);union=self._helper_subtract_fixed(summ,ints[i,j]);v={'individual_a':number(ca.volume),'individual_b':number(cb.volume),'intersection':number(ints[i,j]),'join':number(joins[i,j]),'sum':number(summ),'union':number(union),'priority':number(entries[frozenset((ca.cluster_id,cb.cluster_id))])};pairs.append({'ids':[ca.cluster_id,cb.cluster_id],'members':[self.members(ca),self.members(cb)],'logs':v,'unsupported':primitive_reason(v)})
  self.audit.append({'stage':len(self.merge_history)+1,'active':[{'id':c.cluster_id,'members':self.members(c),'lower':c.box.z.detach().tolist(),'upper':c.box.Z.detach().tolist(),'raw':c.box.data.detach().tolist()} for c in active],'pairs':pairs})
 def _build_initial_priority_queue(self,*args,**kwargs):
  q=super()._build_initial_priority_queue(*args,**kwargs);self.snapshot(q);return q
 def _update_priority_queue(self,q,new_cluster):super()._update_priority_queue(q,new_cluster);self.snapshot(q)
def run_native(context,dtype):
 from fractions import Fraction
 order=context['order'];by={b['id']:b for b in context['boxes']};boxes=[];torch.set_num_threads(1)
 for name in order:
  b=by[name];lo=torch.tensor([float(Fraction(x)) for x in b['lower']],dtype=getattr(torch,dtype),device='cpu');hi=torch.tensor([float(Fraction(x)) for x in b['upper']],dtype=getattr(torch,dtype),device='cpu');boxes.append(B['CenterDeltaBoxTensor'].from_zZ(lo,hi))
 h=Observed(boxes,order);exception=None
 try:
  with torch.no_grad(),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):h.fit()
 except Exception as e:exception={'type':type(e).__name__,'message':str(e)}
 merges=[]
 for stage,(_,i,j,k,p) in enumerate(h.merge_history,1):
  pair=next((x for x in h.audit[stage-1]['pairs'] if set(x['ids'])=={i,j}),None);merges.append({'stage':stage,'children':[h.members(h.clusters[i]),h.members(h.clusters[j])],'members':h.members(h.clusters[k]),'priority':number(p),'selected_unsupported':pair['unsupported'] if pair else 'audit missing'})
 return {'dtype':dtype,'order':order,'complete':len(merges)==4,'exception':exception,'merges':merges,'audit':h.audit}
def run_ward(context):
 from fractions import Fraction as F
 by={b['id']:b for b in context['boxes']};order=context['order'];centers=np.array([[float((F(lo)+F(hi))/2) for lo,hi in zip(by[name]['lower'],by[name]['upper'])] for name in order],dtype=np.float64)
 h=V['VectorHierarchicalClustering'](centers)
 with contextlib.redirect_stdout(io.StringIO()):h.fit()
 member=lambda k:''.join(sorted(order[i] for i in h.clusters[k].members))
 return [{'stage':n,'children':[member(i),member(j)],'members':member(k),'distance':d} for n,(_,i,j,k,d) in enumerate(h.merge_history,1)]
