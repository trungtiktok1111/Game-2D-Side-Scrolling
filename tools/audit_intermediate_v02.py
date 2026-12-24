from audit_balance_v02 import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
 cfg=json.loads(args.profile.read_text());d=apply(load_data(args.data_dir),cfg)
 tasks=duel_tasks([15,45,75,105,135],[2201,2202,2203],['preset','balanced','offense','guard','agile','precision'],sc='mid_extended')+duel_tasks(LEVELS,[2301,2302,2303],['preset','balanced','offense','guard','agile','precision'],elemental=False,sc='neutral_extended')
 rows=batch(d,tasks,args.workers)
 result={}
 for s in ['mid_extended','neutral_extended']:
  r=[x for x in rows if x['scenario'].startswith(s)];m=metrics(r);_,w,_=ratings(r);result[s]={'summary':m,'branch_level':[{'level':l,'branch':b,'n':v['n'],'wins':v['win'],'draws':v['draw'],'score_pct':round(100*(v['win']+.5*v['draw'])/v['n'],2)} for (l,b),v in sorted(w.items())]}
 (args.out_dir/'Chibi_Intermediate_Neutral_Audit_v0.2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print({k:v['summary'] for k,v in result.items()},flush=True)
if __name__=='__main__':main()
