#!/usr/bin/env python3
"""Pooled position-aware tuning, exact duel-preserving situational effects."""
import argparse,hashlib,json,statistics
from pathlib import Path
from collections import defaultdict
from multiprocessing import Pool
import orthogonal as o
w=o.w;e=o.e;p=o.p;c=o.c;a=o.a;sim=o.sim;ROOT=o.ROOT
def variants():
    return {'baseline':{},'strong':o.PARAM,
            'medium':{'speed':{'nd_dao':1.35,'vd_kiem':1.12},'approach_guard_pp':{'nd_dao':20,'vd_kiem':8},'secondary':{'tl_con':.90,'cb_bong':1.15,'cb_chuong':.75,'nd_chuong':.78,'vd_kiem':1.10,'vd_khi':1.35,'nm_chuong':1.15}},
            'mild':{'speed':{'nd_dao':1.25,'vd_kiem':1.08},'approach_guard_pp':{'nd_dao':15,'vd_kiem':5},'secondary':{'tl_con':.95,'cb_bong':1.10,'cb_chuong':.85,'nd_chuong':.85,'vd_kiem':1.08,'vd_khi':1.25,'nm_chuong':1.10}},
            'medium_guard':{'speed':{'nd_dao':1.35,'vd_kiem':1.10},'approach_guard_pp':{'nd_dao':30,'vd_kiem':8},'secondary':{'tl_con':.90,'cb_bong':1.12,'cb_chuong':.80,'nd_chuong':.80,'vd_kiem':1.08,'vd_khi':1.35,'nm_chuong':1.12}}}
def init(d,pr,param):
    c.worker_init(d,pr);e.PARAM=param
    sim.Battle=w.WindupBattle if param else p.ORIGINAL
def evaluate(d,pr,param,job,workers):
    cells=defaultdict(lambda:[0,0.]);errors=0
    with Pool(workers,initializer=init,initargs=(d,pr,param)) as pool:
        for (t,s),(winner,ms,ok) in zip(job,pool.imap(c.task,job,chunksize=12)):
            l,x,y,k,_,seed,el,*_=t;errors+=int(not ok)
            for j,b in enumerate((x[s],y[s])):
                z=cells[l,b,s];z[0]+=1;z[1]+=.5 if winner is None else int(winner==j)
    assert sum(v[0] for v in cells.values())==2*len(job)
    ps=[v[1]/v[0] for v in cells.values()]
    seat={b:[round(statistics.mean(v[1]/v[0] for (l,k,s),v in cells.items() if k==b and s==i)*100,3) for i in range(5)] for b in c.IDS}
    return {'cases':len(job),'cells':len(cells),'observations_per_cell':sorted(set(v[0] for v in cells.values())),'mirror_checks':sum(t[8] for t,s in job),'mirror_errors':errors,
            'flags':sum(not .30<=q<=.70 for q in ps),'loss':statistics.mean((q-.5)**2 for q in ps),'seat':seat,'branches':{b:round(statistics.mean(q),3) for b,q in seat.items()},'worst_seat_distance':max(abs(q-50) for arr in seat.values() for q in arr)}
def jobs(seeds,levels,mirror):
    return [j for seed in seeds for j in p.jobs(seed,mirror) if j[1]>=0 and j[0][0] in levels]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=7);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert base['source_sha256']==cfg['base_source_sha256']
    d=c.cal.apply(base,cfg);pr=a.make_presets(d,10);vs=variants()
    res={'params':vs,'screen':{},'holdout':{},'status':'research_only'}
    training=jobs([12101,12102,12103],[60,120,150],False)
    for k,q in vs.items():
        z=evaluate(d,pr,q,training,args.workers);res['screen'][k]=z;args.out.write_text(json.dumps(res,indent=2));print('TRAIN',k,json.dumps(z),flush=True)
    b=res['screen']['baseline'];eligible=[k for k,z in res['screen'].items() if k!='baseline' and z['flags']<=b['flags'] and z['loss']<=b['loss'] and z['worst_seat_distance']<=b['worst_seat_distance']]
    best=min(eligible or [k for k in vs if k!='baseline'],key=lambda k:(res['screen'][k]['loss'],res['screen'][k]['flags']))
    res['chosen']=best;res['train_gate']=best in eligible;args.out.write_text(json.dumps(res,indent=2));print('SELECTED',best,res['train_gate'],flush=True)
    hold=jobs([12201,12202,12203],list(sim.LEVELS),True)
    for k in ['baseline',best]:
        z=evaluate(d,pr,vs[k],hold,args.workers);res['holdout'][k]=z;args.out.write_text(json.dumps(res,indent=2));print('HOLDOUT',k,json.dumps(z),flush=True)
    b,t=res['holdout']['baseline'],res['holdout'][best];res['holdout_gate']=t['flags']<=b['flags'] and t['loss']<=b['loss'] and t['worst_seat_distance']<=b['worst_seat_distance'] and t['mirror_errors']==0
    args.out.write_text(json.dumps(res,indent=2))
    print('HOLDOUT_GATE',res['holdout_gate'],flush=True)
if __name__=='__main__':main()
