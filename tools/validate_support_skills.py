#!/usr/bin/env python3
# Reference arithmetic audit, not a game runtime.
import json
import argparse
from pathlib import Path
from fractions import Fraction as F
parser=argparse.ArgumentParser()
parser.add_argument('support',type=Path)
parser.add_argument('basic',type=Path)
args=parser.parse_args()
data=json.loads(args.support.read_text())
basic=json.loads(args.basic.read_text())
branches=data['branches']
assert len(branches)==10 and len({b['id'] for b in branches})==10
for b in branches:
 assert [t['min_level'] for t in b['tiers']]==[1,30,60,90,120,150]
def f(x):return F(str(x))
def sc(L):return F(L+499,500)
def rh(x):return int(max(F(0),x)+F(1,2))
def val(t,k,L):return f(t.get(k,0))*sc(L)
def amount(t,L,hp,a,hkey,akey,mod=100):return rh((hp*f(t.get(hkey,0))+a*f(t.get(akey,0)))*sc(L)*f(mod)/10000)
def damage(x,m):return rh(f(x)*max(F(0),1-f(m)/100))
def dot_total(t,L,a,res=0,amp=0,boost=False):
 raw=f(a)*f(t['per_tick_atk_pct'])*sc(L)*t['duration_s']/100
 if boost:raw*=1+f(t['boost_pct'])/100
 return rh(raw*max(F(0),1+(f(amp)-f(res))/100))
def distribution(total,N):q,r=divmod(total,N);return [q]*(N-1)+[q+r]
def row(b,t,s):
 L=s['level'];hp=s['max_hp'];A=s['active_attack'];x=s['damage_per_hit'];id=b['id'];v=lambda k:val(t,k,L);r={}
 if id=='tl_con':
  q=amount(t,L,hp,A,'target_hp_pct','caster_atk_pct');r={'shield_each':q,'shield_all_capacity':q*t['target_cap'],'reserve':rh(f(q)*t['reserve_fraction_pct']/100)}
 elif id=='tl_quyen':
  base=v('base_reduce_pp');guard=min(F(60),base+v('guard_reduce_pp'));peak=min(F(60),sum(v(k) for k in ['base_reduce_pp','guard_reduce_pp','heavy_reduce_pp','crowd_reduce_pp','low_reduce_pp','extreme_reduce_pp']))
  r={'base_reduce_pp':float(base),'guard_reduce_pp':float(guard),'peak_reduce_pp':float(peak),'base_hit_loss':damage(x,base),'guard_hit_loss':damage(x,guard)}
 elif id=='cb_bong':
  bs=v('base_speed_pp');flow=min(F(35),bs+v('flow_speed_pp'));peak=min(F(35),flow+v('recover_speed_pp'))
  r={'base_speed_pp':float(bs),'flow_speed_pp':float(flow),'peak_speed_pp':float(peak),'interval_flow_s':float(F(6,5)/(1+flow/100))}
 elif id=='cb_chuong':
  bv=min(F(30),v('base_inner_buff_pct'));full=min(F(30),bv+v('full_inner_extra_pct'));r={'base_inner_buff_pct':float(bv),'full_inner_buff_pct':float(full),'inner_safe':float(A*(1+bv/100)),'inner_full':float(A*(1+full/100))}
 elif id=='vd_kiem':
  bv=v('base_evasion_pp');flow=min(F(45),bv+v('flow_evasion_pp'));peak=min(F(45),flow+v('low_evasion_pp'))
  r={'base_evasion_pp':float(bv),'flow_evasion_pp':float(flow),'peak_evasion_pp':float(peak),'hit_chance_at_neutral_flow':float(max(F(0),100-flow))}
 elif id=='vd_khi':
  bv=v('base_skill_reduce_pp');flow=min(F(55),bv+v('flow_reduce_pp'));peak=min(F(55),sum(v(k) for k in ['base_skill_reduce_pp','flow_reduce_pp','heavy_reduce_pp','multi_reduce_pp','extreme_reduce_pp']))
  r={'base_skill_reduce_pp':float(bv),'flow_skill_reduce_pp':float(flow),'peak_skill_reduce_pp':float(peak),'normal_hit_loss':x,'skill_hit_loss_if_same_after_def':damage(x,flow)}
 elif id=='nm_kiem':
  r={'max_clear_instances':t['target_cap']*t['remove_per_target']+t['extra_remove'],'resist_same_kind_pp':float(v('same_kind_resist_pp'))}
 elif id=='nm_chuong':
  q=amount(t,L,hp,A,'target_hp_pct','caster_atk_pct');hot=amount(t,L,hp,A,'hot_hp_pct','hot_atk_pct');reserve=amount(t,L,hp,A,'reserve_hp_pct','reserve_atk_pct')
  r={'heal_each':q,'heal_all_capacity':q*t['target_cap'],'hot_total':hot,'hot_ticks':distribution(hot,t['hot_ticks']) if t['hot_ticks'] else [],'reserve':reserve}
 elif id.startswith('nd_'):
  tot=dot_total(t,L,A);ticks=distribution(tot,t['duration_s']);bst=dot_total(t,L,A,boost=True) if t['boost_pct'] else tot
  r={'poison_resist_pp':float(v('poison_resist_pp')),'dot_one_layer_total':tot,'dot_one_layer_ticks':ticks,'dot_layer_boost_ticks':distribution(bst,t['duration_s']),'dot_steady_per_target':float(F(tot,t['duration_s'])*t['stack_cap']),'dot_steady_all_capacity':float(F(tot,t['duration_s'])*t['stack_cap']*t['target_cap'])}
  if id=='nd_dao':r['conditional_direct_reduce_pp']=float(v('infected_direct_reduce_pp'))
 return {'branch_id':id,'tier':t['tier'],'level':L,'hp':hp,'attack':A,**r}
bench=[row(b,t,s) for b in branches for t,s in zip(b['tiers'],basic['neutral_reference_build']['levels'])]
assert len(bench)==60
# Audit monotonic at common frozen HP/attack/level. Compare local strength metrics (durations, caps independently).
monot=0
for b in branches:
 for ta,tb in zip(b['tiers'][:-1],b['tiers'][1:]):
  for L in [1,30,60,90,120,150]:
   for hp in [1,300,1000,3010,10000]:
    for a in [0,34,100,337,1000]:
     s={'level':L,'max_hp':hp,'active_attack':a,'damage_per_hit':338}
     x,y=row(b,ta,s),row(b,tb,s)
     # Metrics that represent strength; loss and interval are decreasing. Tick schedule not monotone individual ticks, total/average is.
     for k in x:
      if k in ['branch_id','tier','level','hp','attack','dot_one_layer_ticks','dot_layer_boost_ticks','hot_ticks']:continue
      if isinstance(x[k],(float,int)):
       if k.endswith('_loss') or k in ['interval_flow_s','hit_chance_at_neutral_flow','skill_hit_loss_if_same_after_def']:assert y[k]<=x[k]+1e-8,(b['id'],ta['tier'],k,x[k],y[k])
       else:assert y[k]>=x[k]-1e-8,(b['id'],ta['tier'],k,x[k],y[k])
     monot+=1
# Boundary exact: heal never exceeds missing; shield doesn't alter HP, F06 zero possible, poison resist and sum schedule, p hit clamp.
checks=0
for b in branches:
 for t in b['tiers']:
  L=t['min_level']
  if b['id']=='nm_chuong':
   for hp in (1,300,3010,10000):
    q=amount(t,L,hp,337,'target_hp_pct','caster_atk_pct')
    for cur in [0,hp//2,hp]:
     healed=0 if cur==0 else min(hp-cur,q)
     assert 0<=healed<=hp-cur and (healed==0 if cur in [0,hp] else True);checks+=1
  if b['id']=='tl_con':
   for hp in (1,300,3010,10000):
    q=amount(t,L,hp,337,'target_hp_pct','caster_atk_pct')
    for incoming in (0,q,q+1,q+100):
     hp_loss=max(0,incoming-q);left=q-min(q,incoming)
     assert hp_loss+min(q,incoming)==incoming and left>=0 and hp_loss>=0;checks+=1
  if b['id'] in ['tl_quyen','vd_khi','nd_dao']:
   for after in (0,1,31,338,1000):
    for red in (0,20,100,130):
     q=damage(after,red);assert 0<=q<=after and (q==0 if red>=100 else True);checks+=1
  if b['id']=='vd_kiem':
   for acc in (0,100,120,200):
    for ev in (0,100,120,200):
     pp=max(F(0),min(F(100),f(acc)-f(ev)-val(t,'base_evasion_pp',L)))
     assert 0<=pp<=100 and (pp==0 if ev>=acc else True);checks+=1
  if b['id'].startswith('nd_'):
   for A in (0,1,31,337,1000):
    for resist in (0,20,50,100,150):
     q=dot_total(t,L,A,resist)
     ticks=distribution(q,t['duration_s'])
     assert sum(ticks)==q and all(x>=0 for x in ticks) and (q==0 if resist>=100 else True);checks+=1
# Reference event state tests for poison caps, cd and refresh. Not gameplay runtime.
# Small deterministic model: only successful hits, fixed layer rate / time, source+target group. 
def poison_reference(t,events):
 groups={};cast_seen=set();result=[]
 for now,cast,target,hit,res,immune in events:
  for k in list(groups):
   groups[k]['layers']=[x for x in groups[k]['layers'] if x['expire']>now]
   if not groups[k]['layers']:del groups[k]
  if not hit:result.append('miss');continue
  key=(cast,target)
  if key in cast_seen:result.append('duplicate');continue
  cast_seen.add(key)
  if immune or res>=100:result.append('immune');continue
  if target not in groups and len(groups)>=t['target_cap']:result.append('target_cap');continue
  g=groups.setdefault(target,{'layers':[],'boost_until':0,'boost_ready':0})
  old=len(g['layers'])
  if old<t['stack_cap']:g['layers'].append({'expire':now+t['duration_s'],'next_tick':now+1})
  if old and t['refresh_existing']:
   for layer in g['layers']:layer['expire']=max(layer['expire'],now+t['duration_s'])
  if t['boost_pct'] and old>=t['stack_cap'] and now>=g['boost_ready']:
   g['boost_ready']=now+t['boost_cd_s'];g['boost_until']=now+t['boost_duration_s']
  assert len(g['layers'])<=t['stack_cap'] and len(groups)<=t['target_cap']
  result.append({'layers':len(g['layers']),'expire':[x['expire'] for x in g['layers']],'next':[x['next_tick'] for x in g['layers']],'boost_until':g['boost_until']})
 return result
dao=branches[8]['tiers'][5];ch=branches[9]['tiers'][5]
p=poison_reference(dao,[(0,1,'A',False,0,False),(0,1,'A',True,0,False),(.1,1,'A',True,0,False),(1,2,'A',True,0,False),(2,3,'A',True,0,False),(3,4,'A',True,0,False),(4,5,'A',True,0,False)])
assert p[0]=='miss' and p[1]['layers']==1 and p[2]=='duplicate' and p[3]['layers']==2 and p[4]['layers']==3 and p[5]['layers']==3 and p[5]['boost_until']==6 and p[6]['boost_until']==6 and p[5]['next'][0]==1
c=poison_reference(ch,[(0,i+1,str(i),True,0,False) for i in range(6)]+[(1,7,'0',True,0,False),(2,8,'x',True,100,False),(8,9,'x',True,0,False)])
assert c[5]=='target_cap' and c[6]['layers']==1 and c[6]['boost_until']==4 and c[7]=='immune' and c[8]['layers']==1

assert bench==data['reference_benchmarks']
assert monot==data['validation']['stationary_tier_transition_fixtures']
assert checks==data['validation']['boundary_arithmetic_cases']
assert p==data['validation']['poison_dao_scenario']
assert c==data['validation']['poison_chuong_scenario']
print(f'PASS: {len(bench)} configurations; {monot} tier transition fixtures; {checks} boundary fixtures; 2 poison scenarios')
