#!/usr/bin/env python3
"""Deterministic decision/geometry/timer fixtures for Chibi AI v0.1.
Not a full combat simulator: no HP damage engine, projectile trajectories, RNG or live UI.
Usage: python tools/validate_combat_ai.py --data-dir data/combat [--write]
"""
import argparse,json
from fractions import Fraction as F
from itertools import product,permutations
from pathlib import Path

LEVELS=(1,30,60,90,120,150)
GAP=F(1)
SPEED=F(3)
MOVE_STEP_MS=50
LOCK=1200
CD=12000
PVP_LIMIT=90000
PVE_LIMIT=180000

def q(x):return F(str(x))
def n(x):return float(round(x,6))
def load(p):return json.loads(p.read_text(encoding="utf-8"))
def live(a):return a.get("alive",True) and a.get("active",True) and a.get("hp",100)>0
def distance(a,b):return abs(q(a["x"])-q(b["x"]))
def valid_enemy(a,b):return live(b) and live(a) and a["side"]!=b["side"] and a["id"]!=b["id"] and b.get("targetable",True)
def enemies(a,roster):return [b for b in roster if valid_enemy(a,b)]
def in_range(a,b,r):return distance(a,b)<=q(r)
def nearest(a,ls):return min(ls,key=lambda b:(distance(a,b),b["id"]),default=None)
def basic_target(a,roster,r,blocked=False):
    es=enemies(a,roster);held=next((b for b in es if b["id"]==a.get("held")),None)
    # A held target that cannot be reached due to a nearer enemy body after 500ms
    # is invalid for approach, only when nearer enemy is currently in basic range.
    if held and blocked and not in_range(a,held,r):
        reachable=[b for b in es if in_range(a,b,r)]
        if reachable:return nearest(a,reachable)
    return held or nearest(a,es)
def active_target(a,roster,branch,level):
    es=[b for b in enemies(a,roster) if in_range(a,b,branch["range_u"])]
    if not es:return None
    k=branch["id"];tier=next(t for t in reversed(branch["tiers"]) if t["min_level"]<=level)
    if k=="nd_dao":
        pref=[b for b in es if a["id"] in b.get("poison_from",[])]
        return nearest(a,pref or es)
    if branch["range_type"]=="melee" or k=="cb_bong":return nearest(a,es)
    # Count a current-position cluster, not predicted hit/kill. Max radius from actual tier.
    radius=max((q(e.get("hop_radius_u",e.get("radius_u",0))) for e in tier["events"] if e["mode"] in ("area","new_ring","chain","fan")),default=F(0))
    if radius==0:return nearest(a,es)
    return min(es,key=lambda b:(-sum(distance(b,z)<=radius for z in es),distance(a,b),b["id"]))
def allies(a,roster):return [b for b in roster if live(b) and b["side"]==a["side"] and in_range(a,b,5)]
def pressure(b,now):
    t=b.get("last_positive_direct_ms")
    return t is not None and 0<=now-t<=2000
def hp_pct(b):return F(b.get("hp",100),b.get("max_hp",100))
def cleanse_kind(b):
    ranks={"stun":0,"root":0,"silence":0,"stagger":0,"poison":1,"slow":2,"debuff":2}
    valid=[ranks[s["kind"]] for s in b.get("statuses",[]) if s["kind"] in ranks and s.get("dispellable",True)]
    return min(valid,default=99)
def support_targets(a,roster,branch,level,now):
    if not live(a):return ()
    typ=branch["id"];mode=branch["mode"]
    if mode=="passive":return ()
    ls=allies(a,roster);tier=next(t for t in reversed(branch["tiers"]) if t["min_level"]<=level)
    cap=tier["target_cap"]
    if typ=="tl_con":
        if not any(pressure(b,now) for b in ls):return ()
        # caster first, then most recent positive direct hit, lowest HP%, ID.
        ls=sorted(ls,key=lambda b:(b["id"]!=a["id"],not pressure(b,now),-b.get("last_positive_direct_ms",-1000000) if pressure(b,now) else 0,hp_pct(b),b["id"]))
    elif typ=="nm_chuong":
        if not any(hp_pct(b)<=F(4,5) and b["hp"]<b["max_hp"] for b in ls):return ()
        ls=sorted([b for b in ls if b["hp"]<b["max_hp"]],key=lambda b:(hp_pct(b),not pressure(b,now),b["id"]))
    elif typ=="nm_kiem":
        if a.get("disable_passive",False):return ()
        ls=[b for b in ls if cleanse_kind(b)<99]
        ls=sorted(ls,key=lambda b:(cleanse_kind(b),hp_pct(b),b["id"]))
        # T1 self only; T2–4 separate self/ally quota, no reallocating unused self.
        t=tier["tier"]
        if t<=4:
            s=[b for b in ls if b["id"]==a["id"]]
            other=[b for b in ls if b["id"]!=a["id"]][:cap-1]
            ids={b["id"] for b in s+other}
            return tuple(b["id"] for b in ls if b["id"] in ids)
    else:raise ValueError(typ)
    return tuple(b["id"] for b in ls[:cap])
def support_release(a,roster,locked,kind):
    if not live(a) or a.get("stun") or a.get("stagger") or a.get("silence"):return ()
    byid={b["id"]:b for b in allies(a,roster)}
    return tuple(i for i in locked if i in byid and (kind!="nm_chuong" or byid[i]["hp"]<byid[i]["max_hp"]))
def action(a,roster,basic,active,support,level,now):
    if not live(a):return ("DEAD",None,())
    stun=a.get("stun",False) or a.get("stagger",False)
    silence=a.get("silence",False);root=a.get("root",False)
    reaction=()
    if support["mode"]=="auto_reaction" and a.get("support_ready",True) and q(a.get("cd_rate",1))>0:
        reaction=support_targets(a,roster,support,level,now)
    # reaction is independent of action lock; returned separately, not another main action.
    if stun:return ("CONTROLLED",None,reaction)
    if a.get("busy",False):return ("LOCKED",None,reaction)
    sr=bool(a.get("support_ready",True) and q(a.get("cd_rate",1))>0 and not silence)
    if support["mode"]=="auto_cast" and sr:
        targets=support_targets(a,roster,support,level,now)
        if targets:return ("SUPPORT",targets,reaction)
    if a.get("active_ready",True) and q(a.get("cd_rate",1))>0 and not silence:
        b=active_target(a,roster,active,level)
        if b:return ("ACTIVE",b["id"],reaction)
    b=basic_target(a,roster,basic["range_u"],a.get("blocked_500ms",False))
    if b and in_range(a,b,basic["range_u"]):
        if a.get("basic_ready",True) and q(a.get("attack_rate",1))>0:return ("BASIC",b["id"],reaction)
        return ("WAIT",b["id"],reaction)
    if b and not root and q(a.get("move_rate",1))>0:return ("APPROACH",b["id"],reaction)
    return ("WAIT",b["id"] if b else None,reaction)
def step_amount(a,b,range_u,ms=50):
    # No autonomous backstep; movement target distance is basic range, not max skill range.
    if not live(a) or not b or a.get("root") or a.get("stun") or a.get("stagger") or a.get("busy"):return F(0)
    return min(max(F(0),distance(a,b)-q(range_u)),SPEED*max(F(0),q(a.get("move_rate",1)))*ms/1000)
def motion(left,right,dl,dr):
    """Simultaneous approach, fixed enemy ordering A<=B, allies may overlap.
    Inputs are positions and nonnegative toward-opponent displacements.
    """
    l=list(map(q,left));r=list(map(q,right));dl=list(map(q,dl));dr=list(map(q,dr))
    assert len(l)==len(dl) and len(r)==len(dr) and min(dl+dr)>=0
    lf=max(l);rf=min(r);space=rf-lf-GAP
    assert space>=0
    ld=[x+d for x,d in zip(l,dl)];rd=[x-d for x,d in zip(r,dr)]
    al=max(ld)-lf;br=rf-min(rd)
    if al+br>space:
        la=space*al/(al+br);rb=space*br/(al+br)
        ld=[min(x,lf+la) for x in ld];rd=[max(x,rf-rb) for x in rd]
    assert min(rd)-max(ld)>=GAP
    return ld,rd
def legal_emit(a,b,r,kind="basic",released=False):
    # Range is required at start and release, but locked projectile after release does not retest it.
    if not b or not live(b) or not b.get("targetable",True) or b["side"]==a["side"]:return False
    if released:return True
    if not live(a) or a.get("stun") or a.get("stagger"):return False
    if kind=="active" and a.get("silence"):return False
    return in_range(a,b,r)
def timer(remaining,ms,rate):return max(F(0),q(remaining)-ms*max(F(0),q(rate)))
def canceled(kind,status):
    if status in ("death","stun","stagger"):return True
    return kind in ("active","support") and status=="silence"
def surviving_emissions(tier,cut_ms):
    """Committed roots at or before interruption. Dependent emissions use committed parents.
    This is graph eligibility, not flight timing. Equal-time release phase precedes impacts.
    """
    committed=[]
    outgoing=[]
    for e in tier["events"]:
        if e["mode"]=="line_return":
            ok=outgoing[e["paired_out"]]
        elif e.get("after")=="all_returns":
            ok=bool(outgoing) and all(outgoing)
        elif e.get("after")=="prev_arrival":
            ok=bool(committed) and committed[-1]
        else:ok=q(e["time_s"])*1000<=cut_ms
        if e["mode"]=="line_out":outgoing.append(ok)
        committed.append(ok)
    return tuple(e["id"] for e,ok in zip(tier["events"],committed) if ok)
def terminal(mode,left_alive,right_alive,elapsed,final_wave=True):
    assert mode in ("pve","pvp")
    if not left_alive and not right_alive:return "DRAW" if mode=="pvp" else "LOSS"
    if not left_alive:return "LOSS"
    if not right_alive:
        if mode=="pvp" or final_wave:return "WIN"
        return "NEXT_WAVE" if elapsed<PVE_LIMIT else "LOSS"
    if elapsed>=(PVP_LIMIT if mode=="pvp" else PVE_LIMIT):return "DRAW" if mode=="pvp" else "LOSS"
    return "RUNNING"
def unit(id,side,x,**kw):
    return {"id":id,"side":side,"x":x,"hp":100,"max_hp":100,**kw}

def generate(root):
    B=load(root/"Chibi_Basic_Attacks_v0.2.json")["attacks"]
    A=load(root/"Chibi_Active_Attacks_v0.1.json")["branches"]
    S=load(root/"Chibi_Support_Skills_v0.1.json")["branches"]
    assert len(B)==len(A)==len(S)==10
    assert all(b["id"]==a["id"]==s["id"] and b["element"]==a["element"]==s["element"] for b,a,s in zip(B,A,S))
    branches=[];counts={};vectors=[]
    def eq(name,actual,expected,group="named"):
        assert actual==expected,(name,actual,expected)
        counts[group]=counts.get(group,0)+1
        if group=="named":vectors.append({"case":name,"actual":actual,"expected":expected})
    for b,a,s in zip(B,A,S):
        assert a["cast_lock_s"]*1000==LOCK and a["cooldown_s"]*1000==CD
        assert b["base_interval_s"]==1.2 and b["windup_s"]+b["recovery_s"]==1.2
        assert [t["min_level"] for t in a["tiers"]]==list(LEVELS)==[t["min_level"] for t in s["tiers"]]
        branches.append({"id":b["id"],"name":b["branch"],"element":b["element"],"basic":b["attack_name"],"basic_range_u":b["range_u"],"windup_s":b["windup_s"],"recovery_s":b["recovery_s"],"active":a["skill"],"active_range_u":a["range_u"],"support":s["support"],"support_mode":s["mode"],"active_target_policy":"own_poison_then_nearest" if b["id"]=="nd_dao" else "nearest_front" if a["range_type"]=="melee" or b["id"]=="cb_bong" else "tier_cluster_then_nearest", "source_tiers":list(LEVELS)})
        # Across all tiers, 10 positions, alive flags, locks, three control types, readiness, and rates.
        for L,dist,alive,busy,control,ar,br,rate in product(LEVELS,(0,1,1.25,1.251,3,4,4.001,5,6,6.001),(False,True),(False,True),("none","stun","root","silence"),(False,True),(False,True),(0,1)):
            u=unit("a","A",0,alive=alive,busy=busy,active_ready=ar,basic_ready=br,support_ready=False,cd_rate=rate,attack_rate=rate,move_rate=1,**({control:True} if control!="none" else {}))
            e=unit("e","B",dist)
            observed=action(u,[u,e],b,a,s,L,1000)[0]
            if not alive:expected="DEAD"
            elif control=="stun":expected="CONTROLLED"
            elif busy:expected="LOCKED"
            elif ar and rate and control!="silence" and dist<=a["range_u"]:expected="ACTIVE"
            elif dist<=b["range_u"]:expected="BASIC" if br and rate else "WAIT"
            else:expected="WAIT" if control=="root" else "APPROACH"
            eq("",observed,expected,"decision_grid")
        for L,near,far in product(LEVELS,(1,1.25,2,4),(4.5,5,6,7)):
            u=unit("a","A",0,held="far")
            e=unit("near","B",near);f=unit("far","B",far)
            eq("",basic_target(u,[f,e],b["range_u"])["id"],"far","target_retention")
            f["alive"]=False
            eq("",basic_target(u,[f,e],b["range_u"])["id"],"near","target_retention")
        for t in a["tiers"]:
            roots=[e for e in t["events"] if not e.get("after") and e["mode"]!="line_return"]
            assert all(0<=q(e["time_s"])*1000<=LOCK for e in roots)
            for cut in (-1,0,250,450,650,920,1200):
                survivors=surviving_emissions(t,cut)
                for e in roots:eq("",e["id"] in survivors,q(e["time_s"])*1000<=cut,"emission_roots")
    by={x["id"]:(b,a,s) for x,b,a,s in zip(branches,B,A,S)}
    # All roster order permutations must have stable target selection.
    for b,a,s in zip(B,A,S):
        for L in LEVELS:
            u=unit("src","A",0)
            rs=[unit("d","B",1.1),unit("c","B",1.1),unit("b","B",3),unit("a","B",3.5),unit("z","B",4.2,alive=False)]
            gold=active_target(u,rs,a,L)["id"]
            for perm in permutations(rs):
                eq("",active_target(u,perm,a,L)["id"],gold,"target_order")
    # Source-specific priority named cases.
    for k in ("tl_con","cb_bong"):
        b,a,s=by[k];u=unit("a","A",0);e=unit("e","B",4.5)
        eq(k+"_range_active_before_melee",action(u,[u,e],b,a,s,150,0)[0],"ACTIVE")
        u["active_ready"]=False;eq(k+"_move_to_melee_not_backstep",action(u,[u,e],b,a,s,150,0)[0],"APPROACH")
    b,a,s=by["vd_khi"];u=unit("a","A",0,active_ready=False);e=unit("e","B",1)
    eq("vd_khi_no_kite_when_close",action(u,[u,e],b,a,s,150,0)[0],"BASIC")
    b,a,s=by["nd_dao"];u=unit("a","A",0);e=unit("e","B",1);f=unit("f","B",1.25,poison_from=["a"])
    eq("nd_dao_own_poison",active_target(u,[e,f],a,150)["id"],"f")
    f["poison_from"]=["another"];eq("nd_dao_other_poison_no_priority",active_target(u,[e,f],a,150)["id"],"e")
    u["held"]="far";f=unit("far","B",5);eq("blocked_melee_retarget",basic_target(u,[e,f],1.25,True)["id"],"e")
    b,a,s=by["tl_con"];u=unit("u","A",0);e=unit("e","B",1)
    ally=unit("h","A",-4,hp=20,last_positive_direct_ms=1000)
    eq("shield_before_active",action(u,[u,e,ally],b,a,s,150,1500)[:2],("SUPPORT",("u","h")))
    eq("shield_does_not_preempt_basic",action({**u,"busy":True},[u,e,ally],b,a,s,150,1500)[0],"LOCKED")
    eq("shield_expired_pressure",action(u,[u,e,ally],b,a,s,150,3001)[0],"ACTIVE")
    b,a,s=by["nm_chuong"];u=unit("u","A",0);e=unit("e","B",1)
    for hp,dist,alive in product((0,30,80,81,100),(0,5,5.001),(False,True)):
        h=unit("h","A",dist,hp=hp,alive=alive)
        expected=alive and 0<hp<=80 and dist<=5
        eq("",bool(support_targets(u,[u,h],s,150,100)),expected,"heal_boundary")
    h=unit("h","A",5,hp=80);eq("heal_before_attack",action(u,[u,e,h],b,a,s,1,0)[:2],("SUPPORT",("h",)))
    eq("silence_can_basic_no_heal",action({**u,"silence":True},[u,e,h],b,a,s,150,0)[0],"BASIC")
    b,a,s=by["nm_kiem"];u=unit("u","A",0,stun=True)
    h=unit("h","A",1,statuses=[{"kind":"poison"}]);e=unit("e","B",1)
    eq("cleanse_t1_no_ally",support_targets(u,[u,h],s,1,0),())
    eq("cleanse_in_stun_t2",action(u,[u,h,e],b,a,s,30,0),("CONTROLLED",None,("h",)))
    eq("disable_passive_blocks_cleanse",action({**u,"disable_passive":True},[u,h,e],b,a,s,30,0)[2],())
    # Geometry: simultaneous movement symmetry and enemy gap, no overshoot.
    for gap,adv_a,adv_b in product((1,1.01,1.1,1.25,1.5,3,8),(0,.05,.15,.3,1),(0,.05,.15,.3,1)):
        l,r=motion([0],[gap],[adv_a],[adv_b])
        eq("",min(r)-max(l)>=GAP,True,"movement")
        eq("",(l[0]>=0 and r[0]<=q(gap)),True,"movement")
        l2,r2=motion([-q(gap)],[0],[adv_b],[adv_a])
        eq("",(l2[0],r2[0]),(-r[0],-l[0]),"movement_mirror")
    l,r=motion([0,-1],[1.1,2.1],[.15,.15],[.15,.15])
    eq("two_fronts_share_gap",(n(l[0]),n(r[0])),(.05,1.05))
    eq("rear_can_keep_approaching",n(l[1]),-.85)
    for ran,dist,rate,root,busy in product((1.25,4),(1,1.25,1.251,4,5,7),(0,.5,1,2),(False,True),(False,True)):
        u=unit("a","A",0,root=root,busy=busy,move_rate=rate);e=unit("e","B",dist)
        d=step_amount(u,e,ran)
        eq("",d== (F(0) if root or busy else min(max(F(0),q(dist)-q(ran)),q(rate)*F(3,20))),True,"movement_stop")
    # Range recheck for releases, locked projectile can arrive from beyond original range, no retarget.
    for r,dist,alive,source_alive,stun,silence,released,kind in product((1.25,4,5,6),(1,1.25,4,6,8),(False,True),(False,True),(False,True),(False,True),(False,True),("basic","active")):
        u=unit("a","A",0,alive=source_alive,stun=stun,silence=silence);e=unit("e","B",dist,alive=alive)
        expected=alive and (released or (source_alive and not stun and not(kind=="active" and silence) and dist<=r))
        eq("",legal_emit(u,e,r,kind,released),expected,"release_range")
    for remaining,ms,rate in product((0,350,1200,12000),(0,50,350,1200,12000),(0,.25,1,1.5,2)):
        eq("",timer(remaining,ms,rate),max(F(0),F(remaining)-F(ms)*q(rate)),"timers")
    eq("basic_pauses_when_rate_zero",timer(350,300,0),350)
    eq("cooldown_dynamic_rate",timer(timer(CD,6000,1),3000,2),0)
    eq("cast_lock_constant_independent_speed",timer(LOCK,600,1),600)
    for kind,stat in product(("basic","active","support"),("death","stun","stagger","root","silence","slow")):
        eq("",canceled(kind,stat),stat in ("death","stun","stagger") or (stat=="silence" and kind!="basic"),"interrupt")
    cb=by["cb_bong"][1]["tiers"][-1]
    eq("bong_only_first_two_released_return",surviving_emissions(cb,500),(1,2,4,5))
    eq("bong_all_three_return_and_swirl",surviving_emissions(cb,650),(1,2,3,4,5,6,7))
    eq("projectile_parent_committed_chain_survives",surviving_emissions(by["nm_kiem"][1]["tiers"][-1],350),(1,2,3))
    # Exact terminal boundary: kill at deadline evaluated before timeout; unresolved future hits discarded.
    for mode,aa,bb,t,final in product(("pvp","pve"),(False,True),(False,True),(0,89999,90000,179999,180000),(False,True)):
        r=terminal(mode,aa,bb,t,final)
        if not aa:exp="DRAW" if not bb and mode=="pvp" else "LOSS"
        elif not bb:exp="WIN" if mode=="pvp" or final else "NEXT_WAVE" if t<PVE_LIMIT else "LOSS"
        elif t>=(PVP_LIMIT if mode=="pvp" else PVE_LIMIT):exp="DRAW" if mode=="pvp" else "LOSS"
        else:exp="RUNNING"
        eq("",r,exp,"terminal")
    eq("pvp_double_ko_at_same_timestamp",terminal("pvp",False,False,1000),"DRAW")
    eq("pve_double_ko",terminal("pve",False,False,1000),"LOSS")
    eq("pvp_no_damage_timeout",terminal("pvp",True,True,PVP_LIMIT),"DRAW")
    eq("pve_final_clear_at_deadline",terminal("pve",True,False,PVE_LIMIT),"WIN")
    for kind,dist,hp,alive,silence in product(("tl_con","nm_chuong"),(5,5.001),(80,100),(False,True),(False,True)):
        u=unit("a","A",0,silence=silence);b=unit("b","A",dist,hp=hp,alive=alive);c=unit("c","A",1,hp=10)
        expected=("b",) if dist<=5 and alive and not silence and (kind=="tl_con" or hp<100) else ()
        eq("",support_release(u,[u,b,c],("b",),kind),expected,"support_release")
    config={
      "schema_version":"0.1-draft","project":"Game-2D-Side-Scrolling","status":"Dự thảo C06, kiểm toán tham chiếu quyết định/timer/không gian. Chưa phải engine chiến đấu.",
      "sources":["Ho_so_game_vo_hiep_Chibi_2D_v0.16.docx","Combat_Stats_Master_v1.1.json","Chibi_Basic_Attacks_v0.2.json","Chibi_Active_Attacks_v0.1.json","Chibi_Support_Skills_v0.1.json","Chibi_Potential_Presets_v0.1.json","Chibi_Five_Elements_v0.1.json"],
      "configuration":{"time_unit":"ms","movement_quantum_ms":MOVE_STEP_MS,"base_move_speed_u_per_s":3,"enemy_center_gap_u":1,"initial_slot_spacing_u":1.25,"reference_front_gap_u":10,"stalled_retarget_ms":500,"basic_interval_ms":1200,"active_cd_work_ms":CD,"support_cd_work_ms":CD,"cast_lock_ms":LOCK,"pvp_deadline_ms":PVP_LIMIT,"pve_encounter_deadline_ms":PVE_LIMIT,"pve_between_wave_ms":1000,"resurrection":False,"manual_battle_control":False,"decision_event_driven":True,"life_wipe_resolve_after_timestamp_batch":True},
      "branches":branches,
      "rules":{
        "roster":"Roster 1–5 per side; player personal 1 main + up to 4 cards. Team A17 ownership rules unchanged. Main mandatory at entry, not required alive for remaining allies to continue; no in-battle card swap/automatic replacement. Coordinate x alone affects combat; visual y offsets only. Slot order initial from front, player chooses, branch not fixed role.",
        "decision":"Reaction lane cleanse independently; then main action priority dead > stun/stagger > committed lock > legal support auto cast > ready active in its actual range > ready basic in basic range > approach toward held basic target if outside range > wait. No interruption by own new priority. no energy cost. root forbids movement only; silence blocks active/support, basic allowed. Rate<=0 no new action of that rate; cooldown at zero rate no new skill. passive reaction only if alive/eligible, no action lock.",
        "targeting":"Basic nearest alive hostile targetable, ID tie; keep held until invalid/dead; if blocked by nearer opponent >=500ms of intended unprogressed approach and nearer target inside basic range, reselect nearest reachable. No global focus based on HP/Ngũ Hành, no forced backline dive. Active target independent of held basic; melee nearest except ND Đao own poison preference, VD Kiếm frontmost nearest. CB Bổng nearest fixes line direction; other ranged rank by largest current eligible cluster within max area/hop radius from tier, then nearest, stable ID; heuristic not guaranteed hit. No cross-target auto retarget of projectiles, no attack outside range except committed emitted projectile/descendants as specified.",
        "movement":"Horizontal, sign fixed by enemy side in 1D closed encounter; walk only toward basic target when outside basic range, stop at range; no auto retreat/kiting/teleport or dodge step. Same-side units may overlap logically, separation visual only. Enemy fronts never cross; min x gap 1u; simultaneously propose, share available front gap proportional to requested advance, clamp all positions individually; room behind still moves. Forced displacement only existing explicit effect, arena clamp/no cross; no invented obstacle mechanics; map blocker/occlusion requires authored adapter and later tests.",
        "timers":"Milliseconds; store work in fixed rational/fixed-point with remainder, no per-tick rounding. F09 work decreases by dt*current rate; attack windup/recovery work 350/850ms melee or 450/750ms ranged, basic interval 1200ms work. Rate=0 pauses basic/cd work, no division by zero; movement speed=3*move_rate. Skill casts fixed wall-clock 1200ms, cooldown 12000 work from start independent of attack speed. Active and support separate CDs. On cancel no refund; cancelled basic loses its unreleased hit; remaining interval work gate still counts down and is not reset, active/support can act after control ends.",
        "time_order":"Authoritative simulation time not animation/render. Movement quantum <=50ms; wake on committed release/contact, state expiry, timer completion, eligible support change and movement step. At same timestamp: previously due DOT/HoT ticks in stable sequence; expire after those ticks; apply/prevalidate releases simultaneously using live state before direct impacts, then resolve committed hits by stable sequence, immediate F02–F13/status/death/passive/reaction/reflect effects per existing sources; update live roster and Sinh for later events; check terminal after all causal same-time events; if running choose actions from same settled snapshot and register releases. Use seed-derived global stable initiative order (not fixed faction priority), log seed, event IDs. No new same-timestamp zero-delay skill loops; late future events discarded on terminal.",
        "target_geometry":"Start/release checks of basic as Basic v0.2; melee each impact check live target and current range. Ranged root launch requires live target and range; main emitted projectile locks target, no new range check on arrival, no retarget; AoE locks pivot/root origin and checks actual recipients per active data incl R from origin. Each eligible target/hit its own F02, F03, F13 etc. Reuse Active v0.1 first_on_line, out/return, rear, between, chain, fan, new_ring; no other hits. Geometry/collision trajectory and damage still need full engine.",
        "emissions":"Commit root at configured release/hit. Stun/stagger/death cancel unreleased independent root events; silence cancels active/support roots, root/slow alone don't interrupt. Already emitted projectiles and autonomous after=prev_arrival descendants stay committed if parent committed; no extra hit on invalid target. Bổng return only if paired out emitted; all_returns swirl only after all three returned. Melee prior-hit conditional requires actual hit as source. Source dead cannot start new casts, poison application/refresh or Sinh; already emitted direct/old DOT may resolve per previous rules until battle terminal.",
        "support":"Shield at least one living ally/self <=5u with positive direct pre-shield hit in previous 2s inclusive; caster first then pressured recency, low HP%, ID, cap. Heal at least one living ally/self <=5u <=80% HP and missing; choose missing targets HP%, pressure then ID, cap. Lock IDs at start; at 1200ms resolve only locked living allied IDs still within 5u (heal requires missing HP, shield does not retest pressure), no fill from other IDs. Support does not move to ally. Cleanse immediate independent of lock, T1 self only; T2–4 self conditional and cap-1 allies, T5–6 cap; sort hard CC/poison/debuff, HP%, ID; T6 extra as source; no passive if disable_passive. Preserve all passive mechanics and exact skill formula from Support v0.1.",
        "terminal":"After same-timestamp batch, PvP elimination: remaining living side wins; double KO draw. PvE main down not loss if other player roster members live; final enemy wipe and at least one player alive win; double wipe loss. PvP 90s both alive draw, PvE 180s per encounter both alive or nonfinal wave cleared at deadline loss; final kill at exact deadline processed before deadline. No forced minimum damage, forced hit, sudden death or LC tiebreak. On terminal stop future events, no late heal/revive, record one result. Nonfinal PvE wave 1000ms gap while clock/CDs/ticks continue; keep HP/status/shield/CD, clear prior-wave projectiles/active cast events; no reset/heal; if roster dies or deadline then loss. No game mode resurrection unless separately approved."
      },
      "validation":{"counts":counts,"total_checks":sum(counts.values()),"named_fixtures":len(vectors),"note":"Reference functions/grid and graph eligibility only. No full 1v1/5v5 battle, projectile path, dynamic event replay, integrated damage or final balance."},
      "named_fixtures":vectors
    }
    # JSON serialization normalizes tuples and fractions in named fixtures.
    return config

def main():
    p=argparse.ArgumentParser();p.add_argument("--data-dir",type=Path,required=True);p.add_argument("--write",action="store_true");args=p.parse_args()
    result=generate(args.data_dir)
    enc=json.dumps(result,ensure_ascii=False,indent=2,default=lambda x:n(x) if isinstance(x,F) else str(x))
    path=args.data_dir/"Chibi_Combat_AI_v0.1.json"
    if args.write:path.write_text(enc+"\n",encoding="utf-8")
    else:assert load(path)==json.loads(enc),"Fixture/config mismatch"
    print(json.dumps(result["validation"],ensure_ascii=False,indent=2))
if __name__=="__main__":main()
