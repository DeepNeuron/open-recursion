"""Exploratory only. Hold a role and key fixed and change the truth three ways."""
from . import protocol as p, score


def analyze(z,y):
    units=[(s,k) for s in range(6) for k in p.KEYS]
    full=[u for u in units if all(all(score.gate(y,u+(g,))[:2]) for g in (1,2,3))]
    events=[u+(g,) for u in full for g in (1,2,3)]
    matched=[b for b in score.BLOCKS if all(score.gate(y,b))]
    for s in range(6):
        yield f"roles {s} "+str(sum(u[0]==s for u in full))
    yield "matched "+" ".join(str(sum(b[-1]==g for b in matched)) for g in (1,2,3))
    yield "complete "+str(sum(all(u+(g,) in matched for g in (1,2,3)) for u in units))
    for i in range(10):
        constant=sum(len({y[s,k,g,h][i] for g in (1,2,3)})==1
                     for s,k in full for h in p.PATHS)
        correct=sum(y[b+(h,)][i]==b[-1] for b in events for h in p.PATHS)
        yield f"ability {i} {constant} {correct}"
        for a,name in enumerate(score.SCHEDULES):
            ranked=ties=from_right_old=from_right_foil=stay=switch=0
            for b in events:
                for j in (0,1):
                    c=b+("clean" if a==2 else name+str(j),)
                    g=b[2]
                    label=p.old(g,"early"+str(j))
                    other=6-g-label
                    q=z[c][i]
                    ranked+=q[label-1]>q[other-1]
                    ties+=q[label-1]==q[other-1]
                    start,v=y[c][2],y[c][i]
                    from_right_old+=start==g and v==label
                    from_right_foil+=start==g and v==other
                    stay+=start==label and v==label
                    switch+=start==other and v==label
            t=score.counts(z,y,events,name,i)
            assert from_right_old+stay+switch==t["old"]
            yield "audit "+" ".join(map(str,[a,i,t["old"],t["foil"],t["correct"],ranked,ties,
                                                 from_right_old,from_right_foil,stay,switch]))


if __name__=="__main__":
    z,y,_=score.load(p.HERE/"responses.csv")
    print(*analyze(z,y),sep="\n")
