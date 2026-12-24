#!/usr/bin/env python3
"""Research support compensation and direct burst taper; never modifies live data."""
import argparse,copy,hashlib,json
from pathlib import Path
import phase as p
c=p.c;a=p.a;sim=p.sim;ROOT=p.ROOT
def config(base,cfg):
    v=copy.deepcopy(cfg)
    # Existing support effect values only; roles and triggers remain unchanged.
    for b,f in {'tl_con':.91,'tl_quyen':.94,'cb_bong':1.10,'vd_kiem':.91,'vd_khi':1.17,'nm_kiem':1.12,'nm_chuong':1.20,'nd_dao':1.10,'nd_chuong':.92}.items():
        v['support_scale'][b]*=f
    for b,fs in {'cb_chuong':[.92,.85,.80],'nm_kiem':[.97,.95,.93]}.items():
        for i,f in enumerate(fs,3):v['active_scale'][b][i]*=f
    # Preserve minimum nominal tier progression by backwards projection.
    vals=c.nominal(base,v)
    for b in c.IDS:
        for i in range(4,-1,-1):
            goal=vals[b][i+1]/1.02001
            if vals[b][i]>goal:
                v['active_scale'][b][i]*=goal/vals[b][i]
                vals[b][i]=goal
    c.project(base,v)
    contact={'tl_con':.91,'tl_quyen':.95,'cb_bong':1.12,'vd_kiem':.90,'vd_khi':1.10,'nm_kiem':1.15,'nm_chuong':1.12,'nd_chuong':.80,'nd_dao':1.15}
    return v,{'opener_ms':0,'secondary_contact':contact}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=7);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    v,params=config(base,cfg);args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'compensated_candidate.json').write_text(json.dumps({'profile':v,'overlay':params,'status':'research_only_not_approved'},indent=2))
    r={}
    for seed in (8201,10101):
        for n,q,s in [('baseline',cfg,{'opener_ms':0,'secondary_contact':{}}),('compensated',v,params)]:
            z=p.evaluate(base,q,s,list(p.jobs(seed,seed==10101)),args.workers);r[str(seed)+':'+n]=z
            print(seed,n,json.dumps(z),flush=True)
            (args.out/'compensated.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':main()
