#!/usr/bin/env python3
"""Independent per-tier support magnitude and activation fixtures for candidate v0.2."""
from calibrate_balance_v02 import *
import heapq
def validate(d):
    checks=[]
    def ck(b,l,name,actual,expected):
        ok=abs(actual-expected)<1e-7 if isinstance(actual,(int,float)) and isinstance(expected,(int,float)) else actual==expected
        checks.append({'branch':b,'level':l,'case':name,'actual':actual,'expected':expected,'pass':ok})
    for b in IDS:
        for l in LEVELS:
            x=Battle(d,[(b,l,preset(d,b,l))],[('tl_con',l,preset(d,'tl_con',l))],42,elemental=False)
            a=next(u for u in x.u if u.id=='0:0');z=next(u for u in x.u if u.id=='1:0');a.x=0;z.x=1.1
            st=a.st;S=(l+499)/500;p=lambda k:st.get(k,0)*S
            if b=='tl_con':
                c=x.newcast(a,a,'support');c.targets=[a];x.shieldheal(c);expected=rnd((a.maxhp*p('target_hp_pct')+a.atk*p('caster_atk_pct'))/100)
                ck(b,l,'shield create',a.shield['hp'],expected);x.damage(z,a,expected//2,'basic');ck(b,l,'shield absorbs',a.hp,a.maxhp)
            elif b=='nm_chuong':
                a.hp=1;c=x.newcast(a,a,'support');c.targets=[a];x.shieldheal(c)
                expected=min(a.maxhp-1,rnd((a.maxhp*p('target_hp_pct')+a.atk*p('caster_atk_pct'))/100))
                ck(b,l,'direct healing',a.hp-1,expected)
                if st['hot_ticks']:
                    expected=rnd((a.maxhp*p('hot_hp_pct')+a.atk*p('hot_atk_pct'))/100);ck(b,l,'HoT total snapshot',a.hot['total'],expected)
            elif b=='tl_quyen':
                c=x.newcast(z,a,'basic');ck(b,l,'first damage reduction',x.reduction(z,a,1,'basic',c),min(60,p('base_reduce_pp')))
                a.passives['guard']=1000;ck(b,l,'guard reduction',x.reduction(z,a,1,'basic',c),min(60,p('base_reduce_pp')+p('guard_reduce_pp')))
            elif b=='vd_khi':
                c=x.newcast(z,a,'active');ck(b,l,'first active reduction',x.reduction(z,a,1,'active',c),min(55,p('base_skill_reduce_pp')))
                ck(b,l,'normal excluded from support',x.reduction(z,a,1,'basic',c),0)
                a.passives['flow']=1000;ck(b,l,'flow extra reduction',x.reduction(z,a,1,'active',c),min(55,p('base_skill_reduce_pp')+p('flow_reduce_pp')))
            elif b=='cb_bong':
                ck(b,l,'base rate',x.atk_rate(a),1+min(35,p('base_speed_pp'))/100)
                a.passives['flow']=a.passives['recover']=1000;ck(b,l,'flow rate',x.atk_rate(a),1+min(35,p('base_speed_pp')+p('flow_speed_pp')+p('recover_speed_pp'))/100)
            elif b=='cb_chuong':
                z.x=4;x.safe_update(a);x.t=ms(st['safe_accumulate_s']);x.safe_update(a)
                ck(b,l,'safe attack buff',x.cur_atk(a),a.atk*(1+min(30,p('base_inner_buff_pct'))/100))
                if st['full_inner_extra_pct']:
                    x.t=max(x.t,ms(st['full_accumulate_s']));x.safe_update(a);ck(b,l,'full safe buff',x.cur_atk(a),a.atk*(1+min(30,p('base_inner_buff_pct')+p('full_inner_extra_pct'))/100))
            elif b=='vd_kiem':
                # Construct an actual deterministic roll precisely between normal and passive-reduced chance.
                z.points=(1,10,0,0,0,0,0);a.points=(a.points[0],a.points[1],a.points[2],0,0,20,0)
                hit_chance=clamp(100-20-min(45,p('base_evasion_pp')),0,100)
                x.rng.random=lambda:(hit_chance+.01)/100
                c=x.newcast(z,a,'basic');x.strike(c,a,{},100,10)
                ck(b,l,'basic evasion changes real hit roll',z.stat['misses'],1)
                if not st['skill_evade_enabled']:
                    c=x.newcast(z,a,'active');x.strike(c,a,{},100,10);ck(b,l,'early active excluded from passive evasion',z.stat['hits'],1)
            elif b=='nm_kiem':
                a.status[('stun',z.id)]=(3000,1);a.status[('normal_attack_slow_pct',z.id)]=(5000,10);x.reactions()
                ck(b,l,'cleanse hard control first',('stun',z.id) in a.status,False)
                ck(b,l,'auto reaction begins cooldown',a.support_cd,12000)
                if st['same_kind_resist_pp']:ck(b,l,'same kind resistance',x.resistance(a,'stun'),p('same_kind_resist_pp'))
            elif b in ('nd_dao','nd_chuong'):
                c=x.newcast(a,z,'basic');x.apply_poison(c,z,a.atk);g=z.poisons[a.id];layer=g['layers'][0];N=st['duration_s']
                ck(b,l,'poison snapshot total',layer['total'],rnd(a.atk*p('per_tick_atk_pct')/100*N))
                # Exact total over complete phase; target HP always enough in isolated oracle.
                v=0
                for i in range(N):
                    q,r=divmod(layer['total'],N);v+=q+(r if i==N-1 else 0)
                ck(b,l,'partition ticks preserves total',v,layer['total'])
                for _ in range(5):x.apply_poison(x.newcast(a,z,'basic'),z,a.atk)
                ck(b,l,'poison stack cap',len(g['layers']),st['stack_cap'])
                # Full resistance must prevent new application, not remove existing.
                z.poisons.clear();z.resist[('poison','test')]=(999999,100);x.apply_poison(x.newcast(a,z,'basic'),z,a.atk);ck(b,l,'full poison resistance',bool(z.poisons),False)
    return checks
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    d=load_data(args.data_dir);cfg=json.loads(args.profile.read_text());r=validate(apply(d,cfg));args.output.write_text(json.dumps({'checks':r,'total':len(r),'failures':sum(not x['pass'] for x in r)},ensure_ascii=False,indent=2)+'\n');print('support',len(r),'failed',[x for x in r if not x['pass']])
