from audit_balance_v02 import *
def team_tasks(seeds,levels=LEVELS):
    return [(l,a,b,'preset','preset',s,True,50,False,'team:'+n+':'+m) for l in levels for (n,a),(m,b) in combinations(TEAMS,2) for s in seeds]
def team_scores(rows):
    ts=defaultdict(Counter)
    for r in rows:
        _,a,b=r['scenario'].split(':');ts[a]['n']+=1;ts[b]['n']+=1;ts[a]['w']+=r['winner']==0;ts[b]['w']+=r['winner']==1;ts[a]['d']+=r['winner'] is None;ts[b]['d']+=r['winner'] is None
    return {k:round((v['w']+.5*v['d'])/v['n']*100,2) for k,v in ts.items()}
def main():
    p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
    base=load_data(args.data_dir);orig=json.loads(args.profile.read_text());args.out_dir.mkdir(exist_ok=True,parents=True)
    history=[];best=None
    for label,cd,dd,ac,ad,secondary,side in [('area',1.6,.9,1,1,2.5,.8),('dot1',1.9,1.1,.91,.92,2.5,.8),('dot2',2.2,1.25,.83,.85,2.5,.8),('dot3',2.5,1.4,.76,.8,2.5,.8),('dot4',2.2,1.4,.85,.8,2.5,.8),('dot5',2.1,1.2,.87,.89,2.5,.65)]:
        c=copy.deepcopy(orig);c['secondary_scale']={b:(secondary if b=='nd_chuong' else 2 if b=='nd_dao' else side) for b in IDS};c['secondary_limit']=.9
        c['poison_area']={'tier1_area':True,'tier1_side_ratio':.8,'ch_mask':[2,3,3,4,4,5],'dao_cap':3,'dot_mask':[2,3,3,4,4,5]}
        c['support_scale']['nd_chuong']=cd;c['support_scale']['nd_dao']=dd
        for b,v in [('nd_chuong',ac),('nd_dao',ad)]:c['active_scale'][b]=[round(x*v,6) for x in c['active_scale'][b]]
        project(base,c)
        d=apply(base,c);ts=team_scores(batch(d,team_tasks([811,812]),args.workers));r=batch(d,duel_tasks(LEVELS,[505,606],['preset','balanced','guard'],sc='team_train'),args.workers);m=metrics(r)
        # Every lineup intentionally has different composition. Penalize <25%; prioritize fair 1v1 and group diversity.
        j=objective(m)+.00005*sum((v-50)**2 for v in ts.values())+.001*max(0,25-ts['poison'])
        print(label,ts,m['score_min'],m['score_max'],m['flag_30_70'],j,flush=True)
        history.append({'label':label,'profile':c,'team_scores':ts,'duel_metric':m,'objective':j})
        if best is None or j<best[0]:best=(j,c,label)
    c=best[1];c['rules']['team_overlay']='Proposed secondary coefficient cap 90% of primary; Ngũ Độc Chưởng tier 1 area, higher area/poison capacity, Dao side cap 3 at T5/6. No team-size damage multipliers.'
    (args.out_dir/'Chibi_Combat_Balance_Profile_v0.2.json').write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')
    (args.out_dir/'Chibi_Team_Calibration_v0.2.json').write_text(json.dumps({'chosen':best[2],'trials':history},ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
