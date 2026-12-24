#!/usr/bin/env python3
"""Generate or verify optional Chibi potential presets. Arithmetic only, not runtime combat.
Usage from repository root:
  python tools/validate_potential_presets.py --data-dir data/combat
  python tools/validate_potential_presets.py --data-dir data/combat --write
"""
import argparse
import json
from fractions import Fraction as F
from pathlib import Path

ORDER = ["vitality","external_attack","internal_attack","external_defense","internal_defense","evasion","accuracy"]
LEVELS = [1,30,60,90,120,150]
# 7-point order above. Sum 100. Inactive attack intentionally zero, not a restriction.
PROFILES = {
 "tl_con": ([34,29,0,10,10,7,10], "Bảo hộ tuyến trước; HP giữ mạng, ngoại công góp vào khiên."),
 "tl_quyen": ([36,0,26,11,11,6,10], "Chống chịu; đầu tư sinh khí và hai phòng, vẫn có nội công."),
 "cb_bong": ([27,36,0,9,9,8,11], "Cận chiến thiên công, tốc đánh từ bổ trợ; chính xác giữ nhịp."),
 "cb_chuong": ([24,0,41,8,8,8,11], "Tấn công xa, nội công cao cộng hưởng với Cửu Dương khi an toàn."),
 "vd_kiem": ([26,32,0,9,9,13,11], "Cận chiến né tránh; thân pháp cao nhất trong 10 khuyến nghị."),
 "vd_khi": ([33,0,30,10,10,7,10], "Đánh xa, sinh tồn trước công kích; không giả định đứng hàng trước."),
 "nm_kiem": ([26,37,0,8,8,9,12], "Kiếm xa; công và chính xác, giải hiệu ứng thay vì hồi máu."),
 "nm_chuong": ([34,0,33,8,8,7,10], "Nội công góp vào hồi máu, sinh khí giúp người trị liệu sống."),
 "nd_dao": ([30,33,0,9,9,8,11], "Cận chiến duy trì độc; công, máu, chính xác để tích lớp."),
 "nd_chuong": ([25,0,38,8,8,9,12], "Độc nhiều mục tiêu; nội công và chính xác để lưu độc."),
}

def load(p): return json.loads(p.read_text(encoding="utf-8"))
def q(x): return F(str(x))
def rh(x):return int(max(F(0),x)+F(1,2))
def rounded(x):return float(round(x,4))
def sc(L):return F(L+499,500)
def budget(L):return 100+6*(L-1)
def tier(b,L):return next(t for t in reversed(b["tiers"]) if t["min_level"]<=L)
def valid(L,v,unused):
    return (isinstance(L,int) and not isinstance(L,bool) and 1<=L<=150 and len(v)==7
        and all(type(n)==int and n>=0 for n in v) and type(unused)==int and unused>=0
        and sum(v)+unused==budget(L))
def schedule(w):
    assert sum(w)==100 and len(w)==7 and min(w)>=0
    p=w.copy();out=[p.copy()]
    for L in range(2,151):
        for _ in range(6):
            k=max(range(7),key=lambda j: (w[j]*(sum(p)+1)-100*p[j],-j))
            p[k]+=1
        out.append(p.copy())
    return out
def hit(a,d,ev_bonus=F(0)):return max(F(0),min(F(100),100+a[6]-d[5]-ev_bonus))
def atk(a,b):return a[1] if b["damage_type"]=="external" else a[2]
def defense(d,b):return d[3] if b["damage_type"]=="external" else d[4]
def single_events(t):
    """Identical 1-target fallback semantics as validate_active_attacks.py."""
    ev=[]
    for e in t["events"]:
        m=e["mode"]
        if m in ("main","first_on_line","area","line_out","line_return"):c=e["coef"]
        elif m in ("rear","between"):c=e["fallback_coef"]
        elif m in ("chain","fan"):c=min(e["fallback_cap"],e.get("cap",1)*e["fallback_per_missing"])
        elif m=="new_ring":continue
        else:raise ValueError(m)
        if c>0:ev.append((c,e.get("pierce_attack_pct",0),e.get("pierce_cap_def_pct",0)))
    return ev
def direct(A,D,L,c,pr=0,pc=0):
    return rh(F(A)*c*sc(L)/100-D+min(F(A*pr,100),F(D*pc,100)))
def metrics(a,d,b,L,st, *, ev_bonus=F(0)):
    A=atk(a,b);D=defense(d,b);p=hit(a,d,ev_bonus)/100
    normal=direct(A,D,L,100)
    t=tier(b,L);es=single_events(t)
    unconditional=[direct(A,D,L,*e) for e in es]
    # VD Kiếm from tier 3: third hit only if >=1 of first two hits succeeded.
    if b["id"]=="vd_kiem" and t["tier"]>=3:
        assert len(es)==3
        expected=sum(x*(p if i<2 else p*(1-(1-p)**2)) for i,x in enumerate(unconditional))
    else:expected=sum(unconditional)*p
    return {"hit_pct":rounded(p*100),"normal_hit":normal,
      "normal_expected":rounded(normal*p),"active_if_all_hit":sum(unconditional),
      "active_expected":rounded(expected),
      "direct_reference_dps":rounded((9*normal*p+expected)/12)}
def scale_value(t,k,L):return q(t.get(k,0))*sc(L)
def hp_amount(t,L,hp,A,hkey,akey):return rh((hp*q(t.get(hkey,0))+A*q(t.get(akey,0)))*sc(L)/100)
def support_values(b,a,L,ref):
    t=tier(b,L);A=atk(a,b);hp=10*a[0];hpr=ref[0]*10;kind=b["id"];v=lambda k:scale_value(t,k,L)
    if kind=="tl_con":
        return {"self_shield":hp_amount(t,L,hp,A,"target_hp_pct","caster_atk_pct"),
                "neutral_ally_shield":hp_amount(t,L,hpr,A,"target_hp_pct","caster_atk_pct"),"target_cap":t["target_cap"]}
    if kind=="tl_quyen":return {"base_reduce_pp":rounded(v("base_reduce_pp")),"guard_reduce_pp":rounded(min(F(60),v("base_reduce_pp")+v("guard_reduce_pp")))}
    if kind=="cb_bong":return {"base_speed_pp":rounded(v("base_speed_pp")),"flow_speed_pp":rounded(min(F(35),v("base_speed_pp")+v("flow_speed_pp")))}
    if kind=="cb_chuong":return {"safe_attack":rounded(A*(1+min(F(30),v("base_inner_buff_pct"))/100)),"full_attack":rounded(A*(1+min(F(30),v("base_inner_buff_pct")+v("full_inner_extra_pct"))/100))}
    if kind=="vd_kiem":return {"base_evasion_pp":rounded(v("base_evasion_pp")),"peak_skill_evasion_pp":rounded(min(F(45),v("base_evasion_pp")+v("flow_evasion_pp")+v("low_evasion_pp")))}
    if kind=="vd_khi":return {"base_skill_reduce_pp":rounded(v("base_skill_reduce_pp")),"flow_skill_reduce_pp":rounded(min(F(55),v("base_skill_reduce_pp")+v("flow_reduce_pp")))}
    if kind=="nm_kiem":return {"max_clear_instances":t["target_cap"]*t["remove_per_target"]+t["extra_remove"],"same_kind_resist_pp":rounded(v("same_kind_resist_pp"))}
    if kind=="nm_chuong":return {"self_heal_capacity":hp_amount(t,L,hp,A,"target_hp_pct","caster_atk_pct"),"neutral_ally_heal_capacity":hp_amount(t,L,hpr,A,"target_hp_pct","caster_atk_pct"),"neutral_ally_hot_capacity":hp_amount(t,L,hpr,A,"hot_hp_pct","hot_atk_pct"),"target_cap":t["target_cap"]}
    if kind.startswith("nd_"):
        total=rh(A*v("per_tick_atk_pct")*t["duration_s"]/100)
        return {"poison_total_per_layer_unresisted":total,"poison_duration_s":t["duration_s"],"stack_cap":t["stack_cap"],"target_cap":t["target_cap"],"resist_pp":rounded(v("poison_resist_pp"))}
    raise ValueError(kind)
def neutral(L,kind):
    B=budget(L);A=34*B//100;D=10*B//100;E=8*B//100
    return [B-A-2*D-2*E,A if kind=="external" else 0,A if kind=="internal" else 0,D,D,E,E]
def generate(root):
    master=load(root/"Combat_Stats_Master_v1.1.json")["chibi_profile"]["parameters"]
    assert (master["initial_potential_budget"],master["free_potential_per_level"],master["automatic_potential_per_level"],master["hp_per_vitality"],master["accuracy_base_percent"],master["forced_min_damage"])==(100,6,0,10,100,0)
    basic={x["id"]:x for x in load(root/"Chibi_Basic_Attacks_v0.2.json")["attacks"]}
    active_source=load(root/"Chibi_Active_Attacks_v0.1.json"); active={x["id"]:x for x in active_source["branches"]}
    active_ref={(x["branch_id"],x["level"]):x for x in active_source["benchmarks"]}
    support={x["id"]:x for x in load(root/"Chibi_Support_Skills_v0.1.json")["branches"]}
    assert list(PROFILES)==list(basic)==list(active)==list(support)
    assert basic["vd_khi"]["range_type"]==active["vd_khi"]["range_type"]=="ranged"
    ids=list(PROFILES);tables={k:schedule(PROFILES[k][0]) for k in ids}
    profiles=[];anchors=[];max_dev=F(0);neutral_checks=0;transitions=0;stress=0;pair_count=0;minp=100;min_dps=None;min_peak=100
    maxp=0;zero_pairs=0;perlevel=[];pairs=[]
    for k in ids:
        b=active[k];w,why=PROFILES[k];v=tables[k];inactive=2 if b["damage_type"]=="external" else 1
        assert b["damage_type"]==basic[k]["damage_type"]==support[k]["damage_type"]
        for L,p in enumerate(v,1):
            assert valid(L,p,0) and p[inactive]==0 and p[0]>0 and atk(p,b)>0
            max_dev=max(max_dev,*(abs(F(n)-F(budget(L)*w_i,100)) for n,w_i in zip(p,w)))
            if L>1:
                delta=[x-y for x,y in zip(p,v[L-2])]
                assert min(delta)>=0 and sum(delta)==6
                transitions+=1
            if L in LEVELS:
                ref=neutral(L,b["damage_type"])
                m=metrics(p,ref,b,L,support[k])
                benchmark=active_ref[k,L]
                r=metrics(ref,ref,b,L,support[k])
                assert r["normal_hit"]==benchmark["normal_hit"] and r["active_if_all_hit"]==benchmark["skill_1"]
                assert abs(r["direct_reference_dps"]-benchmark["cycle_dps_1"])<=0.000051
                neutral_checks+=1
                anchors.append({"id":k,"level":L,"points":p,"hp":10*p[0],"active_attack":atk(p,b),"accuracy_total_pct":100+p[6],"against_neutral":m,"support_isolated":support_values(support[k],p,L,ref)})
        profiles.append({"id":k,"name":b["branch"],"element":b["element"],"damage_type":b["damage_type"],"basic_range":b["basic_range"],"skill_range":b["range_type"],"reason_vi":why,"weights":w,"levels_1_to_150":v})
    assert max_dev<1
    for L in range(1,151):
        localmin=100;localmax=0;localzero=0;localpeak=100
        for i in ids:
            for j in ids:
                a=tables[i][L-1];d=tables[j][L-1];b=active[i]
                m=metrics(a,d,b,L,support[i]);p=m["hit_pct"];dp=m["direct_reference_dps"]
                assert 0<=p<=100 and m["normal_hit"]>=0 and dp>=0
                ev=F(0)
                if j=="vd_kiem":
                    t=tier(support[j],L);ev=min(F(45),sum(scale_value(t,k,L) for k in ("base_evasion_pp","flow_evasion_pp","low_evasion_pp")))
                peak=rounded(hit(a,d,ev))
                # This peak includes conditional evasion rating only, not guaranteed miss charge.
                localpeak=min(localpeak,peak);localmin=min(localmin,p);localmax=max(localmax,p)
                min_dps=dp if min_dps is None else min(min_dps,dp)
                if dp==0:localzero+=1
                pair_count+=1
                if L in LEVELS:pairs.append([L,i,j,p,m["normal_hit"],m["active_expected"],dp,peak])
        minp=min(minp,localmin);maxp=max(maxp,localmax);min_peak=min(min_peak,localpeak);zero_pairs+=localzero
        perlevel.append([L,localmin,localmax,localpeak,localzero])
    # Stress fixtures: no arbitrary caps, 7 axes valid, allow an inactive attack and unspent points.
    examples=[]
    for L in LEVELS:
        B=budget(L)
        for i in ids:
            b=active[i];Aidx=1 if b["damage_type"]=="external" else 2;Didx=3 if Aidx==1 else 4
            a=tables[i][L-1]
            def full(idx):
                v=[0]*7;v[0]=1;v[idx]+=B-1;return v
            # 1 SK for HP; remaining points into one axis; all 7 allowed.
            for k in range(7):
                v=full(k);assert valid(L,v,0)
                m1=metrics(a,v,b,L,support[i]);m2=metrics(v,a,b,L,support[i])
                assert 0<=m1["hit_pct"]<=100 and 0<=m2["hit_pct"]<=100
                assert m1["normal_hit"]>=0 and m2["normal_hit"]>=0
                if k==Didx and B-1>=F(atk(a,b))*sc(L):assert m1["normal_hit"]==0
                if k==5 and B-1>=100+a[6]:assert m1["hit_pct"]==0 and m1["active_expected"]==0
                if k==6:assert m2["hit_pct"]==100
                if k!=Aidx:assert m2["normal_hit"]==0 and m2["active_expected"]==0
                stress+=1
            assert valid(L,[0]*7,B) and valid(L,[1,0,0,0,0,0,0],B-1)
            assert not valid(L,a,1) and not valid(L,[-1]+a[1:],1) and not valid(L,[1.0,0,0,0,0,0,0],B-1)
    # Named reproducible stress samples with exact inputs.
    L=150;b=active["cb_chuong"];a=tables["cb_chuong"][149];B=budget(L)
    for label,tar in [("max_internal_defense",[1,0,0,0,B-1,0,0]),("max_evasion",[1,0,0,0,0,B-1,0]),("max_hp",[B,0,0,0,0,0,0])]:
        examples.append({"label":label,"level":L,"attacker":"cb_chuong","attacker_points":a,"defender_points":tar,"metrics":metrics(a,tar,b,L,support["cb_chuong"])})
    return {"schema_version":"0.1-draft","project":"Game-2D-Side-Scrolling","status":"Khuyến nghị tự nguyện; đã kiểm số học, chưa cân bằng thực chiến.",
            "sources":["Combat_Stats_Master_v1.1.json","Chibi_Basic_Attacks_v0.2.json","Chibi_Active_Attacks_v0.1.json","Chibi_Support_Skills_v0.1.json","He_thong_suc_manh_nhan_vat_chinh_v0.2.docx"],
            "attribute_order":ORDER,"level_formula":"100+6*(L-1)","level_growth_rule":"Start with weights at L1; for each of six points select max(weight[j]*(sum(points)+1)-100*points[j]); ties use attribute_order. No points assigned automatically in game.",
            "rules":{"optional":True,"automatic_allocation":False,"leave_unspent":True,"inactive_attack_allowed":True,"min_hp_to_battle":1,"preset_does_not_reset_existing_allocation":True,"apply_only_after_player_confirmation":True,"apply_exact_if_all_current_points_le_recommendation":True,"otherwise_preview_manual_or_respec":"No silent respec; cost/time not defined here."},
            "profiles":profiles,"benchmark_definition":"Stationary same-level 1-target, no movement, gear, crit, elements, support in direct damage; normal and skill expected at F02 hit chance, 9 normal + 1 active each 12s is a comparison fixture, not combat DPS. WD Kiếm T3+ hit 3 conditional; defense pierce included. Support values isolated; peak hit column includes only VD Kiếm possible bonus evasion rating, not charge or other state.",
            "six_tier_benchmarks":anchors,
            "pair_columns":["level","attacker","defender","hit_pct","normal_hit","active_expected","direct_reference_dps","hit_pct_at_defender_peak_evasion_rating"],
            "six_tier_ordered_pairs":pairs,
            "all_level_summary_columns":["level","min_hit_pct","max_hit_pct","min_hit_pct_peak_evasion_rating","zero_direct_dps_pairs"],
            "all_level_summary":perlevel,"stress_examples":examples,
            "validation":{"allocation_rows":1500,"neutral_reference_crosschecks":neutral_checks,"adjacent_level_checks":transitions,"ordered_pair_checks":pair_count,"anchor_ordered_pair_rows":len(pairs),"stress_cases":stress,"stress_directional_metrics":stress*2,"max_deviation_points":rounded(max_dev),"min_base_hit_pct":minp,"max_base_hit_pct":maxp,"min_peak_evasion_hit_pct":min_peak,"zero_direct_dps_pairs":zero_pairs,"min_reference_direct_dps":min_dps,"note":"Counts do not imply full balance; no action scheduler, no team/element/gear/conditional support simulation."}}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--data-dir",type=Path,required=True);ap.add_argument("--write",action="store_true");args=ap.parse_args()
    actual=generate(args.data_dir);p=args.data_dir/"Chibi_Potential_Presets_v0.1.json"
    if args.write:p.write_text(json.dumps(actual,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    else:assert load(p)==actual,"Generated fixture differs from saved data"
    print(json.dumps(actual["validation"],ensure_ascii=False,indent=2))
if __name__=="__main__":main()
