#!/usr/bin/env python3
"""Isolated focused diagnostic: guard through first melee skill windup."""
import argparse,json,hashlib
from pathlib import Path
from multiprocessing import Pool
from collections import defaultdict
import reactive as r
e=r.entry;p=r.p;c=r.c;a=r.a;sim=r.sim;ROOT=r.ROOT
class WindupBattle(r.ReactiveBattle):
    def active_start(self,s,target):
        opening=s.branch=='nd_dao' and not s.passives.get('entry_ended')
        super().active_start(s,target)
        if opening:s.passives['entry_cast_guard_until']=s.lock
    def reduction(self,s,b,after,kind,cast):
        v=super().reduction(s,b,after,kind,cast)
        if (kind=='active' and b.branch=='nd_dao' and b.passives.get('entry_cast_guard_until',0)>self.t
            and s.active['range_type']=='ranged' and any(k!=s.id and self.t-v<=1000 for k,v in b.pressure.items())):
            v+=e.PARAM['approach_guard_pp']['nd_dao']
        return v
def init(d,pr,q,trial):
    c.worker_init(d,pr);e.PARAM=q
    sim.Battle=WindupBattle if trial else r.ReactiveBattle
def run(base,cfg,seed,trial,w,mirror):
    d=c.cal.apply(base,cfg);pr=a.make_presets(d,10)
    q=r.config(base,cfg) # both use identical mobility and secondary factor; no stagger here.
    cases=[(t,s) for t,s in p.jobs(seed,mirror) if (s>=0 or (t[3]=='preset' and t[6])) and 'nd_dao' in (t[1][max(0,s)],t[2][max(0,s)])]
    metrics=defaultdict(lambda:[0,0.]);errors=0
    with Pool(w,initializer=init,initargs=(d,pr,q,trial)) as pool:
        for (t,s),(winner,ms,ok) in zip(cases,pool.imap(c.task,cases,chunksize=8)):
            errors+=int(not ok)
            i=0 if t[1][max(0,s)]=='nd_dao' else 1
            z=metrics['duel' if s<0 else str(s+1)];z[0]+=1;z[1]+=.5 if winner is None else int(winner==i)
    return {'cases':len(cases),'mirror_checks':len(cases) if mirror else 0,'mirror_errors':errors,'cells':dict(metrics)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=3);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert base['source_sha256']==cfg['base_source_sha256']
    data={}
    for seed in (8601,10601):
        for trial in (False,True):
            k=f'{seed}:{trial}';data[k]=run(base,cfg,seed,trial,args.workers,seed==10601);print(k,json.dumps(data[k]),flush=True)
    args.out.write_text(json.dumps(data,indent=2))
if __name__=='__main__':main()
