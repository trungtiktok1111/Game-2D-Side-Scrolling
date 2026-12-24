#!/usr/bin/env python3
"""Isolated research: approach mobility, conditional crowd protection, and ranged burst."""
import argparse,copy,hashlib,inspect,json,sys,textwrap
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'research/calibration10_next'))
import phase as p
c=p.c;a=p.a;sim=p.sim
PARAM={}
class EntryBattle(p.ORIGINAL):
    def entry_speed(self,u):
        if u.passives.get('entry_ended'):return 3.0
        return 3.0*PARAM.get('speed',{}).get(u.branch,1.0)
    def active_start(self,s,target):
        if s.active['range_type']=='melee':s.passives['entry_ended']=True
        return super().active_start(s,target)
    def basic_start(self,s,target):
        if s.basic['range_type']=='melee':s.passives['entry_ended']=True
        return super().basic_start(s,target)
    def reduction(self,s,b,after,kind,cast):
        r=super().reduction(s,b,after,kind,cast)
        # No protection against single attackers; no forced minimum damage.
        # Additional conditional support when exposed to >=2 independent attackers,
        # before first melee attack, only while closing and only for direct active damage.
        if (kind=='active' and not b.passives.get('entry_ended')
            and b.walking and self.t<=4000 and s.active['range_type']=='ranged'
            and any(k!=s.id and self.t-v<=1000 for k,v in b.pressure.items())):
            r+=PARAM.get('approach_guard_pp',{}).get(b.branch,0)
        return r
    def strike(self,cast,b,e,coef,attack):
        if cast.kind=='active' and b is not cast.p:
            coef*=PARAM.get('secondary',{}).get(cast.s.branch,1.0)
        return super().strike(cast,b,e,coef,attack)
# Copy only the frozen step body and replace its single movement-speed constant.
# Hash validated in main before any battle. No mutation of production source.
_src=textwrap.dedent(inspect.getsource(p.ORIGINAL.step))
_needle="3*max(0,1-self.slow(a,'move_slow_pct')/100)*dt/1000"
assert _src.count(_needle)==1
_scope=dict(vars(sim))
exec(compile(_src.replace(_needle,"self.entry_speed(a)*max(0,1-self.slow(a,'move_slow_pct')/100)*dt/1000"),'<entry-research>','exec'),_scope)
EntryBattle.step=_scope['step']
def init(d,presets,params):
    c.worker_init(d,presets)
    global PARAM
    PARAM=params
    sim.Battle=EntryBattle if params else p.ORIGINAL
def configs(base,cfg):
    move={'speed':{'nd_dao':1.50,'vd_kiem':1.12,'tl_quyen':1.06},
          'approach_guard_pp':{'nd_dao':25,'vd_kiem':8}}
    ranged={'secondary':{'cb_chuong':.72,'nd_chuong':.72,'vd_khi':1.12,'nm_chuong':1.12}}
    direct=copy.deepcopy(cfg)
    # Reduce only the burst-heavy, above-average Cái Bang Chưởng; leave Nga Mi Kiếm.
    for i,f in enumerate((.96,.90,.84),3):direct['active_scale']['cb_chuong'][i]*=f
    vals=c.nominal(base,direct)
    for i in range(4,-1,-1):
        goal=vals['cb_chuong'][i+1]/1.02001
        if vals['cb_chuong'][i]>goal:
            direct['active_scale']['cb_chuong'][i]*=goal/vals['cb_chuong'][i]
            vals['cb_chuong'][i]=goal
    c.project(base,direct)
    return {'baseline':(cfg,{}),'approach':(cfg,move),'ranged':(direct,ranged),'combined':(direct,dict(move,**ranged))}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--workers',type=int,default=8);ap.add_argument('--full',action='store_true');args=ap.parse_args()
    assert hashlib.sha256((ROOT/'tools/combat_simulator_v02.py').read_bytes()).hexdigest()==a.ENGINE_HASH
    base=sim.load_data(ROOT/'data/combat');cfg=json.loads((ROOT/'data/combat/Chibi_Combat_Balance_Profile_v0.2.json').read_text())
    assert cfg['base_source_sha256']==base['source_sha256'];assert a.verify(base)==36000
    p.init=init
    variants=configs(base,cfg);res={'training':{},'holdout':{},'configs':{k:{'profile':v,'overlay':q} for k,(v,q) in variants.items()}}
    args.out.mkdir(parents=True,exist_ok=True)
    for seed,stage,names in [(8401,'training',list(variants)),(10401,'holdout',['baseline','combined'])]:
        for n in names:
            v,q=variants[n];r=p.evaluate(base,v,q,list(p.jobs(seed,stage=='holdout')),args.workers);res[stage][n]=r
            (args.out/'entry_results.json').write_text(json.dumps(res,indent=2))
            print(stage,n,json.dumps(r),flush=True)
if __name__=='__main__':main()
