"""Cross-branch screen; independent seeds. Not a production balance gate."""
from collections import defaultdict,Counter
import json
import model as m
import core
def run():
    d=m.read_combat();ids=list(m.CARDS);cells=defaultdict(Counter)
    for l in core.MILESTONES:
        for a in ids:
            for b in ids:
                if a==b:continue
                for seed in (28201,28202):
                    x=m.fixture_card(a,6,l,d,owner='A');y=m.fixture_card(b,4,l,d,owner='B')
                    r=m.battle(d,[x],[y],seed);q=m.battle(d,[x],[y],seed,True)
                    c=cells[(l,a,b)];c['n']+=1;c['win']+=int(r['winner']==0);c['draw']+=int(r['winner'] is None);c['short']+=int(r['ms']<=5000);c['mirror_errors']+=int(r!=q)
        print('PROGRESS_CROSS',l,flush=True)
    total=Counter()
    for c in cells.values():total.update(c)
    report={'production_approved':False,'nominal':total['n'],'mirror':total['n'],'win':total['win'],'draw':total['draw'],'loss':total['n']-total['win']-total['draw'],'short':total['short'],'mirror_errors':total['mirror_errors'],'cells':{f'{l}:{a}:{b}':dict(c) for (l,a,b),c in cells.items()}}
    with open('cross_report.json','w') as f:json.dump(report,f,indent=2)
    print('REPORT_CROSS '+json.dumps({k:v for k,v in report.items() if k!='cells'}),flush=True)
    assert total['n']==1080 and total['mirror_errors']==0
if __name__=='__main__':run()
