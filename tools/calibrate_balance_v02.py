#!/usr/bin/env python3
"""Reproducible calibration and frozen hold-out audit. Never overwrites v0.1 combat data."""
import argparse, copy, json, math, csv, os, random, statistics, hashlib
from pathlib import Path
from multiprocessing import Pool
from collections import Counter, defaultdict
from itertools import combinations
from combat_simulator_v02 import *
IDS=['tl_con','tl_quyen','cb_bong','cb_chuong','vd_kiem','vd_khi','nm_kiem','nm_chuong','nd_dao','nd_chuong']
SUP_FIELDS={
 'tl_con':['target_hp_pct','caster_atk_pct'],
 'tl_quyen':['base_reduce_pp','guard_reduce_pp','heavy_reduce_pp','crowd_reduce_pp','low_reduce_pp','extreme_reduce_pp'],
 'cb_bong':['base_speed_pp','flow_speed_pp','recover_speed_pp'],
 'cb_chuong':['base_inner_buff_pct','full_inner_extra_pct'],
 'vd_kiem':['base_evasion_pp','flow_evasion_pp','low_evasion_pp'],
 'vd_khi':['base_skill_reduce_pp','flow_reduce_pp','heavy_reduce_pp','multi_reduce_pp','extreme_reduce_pp'],
 'nm_kiem':['same_kind_resist_pp'],
 'nm_chuong':['target_hp_pct','caster_atk_pct','hot_hp_pct','hot_atk_pct','reserve_hp_pct','reserve_atk_pct'],
 'nd_dao':['per_tick_atk_pct'],
 'nd_chuong':['per_tick_atk_pct'],
}
DAMAGE_KEYS=('coef','side_coef','fallback_coef','fallback_per_missing','fallback_cap')
def tier_budget(events):
    # Nominal single target: no extra targets available; conditional return & prior hit possible.
    return sum(e['fallback_cap'] if e['mode'] in ('chain','fan') else e.get('fallback_coef',e['coef']) if e['mode'] in ('rear','between') else 0 if e['mode']=='new_ring' else e['coef'] for e in events)
def initial():
    factors=[.92,.80,.70,.66,.59,.54]
    return {'schema_version':'0.2-candidate','status':'research_candidate_not_approved','basic_interval_s':{b:1.5 for b in IDS},
       'active_scale':{b:list(factors) for b in IDS},
       'support_scale':{b:v for b,v in zip(IDS,[1.05,.74,1,1.25,.65,1,1,.62,.90,1.6])},
       'active_damage_keys':list(DAMAGE_KEYS),'support_fields':SUP_FIELDS,
       'rules':{'core_unchanged':True,'active_overlay':'Multiply listed coefficient fields of each tier once; preserve event topology, range, cooldown, cast lock and status effects. Scale(L) from master once after overlay.','basic_overlay':'Scale interval and both phases proportionally; base hit 100%, growth and range unchanged.','support_overlay':'Multiply listed values once, preserve duration, activation, caps and special effects.','approval':'Candidate, not final production profile.'}}
def apply(base,cfg):
    d=copy.deepcopy(base)
    for b in IDS:
        ba=d['basic_map'][b];ta=cfg['basic_interval_s'][b]/ba['base_interval_s']
        ba['base_interval_s']=cfg['basic_interval_s'][b]
        for k in ('windup_s','recovery_s'):ba[k]=round(ba[k]*ta,6)
        for i,t in enumerate(d['active_map'][b]['tiers']):
            f=cfg['active_scale'][b][i]
            for e in t['events']:
                for k in DAMAGE_KEYS:
                    if k in e:e[k]=round(e[k]*f,6)
                secondary=cfg.get('secondary_scale',{}).get(b,1)
                if 'side_coef' in e:e['side_coef']=round(e['side_coef']*secondary,6)
                if e['mode']=='new_ring':e['coef']=round(e['coef']*secondary,6)
                if cfg.get('secondary_limit') and 'side_coef' in e:e['side_coef']=min(e['side_coef'],round(e['coef']*cfg['secondary_limit'],6))
            if cfg.get('poison_area'):
                opts=cfg['poison_area']
                if b=='nd_chuong':
                    if i==0 and opts.get('tier1_area'):
                        e=t['events'][0];e.update({'mode':'area','side_coef':round(e['coef']*opts['tier1_side_ratio'],6),'cap':2,'radius_u':.9})
                    for e in t['events']:
                        if e['mode']=='area':e['cap']=max(e['cap'],opts['ch_mask'][i])
                        if e['mode']=='new_ring':
                            # Ring pulse only new victims; bound vs largest primary event in this tier.
                            e['coef']=min(e['coef'],round(max(x['coef'] for x in t['events'] if x['mode']!='new_ring')*.9,6))
                if b=='nd_dao':
                    for e in t['events']:
                        if e['mode']=='area':e['cap']=max(e['cap'],opts['dao_cap'])

        for t in d['support_map'][b]['tiers']:
            for k in SUP_FIELDS[b]:
                if k in t:t[k]=round(t[k]*cfg['support_scale'][b],6)
            if cfg.get('poison_area') and b=='nd_chuong':t['target_cap']=max(t['target_cap'],cfg['poison_area']['dot_mask'][t['tier']-1])
    return d
def project(base,cfg):
    # enforce nominal total grows >= 2% across tiers, without extra hits or hidden multiplier.
    for b in IDS:
        previous=0
        for i,t in enumerate(base['active_map'][b]['tiers']):
            n=tier_budget(t['events']);v=clamp(cfg['active_scale'][b][i],.32,1.60)
            if previous:v=max(v,previous*1.02/n)
            cfg['active_scale'][b][i]=round(v,6);previous=n*cfg['active_scale'][b][i]
    return cfg
def roster(d,bs,l,kind):
    return [(b,l,build2(d,b,l,k)) for b,k in zip(bs,kind if isinstance(kind,list) else [kind]*len(bs))]
def build2(d,b,l,k):
    if k in ('preset','balanced','attack','evade','accuracy','hp','external_def','internal_def'):return build(d,b,l,k)
    budgets={'offense':[24,46,8,8,4,10],'guard':[38,22,15,15,4,6],'agile':[27,28,8,8,17,12],'precision':[28,30,8,8,5,21]}
    w=budgets[k];B=100+6*(l-1);a=1 if d['basic_map'][b]['damage_type']=='external' else 2
    xs=[B*v//100 for v in w];remain=B-sum(xs)
    for i in sorted(range(6),key=lambda i:(-(B*w[i]%100),i))[:remain]:xs[i]+=1
    p=[xs[0],0,0,xs[2],xs[3],xs[4],xs[5]];p[a]=xs[1];return tuple(p)
WORK=None
def initworker(data):
    global WORK;WORK=data
def task(z):
    l,a,b,ka,kb,seed,elemental,quantum,mirror,sc=z
    d=WORK;aa=roster(d,a,l,ka);bb=roster(d,b,l,kb);r=Battle(d,aa,bb,seed,quantum,elemental).run()
    m=None
    if mirror:
        r2=Battle(d,aa,bb,seed,quantum,elemental,mirror=True).run()
        m=(r['winner'],r['reason'],r['ms'],r['units'])==(r2['winner'],r2['reason'],r2['ms'],r2['units'])
    ah=sum(u['hp'] for u in r['units'] if u['id'].startswith('0:'));bh=sum(u['hp'] for u in r['units'] if u['id'].startswith('1:'))
    am=sum(u['maxhp'] for u in r['units'] if u['id'].startswith('0:'));bm=sum(u['maxhp'] for u in r['units'] if u['id'].startswith('1:'))
    return {'level':l,'a':a,'b':b,'ka':ka,'kb':kb,'seed':seed,'elemental':elemental,'quantum_ms':quantum,'scenario':sc,'winner':r['winner'],'reason':r['reason'],'ms':r['ms'],'a_hp':ah,'b_hp':bh,'a_maxhp':am,'b_maxhp':bm,'mirror_match':m,'units':r['units']}
def batch(data,tasks,workers):
    if workers==1:
        initworker(data);return [task(t) for t in tasks]
    with Pool(workers,initializer=initworker,initargs=(data,)) as p:return p.map(task,tasks,chunksize=6)
def duel_tasks(levels,seeds,kinds,mirror=False,quantum=50,sc='comparison',elemental=True):
    return [(l,[a],[b],k,k,s,elemental,quantum,mirror,sc+':'+k) for l in levels for a,b in combinations(IDS,2) for k in kinds for s in seeds]
def ratings(rows):
    scores=defaultdict(list);wins=defaultdict(Counter);dur=defaultdict(list)
    for r in rows:
        if len(r['a'])!=1 or len(r['b'])!=1:continue
        l=r['level'];dur[l].append(r['ms']/1000)
        for i,side in enumerate(('a','b')):
            b=r[side][0];w=1 if r['winner']==i else .5 if r['winner'] is None else 0
            margin=r['a_hp']/r['a_maxhp']-r['b_hp']/r['b_maxhp']
            scores[(l,b)].append(.75*w+.25*(.5+.5*margin*(1 if i==0 else -1)))
            c=wins[(l,b)];c['n']+=1;c['win']+=r['winner']==i;c['draw']+=r['winner'] is None
    return {k:sum(v)/len(v) for k,v in scores.items()},wins,{k:statistics.mean(v) for k,v in dur.items()}
def metrics(rows):
    sc,w,tm=ratings(rows);rate=[(v['win']+.5*v['draw'])/v['n'] for v in w.values()]
    return {'objective':round(sum((x-.5)**2 for x in sc.values())/len(sc),6),'score_min':min(rate),'score_max':max(rate),'flag_30_70':sum(x<.30-1e-9 or x>.70+1e-9 for x in rate),'flag_35_65':sum(x<.35-1e-9 or x>.65+1e-9 for x in rate),'times':{str(k):round(v,3) for k,v in tm.items()},'draws':sum(r['winner'] is None for r in rows),'n':len(rows)}
def objective(m):
    # penalize both skew and short/long timing; keep transparent threshold.
    return m['objective']+0.002*m['flag_30_70']+.001*sum(max(0,10-t)**2+max(0,t-26)**2 for t in m['times'].values())+max(0,m['draws']/m['n']-.10)*.15
def calibrate(base,workers,rounds,out):
    cfg=project(base,initial());history=[];best=None;tasks=duel_tasks(LEVELS,[101],['preset','balanced'],sc='train')
    base_rows=batch(base,tasks,workers);base_m=metrics(base_rows);print('original',base_m,flush=True)
    for i in range(rounds):
        rows=batch(apply(base,cfg),tasks,workers);sc,w,tm=ratings(rows);m=metrics(rows);j=objective(m)
        print('round',i,j,m,flush=True);history.append({'round':i,'metrics':m,'objective':j,'profile':copy.deepcopy(cfg)})
        if best is None or j<best[0]:best=(j,copy.deepcopy(cfg),m)
        (out/'balance_calibration_checkpoint.json').write_text(json.dumps({'baseline':base_m,'history':history,'best':best},ensure_ascii=False,indent=2))
        # Fixed feedback schedule. Per-tier coefficient, branch-wide tempo. Larger adjustment for systematic imbalance.
        for b in IDS:
            avg=statistics.mean(sc[(l,b)] for l in LEVELS)-.5
            cfg['basic_interval_s'][b]=round(clamp(cfg['basic_interval_s'][b]*math.exp(.28*avg),1.05,2.0),4)
            for li,l in enumerate(LEVELS):
                error=.5-sc[(l,b)]
                cfg['active_scale'][b][li]*=math.exp((.67 if i<5 else .42)*error)
        project(base,cfg)
    return best[1],{'baseline':base_m,'rounds':history,'selected_objective':best[0],'selected_metrics':best[2]}
def main():
    p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=6);p.add_argument('--rounds',type=int,default=8);p.add_argument('--profile',type=Path);p.add_argument('--calibrate-only',action='store_true');args=p.parse_args()
    out=args.out_dir;out.mkdir(parents=True,exist_ok=True);base=load_data(args.data_dir)
    if args.profile:cfg=json.loads(args.profile.read_text());hist={}
    else:
        cfg,hist=calibrate(base,args.workers,args.rounds,out);cfg['base_source_sha256']=base['source_sha256']
        (out/'Chibi_Combat_Balance_Profile_v0.2.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
        (out/'Chibi_Combat_Calibration_History_v0.2.json').write_text(json.dumps(hist,ensure_ascii=False,indent=2)+'\n')
    if args.calibrate_only:return
    print("Profile generated; run audit_balance_v02.py for independent audit.")
if __name__=='__main__':main()
