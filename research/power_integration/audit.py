"""Limited paired screening, not balance approval. Each observation mirrored."""
import json, collections, statistics, hashlib
import model as m
import core
def score(r):return .5 if r['winner'] is None else float(r['winner']==0)
def run():
    d=m.read_combat();m.verify_catalog(d)
    counts=collections.defaultdict(lambda:collections.Counter())
    by=collections.defaultdict(lambda:collections.Counter())
    seeds=(28101,28102,28103)
    def play(label,level,branch,left,right,seed):
        r=m.battle(d,left,right,seed);mir=m.battle(d,left,right,seed,True)
        for c in [counts[label],by[f'{label}:{level}:{branch}']]:
            c['n']+=1;c['mirror_errors']+=int(r!=mir);c['score']+=score(r)
            c['burst']+=int(r['ms']<=5000);c['draw']+=int(r['winner'] is None);c['ms']+=r['ms']
        return score(r)
    ids=list(m.CARDS)
    for l in core.MILESTONES:
        for i,cid in enumerate(ids):
            branch=m.CARDS[cid]['branch']
            for seed in seeds:
                gold=m.fixture_card(cid,4,l,d,owner='G')
                red=m.fixture_card(cid,6,l,d,owner='R')
                black=m.fixture_card(cid,7,l,d,owner='B')
                main=m.fixture_main(branch,l,d,owner='M')
                equipped=m.fixture_main(branch,l,d,m.full_gear('M',branch,l),owner='M')
                play('red_vs_gold',l,branch,[red],[gold],seed)
                play('black_vs_red',l,branch,[black],[red],seed)
                play('main_vs_black',l,branch,[main],[black],seed)
                play('gear_vs_no_gear',l,branch,[equipped],[main],seed)
                # 5v5: 1 main + 4 cards on both sides, one slot changed.
                others=[ids[(i+j)%10] for j in (1,3,5)]
                left=[m.fixture_main(m.CARDS[ids[(i+7)%10]]['branch'],l,d,owner='L')]
                right=[m.fixture_main(left[0].branch,l,d,owner='R-main')]
                for k,other in enumerate(others):
                    left.append(m.fixture_card(other,4,l,d,owner='L'))
                    right.append(m.fixture_card(other,4,l,d,owner='R'))
                # rotate changed slot among four card positions; same composition and seed
                slot=1+(i+seed)%4
                left.insert(slot,gold);right.insert(slot,m.fixture_card(cid,4,l,d,owner='R'))
                before=play('team_gold_control',l,branch,left,right,seed)
                left[slot]=red
                after=play('team_single_red_upgrade',l,branch,left,right,seed)
                q=counts['team_paired_change'];q['n']+=1;q['improved']+=int(after>before)
                q['worsened']+=int(after<before);q['unchanged']+=int(after==before);q['score_delta']+=after-before
            print(f'PROGRESS level={l} branch={branch}',flush=True)
    def summarize(c):
        return dict(c,score_pct=round(100*c['score']/c['n'],3),burst_pct=round(100*c['burst']/c['n'],3),mean_seconds=round(c['ms']/c['n']/1000,3))
    actual={k:summarize(v) for k,v in counts.items() if k!='team_paired_change'}
    report={'production_approved':False,'status':'screening_only','seed_count':len(seeds),'nominal':sum(v['n'] for v in actual.values()),'mirror':sum(v['n'] for v in actual.values()),'mirror_errors':sum(v['mirror_errors'] for v in actual.values()),'summary':actual,'team_paired_change':dict(counts['team_paired_change']),'cells':{k:summarize(v) for k,v in by.items()}}
    print('REPORT_POWER '+json.dumps(report,separators=(',',':')),flush=True)
    with open('audit_report.json','w') as f:json.dump(report,f,indent=2)
    assert report['nominal']==1080 and report['mirror']==1080 and report['mirror_errors']==0
if __name__=='__main__':run()
