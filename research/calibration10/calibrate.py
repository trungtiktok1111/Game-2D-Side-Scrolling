#!/usr/bin/env python3
"""Research +10 balance calibration. No changes to frozen sources or core rules."""
import argparse, copy, hashlib, json, math, random, statistics
from collections import defaultdict
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'potential10'))
import audit as a
sim,cal=a.sim,a.cal
LEVELS=sim.LEVELS
IDS=cal.IDS
BUILDS=a.ALL_BUILDS
def tasks(seeds,full=False):
    for l in LEVELS:
        for i,(x,y) in enumerate(combinations(IDS,2)):
            for seed in seeds:
                for k in BUILDS:
                    for e in (False,True):
                        yield (l,[x],[y],k,k,seed,e,50,full,'duel'),-1
                team=random.Random(seed+17).sample([b for b in IDS if b not in (x,y)],4)
                for s in (range(5) if full else [(i+seed+l)%5]):
                    left,right=team.copy(),team.copy()
                    left.insert(s,x);right.insert(s,y)
                    yield (l,left,right,'preset','preset',seed,True,50,full,'team'),s
def worker_init(d,p):
    a.initworker(d,10,p)
def task(item):
    t,s=item;l,x,y,ka,kb,seed,e,q,mirror,sc=t
    def roster(ids,k):return [(b,l,a.points(a.DATA,b,l,k,10,a.PRESETS)) for b in ids]
    aa,bb=roster(x,ka),roster(y,kb)
    r=sim.Battle(a.DATA,aa,bb,seed,q,e).run()
    ok=True
    if mirror:
        m=sim.Battle(a.DATA,aa,bb,seed,q,e,mirror=True).run()
        ok=(r['winner'],r['reason'],r['ms'],r['units'])==(m['winner'],m['reason'],m['ms'],m['units'])
    return r['winner'],r['ms'],ok
def evaluate(base,cfg,jobs,workers):
    d=cal.apply(base,cfg);p=a.make_presets(d,10)
    stats=defaultdict(lambda:[0,0.,0,0]); burst=defaultdict(lambda:[0,0]);times=defaultdict(lambda:[0,0,0,0]);mirror_errors=0
    with Pool(workers,initializer=worker_init,initargs=(d,p)) as pool:
        for (t,s),(winner,ms,ok) in zip(jobs,pool.imap(task,jobs,chunksize=8)):
            l,x,y,k,_,seed,e,*_=t;mirror_errors+=int(not ok)
            key=f'{l}:{"duel" if s<0 else "team"}'
            v=times[key];v[0]+=1;v[1]+=int(winner is None);v[2]+=ms;v[3]+=int(ms<=5000)
            if s<0 and e and k=='preset':
                v=burst[l];v[0]+=int(ms<=5000);v[1]+=1
            for j,b in enumerate((x[max(0,s)],y[max(0,s)])):
                v=stats[f'{l}:{b}:{s+1}:{int(e)}:{k}'];v[0]+=1;v[1]+=.5 if winner is None else int(winner==j);v[2]+=int(ms<=5000);v[3]+=int(winner is None)
    assert sum(v[0] for v in stats.values())==2*len(jobs)
    flags={};group=defaultdict(list);errors=defaultdict(list)
    for k,v in stats.items():
        l,b,s,e,kind=k.split(':');p=v[1]/v[0];mode='duel' if s=='0' else 'team'
        group[mode].append(p);errors[(int(l),b,mode)].append(p-.5)
        low=.35 if mode=='duel' else .30
        if not low<=p<=1-low:flags[k]=100*p
    loss={}
    for mode,ps in group.items():
        low=.35 if mode=='duel' else .30
        loss[mode]=statistics.mean((p-.5)**2+2*max(0,low-p,p-(1-low))**2 for p in ps)
    burst_loss=statistics.mean(max(0,n/d-.05)**2 for n,d in burst.values())
    objective=loss['duel']+.7*loss['team']+2*burst_loss
    return dict(objective=objective,cells=len(stats),cases=len(jobs),mirror_errors=mirror_errors,flags=flags,burst=dict(burst),time=dict(times),stats=dict(stats),errors=errors,loss=loss)
def nominal(base,cfg):
    d=cal.apply(base,cfg)
    return {b:[cal.tier_budget(t['events']) for t in d['active_map'][b]['tiers']] for b in IDS}
def project(base,cfg):
    # Nominal single-target budget must rise at least 2% per tier; no changes to event topology.
    vals=nominal(base,cfg)
    for b in IDS:
        for i in range(1,6):
            old=vals[b][i];target=vals[b][i-1]*1.02001
            if old<target:
                cfg['active_scale'][b][i]*=target/old
                vals[b][i]=target
    if not all(0.25<=x<=2.0 for b in IDS for x in cfg['active_scale'][b]):raise ValueError('active scale outside research bounds')
    vals=nominal(base,cfg)
    if any(vals[b][i]<vals[b][i-1]*1.02-1e-4 for b in IDS for i in range(1,6)):raise ValueError('tier regression')
    return cfg
def proposal(base,cfg,stats,step):
    c=copy.deepcopy(cfg)
    for b in IDS:
        es=[statistics.mean(stats['errors'][(l,b,'duel')]) for l in LEVELS]
        avg=statistics.mean(es)
        c['basic_interval_s'][b]=min(2.2,max(.95,c['basic_interval_s'][b]*math.exp(step*.32*avg)))
        for i,l in enumerate(LEVELS):
            # Reduce overperforming branch at its actual tier; avoid a uniform damage nerf.
            f=math.exp(-step*.95*es[i])
            c['active_scale'][b][i]=min(1.65,max(.32,c['active_scale'][b][i]*f))
        te=statistics.mean(statistics.mean(stats['errors'][(l,b,'team')]) for l in LEVELS)
        # Team-specific excess/deficit: change existing secondary hit coefficient only.
        c['secondary_scale'][b]=min(3.0,max(.45,c['secondary_scale'][b]*math.exp(-step*.8*(te-avg))))
    return project(base,c)
def brief(r):
    return dict(objective=r['objective'],cells=r['cells'],cases=r['cases'],mirror_errors=r['mirror_errors'],duel_flags=sum(k.split(':')[2]=='0' for k in r['flags']),team_flags=sum(k.split(':')[2]!='0' for k in r['flags']),burst=r['burst'],loss=r['loss'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--rounds',type=int,default=4);p.add_argument('--workers',type=int,default=6);p.add_argument('--out',type=Path,required=True);p.add_argument('--candidate',type=Path);p.add_argument('--full',action='store_true');args=p.parse_args()
    if hashlib.sha256((a.ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()!=a.ENGINE_HASH:raise ValueError('engine drift')
    base=sim.load_data(a.ROOT/'data/combat');cfg=json.loads((a.ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    assert cfg['base_source_sha256']==base['source_sha256']
    print('allocation_checks',a.verify(base),flush=True)
    args.out.mkdir(parents=True,exist_ok=True)
    if args.candidate:
        c=json.loads(args.candidate.read_text());assert c['base_source_sha256']==base['source_sha256'];assert c['potential_per_level']==10
        seeds=range(7101,7107) if args.full else [7101]
        j=list(tasks(seeds,full=args.full));print('CASES',len(j),flush=True)
        for name,profile in [('baseline',cfg),('candidate',c)]:
            r=evaluate(base,profile,j,args.workers)
            if args.full:
                assert len(j)==27540 and r['cells']==1020 and all(v[0]==54 for v in r['stats'].values())
            print('REPORT_META '+json.dumps(dict(tag=name,**brief(r),time=r['time'],nominal=nominal(base,profile)),separators=(',',':')),flush=True)
            for k,v in sorted(r['stats'].items()):print('REPORT_CELL '+json.dumps([name,k,v],separators=(',',':')))
            for k,v in sorted(r['flags'].items()):print('REPORT_FLAG '+json.dumps([name,k,v],separators=(',',':')))
            if r['mirror_errors']:raise ValueError('mirror mismatch')
        return
    train=list(tasks([5101]));print('TRAIN CASES',len(train),flush=True)
    baseline=evaluate(base,cfg,train,args.workers);hist=[dict(round='base',**brief(baseline))];print(hist[-1],flush=True)
    best=(baseline['objective'],copy.deepcopy(cfg),baseline)
    current=copy.deepcopy(cfg);r=baseline
    for i in range(args.rounds):
        current=proposal(base,current,r,1.0 if i<2 else .65)
        r=evaluate(base,current,train,args.workers);hist.append(dict(round=i+1,**brief(r)));print(hist[-1],flush=True)
        if r['objective']<best[0]:best=(r['objective'],copy.deepcopy(current),r)
        # Retain best on non-improvement to avoid drifting.
        else:current=copy.deepcopy(best[1]);r=best[2]
        (args.out/'training.json').write_text(json.dumps(hist,indent=2))
    # No use of holdout to select or tune. Baseline fallback remains unapproved.
    chosen=copy.deepcopy(best[1]);chosen['schema_version']='0.4-potential10-research';chosen['potential_per_level']=10;chosen['status']='research_candidate_not_approved';chosen['training_seed']=5101
    (args.out/'candidate.json').write_text(json.dumps(chosen,indent=2))
    print('SELECTED',brief(best[2]),'NOMINAL',nominal(base,chosen),flush=True)
    hold=list(tasks([6101]));res={}
    for name,c in [('baseline',cfg),('candidate',chosen)]:
        rr=evaluate(base,c,hold,args.workers);res[name]=dict(**brief(rr),time=rr['time']);print('HOLDOUT',name,res[name],flush=True)
    (args.out/'holdout.json').write_text(json.dumps(res,indent=2))
if __name__=='__main__':main()
