#!/usr/bin/env python3
"""Fail closed. Research candidate is not an approved production release."""
import argparse, json, sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--audit-dir',type=Path,required=True);p.add_argument('--output',type=Path);a=p.parse_args()
 def load(n):return json.loads((a.audit_dir/n).read_text())
 r=load('Chibi_Combat_Balance_Audit_v0.2.json');s=load('Chibi_Support_Fixtures_v0.2.json');m=load('Chibi_Intermediate_Neutral_Audit_v0.2.json');f=load('Chibi_Poison_Formation_Confirmation_v0.2.json')
 d=r['after'];checks=[]
 def add(name,ok,value):checks.append({'check':name,'pass':bool(ok),'value':value})
 add('direct fixtures',all(x['pass'] for x in r['fixture_checks']),len(r['fixture_checks']))
 add('support fixtures',not s['failures'],s['total'])
 add('mirrored sides',d['mirror_failed']==0,d['mirror_checked'])
 add('quantum outcome',all(x['same_winner'] for x in r['convergence']),len(r['convergence']))
 add('main 30-70',d['main']['flag_30_70']==0,d['main']['flag_30_70'])
 add('mixed build 30-70',d['mixed']['flag_30_70']==0,d['mixed']['flag_30_70'])
 add('mid extended 35-65',m['mid_extended']['summary']['flag_35_65']==0,m['mid_extended']['summary']['flag_35_65'])
 add('confirmed poison formation 30-70',30<=f['result']['selected']['score_pct']<=70,f['result']['selected']['score_pct'])
 # Conservative release checks, proposed, not approved by project owner.
 add('main stretch 35-65',d['main']['flag_35_65']==0,d['main']['flag_35_65'])
 add('neutral diagnostic 30-70',m['neutral_extended']['summary']['flag_30_70']==0,m['neutral_extended']['summary']['flag_30_70'])
 bad_slots=sum(not 30<=x['score_pct']<=70 for x in d['slot_summary'])
 add('slot diagnostics 30-70',bad_slots==0,bad_slots)
 add('burst screening <=5s all levels: needs design decision',False,{l:z['under_5'] for l,z in d['duration'].items()})
 add('production engine, equipment, cards, PvE: integration not yet tested',False,'pending')
 add('owner production approval',False,'not approved')
 out={'schema_version':'0.2-release-gate','status':'BLOCKED' if not all(x['pass'] for x in checks) else 'PASS','profile_sha256':r['profile_sha256'],'checks':checks}
 if a.output:a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(out,ensure_ascii=False));return 0 if out['status']=='PASS' else 1
if __name__=='__main__':sys.exit(main())
