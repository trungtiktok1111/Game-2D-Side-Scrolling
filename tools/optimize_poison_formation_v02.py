from optimize_teams_v02 import *
from itertools import permutations
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
 d=apply(load_data(args.data_dir),json.loads(args.profile.read_text()))
 orig=dict(TEAMS)['poison'];others=[(n,b) for n,b in TEAMS if n!='poison']
 variants=sorted(set(permutations(orig)));tasks=[]
 for i,roster_ in enumerate(variants):
  for l in [1,60,150]:
   for n,b in others:tasks.append((l,list(roster_),b,'preset','preset',2017,True,50,False,f'form:{i}:{n}'))
 rows=batch(d,tasks,args.workers);scores=defaultdict(list)
 for r in rows:scores[int(r['scenario'].split(':')[1])].append(1 if r['winner']==0 else .5 if r['winner'] is None else 0)
 rank=sorted(scores,key=lambda i:(-statistics.mean(scores[i]),i))
 finalists=list(dict.fromkeys([variants.index(tuple(orig))]+rank[:8]))
 hold=[]
 for i in finalists:
  for l in LEVELS:
   for n,b in others:
    for seed in [2101,2102,2103]:hold.append((l,list(variants[i]),b,'preset','preset',seed,True,50,False,f'form:{i}:{n}'))
 v=batch(d,hold,args.workers);sc=defaultdict(list)
 for r in v:sc[int(r['scenario'].split(':')[1])].append(1 if r['winner']==0 else .5 if r['winner'] is None else 0)
 out={'training_seed':2017,'holdout_seeds':[2101,2102,2103],'training':[{'roster':variants[i],'score_pct':round(100*statistics.mean(scores[i]),2)} for i in rank],'holdout':[{'roster':variants[i],'score_pct':round(100*statistics.mean(sc[i]),2),'n':len(sc[i]),'original':list(variants[i])==orig} for i in finalists]}
 (args.out_dir/'Chibi_Poison_Formation_Audit_v0.2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['holdout'],flush=True)
if __name__=='__main__':main()
