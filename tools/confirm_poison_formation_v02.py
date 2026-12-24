from optimize_teams_v02 import *
def main():
 p=argparse.ArgumentParser();p.add_argument('--data-dir',type=Path,required=True);p.add_argument('--profile',type=Path,required=True);p.add_argument('--out-dir',type=Path,required=True);p.add_argument('--workers',type=int,default=8);args=p.parse_args()
 d=apply(load_data(args.data_dir),json.loads(args.profile.read_text()));old=dict(TEAMS)['poison'];new=['nm_chuong','nd_dao','nd_chuong','tl_con','nd_dao'];tasks=[]
 for label,a in [('original',old),('selected',new)]:
  for l in LEVELS:
   for name,b in TEAMS:
    if name=='poison':continue
    for seed in [2401,2402,2403,2404,2405,2406]:
     tasks.append((l,a,b,'preset','preset',seed,True,50,False,'confirm:'+label+':'+name))
 rows=batch(d,tasks,args.workers);r={}
 for label,a in [('original',old),('selected',new)]:
  z=[x for x in rows if x['scenario'].split(':')[1]==label];r[label]={'roster':a,'n':len(z),'wins':sum(x['winner']==0 for x in z),'draws':sum(x['winner'] is None for x in z),'score_pct':round(100*statistics.mean(1 if x['winner']==0 else .5 if x['winner'] is None else 0 for x in z),2)}
 (args.out_dir/'Chibi_Poison_Formation_Confirmation_v0.2.json').write_text(json.dumps({'seeds':[2401,2402,2403,2404,2405,2406],'result':r},ensure_ascii=False,indent=2)+'\n');print(r,flush=True)
if __name__=='__main__':main()
