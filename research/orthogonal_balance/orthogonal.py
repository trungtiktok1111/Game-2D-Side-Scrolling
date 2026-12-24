#!/usr/bin/env python3
"""Team-only situational benefit (physical threat condition, NOT game-mode condition).
Exact paired duel invariance plus seat telemetry, preserved frozen production rules."""
import argparse,hashlib,json,sys,statistics
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/entry_balance'))
import windup_focus as w
r=w.r;e=w.e;p=w.p;c=w.c;a=w.a;sim=w.sim
DATA=None;PRESETS=None
PARAM={'speed':{'nd_dao':1.65,'vd_kiem':1.18,'tl_quyen':1.08},
       'approach_guard_pp':{'nd_dao':30,'vd_kiem':10},
       'secondary':{'cb_chuong':.72,'nd_chuong':.72,'vd_khi':1.12,'nm_chuong':1.12}}
def init(d,pr,trial):
    c.worker_init(d,pr)
    global DATA,PRESETS
    DATA,PRESETS=d,pr;e.PARAM=PARAM
    sim.Battle=w.WindupBattle if trial else p.ORIGINAL
def task(item):
    t,seat=item;l,x,y,ka,kb,seed,el,q,mirror,scenario=t
    def roster(ids,k):return [(b,l,a.points(DATA,b,l,k,10,PRESETS)) for b in ids]
    aa,bb=roster(x,ka),roster(y,kb)
    rr=sim.Battle(DATA,aa,bb,seed,q,el,trace=True).run()
    sig=lambda z:(z['winner'],z['reason'],z['ms'],z['units'])
    ok=True
    if mirror:
        mm=sim.Battle(DATA,aa,bb,seed,q,el,mirror=True).run()
        ok=sig(rr)==sig(mm)
    digest=hashlib.sha256(json.dumps(sig(rr),sort_keys=True).encode()).hexdigest() if seat<0 else ''
    tele=[]
    if seat>=0:
        for side in (0,1):
            uid=f'{side}:{seat}';u=next(v for v in rr['units'] if v['id']==uid)
            cast=next((ev['t_ms'] for ev in rr['events'] if ev['kind']=='active_cast' and ev.get('s')==uid),None)
            hit=next((ev['t_ms'] for ev in rr['events'] if ev['kind']=='damage' and ev.get('s')==uid and ev.get('hp_loss',0)>0),None)
            death=next((ev['t_ms'] for ev in rr['events'] if ev['kind']=='death' and ev.get('unit')==uid),None)
            tele.append((cast,hit,death,u.get('damage',0)))
    return rr['winner'],rr['ms'],ok,digest,tele
def evaluate(data,pr,job,trial,workers):
    stats=defaultdict(lambda:[0,0.]);burst=defaultdict(lambda:[0,0]);telemetry=defaultdict(lambda:[0,0,0,0,0,0,0,0]);dig=hashlib.sha256();errors=0
    with Pool(workers,initializer=init,initargs=(data,pr,trial)) as pool:
        for (t,seat),(winner,ms,ok,digest,tele) in zip(job,pool.imap(task,job,chunksize=12)):
            l,x,y,k,_,seed,el,*_=t;errors+=int(not ok)
            if seat<0:
                dig.update(digest.encode())
                if el and k=='preset':
                    z=burst[l];z[0]+=int(ms<=5000);z[1]+=1
            for j,b in enumerate((x[max(0,seat)],y[max(0,seat)])):
                z=stats[(l,b,seat,k,el)];z[0]+=1;z[1]+=.5 if winner is None else int(winner==j)
                if seat>=0:
                    cast,hit,death,damage=tele[j];v=telemetry[(b,seat+1)];v[0]+=1;v[1]+=cast is not None;v[2]+=cast or 0;v[3]+=hit is not None;v[4]+=hit or 0;v[5]+=death is not None and hit is None;v[6]+=damage;v[7]+=death is not None
    assert sum(v[0] for v in stats.values())==2*len(job)
    groups={'duel':[],'team':[]};flags={'duel':0,'team':0};branches=defaultdict(list);seats=defaultdict(list)
    for (l,b,s,k,el),v in stats.items():
        mode='duel' if s<0 else 'team';q=v[1]/v[0];lo=.35 if s<0 else .30
        groups[mode].append(q);flags[mode]+=int(not lo<=q<=1-lo);branches[b,mode].append(q)
        if s>=0:seats[b,s+1].append(q)
    return {'cases':len(job),'cells':len(stats),'observations_per_cell':sorted(set(v[0] for v in stats.values())),
            'mirror_checks':sum(j[0][8] for j in job),'mirror_errors':errors,'duel_digest':dig.hexdigest(),
            'flags':flags,'losses':{m:statistics.mean((q-.5)**2 for q in vs) for m,vs in groups.items()},
            'burst':dict(burst),'branches':{b:{m:round(statistics.mean(branches[b,m])*100,3) for m in groups} for b in c.IDS},
            'seats':{b:[round(statistics.mean(seats[b,s])*100,3) for s in range(1,6)] for b in c.IDS},
            'telemetry':{f'{b}:{s}':v for (b,s),v in telemetry.items()}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=8);ap.add_argument('--full',action='store_true');ap.add_argument('--only',choices=['baseline','trial']);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    assert base['source_sha256']==cfg['base_source_sha256'];assert a.verify(base)==36000
    data=c.cal.apply(base,cfg);pr=a.make_presets(data,10)
    res={'overlay':PARAM,'status':'research_only'}
    stages=[('full',range(11701,11707),True)] if args.full else [('screen',[11501],False),('holdout',[11601],True)]
    args.out.parent.mkdir(parents=True,exist_ok=True)
    for stage,seeds,mirror in stages:
        jobs=[j for seed in seeds for j in p.jobs(seed,mirror)];res[stage]={}
        for name in ([args.only] if args.only else ['baseline','trial']):
            z=evaluate(data,pr,jobs,name=='trial',args.workers)
            assert len(jobs)==4590*len(seeds) and z['cells']==1020 and z['observations_per_cell']==[9*len(seeds)]
            res[stage][name]=z;args.out.write_text(json.dumps(res,indent=2))
            print('REPORT_ORTHOGONAL '+json.dumps({'stage':stage,'name':name,**z},separators=(',',':')),flush=True)
        if not args.only:
            b,t=res[stage]['baseline'],res[stage]['trial']
            res[stage]['duel_exact']=b['duel_digest']==t['duel_digest']
            args.out.write_text(json.dumps(res,indent=2))
            assert res[stage]['duel_exact'], 'unexpected duel regression'
if __name__=='__main__':main()
