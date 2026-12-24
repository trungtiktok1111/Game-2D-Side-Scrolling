#!/usr/bin/env python3
"""Research only: independent knobs for opener, secondary contacts and basic cadence."""
import argparse,copy,hashlib,itertools,json,random,statistics,sys
from pathlib import Path
from multiprocessing import Pool
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/calibration10'))
import calibrate as c
a=c.a
sim=c.sim
ORIGINAL=sim.Battle
PARAM={}
class TrialBattle(ORIGINAL):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for u in self.u:u.active_cd=PARAM['opener_ms']
    def strike(self,cast,b,e,coef,attack):
        if cast.kind=='active' and b is not cast.p and len(self.enemies(cast.s))>0:
            coef*=PARAM['secondary_contact'].get(cast.s.branch,1.0)
        return super().strike(cast,b,e,coef,attack)
def init(d,p,params):
    c.worker_init(d,p)
    global PARAM
    PARAM=params
    sim.Battle=TrialBattle
def jobs(seed,mirrored=False):
    # All seats, same pair, identical allies. Mixed builds add stress on defense/accuracy.
    for level in sim.LEVELS:
        for i,(x,y) in enumerate(itertools.combinations(c.IDS,2)):
            for k in ('preset','guard','offense','agile','precision','balanced'):
                for elemental in (False,True):
                    yield (level,[x],[y],k,k,seed,elemental,50,mirrored,'duel'),-1
            team=random.Random(seed+17).sample([b for b in c.IDS if b not in (x,y)],4)
            for seat in range(5):
                aa,bb=team.copy(),team.copy();aa.insert(seat,x);bb.insert(seat,y)
                yield (level,aa,bb,'preset','preset',seed,True,50,mirrored,'team'),seat
def evaluate(base,cfg,params,job,workers):
    d=c.cal.apply(base,cfg);p=a.make_presets(d,10)
    stats={};burst={};dur={};mirrors=0
    from collections import defaultdict
    stats=defaultdict(lambda:[0,0.,0]);burst=defaultdict(lambda:[0,0]);dur=defaultdict(lambda:[0,0])
    with Pool(workers,initializer=init,initargs=(d,p,params)) as pool:
        for (t,seat),(winner,ms,sym) in zip(job,pool.imap(c.task,job,chunksize=12)):
            l,x,y,k,_,_,e,*_=t;mirrors+=int(not sym)
            if seat<0 and e and k=='preset':
                v=burst[l];v[0]+=int(ms<=5000);v[1]+=1
            mode='duel' if seat<0 else 'team';v=dur[mode];v[0]+=ms;v[1]+=1
            for j,b in enumerate((x[max(0,seat)],y[max(0,seat)])):
                v=stats[(l,b,seat,k,e)];v[0]+=1;v[1]+=.5 if winner is None else int(winner==j);v[2]+=int(winner is None)
    assert sum(v[0] for v in stats.values())==2*len(job)
    assert len(stats)==1020 and all(v[0]==9 for v in stats.values())
    groups={'duel':[],'team':[]};flags={'duel':0,'team':0};branch={}
    for (l,b,s,k,e),v in stats.items():
        mode='duel' if s<0 else 'team';q=v[1]/v[0];groups[mode].append(q);lo=.35 if s<0 else .30
        flags[mode]+=int(not lo<=q<=1-lo)
        branch.setdefault((b,mode),[]).append(q)
    # Multi-objective gates, no weighted score can hide a worse axis.
    losses={m:statistics.mean((q-.5)**2 for q in vs) for m,vs in groups.items()}
    return {'cases':len(job),'cells':len(stats),'observations_per_cell':9,'mirror_checks':len(job) if job[0][0][8] else 0,'mirror_errors':mirrors,'flags':flags,'losses':losses,'burst':dict(burst),'mean_duration_ms':{m:v[0]/v[1] for m,v in dur.items()},'branches':{b:{m:round(statistics.mean(branch[b,m])*100,3) for m in groups} for b in c.IDS}}
def variants(base,cfg):
    p={'opener_ms':0,'secondary_contact':{}}
    tempo={ 'vd_khi':.93,'nm_kiem':.96,'vd_kiem':1.07,'tl_quyen':1.04}
    secondary={'cb_chuong':.80,'nd_chuong':.82,'nd_dao':1.20,'cb_bong':1.15,'vd_khi':1.15}
    updated=copy.deepcopy(cfg)
    for k,f in tempo.items():updated['basic_interval_s'][k]*=f
    return {'baseline':(cfg,p),'opener':(cfg,dict(p,opener_ms=3500)),'contact':(updated,dict(p,secondary_contact=secondary)),'combined':(updated,dict(p,opener_ms=3500,secondary_contact=secondary))}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=8);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    print('ALLOCATION',a.verify(base),flush=True)
    vs=variants(base,cfg);result={'train':{},'holdout':{}}
    for n,(v,p) in vs.items():
        r=evaluate(base,v,p,list(jobs(8101)),args.workers);result['train'][n]=r;print('TRAIN',n,json.dumps(r),flush=True)
        args.out.mkdir(parents=True,exist_ok=True);(args.out/'phase.json').write_text(json.dumps(result,indent=2))
    # Combined hypothesis pre-registered: independently evaluate even if train fails.
    for n in ('baseline','combined'):
        v,p=vs[n];r=evaluate(base,v,p,list(jobs(9101,True)),args.workers);result['holdout'][n]=r;print('HOLDOUT',n,json.dumps(r),flush=True)
        (args.out/'phase.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
