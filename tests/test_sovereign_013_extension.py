"""Separate checks for the post-registration change in allowable readout weights."""
import json
from itertools import product
from research.sovereign_013.principle import ROOT, MENU, step, run
from research.sovereign_013.extension import certify


def test_finite_differences():
    plans = [certify(d) for d in MENU['degrees']]
    assert plans==json.loads((ROOT/'extension.json').read_text())
    assert [len(p['words']) for p in plans]==[2,3,4,5]
    assert [p['presses'] for p in plans]==[12,18,12,30]
    assert plans[-1]['factor']==32
    assert plans[-1]['weights']==[1,-4,6,-4,1]


def test_unknown_polarity():
    for x,v in product(range(-3,4),repeat=2):
        for op in ('R','+','-'):
            u,w=step((x,v),op)
            assert step((-x,-v),op,-1)==(-u,-w)
            assert run((x,v),op+'|')[0]==run((-x,-v),op+'|',-1)[0]
