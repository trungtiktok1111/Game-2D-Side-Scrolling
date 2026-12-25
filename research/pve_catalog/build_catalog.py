"""Build and validate PvE catalog in one deterministic pass. No PvP simulations."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
# Stat order: vitality, external attack, internal attack, external defense,
# internal defense, evasion, accuracy. Coefficients are percent of B_main.
# The attack column is mapped to the declared damage type exactly once.
ROLES={
    "vanguard":dict(rank="normal",range_u=1.2,interval_ms=1400,pct=[35,29,0,11,8,5,8],target="nearest"),
    "skirmisher":dict(rank="normal",range_u=1.5,interval_ms=1300,pct=[28,34,0,8,8,9,9],target="nearest"),
    "ranged":dict(rank="normal",range_u=7.0,interval_ms=1600,pct=[23,33,0,7,8,6,11],target="nearest"),
    "elite":dict(rank="elite",range_u=1.8,interval_ms=1500,pct=[85,38,0,13,13,7,12],target="nearest"),
    "boss":dict(rank="boss",range_u=2.0,interval_ms=1600,pct=[210,46,0,16,16,6,15],target="nearest"),
}
# Each band has three normal foes, one elite, one boss. IDs are stable.
# tuple name, element, damage type
BANDS=[
 (1,29,[
 ("Sơn Lâm Tiểu Hổ","wood","external"),
 ("Hắc Phong Tiểu Tặc","fire","external"),
 ("Thanh Trúc Yêu Hồ","water","internal"),
 ("Thiết Tí Sơn Tặc","metal","external"),
 ("Trấn Cốc Hùng Vương","earth","external")]),
 (30,59,[
 ("Hoàng Sa Thạch Vệ","earth","external"),
 ("Hỏa Vũ Đao Khách","fire","external"),
 ("Bích Xà Ẩn Sĩ","wood","internal"),
 ("Hàn Uyên Thủy Sứ","water","internal"),
 ("Kim Sa Đao Vương","metal","external")]),
 (60,89,[
 ("Hàn Nham Lang Vệ","water","external"),
 ("Xích Diệm Du Hiệp","fire","external"),
 ("Thiên Mộc Linh Sứ","wood","internal"),
 ("Kim Giáp Hộ Vệ","metal","external"),
 ("Huyền Nham Thạch Quân","earth","internal")]),
 (90,119,[
 ("Tử Kim Hổ Vệ","metal","external"),
 ("U Cốc Độc Khách","wood","external"),
 ("Bạch Lãng Linh Sứ","water","internal"),
 ("Liệt Dương Hỏa Sứ","fire","internal"),
 ("Huyền Thổ Ma Tướng","earth","external")]),
 (120,149,[
 ("Thiết Vân Kiếm Vệ","metal","external"),
 ("Huyền Sa Kỵ Vệ","earth","external"),
 ("Hàn Quang Huyền Sứ","water","internal"),
 ("Cửu Diệp Độc Sứ","wood","internal"),
 ("Thiên Hỏa Ma Quân","fire","internal")]),
 (150,150,[
 ("Kim Quang Thiên Vệ","metal","external"),
 ("Xích Phong Hỏa Vệ","fire","external"),
 ("Bích Lạc Thủy Sứ","water","internal"),
 ("Huyền Nham Hộ Pháp","earth","external"),
 ("U Mộc Linh Tôn","wood","internal")]),
]
# Skills are data contracts for future PvE adapter (not simulator's player skills).
# Attack ratios in %, no raw absolute damage; apply common defense/hit/element pipeline.
# Telegraph is animation/cast time for automatic combat, not a manual dodge prompt.
BOSS=[
 ("Hùng Sơn Chấn Địa","Nham Cương Hộ Thể","front_arc","guard"),
 ("Kim Sa Liệt Trảm","Hoành Sa Đoạt Ảnh","line","attack"),
 ("Huyền Nham Thiên Chấn","Vạn Thạch Quy Nguyên","front_arc","guard"),
 ("Địa Mạch Phá Không","Trấn Nhạc Liên Hoàn","line","attack"),
 ("Thiên Hỏa Phần Vân","Liệt Diệm Lưu Quang","front_arc","dot"),
 ("U Mộc Tỏa Linh","Bách Diệp Tàn Hương","line","dot"),
]
ELITE=["Cương Phong Liệt Thức","Hàn Triều Phá Vân","Kim Giáp Chấn Sơn",
       "Liệt Nhật Xung Thiên","Cửu Diệp Xuyên Phong","Huyền Nham Chấn Hộ"]
ELEMENTS={"metal","wood","water","fire","earth"}
ROSTER=list(ROLES)

def attack_skill(name, shape, coef, cd, telegraph, cap, reach):
    return dict(name=name,kind="attack",shape=shape,coefficient_pct=coef,
                cooldown_ms=cd,windup_ms=telegraph,target_cap=cap,range_u=reach,
                first_ready_ms=cd,hit_count=1,damage_type="inherit",interrupt_on_death=True)

def secondary(name, effect, reach):
    if effect=="attack":
        return attack_skill(name,"front_arc",120,18000,1200,2,reach)
    if effect=="guard":
        return dict(name=name,kind="self_guard",damage_reduction_pp=15,
                    duration_ms=3000,cooldown_ms=18000,first_ready_ms=18000,
                    windup_ms=1000,target_cap=1,stack="refresh_same_source",
                    interrupt_on_death=True,expires_on_death=True)
    # Same hit/defense/element pipeline for opening damage; effect-specific
    # resistance on non-stacking DOT only, not fixed HP loss or guaranteed hit.
    return dict(name=name,kind="attack_dot",shape="front_arc",coefficient_pct=80,
                dot_total_coefficient_pct=60,dot_ticks=3,dot_interval_ms=1000,
                dot_type="burn" if "Diệm" in name else "poison",
                cooldown_ms=18000,first_ready_ms=18000,windup_ms=1200,
                target_cap=2,range_u=reach,damage_type="inherit",stack="refresh_same_source",
                requires_successful_hit=True,interrupt_on_death=True)

def round_half_up_pct(b,p):
    return (b*p+50)//100

def points(role,damage,level):
    b=100+10*(level-1)
    v=[round_half_up_pct(b,p) for p in ROLES[role]["pct"]]
    if damage=="internal":
        v[1],v[2]=v[2],v[1]
    return v

def build():
    enemy=[];samples=[];rows=0;seen=set()
    for n,(lo,hi,entities) in enumerate(BANDS,1):
        assert set(x[1] for x in entities)==ELEMENTS
        for pos,(name,element,damage) in enumerate(entities):
            role=ROSTER[pos];r=ROLES[role]
            uid=f"pve_{n:02d}_{role}"
            assert uid not in seen;seen.add(uid)
            reach=r["range_u"]
            # Ranged internal elite/boss uses fixed range; declared in catalog,
            # not dynamically changed by player party power.
            if damage=="internal" and role in ("elite","boss"):reach=6.0
            skills=[]
            if role=="elite":
                skills=[attack_skill(ELITE[n-1],"front_arc",130,15000,1000,2,reach+1)]
            if role=="boss":
                a,b,shape,effect=BOSS[n-1]
                skills=[attack_skill(a,shape,150,14000,1400,3,reach+1),secondary(b,effect,reach+1)]
            rec=dict(id=uid,name=name,level_min=lo,level_max=hi,
                     role=role,rank=r["rank"],element=element,damage_type=damage,
                     movement_speed_u_per_s=3.0,
                     basic=dict(range_u=reach,coefficient_pct=100,interval_ms=r["interval_ms"],
                                windup_ms=350,damage_type="inherit",target="nearest",target_cap=1),
                     skills=skills,stat_reference="main_budget_x_role_pct",
                     loot_profile="pending_economy",scaling="fixed_spawn_level")
            prev=None
            for l in range(lo,hi+1):
                p=points(role,damage,l)
                assert p[0]>0 and p[1 if damage=="external" else 2]>0
                assert p[2 if damage=="external" else 1]==0
                assert prev is None or all(a>=b for a,b in zip(p,prev))
                assert 100+p[6]>=100
                rows+=1;prev=p
            for skill in skills:
                assert skill["first_ready_ms"]>=skill["cooldown_ms"]>skill["windup_ms"]>0
                assert 1<=skill["target_cap"]<=3
            enemy.append(rec)
            p=points(role,damage,lo)
            samples.append(dict(id=uid,level=lo,points=p,hp=10*p[0],accuracy_pct=100+p[6]))
    assert len(enemy)==30 and rows==750 and len(seen)==30
    for l in range(1,151):
        es=[x for x in enemy if x["level_min"]<=l<=x["level_max"]]
        assert len(es)==5
        assert sorted(x["rank"] for x in es)==["boss","elite","normal","normal","normal"]
        assert points("boss","external",l)[0]>points("elite","external",l)[0]>points("vanguard","external",l)[0]
    data=dict(schema_version="0.1",status="design_reference_not_runtime",
              production_approved=False,
              power_reference=dict(commit="c59ac207ff0716aab9ab6ee600edbc2d977b9407",
                   run_id=51698197451,component_pass=False,main_budget="100+10*(level-1)",
                   hp_per_vitality=10,accuracy_base_pct=100),
              attribute_order=["sinh_khi","ngoai_cong","noi_cong","ngoai_phong","noi_phong","than_phap","chinh_xac"],
              stat_formula="floor((main_budget*role_pct+50)/100); map attack to damage_type; HP=10*vitality; accuracy=100+accuracy_points",
              roles=ROLES,enemy_catalog=enemy,reference_snapshots=samples,
              encounter_rules=dict(max_enemies_per_wave=5,deadline_ms=180000,between_wave_ms=1000,
                fixed_spawn_level=True,auto_combat=True,manual_dodge=False,forced_min_damage=0,
                enemy_immunity_override=False,rez=False,heal_between_waves=False,loot_pending=True),
              validation=dict(catalog_entries=len(enemy),level_role_cases=rows,levels=150,
                role_counts={"normal":18,"elite":6,"boss":6},combat_simulated=False))
    return data
if __name__=="__main__":
    d=build()
    (HERE/"monster_catalog_v0.1.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(d["validation"],ensure_ascii=False))
