#!/usr/bin/env python3
"""Frozen hold-out evaluation and per-tier independent direct damage oracle."""
from calibrate_balance_v02 import *
import heapq
NAMES={'tl_con':'Thiếu Lâm Côn','tl_quyen':'Thiếu Lâm Quyền','cb_bong':'Cái Bang Bổng','cb_chuong':'Cái Bang Chưởng','vd_kiem':'Võ Đang Kiếm','vd_khi':'Võ Đang Khí','nm_kiem':'Nga Mi Kiếm','nm_chuong':'Nga Mi Chưởng','nd_dao':'Ngũ Độc Đao','nd_chuong':'Ngũ Độc Chưởng'}
TEAMS=[('five_elements',['tl_quyen','nd_dao','vd_khi','cb_chuong','nm_chuong']),('double_melee',['tl_con','tl_quyen','cb_bong','vd_khi','nm_chuong']),('ranged',['tl_con','cb_chuong','vd_khi','nm_kiem','nd_chuong']),('poison',['nd_dao','nd_chuong','nd_dao','nm_chuong','tl_con']),('healing',['tl_con','tl_quyen','nm_chuong','nm_chuong','nm_kiem']),('burst',['cb_bong','cb_chuong','vd_kiem','nm_kiem','nd_chuong'])]
def test_fixtures(d,cfg,base):
    checks=[]
    def ck(name,ok,detail=None):
        checks.append({'name':name,'pass':bool(ok),**({'detail':detail} if detail is not None else {})})
    ck('31 points normal vs 0 def',direct_raw(31,100,1,1,0)[1]==31)
    ck('31 vs 31 def',direct_raw(31,100,1,1,31)[1]==0)
    ck('100% reduction',direct_raw(999,100,1,1,0,reduction=100)[1]==0)
    ck('120 acc vs 100 evasion',clamp(120-100,0,100)==20)
    ck('100 acc vs 100 evasion',clamp(100-100,0,100)==0)
    ck('round half up',rnd(2.5)==3)
    for b in IDS:
        a=d['basic_map'][b];old=base['basic_map'][b]
        ck('basic growth and range '+b,all(a[k]==old[k] for k in ('range_u','base_hit_coefficient_percent','coefficient_growth_percentage_points_per_level')) and abs(a['windup_s']+a['recovery_s']-a['base_interval_s'])<.000002)
        prev=0
        for l in LEVELS:
            t=tier(d['active_map'][b],l);ot=tier(base['active_map'][b],l)
            sc=tier_budget(t['events']);ck(b+' tier progression '+str(l),sc>prev,round(sc,3));prev=sc
            # Compare event topology ignoring only tuned coefficient fields. Scope, effect, cap, duration must remain exact.
            # Only explicitly versioned Ngũ Độc area/cap changes are allowed.
            allowed=set(DAMAGE_KEYS)
            if cfg.get('poison_area') and b in ('nd_dao','nd_chuong'):
                allowed.add('cap')
                if b=='nd_chuong' and l==1:allowed.update(('mode','radius_u'))
            ck(b+' event invariant '+str(l),[{k:v for k,v in e.items() if k not in allowed} for e in t['events']]==[{k:v for k,v in e.items() if k not in allowed} for e in ot['events']] and all(1<=e.get('cap',1)<=5 for e in t['events']))
            # Closed single-target stationary fixture; 10 attack; no defense, evasion, element or reactions to incoming skill.
            aidx=1 if a['damage_type']=='external' else 2;p=[1,0,0,0,0,0,0];p[aidx]=10
            B=100+6*(l-1);battle=Battle(d,[(b,l,tuple(p))],[('tl_con',l,(B,0,0,0,0,0,0))],seed=7,elemental=False,quantum=25)
            src=next(u for u in battle.u if u.id=='0:0');tar=next(u for u in battle.u if u.id=='1:0');src.x=0;tar.x=1.1
            # No normal AI. Run only skill releases and committed effects.
            battle.active_start(src,tar)
            while battle.t<6000:
                while battle.queue and battle.queue[0][0]<=battle.t and battle.queue[0][1]==0:
                    _,_,_,_,fn,args=heapq.heappop(battle.queue);fn(*args)
                battle.expire()
                while battle.queue and battle.queue[0][0]<=battle.t:
                    _,_,_,_,fn,args=heapq.heappop(battle.queue);fn(*args)
                tt=min(6000,battle.next_time());battle.step(tt)
            co=[]
            for e in t['events']:
                if e['mode']=='new_ring':continue
                if e['mode'] in ('chain','fan'):co.append(e['fallback_cap'])
                elif e['mode'] in ('rear','between'):co.append(e['fallback_coef'])
                else:co.append(e['coef'])
            # Independent expected raw from snapshot and nominal coefficients, round each hit.
            expected=sum(math.floor(10*x*(l+499)/500/100+.500000001) for x in co)
            observed=src.stat['active_damage'];ck(b+' stationary single-target oracle '+str(l),observed==expected,{'expected':expected,'observed':observed})
    # Real integrated boundary, no forced hit/HP minimum.
    b='nd_chuong';l=150
    battle=Battle(d,[(b,l,(10,0,31,0,0,0,0))],[('tl_quyen',l,(1,0,0,0,0,993,0))],77,elemental=False)
    a=next(u for u in battle.u if u.id=='0:0');z=next(u for u in battle.u if u.id=='1:0');battle.strike(battle.newcast(a,z,'basic'),z,{},100,31)
    ck('integrated 100% miss blocks poison',z.hp==10 and not z.poisons and a.stat['misses']==1)
    battle=Battle(d,[(b,l,(10,0,31,0,0,0,0))],[('tl_quyen',l,(10,0,0,0,984,0,0))],77,elemental=False)
    a=next(u for u in battle.u if u.id=='0:0');z=next(u for u in battle.u if u.id=='1:0');battle.strike(battle.newcast(a,z,'basic'),z,{},100,31);ck('integrated direct immunity & independent poison',z.hp==100 and a.id in z.poisons)
    # Shield exact break with zero HP loss must create reserve.
    battle=Battle(d,[('tl_con',l,preset(d,'tl_con',l))],[('vd_kiem',l,preset(d,'vd_kiem',l))],77);a=next(u for u in battle.u if u.id=='0:0');z=next(u for u in battle.u if u.id=='1:0');c=battle.newcast(a,a,'support');a.shield={'hp':100,'initial':100,'end':7000,'main':True,'cast':c};battle.damage(z,a,100,'basic')
    ck('shield break reserve',a.hp==a.maxhp and a.shield['hp']==50 and c.reserve_used)
    return checks
def synth(rows):
    groups=defaultdict(list)
    for r in rows:groups[r['scenario'].split(':')[0]].append(r)
    main=groups['holdout'];m=metrics(main);_,w,tm=ratings(main)
    stats=[]
    for (l,b),c in sorted(w.items()):
        ints=[r for r in main if r['level']==l and b in (r['a'][0],r['b'][0])]
        stats.append({'level':l,'branch':b,**c,'score_pct':round((c['win']+.5*c['draw'])/c['n']*100,3),'win_pct':round(c['win']/c['n']*100,3),'ms_mean':round(sum(r['ms'] for r in ints)/len(ints))})
    splits={}
    for k in ['preset','balanced','offense','guard','agile','precision']:
        split=[r for r in main if r['ka']==k];splits[k]=metrics(split)
    teams=defaultdict(Counter)
    for r in groups.get('team',[]):
        _,a,b=r['scenario'].split(':');teams[a]['n']+=1;teams[b]['n']+=1;teams[a]['wins']+=r['winner']==0;teams[b]['wins']+=r['winner']==1;teams[a]['draw']+=r['winner'] is None;teams[b]['draw']+=r['winner'] is None
    slots=defaultdict(Counter)
    for r in groups.get('slot',[]):
        _,a,b=r['scenario'].split(':')
        for i,k in enumerate((a,b)):
            c=slots[(r['level'],k)];c['n']+=1;c['wins']+=r['winner']==i;c['draw']+=r['winner'] is None
    slot_summary=[{'level':l,'branch':b,**c,'score_pct':round((c['wins']+.5*c['draw'])/c['n']*100,3)} for (l,b),c in sorted(slots.items())]
    slot_agg={}
    for b in IDS:
        z=[r for r in slot_summary if r['branch']==b];slot_agg[b]=round(sum(r['wins']+.5*r['draw'] for r in z)/sum(r['n'] for r in z)*100,2)
    return {'slot_summary':slot_summary,'slot_aggregate':slot_agg,'mixed':metrics(groups['mixed']),'all_count':len(rows),'main':m,'main_by_branch':stats,'by_build':splits,'neutral':metrics(groups['neutral']),'mid':metrics(groups['mid']),'team':{k:{**v,'score_pct':round(100*(v['wins']+.5*v['draw'])/v['n'],2)} for k,v in teams.items()},'team_random_outcomes':dict(Counter(r['reason'] for r in groups['random_team'])),'stress':{k:dict(Counter('draw' if r['winner'] is None else 'extreme_win' if r['winner']==0 else 'preset_win' for r in groups['stress'] if r['ka']==k)) for k in ('attack','evade','accuracy','hp','external_def','internal_def')},'mirror_checked':sum(r['mirror_match'] is not None for r in rows),'mirror_failed':sum(r['mirror_match'] is False for r in rows),'duration':{str(l):{'mean':round(statistics.mean(z),3),'median':round(statistics.median(z),3),'under_5':sum(t<=5 for t in z),'under_12':sum(t<=12 for t in z),'n':len(z)} for l in LEVELS for z in [[r['ms']/1000 for r in main if r['level']==l]]}}
def make_tasks():
    tasks=duel_tasks(LEVELS,[1711,1722,1733],['preset','balanced'],sc='holdout')+duel_tasks(LEVELS,[1744,1755],['offense','guard','agile','precision'],sc='holdout')
    # 14 matches per opponent, 126 per branch-level.
    tasks=[z[:8]+(True if z[3]=='preset' and z[5]==1711 else False,z[9]) for z in tasks]
    tasks+=duel_tasks([15,45,75,105,135],[1766],['preset','balanced'],sc='mid')
    tasks+=duel_tasks(LEVELS,[1777],['preset'],sc='neutral',elemental=False)
    for l in LEVELS:
        for (name,a),(name2,b) in combinations(TEAMS,2):
            for seed in (1788,1799):
                tasks.append((l,a,b,'preset','preset',seed,True,50,seed==1788,'team:'+name+':'+name2))
        for n in range(12):
            rr=random.Random(12345+l*13+n);a=rr.sample(IDS,5);b=rr.sample(IDS,5)
            ka=[rr.choice(['preset','balanced','guard','offense']) for _ in a];kb=[rr.choice(['preset','balanced','guard','offense']) for _ in b]
            tasks.append((l,a,b,ka,kb,1100+n,True,50,n<3,'random_team'))
        for b in IDS:
            # Preserve extreme outcomes; none of these is a normal class balance sample.
            for k in ('attack','evade','accuracy','hp','external_def','internal_def'):
                tasks.append((l,[b],[b],k,'preset',1801,True,50,False,'stress'))
    for l in LEVELS:
        for a,b in combinations(IDS,2):
            # Paired unlike builds, same budget; each branch gets each build once.
            for k1,k2 in [('guard','offense'),('offense','guard'),('precision','agile'),('agile','precision')]:
                tasks.append((l,[a],[b],k1,k2,1811,True,50,False,'mixed'))
            # Matched team experiment: same 4 allies and slot, vary exactly one unit.
            rr=random.Random(1899+l*17+IDS.index(a)*13+IDS.index(b))
            common=rr.sample([z for z in IDS if z not in (a,b)],4)
            for slot in (0,4):
                aa=common.copy();bb=common.copy();aa.insert(slot,a);bb.insert(slot,b)
                tasks.append((l,aa,bb,'preset','preset',1830+slot,True,50,False,'slot:'+a+':'+b))
    return tasks
def main():
    p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
    out=args.out_dir;out.mkdir(parents=True,exist_ok=True);base=load_data(args.data_dir);cfg=json.loads(args.profile.read_text());assert cfg['base_source_sha256']==base['source_sha256'];candidate=apply(base,cfg)
    fixtures=test_fixtures(candidate,cfg,base)
    print('fixtures',len(fixtures),'failed',[x for x in fixtures if not x['pass']],flush=True)
    tasks=make_tasks();results={}
    for tag,d in [('before',base),('after',candidate)]:
        rows=batch(d,tasks,args.workers);results[tag]=synth(rows);print(tag,results[tag]['main'],results[tag]['team'],'mirror failures',results[tag]['mirror_failed'],flush=True)
        # Run CSV of paired cases without large unit event logs.
        with (out/('Chibi_Balance_Battles_'+tag+'_v0.2.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            keys=['level','a','b','ka','kb','seed','elemental','quantum_ms','scenario','winner','reason','ms','a_hp','b_hp','a_maxhp','b_maxhp','mirror_match'];w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
            for r in rows:w.writerow({k:('+'.join(r[k]) if isinstance(r[k],list) else r[k]) for k in keys})
        (out/('audit_'+tag+'.json')).write_text(json.dumps(results[tag],ensure_ascii=False,indent=2))
    # convergence checks at every tier, different roles and AOE team.
    conv=[]
    cases=[(l,[a],[b],'preset','preset',1849,True,50,False,'convergence') for l in LEVELS for a,b in [('cb_bong','nd_chuong'),('nm_chuong','tl_quyen'),('nm_kiem','vd_kiem'),('vd_khi','cb_chuong'),('tl_con','nd_dao')]]
    cases.extend((l,TEAMS[0][1],TEAMS[3][1],'preset','preset',1849,True,50,False,'convergence_team') for l in LEVELS)
    a=batch(candidate,cases,args.workers);b=batch(candidate,[z[:7]+(25,)+z[8:] for z in cases],args.workers)
    for x,y in zip(a,b):conv.append({'level':x['level'],'a':x['a'],'b':x['b'],'winner_50':x['winner'],'winner_25':y['winner'],'ms_50':x['ms'],'ms_25':y['ms'],'same_winner':x['winner']==y['winner']})
    r={'schema_version':'0.2-audit','profile_sha256':hashlib.sha256(args.profile.read_bytes()).hexdigest(),'source_sha256':base['source_sha256'],'holdout_seeds':[1711,1722,1733,1744,1755,1766,1777,1788,1799,1801,1849],'training_seeds':[101,505,606,811,812],'before':results['before'],'after':results['after'],'fixture_checks':fixtures,'convergence':conv,'limitations':['No real players or actual card stats, 1D geometry, fixed travel estimate, sampled passive state; no claim of universal balance.','Holdout scenarios fixed in code, same before/after, no gear; 5v5 uses main kits, not card quality; results within model only.','Threshold proposal not player-approved: class aggregate score 30–70 per tier, desirable 35–65; no demand every counter matchup equal; combat average 10–26s.']}
    (out/'Chibi_Combat_Balance_Audit_v0.2.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print('DONE',len(tasks),'each',sum(x['same_winner'] for x in conv),'/',len(conv),'convergence',flush=True)
if __name__=='__main__':main()
