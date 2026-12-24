#!/usr/bin/env python3
"""Convert excess late burst budget into cooldown cadence; isolated hypothesis."""
import argparse,copy,hashlib,json,statistics
from pathlib import Path
import windup_focus as w
r=w.r;e=w.e;p=w.p;c=w.c;a=w.a;sim=w.sim;ROOT=w.ROOT
CD={}
class SustainBattle(w.WindupBattle):
    def active_start(self,s,target):
        # Use original start logic plus entry guard, without the previous split-pulse lock.
        opening=s.branch=='nd_dao' and not s.passives.get('entry_ended')
        e.EntryBattle.active_start(self,s,target)
        if opening:s.passives['entry_cast_guard_until']=s.lock
        factor=CD.get(s.branch,{}).get(sim.tier(s.active,s.level)['min_level'],1.0)
        s.active_cd=self.t+round(12000*factor)
def init(d,pr,params,cd,trial):
    c.worker_init(d,pr);e.PARAM=params
    global CD
    CD=cd
    sim.Battle=SustainBattle if trial else p.ORIGINAL
def config(base,cfg):
    v=copy.deepcopy(cfg);targets={'cb_chuong':[.90,.84,.76],'nm_kiem':[.95,.90,.83]}
    for b,fs in targets.items():
        for i,f in enumerate(fs,3):v['active_scale'][b][i]*=f
    vals=c.nominal(base,v)
    for b in targets:
        for i in range(4,-1,-1):
            goal=vals[b][i+1]/1.02001
            if vals[b][i]>goal:
                v['active_scale'][b][i]*=goal/vals[b][i];vals[b][i]=goal
    c.project(base,v)
    cd={b:{l:round(min(1,v['active_scale'][b][i]/cfg['active_scale'][b][i]),6) for i,l in enumerate(sim.LEVELS)} for b in targets}
    params=r.config(base,cfg)
    return v,params,cd
def run(base,cfg,trial,seed,workers,mirror):
    v,q,cd=config(base,cfg) if trial else (cfg,{},{});d=c.cal.apply(base,v);pr=a.make_presets(d,10)
    from collections import defaultdict
    from multiprocessing import Pool
    jobs=[j for j in p.jobs(seed,mirror) if j[0][0]>=90]
    stats=defaultdict(lambda:[0,0.]);burst=defaultdict(lambda:[0,0]);errors=0
    with Pool(workers,initializer=init,initargs=(d,pr,q,cd,trial)) as pool:
        for (t,s),(winner,ms,ok) in zip(jobs,pool.imap(c.task,jobs,chunksize=10)):
            l,x,y,k,_,_,el,*_=t;errors+=int(not ok)
            if s<0 and el and k=='preset':z=burst[l];z[0]+=int(ms<=5000);z[1]+=1
            for j,b in enumerate((x[max(0,s)],y[max(0,s)])):
                z=stats[(l,b,s,k,el)];z[0]+=1;z[1]+=.5 if winner is None else int(winner==j)
    assert len(stats)==510 and all(z[0]==9 for z in stats.values())
    groups={'duel':[],'team':[]};flags={'duel':0,'team':0};branch=defaultdict(list)
    for (l,b,s,k,el),z in stats.items():
        m='duel' if s<0 else 'team';q=z[1]/z[0];lo=.35 if s<0 else .30
        flags[m]+=int(not lo<=q<=1-lo);groups[m].append(q);branch[b,m].append(q)
    return {'cases':len(jobs),'cells':len(stats),'mirror_checks':len(jobs) if mirror else 0,'mirror_errors':errors,'flags':flags,'losses':{m:statistics.mean((q-.5)**2 for q in vs) for m,vs in groups.items()},'burst':dict(burst),'branches':{b:{m:round(statistics.mean(branch[b,m])*100,3) for m in groups} for b in c.IDS}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=7);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert base['source_sha256']==cfg['base_source_sha256']
    v,q,cd=config(base,cfg);res={'candidate':{'profile':v,'overlay':q,'cooldown_factor':cd,'status':'research_only'},'training':{},'holdout':{}}
    for seed,stage in [(8701,'training'),(10701,'holdout')]:
        for n in ['baseline','sustain']:
            z=run(base,cfg,n=='sustain',seed,args.workers,stage=='holdout')
            res[stage][n]=z;args.out.write_text(json.dumps(res,indent=2));print(stage,n,json.dumps(z),flush=True)
if __name__=='__main__':main()
