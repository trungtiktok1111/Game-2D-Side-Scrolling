#!/usr/bin/env python3
"""Paired grid search on level 150. Preserve nominal active budget; holdout frozen."""
import argparse,copy,hashlib,itertools,json,statistics,sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/calibration10_next'))
import phase as p
c=p.c;a=p.a;sim=p.sim
DATA={};PR=None;PARAM={}
CB='cb_chuong';NM='nm_kiem'
class BurstBattle(p.ORIGINAL):
    def active_start(self,s,target):
        super().active_start(s,target)
        v=PARAM.get(s.branch,(0,0,12))
        if v[0]>0 and s.level==150:
            s.active_cd=self.t+round(v[2]*1000)
            s.lock=max(s.lock,self.t+round((1.2+v[1])*1000))
    def emit(self,cast,event,dependent=False):
        # Newly introduced follow-up requires living, non-interrupted caster.
        if event.get('research_echo') and (not cast.s.alive or cast.cancelled):return
        return super().emit(cast,event,dependent)
def profile(base,params):
    d=base.copy();d['active_map']=base['active_map'].copy()
    for b,v in params.items():
        share,gap,cd=v
        if not share:continue
        ab=copy.deepcopy(base['active_map'][b]);t=ab['tiers'][-1]
        orig=t['events'][-1] if b==CB else t['events'][0]
        echo=copy.deepcopy(t['events'][-1])
        # Neither replicate slow status nor add poison effects. Main echo for NM.
        for k in list(echo):
            if k not in ('mode','coef','side_coef','cap','radius_u','core_radius_u','center'):echo.pop(k)
        echo['id']=max(e['id'] for e in t['events'])+1;echo['research_echo']=True
        if b==CB:echo['time_s']=orig['time_s']+gap
        else:echo['after']='prev_arrival';echo['time_s']=gap
        for k in ('coef','side_coef'):
            if k in orig:
                full=orig[k];orig[k]=full*(1-share);echo[k]=full*share
        t['events'].append(echo)
        assert abs(c.cal.tier_budget(t['events'])-c.cal.tier_budget(base['active_map'][b]['tiers'][-1]['events']))<1e-6
        d['active_map'][b]=ab
    return d
def init(profiles,pr,params):
    global DATA,PR,PARAM
    DATA,PR,PARAM=profiles,pr,params
    # preserve patched +10 Unit across profiles
    c.worker_init(next(iter(profiles.values())),pr)
def task(q):
    name,job=q;l,x,y,k,el,seed,mirror=job
    d=DATA[name];a.initworker(d,10,PR)
    global PARAM
    settings=PARAM[name] if name in PARAM else {} # overwritten only in child task below
    # Avoid changing global profile map used by subsequent tasks.
    old=PARAM;PARAM=settings
    try:
        aa=[(x,l,a.points(d,x,l,k,10,PR))];bb=[(y,l,a.points(d,y,l,k,10,PR))]
        cls=BurstBattle if any(v[0] for v in settings.values()) else p.ORIGINAL
        r=cls(d,aa,bb,seed,50,el).run();ok=True
        if mirror:
            m=cls(d,aa,bb,seed,50,el,mirror=True).run()
            ok=(r['winner'],r['reason'],r['ms'],r['units'])==(m['winner'],m['reason'],m['ms'],m['units'])
        return name,job,r['winner'],r['ms'],ok
    finally:PARAM=old
def jobs(seeds,mirror):
    for seed,l,(x,y),k,el in itertools.product(seeds,[150],list(itertools.combinations(c.IDS,2)),a.ALL_BUILDS,[False,True]):
        yield (l,x,y,k,el,seed,mirror)
def summary(rows):
    cells=defaultdict(lambda:[0,0.]);hits=defaultdict(lambda:[0,0]);errors=0
    for job,(won,ms,ok) in rows.items():
        l,x,y,k,el,seed,mirror=job;errors+=not ok
        if k=='preset' and el:
            v=hits[seed];v[0]+=int(ms<=5000);v[1]+=1
        for j,b in enumerate([x,y]):
            v=cells[b,k,el];v[0]+=1;v[1]+=.5 if won is None else int(won==j)
    ps=[v[1]/v[0] for v in cells.values()]
    return {'cases':len(rows),'cells':len(cells),'flags':sum(not .35<=q<=.65 for q in ps),'loss':statistics.mean((q-.5)**2 for q in ps),'burst':dict(hits),'mirror_errors':errors,'branches':{b:round(statistics.mean(v[1]/v[0] for k,v in cells.items() if k[0]==b)*100,3) for b in c.IDS}}
def evaluate(d,pr,params,jobs,workers,reuse=True):
    profiles={k:profile(d,v) for k,v in params.items()};rows={k:{} for k in params}
    todo=[]
    for n,param in params.items():
        changed={b for b,v in param.items() if v[0]}
        for j in jobs:
            if not reuse or n=='baseline' or set(j[1:3])&changed:todo.append((n,j))
    with Pool(workers,initializer=init,initargs=(profiles,pr,params)) as pool:
        for n,j,won,ms,ok in pool.imap_unordered(task,todo,chunksize=12):rows[n][j]=(won,ms,ok)
    if reuse:
        for n,row in rows.items():
            for j,z in rows['baseline'].items():row.setdefault(j,z)
    assert all(len(z)==len(jobs) for z in rows.values())
    return {n:summary(z) for n,z in rows.items()},len(todo)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=6);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    d=c.cal.apply(base,cfg);pr=a.make_presets(d,10)
    cb=[(0,0,12),(.3,1.4,10),(.4,2,9.5),(.5,2,9),(.4,1.4,10.5)]
    nm=[(0,0,12),(.2,1.2,10),(.3,1.6,9.5),(.25,2,9),(.2,1.8,10.5)]
    variants={('baseline' if i==j==0 else f'cb{i}_nm{j}'):{CB:x,NM:y} for i,x in enumerate(cb) for j,y in enumerate(nm)}
    training,n=evaluate(d,pr,variants,list(jobs([11801,11802],False)),args.workers);base_r=training['baseline']
    def early(z):return sum(x[0] for x in z['burst'].values())
    shortlist=[k for k,v in training.items() if k!='baseline' and v['flags']<=base_r['flags'] and v['loss']<=base_r['loss'] and all(x[0]<=2 for x in v['burst'].values())]
    # Pre-registered fallback: minimize early-out count, then flags and loss; diagnostic only.
    best=min(shortlist or [k for k in training if k!='baseline'],key=lambda k:(early(training[k]),training[k]['flags'],training[k]['loss']))
    result={'training':training,'params':variants,'chosen':best,'train_gate':best in shortlist,'training_physical':n,'status':'research_only'}
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,indent=2))
    print('TRAIN',json.dumps({'chosen':best,'gate':best in shortlist,'baseline':base_r,'candidate':training[best],'physical':n}),flush=True)
    hold,n=evaluate(d,pr,{'baseline':variants['baseline'],best:variants[best]},list(jobs([11901,11902],True)),args.workers,reuse=False)
    result['holdout']=hold;result['holdout_physical']=2*n;args.out.write_text(json.dumps(result,indent=2))
    print('HOLDOUT',json.dumps(hold),flush=True)
if __name__=='__main__':main()
