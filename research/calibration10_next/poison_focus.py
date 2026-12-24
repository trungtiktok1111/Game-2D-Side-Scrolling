#!/usr/bin/env python3
"""Focused poison spread experiment, no production changes."""
import argparse,hashlib,json
from pathlib import Path
from multiprocessing import Pool
from collections import defaultdict
import phase as p
c=p.c;a=p.a;sim=p.sim;ROOT=p.ROOT
class PoisonTrial(p.ORIGINAL):
    def apply_poison(self,cast,b,attack):
        if cast.s.branch=='nd_chuong' and b is not cast.p:
            attack*=.55
        return super().apply_poison(cast,b,attack)
def init(d,pr,trial):
    c.worker_init(d,pr);sim.Battle=PoisonTrial if trial else p.ORIGINAL
def run(base,cfg,seed,trial,workers,mirror):
    d=c.cal.apply(base,cfg)
    if trial:
        # Existing melee AOE cap is three, allow the support bleed/poison to reach three from T4.
        for t in d['support_map']['nd_dao']['tiers']:
            if t['min_level']>=90:t['target_cap']=max(3,t['target_cap'])
    pr=a.make_presets(d,10)
    job=[(t,s) for t,s in p.jobs(seed,mirror) if (s>=0 or (t[3]=='preset' and t[6])) and any(b in ('nd_dao','nd_chuong') for b in (t[1][max(0,s)],t[2][max(0,s)]))]
    counts=defaultdict(lambda:[0,0.]);burst=defaultdict(lambda:[0,0]);errors=0
    with Pool(workers,initializer=init,initargs=(d,pr,trial)) as pool:
        for (t,s),(winner,ms,ok) in zip(job,pool.imap(c.task,job,chunksize=8)):
            errors+=int(not ok)
            for j,b in enumerate((t[1][max(0,s)],t[2][max(0,s)])):
                if b not in ('nd_dao','nd_chuong'):continue
                k=b+':'+('duel' if s<0 else str(s+1))
                v=counts[k];v[0]+=1;v[1]+=.5 if winner is None else int(winner==j)
            if s<0:v=burst[t[0]];v[0]+=int(ms<=5000);v[1]+=1
    return {'nominal_cases':len(job),'mirror_cases':len(job) if mirror else 0,'mirror_errors':errors,'cells':dict(counts),'burst':dict(burst)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=7);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    res={}
    for seed in (8301,10301):
        for trial in (False,True):
            k=f'{seed}:{trial}';res[k]=run(base,cfg,seed,trial,args.workers,seed==10301);print(k,json.dumps(res[k]),flush=True)
    args.out.write_text(json.dumps(res,indent=2))
if __name__=='__main__':main()
