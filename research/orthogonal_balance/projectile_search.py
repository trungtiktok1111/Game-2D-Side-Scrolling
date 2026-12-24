#!/usr/bin/env python3
"""Search delayed launched follow-up with original action lock.
Once preceding projectile has resolved, follow-up is already launched, as with
existing dependent chain/return events; no new action lock or forced invulnerability."""
import argparse,hashlib,json
from pathlib import Path
import burst_search as b
p=b.p;c=b.c;a=b.a;sim=b.sim;ROOT=b.ROOT
original_profile=b.profile
class LaunchedBattle(p.ORIGINAL):
    def active_start(self,s,target):
        super().active_start(s,target)
        v=b.PARAM.get(s.branch,(0,0,12))
        if v[0]>0 and s.level==150:s.active_cd=self.t+round(v[2]*1000)
def profile(base,params):
    d=original_profile(base,params)
    for k,v in params.items():
        if v[0]:
            ev=d['active_map'][k]['tiers'][-1]['events'][-1]
            ev['after']='prev_arrival';ev['time_s']=v[1]
    return d
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=5);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    d=c.cal.apply(base,cfg);pr=a.make_presets(d,10)
    b.profile=profile;b.BurstBattle=LaunchedBattle
    cb=[(0,0,12),(.4,1.2,12),(.5,1.8,10.5),(.5,2.2,10),(.6,2.2,10)]
    nm=[(0,0,12),(.2,1.2,12),(.3,2,10.5),(.35,2.5,10),(.4,2.5,10)]
    vs={('baseline' if i==j==0 else f'cb{i}_nm{j}'):{b.CB:x,b.NM:y} for i,x in enumerate(cb) for j,y in enumerate(nm)}
    train,n=b.evaluate(d,pr,vs,list(b.jobs([12301,12302],False)),args.workers);base_r=train['baseline']
    early=lambda z:sum(x[0] for x in z['burst'].values())
    def branch_guard(v):
        return all(abs(v['branches'][k]-50)<=abs(base_r['branches'][k]-50)+5 for k in (b.CB,b.NM))
    eligible=[k for k,v in train.items() if k!='baseline' and v['flags']<=base_r['flags'] and v['loss']<=base_r['loss'] and all(x[0]<=2 for x in v['burst'].values()) and branch_guard(v)]
    best=min(eligible or [k for k in vs if k!='baseline' and branch_guard(train[k])] or [k for k in vs if k!='baseline'],key=lambda k:(early(train[k]),train[k]['flags'],train[k]['loss']))
    res={'training':train,'params':vs,'chosen':best,'train_gate':best in eligible,'training_physical':n,'status':'research_only'}
    args.out.write_text(json.dumps(res,indent=2));print('TRAIN',json.dumps({'chosen':best,'gate':best in eligible,'baseline':base_r,'candidate':train[best]}),flush=True)
    hh,n=b.evaluate(d,pr,{'baseline':vs['baseline'],best:vs[best]},list(b.jobs([12401,12402],True)),args.workers,reuse=False)
    res['holdout']=hh;res['holdout_physical']=2*n;args.out.write_text(json.dumps(res,indent=2));print('HOLDOUT',json.dumps(hh),flush=True)
if __name__=='__main__':main()
