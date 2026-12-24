"""Recheck Chibi Active Attacks v0.1 against Basic v0.2; arithmetic only, not a combat engine.
Usage: python validate_active_attacks.py --active Chibi_Active_Attacks_v0.1.json --basic Chibi_Basic_Attacks_v0.2.json
"""
import argparse,json
from fractions import Fraction as F
from pathlib import Path
def verify(active,basic):
 branches=active['branches'];levels=active['tier_levels'];source=basic['attacks']
 assert len(branches)==len(source)==10 and levels==[1,30,60,90,120,150]
 assert sum(b['range_type']=='ranged' for b in branches)==7
 assert next(b for b in branches if b['id']=='vd_khi')['range_type']=='ranged'
 refs={x['id']:x for x in source}
 table={(x['branch_id'],x['tier']):x for x in active['benchmarks']}
 assert len(table)==60
 def events(T,n,poison=False):
  seen=set();result=[]
  for e in T['events']:
   m=e['mode'];c=e['coef'];s=e.get('side_coef',0);cap=e.get('cap',1)
   if m in ('main','first_on_line'):pairs=[(0,c)]
   elif m in ('area','line_out','line_return'):pairs=[(0,c)]+[(j,s) for j in range(1,min(n,cap))]
   elif m=='rear':pairs=[(1,c)] if n>1 else [(0,e['fallback_coef'])]
   elif m=='between':pairs=[(j,c) for j in range(2,min(n,2+cap))] if n>1 else [(0,e['fallback_coef'])]
   elif m in ('chain','fan'):
    k=min(n-1,cap);pairs=[(j,c) for j in range(1,k+1)]
    if k<cap:pairs.append((0,min(e['fallback_cap'],(cap-k)*e['fallback_per_missing'])))
   elif m=='new_ring':pairs=[(j,c) for j in range(1,n) if j not in seen][:cap]
   else:raise ValueError(m)
   assert len({j for j,_ in pairs})==len(pairs)
   for j,v in pairs:
    if v<=0:continue
    seen.add(j)
    pr=e.get('pierce_attack_pct',0) if j==0 else 0
    pc=e.get('pierce_cap_def_pct',0) if j==0 else 0
    bonus=e.get('poison_bonus_pct',0) if j==0 and poison else 0
    result.append((j,F(v*(100+bonus),100),pr,pc))
  return result
 def dmg(c,L,a,d,pr,pc):
  # Rational arithmetic avoids binary-float issues. S = (L+499)/500.
  v=max(F(0),F(a)*c*F(L+499,50000)-d+min(F(a*pr,100),F(d*pc,100)))
  return int(v+F(1,2))
 def amount(t,n,L,a,d,poison=False):
  return sum(dmg(c,L,a,d,pr,pc) for _,c,pr,pc in events(t,n,poison))
 def exp(b,t,L,a,d,p):
  h=events(t,1)
  if b['id']=='vd_kiem' and t['tier']>=3:
   assert len(h)==3
   return sum(dmg(c,L,a,d,pr,pc)*(p if i<2 else p*(1-(1-p)**2)) for i,(_,c,pr,pc) in enumerate(h))
  return amount(t,1,L,a,d)*p
 point_checks=prob_checks=boundary=bench=0
 for b in branches:
  ref=refs[b['id']]
  assert b['branch']==ref['branch'] and b['damage_type']==ref['damage_type'] and b['basic_range']==ref['range_type']
  assert b['cast_lock_s']==1.2 and b['cooldown_s']==12 and b['range_u']==(1.25 if b['range_type']=='melee' else 6 if b['id']=='cb_bong' else 5)
  assert [t['min_level'] for t in b['tiers']]==levels
  for t,s in zip(b['tiers'],basic['neutral_reference_build']['levels']):
   L=s['level'];a=s['active_attack'];d=s['external_defense'] if b['damage_type']=='external' else s['internal_defense'];x=table[b['id'],t['tier']]
   assert x['level']==L and x['normal_hit']==s['damage_per_hit']
   for n,key in [(1,'skill_1'),(3,'skill_3_capacity'),(5,'skill_5_capacity')]:
    assert amount(t,n,L,a,d)==x[key],(b['id'],t['tier'],key)
    assert amount(t,n,150,337,100000)==0;boundary+=1
    assert 0*amount(t,n,150,337,99)==0;boundary+=1
    assert all(0<=j<n and c>0 for j,c,_,_ in events(t,n));boundary+=1
   assert abs(float(exp(b,t,L,a,d,F(1,5)))-x['single_expected_at_p20'])<1e-8
   assert abs(float(F(9*x['normal_hit']+x['skill_1'],12))-x['cycle_dps_1'])<1e-8
   if b['id']=='nd_dao':assert amount(t,1,L,a,d,True)==x['skill_1_with_existing_poison']
   assert all(e['id']==i+1 and e['coef']>0 and 0<=e['time_s']<=1.2 for i,e in enumerate(t['events']))
   bench+=1
  for a_t,z in zip(b['tiers'][:-1],b['tiers'][1:]):
   for L in [1,30,150]:
    for a in [0,1,31,100,337,994]:
     for d in [0,1,10,31,35,50,100,200,400,800,1200,2500,5000]:
      for poison in ([False,True] if b['id']=='nd_dao' else [False]):
       assert amount(z,1,L,a,d,poison)>=amount(a_t,1,L,a,d,poison)
       point_checks+=1
   for L in [1,30,150]:
    for a in [0,31,100,337,994]:
     for d in [0,10,31,100,200,500,1200,5000]:
      for p in [F(0),F(1,5),F(1,2),F(4,5),F(1)]:
       assert exp(b,z,L,a,d,p)>=exp(b,a_t,L,a,d,p)
       prob_checks+=1
 v=active['validation']
 assert (point_checks,prob_checks,boundary,bench)==(v['stationary_single_monotonic_cases'],v['expected_probability_monotonic_cases'],v['boundary_and_target_cases'],60)
 print(f'PASS: {bench} tier benchmarks; {point_checks} stationary upgrades; {prob_checks} expected-damage cases; {boundary} boundary/target checks.')
 print('Not a runtime simulation or proof of overall balance.')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--active',type=Path,required=True);parser.add_argument('--basic',type=Path,required=True);args=parser.parse_args()
 verify(json.loads(args.active.read_text(encoding='utf-8')),json.loads(args.basic.read_text(encoding='utf-8')))
