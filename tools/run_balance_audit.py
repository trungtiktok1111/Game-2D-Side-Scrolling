#!/usr/bin/env python3
"""Run deterministic, reproducible research combat audit. Not final game runtime."""
import argparse,json,time,hashlib,csv
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from combat_simulator import *
def compact(r):
    return {'winner':r['winner'],'reason':r['reason'],'ms':r['ms'],'units':r['units']}
def run(d,out,quick=False):
    ids=list(d['basic_map']);counts=Counter();cover=Counter();stats=defaultdict(Counter);pairs=defaultdict(Counter);rows=[];mirror_fail=[];convergence=[];replays=[];tests=[]
    def check(name,cond):tests.append({'name':name,'pass':bool(cond)});assert cond,name
    check('direct damage can be zero',direct_raw(31,100,1,1,31)[1]==0)
    check('31 attack against zero defense produces 31',direct_raw(31,100,1,1,0)[1]==31)
    check('100% damage reduction',direct_raw(31,100,1,1,0,reduction=100)[1]==0)
    check('accuracy 120 vs evasion 100 => 20%',clamp(120-100,0,100)==20)
    check('half up',rnd(2.5)==3)
    check('element relationship',d['elements']['overcomes']['Kim']=='Mộc')
    def fight(a,b,level,scenario,seed,elemental=True,mirror=True,quantum=50):
        ls=[(x,level,build(d,x,level,k)) for x,k in a];rs=[(x,level,build(d,x,level,k)) for x,k in b]
        A=Battle(d,ls,rs,seed,quantum,elemental);r=A.run();cover.update(r['coverage']);counts[scenario]+=1
        for u in r['units']:
            assert 0<=u['hp']<=u['maxhp']
        assert sum(u.get('damage',0) for u in r['units'])==sum(u.get('taken',0) for u in r['units'])
        if mirror:
            rv=Battle(d,ls,rs,seed,quantum,elemental,mirror=True).run();counts['mirror_checks']+=1
            if compact(r)!=compact(rv):mirror_fail.append({'scenario':scenario,'level':level,'a':a,'b':b,'seed':seed,'original':compact(r),'mirrored':compact(rv)})
        if len(a)==len(b)==1:
            for i,u in enumerate(r['units']):
                branch=u['branch'];s=stats[(scenario,level,branch)];s['n']+=1;s['wins']+=r['winner']==i;s['losses']+=r['winner']==1-i;s['draws']+=r['winner'] is None;s['time_ms']+=r['ms']
                for k in ('damage','basic_damage','active_damage','dot_damage','taken','absorbed','heal','attempts','hits','misses','shield_created'):s[k]+=u.get(k,0)
            pp=pairs[(scenario,level,a[0][0],b[0][0])];pp['n']+=1;pp['a_win']+=r['winner']==0;pp['b_win']+=r['winner']==1;pp['draw']+=r['winner'] is None;pp['ms']+=r['ms']
        rows.append({'scenario':scenario,'level':level,'a':'+'.join(x[0] for x in a),'b':'+'.join(x[0] for x in b),'a_build':'+'.join(x[1] for x in a),'b_build':'+'.join(x[1] for x in b),'seed':seed,'winner':r['winner'],'ms':r['ms'],'reason':r['reason'],'a_hp':sum(x['hp'] for x in r['units'] if x['id'].startswith('0:')),'b_hp':sum(x['hp'] for x in r['units'] if x['id'].startswith('1:')),'a_damage':sum(x.get('damage',0) for x in r['units'] if x['id'].startswith('0:')),'b_damage':sum(x.get('damage',0) for x in r['units'] if x['id'].startswith('1:')),'a_heal':sum(x.get('heal',0) for x in r['units'] if x['id'].startswith('0:')),'b_heal':sum(x.get('heal',0) for x in r['units'] if x['id'].startswith('1:'))})
        return r
    levels=(1,150) if quick else LEVELS
    # Independent seeds 101,202,303; mirrors are validation, not extra statistical samples.
    for l in levels:
        for a,b in combinations(ids,2):
            for seed in ((101,) if quick else (101,202,303)):
                fight([(a,'preset')],[(b,'preset')],l,'preset_element',seed,mirror=True)
            fight([(a,'balanced')],[(b,'balanced')],l,'common_build',101,mirror=True)
            fight([(a,'preset')],[(b,'preset')],l,'preset_neutral',101,False,True)
        for a in ids:fight([(a,'preset')],[(a,'preset')],l,'same_branch',101,mirror=True)
        print('completed level',l,flush=True)
    teams=[
        ('five_elements',['tl_quyen','nd_dao','vd_khi','cb_chuong','nm_chuong']),
        ('double_melee',['tl_con','tl_quyen','cb_bong','vd_khi','nm_chuong']),
        ('ranged',['tl_con','cb_chuong','vd_khi','nm_kiem','nd_chuong']),
        ('poison',['nd_dao','nd_chuong','nd_dao','nm_chuong','tl_con']),
        ('healing',['tl_con','tl_quyen','nm_chuong','nm_chuong','nm_kiem']),
        ('burst',['cb_bong','cb_chuong','vd_kiem','nm_kiem','nd_chuong'])]
    for l in levels:
        for (name,a),(name2,b) in combinations(teams,2):
            for seed in (101,202) if not quick else (101,):
                fight([(x,'preset') for x in a],[(x,'preset') for x in b],l,'team:'+name+':'+name2,seed,mirror=True)
    # Extreme legal builds on both slots; no minimum hit and no fabricated offense.
    for l in levels:
        for a in ids:
            for k in ('attack','evade','accuracy','hp','external_def','internal_def'):
                fight([(a,k)],[(a,'preset')],l,'stress_'+k,101,mirror=False)
    a='vd_kiem';l=150
    r=Battle(d,[(a,l,build(d,a,l,'evade'))],[(a,l,build(d,a,l,'evade'))],99).run()
    check('full evasion mirror times out without HP loss',r['reason']=='timeout' and all(x['hp']==x['maxhp'] and x.get('damage',0)==0 for x in r['units']))
    r=Battle(d,[('vd_kiem',150,(1,0,0,993,0,0,0))],[('vd_kiem',150,(1,0,0,993,0,0,0))],99).run()
    check('zero attack full defense timeout no damage',r['reason']=='timeout' and all(x['hp']==x['maxhp'] for x in r['units']))
    # Integrated hit-path fixtures with valid 994-point allocations.
    l=150
    b=Battle(d,[('cb_chuong',l,(10,0,31,0,0,0,0))],[('tl_quyen',l,(10,0,0,0,993-9,0,0))],77,elemental=False)
    a=next(u for u in b.u if u.id=='0:0');z=next(u for u in b.u if u.id=='1:0');c=b.newcast(a,z,'basic')
    b.strike(c,z,{},100,31)
    check('integrated ordinary hit fully stopped by defense',z.hp==100 and a.stat['hits']==1 and a.stat['damage']==0)
    b=Battle(d,[('nd_chuong',l,(10,0,31,0,0,0,0))],[('tl_quyen',l,(1,0,0,0,0,993,0))],77,elemental=False)
    a=next(u for u in b.u if u.id=='0:0');z=next(u for u in b.u if u.id=='1:0');c=b.newcast(a,z,'basic')
    b.strike(c,z,{},100,31)
    check('integrated full evasion prevents direct and poison',z.hp==10 and not z.poisons and a.stat['misses']==1)
    b=Battle(d,[('nd_chuong',l,(10,0,31,0,0,0,0))],[('tl_quyen',l,(10,0,0,0,984,0,0))],77,elemental=False)
    a=next(u for u in b.u if u.id=='0:0');z=next(u for u in b.u if u.id=='1:0');c=b.newcast(a,z,'basic')
    b.strike(c,z,{},100,31)
    check('zero direct but poison applies on successful hit',z.hp==100 and a.id in z.poisons)
    before=z.hp;b.t=1000
    _,_,_,_,fn,args=heapq.heappop(b.queue);fn(*args)
    check('poison tick bypasses direct defense once',z.hp<before)
    # Shield reserve must activate even when the breaking hit is fully absorbed.
    b=Battle(d,[('tl_con',l,preset(d,'tl_con',l))],[('vd_kiem',l,preset(d,'vd_kiem',l))],77)
    a=next(u for u in b.u if u.id=='0:0');z=next(u for u in b.u if u.id=='1:0');c=b.newcast(a,a,'support')
    a.shield={'hp':100,'initial':100,'end':7000,'main':True,'cast':c}
    b.damage(z,a,100,'basic')
    check('shield reserve on exact break with zero HP loss',a.hp==a.maxhp and a.shield['hp']==50 and c.reserve_used)
    # Combat coverage and convergence: use exactly same rosters/seed at 25/50ms.
    cases=[('cb_bong','nd_chuong'),('nm_chuong','tl_quyen'),('nm_kiem','vd_kiem'),('vd_khi','cb_chuong'),('tl_con','nd_dao')]
    for l in levels:
        for a,b in cases:
            ls=[(a,l,preset(d,a,l))];rs=[(b,l,preset(d,b,l))]
            x=Battle(d,ls,rs,101,50).run();y=Battle(d,ls,rs,101,25).run()
            convergence.append({'level':l,'a':a,'b':b,'winner_50':x['winner'],'winner_25':y['winner'],'ms_50':x['ms'],'ms_25':y['ms'],'same_winner':x['winner']==y['winner']})
    for l in (1,150):
        a=teams[0][1];b=teams[5][1];ls=[(x,l,preset(d,x,l)) for x in a];rs=[(x,l,preset(d,x,l)) for x in b]
        x=Battle(d,ls,rs,101,trace=True).run();y=Battle(d,ls,rs,101,trace=True).run()
        check(f'deterministic replay {l}',x==y);replays.append({'left':a,'right':b,'level':l,'battle':x})
    by_branch=[]
    for (scenario,l,b),s in sorted(stats.items()):
        by_branch.append({'scenario':scenario,'level':l,'branch':b,**s,'win_rate':round(s['wins']/s['n']*100,2),'score_rate':round((s['wins']+.5*s['draws'])/s['n']*100,2),'mean_seconds':round(s['time_ms']/s['n']/1000,3)})
    ret={'version':'0.1-research','quick':quick,'source_sha256':d['source_sha256'],'config':{'levels':levels,'quantum_ms':50,'preset_seeds':[101,202,303] if not quick else [101],'secondary_seed':101,'mirror_is_validation_not_independent_sample':True,'gear':False,'crit_base_chance':0,'PvP_deadline_ms':90000,'no_parameter_changes':True},
         'counts':dict(counts),'primary_battles':len(rows),'mirror_checks':counts['mirror_checks'],'mirror_fail_count':len(mirror_fail),'mirror_examples':mirror_fail[:10],'convergence_cases':convergence,'coverage':dict(cover),'tests':tests,'by_branch':by_branch,'pair_results':[{'scenario':sc,'level':l,'a':a,'b':b,**s} for (sc,l,a,b),s in sorted(pairs.items())],
         'limitations':['research model, not final runtime; moving line contact recorded at step end <=50ms; locked projectile travel time uses target distance at launch, not continuous homing; passive/status changes sampled on event/step boundaries; float arithmetic with epsilon and round half-up; no obstacles, vertical coordinates, equipment, gear modifiers, reflect, crit chance from gear, PvE waves, or final LC; same timestamp dependent zero-delay events not fully simultaneous; no statistical proof; same branch and stress profiles not class balance samples','geometry and passive nuances require independent oracle checks; no hard balance thresholds approved','team lineups are hypothetical five main-character kits, not actual card stats or owner allocation; mirror failures and convergence differences must be reviewed']}
    out.mkdir(parents=True,exist_ok=True)
    (out/'Chibi_Combat_Balance_v0.1.json').write_text(json.dumps(ret,ensure_ascii=False,indent=2)+'\n')
    (out/'Chibi_Combat_Replays_v0.1.json').write_text(json.dumps(replays,ensure_ascii=False,indent=2)+'\n')
    with (out/'Chibi_Combat_Battles_v0.1.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('PRIMARY',len(rows),'MIRROR',counts['mirror_checks'],'MIRROR DIFF',len(mirror_fail),'CONVERGENCE DIFF',sum(not c['same_winner'] for c in convergence),'COVER',dict(cover),flush=True)
    return ret
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--quick',action='store_true');args=p.parse_args();run(load_data(args.data_dir),args.out_dir,args.quick)
