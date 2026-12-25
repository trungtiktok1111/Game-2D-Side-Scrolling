"""Non-destructive sensitivity test. Keep original grade budgets in core."""
import json
from collections import Counter
from dataclasses import replace
import model as m
import core
def run():
    d=m.read_combat();out={}
    for extra in (0,10,15,20,"original"):
        total=Counter();levels={}
        for l in (1,60,150):
            q=Counter()
            for a,c in m.CARDS.items():
                for b in m.CARDS:
                    if a==b:continue
                    x=m.fixture_card(a,6,l,d,owner='A');y=m.fixture_card(b,4,l,d,owner='B')
                    budget=core.card_budget(6,l) if extra=="original" else core.card_budget(4,l)*(100+extra)//100
                    points=m.alloc(budget,tuple(c['weights']))
                    x=replace(x,potential=points,points=points,structural_power=sum(points))
                    r=m.battle(d,[x],[y],28301);mir=m.battle(d,[x],[y],28301,True)
                    q['n']+=1;q['wins']+=int(r['winner']==0);q['draws']+=int(r['winner'] is None);q['short']+=int(r['ms']<=5000);q['mirror_errors']+=int(r!=mir)
            total.update(q);levels[str(l)]=dict(q)
        out[str(extra)]={'total':dict(total),'levels':levels}
        print('GRADE_SENSITIVITY',extra,dict(total),flush=True)
    with open('grade_screen_report.json','w') as f:json.dump({'production_approved':False,'variants':out},f,indent=2)
    assert all(v['total']['n']==270 and v['total']['mirror_errors']==0 for v in out.values())
if __name__=='__main__':run()
