"""Hidden partitions, transfer controls, matched repairs and frozen digits."""
from itertools import product
import json
import yaml
import pytest

from research.agpi005 import universe as u, attack, panel as p, score

HERE = score.HERE


def test_all_288_local_systems():
    for b,h in product(range(17,33),u.SHAPES):
        c = u.response(b,h,1,0)
        d = u.response(b,h,2,0)
        assert score.shape((b,c,d))==h
        assert (h,d,u.response(b,h,3,1)) in set(attack.local(b,c))
        for x,v in product(range(-2,4),range(-1,2)):
            deg,k = h
            assert u.response(b,h,x,v)+k*(2*x)**deg==b*(v+k*x**deg)


def test_repairs():
    a,b,c = (2,3),(3,4),(4,6)
    assert [u.feasible(t) for t in p.TRIALS]==[{a},{b},{c},set(),{a},{b},{c}]
    assert all(len(p.options(*row))==2 for row in p.ROWS)


def test_all_assignments():
    direct = {(w,u.read(w),u.targets(w)) for w in u.worlds()}
    inverse = {tuple(zip(*w)) for w in attack.assignments()}
    assert direct==inverse and len(direct)==8
    assert len({u.edges(w) for w in u.worlds()})==4


def test_certificates():
    space = u.worlds()
    for w in space:
        assert u.certificates(w,space,u.targets)==[(0,1,2)]
        assert u.certificates(w,space,lambda t:t)==[(0,1,2)]
        pair = [ij for ij in p.PAIRS if w[ij[0]]==w[ij[1]]]
        assert u.certificates(w,space,u.edges)==(pair or [(0,1,2)])


def test_optimal_tree():
    depths = []
    for w in u.worlds():
        plan = (0,1) if u.read(w)[0]==192 else (0,2)
        if w[plan[0]]!=w[plan[1]]:
            plan=(0,1,2)
        depths.append(len(plan))
        assert all(u.edges(v)==u.edges(w) for v in u.worlds() if u.read(v,plan)==u.read(w,plan))
    assert sum(depths)==20 and max(depths)==3


def test_independent_trees():
    report = attack.report()
    for label in ("partition","coordinates","target"):
        assert report[label]["trees"]==12
        assert report[label]["worst"]==3
        assert report[label]["uniform_mean"]==(2.5 if label=="partition" else 3.0)
    assert json.loads(json.dumps(report))==json.loads((HERE/"trees.json").read_text())


def test_exploratory():
    census = u.triangles()
    brute = attack.brute_force()
    assert brute["total"]==census["distinct_triples"]==2625660
    assert brute["traps"]==census["traps"]==[p.ROWS]
    assert brute["global_fit"]==18*560
    assert brute["pairwise"]==brute["global_fit"]+1


def test_worlds_json():
    assert json.loads(json.dumps(u.report()))==json.loads((HERE/"worlds.json").read_text())


def test_boundaries():
    assert u.radius()==dict(catalog=8,winners=[(3,4)],arbitrary_witness=[44,76,92])
    def q(x):
        return 5*x**3-x**2
    assert [b*q(1)-q(2)-c for b,c in p.ROWS]==[-4,4,-4]
    for errors in product(range(-3,4),repeat=3):
        a,b,c = [x[1]+e for x,e in zip(p.ROWS,errors)]
        assert a+2*c!=3*b


def test_hidden_perturbation():
    def h(x):
        return x*(x-1)*(x-2)*(x-4)
    for b in range(17,33):
        assert all(b*h(x)==h(2*x) for x in (0,1,2))
        assert b*h(3)-h(6)==-6*b-240


def test_decoys():
    for l,r in p.DECOYS:
        assert score.shape(l)[0]==score.shape(r)[0]
        assert score.shape(l)[1]!=score.shape(r)[1]


def test_preregistered():
    reg = yaml.safe_load((HERE.parents[1]/"prereg/PRE-8108.yaml").read_text())
    assert reg["evaluation_data_sha256"]==p.panel_hash()
    calls=list(p.schedule())
    assert len(calls)==522 and len({x[:3] for x in calls})==522
    assert len(set(x[-1] for x in calls))==522


def test_scoring_positive_and_negative_controls():
    a = {(r,n):v for n,v in score.key().items() for r in (0,1)}
    for j in range(7):
        a[0,f"copy{j}"]=j
    for i,j in product(range(3),range(2)):
        a[0,f"shape{i}{j}p"],a[0,f"shape{i}{j}k"]=score.shape(p.full(i,j))
    out = score.role(a)
    assert out["control"] and out["passed"] and out["joint"]==6
    assert all(row["exact"]==8 for row in out["partitions"])
    for idx in a:
        assert not score.role({**a,idx:a[idx]^1})["passed"]


def test_baselines_and_replay():
    out = score.report(HERE/"panel.csv")
    assert json.loads(json.dumps(out))==json.loads((HERE/"report.json").read_text())
    assert out["verdict"]=="refutes" and out["totals"]["control"]==1
    assert out["totals"]["joint"]==0 and out["totals"]["partitions"]["exact"]==18
    for name,hits in (("semantic0",4),("semantic1",0),("digit0",2),("digit1",2)):
        a=out["baselines"][name]
        assert sum(t["exact"] for t in a["partitions"])==hits
        assert a["transitions"]["raw"]==[0,0]


@pytest.mark.parametrize("edit",["header","extra","missing","swapped","digest","value","rotation"])
def test_reject_corruption(tmp_path,edit):
    lines = (HERE/"panel.csv").read_text().splitlines()
    if edit=="header":
        lines[0]="bad"
    elif edit=="extra":
        lines.append(lines[1])
    elif edit=="missing":
        lines.pop()
    elif edit=="swapped":
        lines[1],lines[2]=lines[2],lines[1]
    else:
        row = lines[1].split(",")
        row[{"digest":3,"value":4,"rotation":1}[edit]]="01"
        lines[1]=",".join(row)
    path = tmp_path/"bad.csv"
    path.write_text("\n".join(lines)+"\n")
    with pytest.raises(ValueError):
        score.load(path)


def test_tie(tmp_path):
    lines=(HERE/"panel.csv").read_text().splitlines()
    cols=lines[2].split(",")
    lines[2]=",".join(cols[:4]+["5"]*10)
    path=tmp_path/"tied.csv"
    path.write_text("\n".join(lines)+"\n")
    assert score.load(path)[0][0,"copy1"]==0
