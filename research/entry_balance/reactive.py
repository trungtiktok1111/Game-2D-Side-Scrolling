#!/usr/bin/env python3
"""Threat-responsive approach and staggered final palm impact; research only."""
import argparse,copy,hashlib,json
from pathlib import Path
import entry
p=entry.p;c=entry.c;a=entry.a;sim=entry.sim;ROOT=entry.ROOT
class ReactiveBattle(entry.EntryBattle):
    def entry_speed(self,u):
        # Same rules in every mode; only activate against actual nearby multiple threats.
        if sum(sim.dist(u,b)<=8.0+sim.EPS for b in self.enemies(u))<2:return 3.0
        return super().entry_speed(u)
    def active_start(self,s,target):
        super().active_start(s,target)
        if s.branch=='cb_chuong' and s.level>=90:
            # The new second pulse is part of the same cast; prevent early next action.
            s.lock=max(s.lock,self.t+sim.ms(max(e['time_s'] for e in s.events)+.05))
def init(d,pr,params):
    c.worker_init(d,pr)
    entry.PARAM=params
    sim.Battle=ReactiveBattle if params else p.ORIGINAL
def config(base,cfg):
    return {'speed':{'nd_dao':1.65,'vd_kiem':1.18,'tl_quyen':1.08},
            'approach_guard_pp':{'nd_dao':30,'vd_kiem':10},
            'secondary':{'cb_chuong':.72,'nd_chuong':.72,'vd_khi':1.12,'nm_chuong':1.12}}
def overlay(d,params):
    if not params:return
    for t in d['active_map']['cb_chuong']['tiers']:
        if t['min_level']<90:continue
        e=t['events'][-1];assert e['mode']=='area' and not e.get('after') and not e.get('status')
        extra=copy.deepcopy(e);extra['id']=max(ev['id'] for ev in t['events'])+1
        extra['time_s']=round(e['time_s']+.95,3)
        for k in ('coef','side_coef'):
            if k in e:
                e[k],extra[k]=.60*e[k],.40*e[k]
        t['events'].append(extra)
def run(base,cfg,params,job,w):
    # Intercept the research initializer after normal frozen profile application.
    def start(d,pr,params):
        overlay(d,params);init(d,pr,params)
    p.init=start
    return p.evaluate(base,cfg,params,job,w)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    assert cfg['base_source_sha256']==base['source_sha256']
    params=config(base,cfg);res={'overlay':params,'training':{},'holdout':{}}
    args.out.parent.mkdir(parents=True,exist_ok=True)
    for seed,stage in [(8501,'training'),(10501,'holdout')]:
        for n,q in [('baseline',{}),('reactive',params)]:
            r=run(base,cfg,q,list(p.jobs(seed,stage=='holdout')),args.workers)
            res[stage][n]=r;args.out.write_text(json.dumps(res,indent=2))
            print(stage,n,json.dumps(r),flush=True)
if __name__=='__main__':main()
