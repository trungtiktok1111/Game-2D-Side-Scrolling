#!/usr/bin/env python3
"""Target burst/team outliers; select on training seed, verify on fresh holdout."""
import argparse,copy,json
from pathlib import Path
import calibrate as c
a=c.a
def variant(base,cfg,kind):
    v=copy.deepcopy(cfg)
    f=1.0 if kind=='targeted' else .55
    for b,fs in {'cb_chuong':[.88,.80,.74], 'nm_kiem':[.91,.85,.80]}.items():
        for i,x in enumerate(fs,3):v['active_scale'][b][i]*=1-f*(1-x)
    for b,m in {'cb_chuong':.75,'nd_chuong':.75,'nd_dao':1.25,'cb_bong':1.25,'vd_khi':1.15}.items():
        v['secondary_scale'][b]*=1+f*(m-1)
    # Project backwards so the late-tier burst reduction cannot be undone.
    vals=c.nominal(base,v)
    for b in c.IDS:
        for i in range(4,-1,-1):
            target=vals[b][i+1]/1.02001
            if vals[b][i]>target:
                v['active_scale'][b][i]*=target/vals[b][i]
                vals[b][i]=target
    return c.project(base,v)
def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=7);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    base=c.sim.load_data(a.ROOT/'data/combat')
    cfg=json.loads((a.ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    variants={'baseline':cfg,**{k:variant(base,cfg,k) for k in ('targeted','moderate')}}
    results={};best='baseline'
    train=list(c.tasks([5201]))
    for name,v in variants.items():
        r=c.evaluate(base,v,train,args.workers);results[name]=c.brief(r);print('TRAIN',name,results[name],flush=True)
        if name!='baseline' and r['objective']<results[best]['objective'] and r['burst'][150][0]<=results['baseline']['burst'][150][0]:best=name
    print('SELECTED',best,flush=True)
    holdout={}
    for name in dict.fromkeys(['baseline',best]):
        r=c.evaluate(base,variants[name],list(c.tasks([6201])),args.workers);holdout[name]=c.brief(r);print('HOLDOUT',name,holdout[name],flush=True)
    chosen=variants[best];chosen.update(schema_version='0.4-potential10-targeted',status='research_candidate_not_approved',potential_per_level=10,training_seed=5201)
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'targeted.json').write_text(json.dumps(dict(train=results,selected=best,holdout=holdout,nominal=c.nominal(base,chosen)),indent=2))
    (args.out/'targeted_candidate.json').write_text(json.dumps(chosen,indent=2))
if __name__=='__main__':main()
