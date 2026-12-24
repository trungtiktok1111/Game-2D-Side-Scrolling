#!/usr/bin/env python3
"""Chibi Five Elements v0.1: deterministic numerical reference, not runtime combat.
Run from repo root: python tools/validate_five_elements.py --data-dir data/combat
Generate golden fixture: append --write.
"""
import argparse, json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
from validate_potential_presets import direct as legacy_direct, hit as legacy_hit, single_events, tier, budget, rh, sc

ELEMENTS=("Kim","Thủy","Mộc","Hỏa","Thổ")
NONE="none"
ALL=ELEMENTS+(NONE,)
SCHOOL={"Thiếu Lâm":"Kim","Nga Mi":"Thủy","Ngũ Độc":"Mộc","Cái Bang":"Hỏa","Võ Đang":"Thổ"}
GENERATES={e:ELEMENTS[(i+1)%5] for i,e in enumerate(ELEMENTS)}
OVERCOMES=dict(zip(("Kim","Mộc","Thổ","Thủy","Hỏa"),("Mộc","Thổ","Thủy","Hỏa","Kim")))
BONUS=15
PENALTY=10
SYNERGY=5

def q(x):return F(str(x))
def n(x):return float(round(x,4))
def load(path):return json.loads(path.read_text(encoding="utf-8"))
def relation(a,b):
    if a==NONE or b==NONE:return "neutral"
    if OVERCOMES[a]==b:return "favorable"
    if OVERCOMES[b]==a:return "unfavorable"
    return "neutral"
def factor(a,b,amp=0,res=0):
    r=relation(a,b)
    if r=="favorable": return 1+max(F(0),BONUS+q(amp)-q(res))/100
    if r=="unfavorable":return max(F(0),1-F(PENALTY,100))
    return F(1)
def sinh(lineup,live_mask,enabled=True):
    """Roster element list; bit i indicates an alive, active, actual roster member."""
    live={e for i,e in enumerate(lineup) if live_mask&(1<<i) and e!=NONE}
    generated={GENERATES[e] for e in live}
    return tuple(SYNERGY if enabled and live_mask&(1<<i) and e in generated else 0
                 for i,e in enumerate(lineup))
def direct(raw,a,b,defense=0,amp=0,res=0,attack_amp=0,damage_reduce=0,syn=0,
           block=0,hit=True,crit=1):
    if not hit:return 0
    raw=max(F(0),q(raw))*q(crit)*factor(a,b,amp,res)
    after=max(F(0),raw-max(F(0),q(defense)))
    after*=max(F(0),1+(q(attack_amp)+q(syn)-q(damage_reduce))/100)
    return rh(after-max(F(0),q(block)))
def hp_apply(damage,shield,hp):
    absorb=min(damage,shield)
    return absorb,min(hp,damage-absorb)
def dot(raw,a,b,amp=0,res=0,dot_amp=0,dot_res=0,syn=0,ticks=1,eligible=True,boost_pct=0):
    if not eligible:return [0]*ticks
    total=rh(max(F(0),q(raw))*factor(a,b,amp,res)*(1+q(boost_pct)/100)*max(F(0),1+(q(dot_amp)+q(syn)-q(dot_res))/100))
    a,r=divmod(total,ticks)
    return [a]*(ticks-1)+[a+r]
def heal(raw,missing,heal_amp=0,heal_res=0,syn=0,living=True):
    return min(missing,rh(max(F(0),q(raw))*max(F(0),1+(q(heal_amp)+q(syn)-q(heal_res))/100))) if living else 0
def shield(raw,shield_amp=0,syn=0):
    return rh(max(F(0),q(raw))*max(F(0),1+(q(shield_amp)+q(syn))/100))
def fixture(a,d,b,L,element_on):
    """Existing preset axis: 9 normals+one active in 12s, stationary, no support."""
    s=b["element"];z=d["element"];at=a["points"];dt=d["points"]
    A=at[1] if b["damage_type"]=="external" else at[2]
    D=dt[3] if b["damage_type"]=="external" else dt[4]
    p=legacy_hit(at,dt)/100
    def h(c,pr=0,pc=0):
        # Same capped flat pierce model as active v0.1; separate from element.
        eff=max(F(0),F(D)-min(F(A*pr,100),F(D*pc,100)))
        raw=F(A)*c*sc(L)/100
        if element_on:return direct(raw,s,z,eff)
        return legacy_direct(A,D,L,c,pr,pc)
    norm=h(100);t=tier(b,L);es=single_events(t);hits=[h(*e) for e in es]
    if b["id"]=="vd_kiem" and t["tier"]>=3:
        assert len(hits)==3
        act=sum(x*(p if i<2 else p*(1-(1-p)**2)) for i,x in enumerate(hits))
    else:act=sum(hits)*p
    return p*100,norm,act,(9*norm*p+act)/12
def comp_average(a,b):
    """Identical 100 raw/30 defense/guaranteed hit. Each attacker samples each target equally."""
    synergy=sinh(a,(1<<len(a))-1)
    return F(sum(direct(100,s,t,30,syn=syn) for s,syn in zip(a,synergy) for t in b),len(a)*len(b))
def generate(root):
    master=load(root/"Combat_Stats_Master_v1.1.json")["chibi_profile"]
    assert master["element_map"]==SCHOOL and dict(master["generates"])==GENERATES and dict(master["overcomes"])==OVERCOMES
    assert master["parameters"]["element_bonus_base_percent"]==0 and master["parameters"]["element_penalty_base_percent"]==0
    bas=load(root/"Chibi_Basic_Attacks_v0.2.json")["attacks"]
    act=load(root/"Chibi_Active_Attacks_v0.1.json")["branches"]
    supp=load(root/"Chibi_Support_Skills_v0.1.json")["branches"]
    pre=load(root/"Chibi_Potential_Presets_v0.1.json")
    assert len(bas)==len(act)==len(supp)==len(pre["profiles"])==10
    for b,c,s,p in zip(bas,act,supp,pre["profiles"]):
        assert b["id"]==c["id"]==s["id"]==p["id"] and b["element"]==c["element"]==s["element"]==p["element"]==SCHOOL[b["branch"].rsplit(" ",1)[0]]
    matrix=[];pair_checks=0
    for a in ALL:
        row=[]
        for b in ALL:
            r=relation(a,b);m=factor(a,b);row.append(n(m))
            assert m==({"favorable":F(115,100),"unfavorable":F(9,10),"neutral":F(1)}[r])
            if a==NONE or b==NONE or a==b:assert m==1
            elif r=="favorable":assert relation(b,a)=="unfavorable" and factor(b,a)==F(9,10)
            elif r=="neutral":assert relation(b,a)=="neutral"
            pair_checks+=1
        matrix.append(row)
    assert all(Counter(matrix[i][:5])=={1.15:1,.9:1,1.0:3} for i in range(5))
    # All ordered player rosters and all live/dead masks, including an empty live roster.
    roster_count=mask_checks=0;distribution=Counter()
    for size in range(1,6):
        for team in product(ELEMENTS,repeat=size):
            roster_count+=1
            for mask in range(1<<size):
                buffs=sinh(team,mask)
                for i,e in enumerate(team):
                    expected=5 if mask&(1<<i) and any(mask&(1<<j) and j!=i and GENERATES[d]==e for j,d in enumerate(team)) else 0
                    assert buffs[i]==expected
                assert sum(buffs)<=mask.bit_count()*5
                assert sinh(team,mask,False)==(0,)*size
                mask_checks+=1
    neutral_checks=0
    for team in [(NONE,),("Kim",NONE),("Thủy",NONE),("Kim","Thủy",NONE),(NONE,)*5]:
        for mask in range(1<<len(team)):
            assert all(v==0 for v,e in zip(sinh(team,mask),team) if e==NONE)
            neutral_checks+=1
    # Boundary arithmetic and monotonicity; no hidden min damage/hit, F13 never turns into penalty via resist.
    boundary=0
    for a,b in product(ALL,repeat=2):
        for amp,res in product((0,10,15,30,100,200),repeat=2):
            m=factor(a,b,amp,res)
            assert m>=F(9,10)
            assert factor(a,b,amp+1,res)>=m and factor(a,b,amp,res+1)<=m
            if relation(a,b)!="favorable":assert m==factor(a,b)
            boundary+=1
        for raw,defense,sy,dr in product((0,1,31,100,337,994),(0,1,10,100,999,5000),(0,5),(0,30,100,105,200)):
            d=direct(raw,a,b,defense,syn=sy,damage_reduce=dr)
            assert d>=0 and direct(raw,a,b,defense+1,syn=sy,damage_reduce=dr)<=d
            assert direct(raw,a,b,defense,syn=sy,damage_reduce=dr,hit=False)==0
            if q(defense)>=q(raw)*factor(a,b) or dr>=100+sy:assert d==0
            sh,hp=hp_apply(d,50,200)
            assert 0<=sh<=50 and 0<=hp<=200 and sh+hp<=d
            boundary+=1
    support_checks=0
    for a,b,raw,res,sy,ticks in product(ALL,ALL,(0,1,17,100,337),(0,25,100,105,150),(0,5),(1,3,7)):
        normal=dot(raw,a,b,dot_res=res,syn=sy,ticks=ticks)
        boosted=dot(raw,a,b,dot_res=res,syn=sy,ticks=ticks,boost_pct=20)
        assert sum(normal)==rh(q(raw)*factor(a,b)*max(F(0),1+F(sy-res,100)))
        assert sum(boosted)>=sum(normal) and len(normal)==ticks and all(x>=0 for x in normal)
        if res>=100+sy:assert sum(normal)==0 and sum(boosted)==0
        assert not any(dot(raw,a,b,syn=sy,ticks=ticks,eligible=False))
        assert heal(raw,50,syn=sy)<=50 and heal(raw,50,syn=sy,living=False)==0
        assert shield(raw,syn=sy)>=shield(raw)
        support_checks+=1
    # Explicit transition reference cases. These compare event snapshots, not an action scheduler.
    transitions=[]
    def check(name,observed,expected):
        assert observed==expected,(name,observed,expected)
        transitions.append({"case":name,"observed":observed,"expected":expected})
    check("duplicate_donors_do_not_stack",sinh(("Kim","Kim","Thủy"),7)[2],5)
    check("one_donor_dies_other_remains",sinh(("Kim","Kim","Thủy"),6)[2],5)
    check("all_donors_dead",sinh(("Kim","Kim","Thủy"),4)[2],0)
    check("receiver_dead",sinh(("Kim","Thủy"),1)[1],0)
    check("receiver_lives_after_donor_dies",sinh(("Kim","Thủy"),2)[1],0)
    check("five_member_aura_recompute",sinh(ELEMENTS,30),(0,0,5,5,5))
    check("no_aura_if_group_disabled",sinh(ELEMENTS,31,False),(0,)*5)
    snapshot=dot(100,"Mộc","Thổ",syn=sinh(("Thủy","Mộc"),3)[1],ticks=5)
    new=dot(100,"Mộc","Thổ",syn=sinh(("Thủy","Mộc"),2)[1],ticks=5)
    check("poison_applied_with_sinh",sum(snapshot),121)
    check("new_poison_after_donor_death",sum(new),115)
    check("old_poison_retains_applied_snapshot",snapshot,[24,24,24,24,25])
    check("shield_reserve_no_second_sinh",rh(F(shield(100,syn=5),2)),53)
    check("heal_capped_at_missing",heal(100,80,syn=5),80)
    check("no_hit_no_poison",sum(dot(100,"Mộc","Thổ",syn=5,ticks=5,eligible=False)),0)
    check("blocked_direct_cannot_be_revived_by_sinh",direct(100,"Kim","Mộc",200,syn=5),0)
    # 126 unordered five-person elemental compositions; all directed composition matchups.
    comps=list(combinations_with_replacement(ELEMENTS,5))
    for c in comps:distribution[sum(v>0 for v in sinh(c,31))]+=1
    comp_min=F(10000);comp_max=F(0)
    for x,y in product(comps,repeat=2):
        avg=comp_average(x,y);comp_min=min(avg,comp_min);comp_max=max(avg,comp_max)
        xr=tuple(GENERATES[e] for e in x);yr=tuple(GENERATES[e] for e in y)
        assert avg==comp_average(xr,yr)
    examples=[]
    for label,x,y in [
      ("Đồng Kim gặp đồng Mộc",("Kim",)*5,("Mộc",)*5),
      ("Đồng Kim gặp đồng Hỏa",("Kim",)*5,("Hỏa",)*5),
      ("Đồng Kim gặp đồng Kim",("Kim",)*5,("Kim",)*5),
      ("Đủ 5 hệ gặp đồng Kim",ELEMENTS,("Kim",)*5),
      ("Đủ 5 hệ gặp đủ 5 hệ",ELEMENTS,ELEMENTS),
      ("1 Mộc + 4 Hỏa gặp đồng Kim",("Mộc",)+("Hỏa",)*4,("Kim",)*5),
      ("2 Kim + 3 Thủy gặp đồng Thủy",("Kim",)*2+("Thủy",)*3,("Thủy",)*5),
    ]:examples.append({"name":label,"a":x,"b":y,"a_sinh":sinh(x,31),"b_sinh":sinh(y,31),"a_to_b":n(comp_average(x,y)),"b_to_a":n(comp_average(y,x))})
    # Regression against saved neutral pair fixture and 10 branch x 10 branch x 150 levels, plus anchor rows.
    profiles={p["id"]:p for p in pre["profiles"]};refs={b["id"]:b for b in act}
    anchors={(r[0],r[1],r[2]):r for r in pre["six_tier_ordered_pairs"]}
    branch_count=regress=0;records=[];zeros=Counter();ordinary_zero=Counter();max_relative=F(0);max_case=None
    for L in range(1,151):
        for i,j in product(profiles,repeat=2):
            a={"element":profiles[i]["element"],"points":profiles[i]["levels_1_to_150"][L-1]}
            d={"element":profiles[j]["element"],"points":profiles[j]["levels_1_to_150"][L-1]}
            b=refs[i];p0,base,act0,dps0=fixture(a,d,b,L,False);p1,elem,act1,dps1=fixture(a,d,b,L,True)
            r=relation(a["element"],d["element"])
            assert p0==p1 and dps1>=0
            if r=="neutral":assert (base,act0,dps0)==(elem,act1,dps1)
            elif r=="favorable":assert dps1>=dps0
            else:assert dps1<=dps0
            if dps1==0:zeros[r]+=1
            if elem==0:ordinary_zero[r]+=1
            if dps0:
                delta=abs(dps1/dps0-1)
                if delta>max_relative:
                    max_relative=delta;max_case=[L,i,j,r,n(dps0),n(dps1),n(delta*100)]
            branch_count+=1
            if L in (1,30,60,90,120,150):
                saved=anchors[L,i,j]
                assert n(p0)==saved[3] and base==saved[4] and n(act0)==saved[5] and n(dps0)==saved[6]
                regress+=1
                records.append([L,i,j,r,n(p1),base,elem,n(act0),n(act1),n(dps0),n(dps1)])
    return {
      "schema_version":"0.1-draft","project":"Game-2D-Side-Scrolling","status":"Dự thảo hệ số, chờ duyệt. Kiểm toán số học, không mô phỏng trận.",
      "activation":{"approved_defaults_unchanged":True,"master_v1_1_base_defaults_zero":True,"enable_only_for_candidate_tests_until_approved":True},
      "sources":["Ho_so_game_vo_hiep_Chibi_2D_v0.15.docx","Combat_Stats_Master_v1.1.json","Chibi_Basic_Attacks_v0.2.json","Chibi_Active_Attacks_v0.1.json","Chibi_Support_Skills_v0.1.json","Chibi_Potential_Presets_v0.1.json"],
      "element_order":list(ALL),"school_map":SCHOOL,"generates":GENERATES,"overcomes":OVERCOMES,
      "base_favorable_bonus_pp":BONUS,"base_unfavorable_penalty_pp":PENALTY,"sinh_bonus_pp":SYNERGY,
      "base_multiplier_matrix":matrix,
      "rules":{
        "f13":"Favorable M=1+max(0,15+source_element_amp-target_element_resist)/100; unfavorable M=0.90; else 1. Apply exactly once. Amp/resist are pp; no extra cap on stored stat; no inversion or neutral bonus. No gear values defined yet.",
        "direct":"F02 hit then F03 crit then F04 raw*M then F05 defense then F06 max(0,1+(damage_amp+sinh-damage_reduction)/100), F07 block/round/shield/HP. Every hit per target. No stat mutation, no min hit/damage. Recompute target resist and sinh at impact; don't change existing attack snapshots.",
        "team":"Actual living active roster members 1..5, same combat side, distinct IDs; each receiver gains +5pp if at least one living member of generating element exists. No distance/position/CC gate. No self/double/chain amplification, identical donors do not stack. Unused cards, dead, summons and spectators excluded. Compute from current living roster per effect event. Same element doesn't generate. Full five each receive +5pp if alive. Source must be alive and eligible to receive sinh at application.",
        "neutral_pve":"Explicit none has no khac/sinh; ordinary enemies default none unless authored. Elemental enemies use F13; sinh enabled symmetrically only on declared actual roster groups 1..5, never undeclared summons; group flags visible. PvP/player parties use same rules, no ownership distinction.",
        "heal_shield":"F10 add +5pp to source's heal_amp or shield_amp if it receives sinh, not target-based and no extra M_element. Only existing qualifying skills; no new healing. HoT snapshots at apply, healing reserve checks at activation per Support v0.1. Shield reserve = existing percent of created shield, no second sinh multiplier. No boost to maxHP, defense, evasion, CC, speed, durations, cooldown, target count, damage-reflection.",
        "dot":"F11 multiply raw total by F13 once when layer is applied, then factor max(0,1+(dot_amp+sinh-dot_res)/100); each source+cast+target first eligible hit only per support v0.1, can apply if hit but direct damage=0. Snapshot M/sinh and base/resistance at apply; refresh preserves snapshot and phase; boosted schedule reuses snapshot and boost_pct, no new F13/sinh; ticks never recalc element/crit/def/evade/resist. New layers use new snapshot. Source death doesn't erase existing layer.",
        "other":"No change to ordinary potential/level/tier, forced hit, immunity, cleanse, reflect F08 or flat HP changes. No extra LC score for temporary aura/counter; roster composition preview separate. AI targeting unmodified until C06; no automatic counter-target override.",
      },
      "composition_distribution_full_team":{str(k):distribution[k] for k in range(6)},
      "composition_examples":examples,"normalized_fixture":"100 raw, 30 defense, all hit, no crit/gear/skill or other effects. Average each attacker x each target, not victory probability.",
      "anchor_columns":["level","attacker","defender","relation","hit_pct","normal_neutral","normal_element","active_expected_neutral","active_expected_element","direct_reference_dps_neutral","direct_reference_dps_element"],
      "anchor_branch_pairs":records,"reference_transition_cases":transitions,
      "validation":{
        "element_matrix_cells":pair_checks,"ordered_player_rosters":roster_count,"alive_mask_cases":mask_checks,"neutral_mask_cases":neutral_checks,"five_member_compositions":len(comps),"directed_composition_matchups":len(comps)**2,
        "boundary_arithmetic_cases":boundary,"support_arithmetic_cases":support_checks,"explicit_transition_fixtures":len(transitions),"ordered_branch_level_pairs":branch_count,"neutral_anchor_regressions":regress,"zero_direct_reference_dps_counts_by_relation":dict(zeros),
        "zero_normal_hit_counts_by_relation":dict(ordinary_zero),"max_absolute_relative_direct_change_pct":n(max_relative*100),"max_change_case":max_case,"normalized_composition_min":n(comp_min),"normalized_composition_max":n(comp_max),
        "note":"Check arithmetic/invariants only. No action scheduler, range/movement, RNG simulation, live target selection or victory. Gear values, balance, A.I. and team makeup remain to approve."
      }}
def main():
    p=argparse.ArgumentParser();p.add_argument("--data-dir",type=Path,required=True);p.add_argument("--write",action="store_true");args=p.parse_args()
    v=generate(args.data_dir)
    # Convert tuples to arrays before deterministic comparison.
    encoded=json.dumps(v,ensure_ascii=False,separators=(",",":"))
    f=args.data_dir/"Chibi_Five_Elements_v0.1.json"
    if args.write:f.write_text(encoded+"\n",encoding="utf-8")
    else:assert load(f)==json.loads(encoded),"Fixture mismatch"
    print(json.dumps(v["validation"],ensure_ascii=False,indent=2))
    print("Đội hình có số người hưởng tương sinh:",v["composition_distribution_full_team"])
    print("Ví dụ:",[(e["name"],e["a_to_b"],e["b_to_a"]) for e in v["composition_examples"]])
if __name__=="__main__":main()
