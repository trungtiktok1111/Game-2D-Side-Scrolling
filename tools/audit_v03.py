"""Run from repository root. Research only."""
from calibrate_balance_v02 import *
def plan():
 for l in LEVELS:
  for a,b in combinations(IDS,2):
   for seed in range(3101,3107):
    team=random.Random(seed).sample([i for i in IDS if i not in (a,b)],4)
    for slot in range(-1,5):
     x,y=([],[]) if slot<0 else (team.copy(),team.copy())
     x.insert(max(0,slot),a);y.insert(max(0,slot),b)
     for e in ([True,False] if slot<0 else [True]):
      for k in (['preset','offense','guard','precision','agile','balanced'] if slot<0 else ['preset']):
       yield (l,x,y,k,k,seed,e,50,True,'duel' if slot<0 else 'slot:'+a+':'+b),slot
def main():
 p=Path('data/combat');base=load_data(p);cfg=json.loads((p/'Chibi_Combat_Balance_Profile_v0.2.json').read_text())
 if cfg['base_source_sha256']!=base['source_sha256']:raise ValueError('source mismatch')
 jobs=list(plan())
 if len(jobs)!=27540:raise ValueError('coverage')
 for tag in ['baseline','trial']:
  c=copy.deepcopy(cfg)
  if tag=='trial':
   for h,v in c['active_scale'].items():
    if len(v)!=6:raise ValueError(h)
    c['active_scale'][h]=[z*f for z,f in zip(v,[1,1,.98,.96,.94,.92])]
   c['active_scale']['vd_kiem'][0]*=.96
  d=apply(copy.deepcopy(base),c);stats=defaultdict(lambda:[0,0,0,0]);short=Counter();fails=0
  for start in range(0,len(jobs),900):
   block=jobs[start:start+900];rows=batch(d,[j[0] for j in block],4)
   if len(rows)!=len(block):raise ValueError('incomplete')
   for r,(t,s) in zip(rows,block):
    l,x,y,k,_,seed,e,*_=t
    if (r['level'],r['seed'],r['a'],r['b'],r['ka'],r['elemental'])!=(l,seed,x,y,k,e):raise ValueError('order')
    fails+=int(r['mirror_match'] is not True)
    if s<0 and e and k=='preset':short[l]+=int(r['ms']<=5000)
    for j,h in enumerate([x[max(0,s)],y[max(0,s)]]):
     v=stats[f'{l}:{h}:{s+1}:{int(e)}:{k}'];v[0]+=1;v[1]+=.5 if r['winner'] is None else int(r['winner']==j);v[2]+=int(r['ms']<=5000);v[3]+=int(r['winner'] is None)
  if len(stats)!=1020 or any(v[0]!=54 for v in stats.values()):raise ValueError('missing cells')
  Path('research_'+tag+'.json').write_text(json.dumps(dict(approved=False,profile=c,mirror_errors=fails,preset_short_per_270=short,fields=['n','points','short','draws'],key='level:branch:slot(0=duel):elements:build',results=stats),indent=2))
  if fails:raise RuntimeError('mirror mismatch')
if __name__=='__main__':main()
