#!/usr/bin/env python3
"""Independent full matrix for the mild formation hypothesis only."""
import argparse,hashlib,json
from pathlib import Path
import orthogonal as o
import team_tune as t
c=o.c;a=o.a;sim=o.sim;ROOT=o.ROOT
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--workers',type=int,default=4);args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text());assert cfg['base_source_sha256']==base['source_sha256']
    assert a.verify(base)==36000
    d=c.cal.apply(base,cfg);pr=a.make_presets(d,10)
    o.PARAM=t.variants()['mild']
    jobs=[j for seed in range(11701,11707) for j in o.p.jobs(seed,True)]
    assert len(jobs)==27540
    res={}
    for n in ['baseline','mild']:
        z=o.evaluate(d,pr,jobs,n=='mild',args.workers)
        assert z['cases']==27540 and z['cells']==1020 and z['observations_per_cell']==[54] and z['mirror_checks']==27540 and z['mirror_errors']==0
        res[n]=z;print('REPORT_COMPONENT '+json.dumps({'tag':n,**z},separators=(',',':')),flush=True)
    b,v=res['baseline'],res['mild']
    maxseat=lambda q:max(abs(x-50) for arr in q['seats'].values() for x in arr)
    gates={'duel_exact':b['duel_digest']==v['duel_digest'],'team_flags_nonregression':v['flags']['team']<=b['flags']['team'],'team_loss_nonregression':v['losses']['team']<=b['losses']['team'],'worst_seat_nonregression':maxseat(v)<=maxseat(b),'branch_outlier_nonregression':all(abs(v['branches'][k]['team']-50)<=abs(b['branches'][k]['team']-50)+5 for k in b['branches']),'burst_unchanged':b['burst']==v['burst']}
    print('REPORT_COMPONENT_GATE '+json.dumps({'gates':gates,'component_pass':all(gates.values()),'overall_burst_gate':all(n*20<=den for n,den in v['burst'].values()),'production_approved':False}),flush=True)
    assert gates['duel_exact'] and gates['burst_unchanged']
if __name__=='__main__':main()
