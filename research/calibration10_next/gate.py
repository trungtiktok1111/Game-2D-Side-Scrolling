#!/usr/bin/env python3
"""Fail-closed research acceptance gate; never approves sparse screening."""
import argparse,json
from pathlib import Path
def check(base,trial):
    axes={}
    for mode in ('duel','team'):
        axes[mode+'_flags_nonregression']=trial['flags'][mode]<=base['flags'][mode]
        axes[mode+'_loss_nonregression']=trial['losses'][mode]<=base['losses'][mode]
    axes['burst_every_level_max_5pct']=all(n*20<=d for n,d in trial['burst'].values()) and len(trial['burst'])==6
    axes['burst_no_level_regression']=all(trial['burst'][l][0]*d<=n*trial['burst'][l][1] for l,(n,d) in base['burst'].items())
    axes['mirror_complete_zero']=trial['mirror_checks']==trial['cases'] and trial['mirror_errors']==0
    axes['full_matrix']=trial['cells']==1020 and trial['observations_per_cell']>=54 and trial['cases']>=27540
    axes['branch_outliers_no_regression']=all(abs(trial['branches'][b][m]-50)<=abs(base['branches'][b][m]-50)+5 for b in base['branches'] for m in ('duel','team'))
    return {'gates':axes,'research_pass':all(axes.values()),'production_approved':False}
def main():
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--baseline',required=True);p.add_argument('--candidate',required=True);args=p.parse_args();r=json.loads(args.file.read_text());print(json.dumps(check(r[args.baseline],r[args.candidate]),indent=2))
if __name__=='__main__':main()
