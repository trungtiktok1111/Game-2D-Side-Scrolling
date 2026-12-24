from calibrate_balance_v02 import *
parser=argparse.ArgumentParser();parser.add_argument('--data-dir',type=Path,required=True);parser.add_argument('--out-dir',type=Path,required=True);parser.add_argument('--workers',type=int,default=8);args=parser.parse_args()
base=load_data(args.data_dir);out=args.out_dir
cfg=json.loads((out/'Chibi_Combat_Balance_Profile_v0.2.json').read_text())
# Secondary training, no holdout seed reuse. 4 archetypes, one seed each plus preset second seed.
tasks=duel_tasks(LEVELS,[505],['preset','balanced','offense','guard'],sc='train2')+duel_tasks(LEVELS,[606],['preset','agile','precision'],sc='train2')
hist=[];best=None
for i in range(6):
    rows=batch(apply(base,cfg),tasks,args.workers);sc,w,tm=ratings(rows);m=metrics(rows);j=objective(m)
    print('refine',i,j,m,flush=True);hist.append({'round':i,'metrics':m,'objective':j,'profile':copy.deepcopy(cfg)})
    if best is None or j<best[0]:best=(j,copy.deepcopy(cfg),m)
    (out/'refine_checkpoint.json').write_text(json.dumps({'history':hist,'best':best},ensure_ascii=False,indent=2))
    for b in IDS:
        avg=statistics.mean(sc[(l,b)] for l in LEVELS)-.5
        cfg['basic_interval_s'][b]=round(clamp(cfg['basic_interval_s'][b]*math.exp(.30*avg),1.05,2.0),4)
        for li,l in enumerate(LEVELS):
            cfg['active_scale'][b][li]*=math.exp(.46*(.5-sc[(l,b)]))
    # only if high-tier combat too short, modestly increase normal tempo globally; no forced damage or health edits.
    if tm[150]<10.0:
        for b in IDS:cfg['basic_interval_s'][b]=round(clamp(cfg['basic_interval_s'][b]*1.025,1.05,2.0),4)
    project(base,cfg)
f=best[1];f['base_source_sha256']=base['source_sha256']
(out/'Chibi_Combat_Balance_Profile_v0.2.json').write_text(json.dumps(f,ensure_ascii=False,indent=2)+'\n')
file=out/'Chibi_Combat_Calibration_History_v0.2.json';old=json.loads(file.read_text());old['refinement']={'rounds':hist,'selected_objective':best[0],'selected_metrics':best[2]};file.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
