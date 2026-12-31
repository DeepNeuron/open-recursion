"""A small FRAME exam. The original record is retained even for rejected proposals."""
from .principle import acquire, design, observed, score, sign
import json

FACTS = dict(provenance='square meter, passive turn',old=[1,4,1,4],
             failure='opposites tie',rivals=[[1,2],[-1,-2]],uncertainty='side unknown')
CONFLICT = 'NON_GLUING_WITNESS'


def gate(before, retained, attempt):
    # Trust boundary: calibration, acquisition and restoration are supplied evidence.
    if retained != before:
        return 'REJECT'
    if attempt.get('conflict'):
        return CONFLICT
    if not attempt.get('active'):
        return 'NO_GAIN'
    if (type(attempt.get('error')) is not int or attempt['error'] < 0 or
            not attempt.get('weights') or not attempt.get('cost')):
        return 'UNRESOLVED'
    if not attempt['restored'] or not attempt['calibrated']:
        return 'UNRESOLVED'
    val = score(attempt['reads'],attempt['weights'])
    if val is None or attempt['error'] >= abs(val):
        return 'UNRESOLVED'
    return 'RIGHT' if val>0 else 'LEFT'


def record(name, *, d=1, drift=(5,2), scale=1, gain=1, calibrated=True,
           loss=0, bound=0, missing=False, broken=False, erase=False,
           conflict=False, active=True):
    s=(1,2)
    p=design(d)
    if broken:
        p['a']=p['a'][:-1]
    raw,end=acquire(s,p,scale)
    reads=observed(raw,gain,drift)
    reads[0]-=loss
    if missing:
        reads[0]=None
    if not active:
        end=s
    kept=dict(FACTS)
    if erase:
        del kept['failure']
    attempt=dict(active=active,calibrated=calibrated,restored=end==s,
                 conflict=conflict,reads=reads if active else [],weights=p['weights'],
                 error=bound,cost=p['presses']-int(broken)*p['shots']//2 if active else 0)
    if name=='relabel only':
        attempt['newLabels']=['distance squared','speed squared']
    if conflict:
        attempt['charts']=[['meter A','positive',1],['meter B','positive',-1]]
    return dict(name=name,before=FACTS,retained=kept,attempt=attempt,
                simulated=dict(actualEnd=end,scale=scale,gain=gain,drift=drift),
                naive=sign(score(reads,p['weights'])) if active else None,
                decision=gate(FACTS,kept,attempt))


def fixtures():
    return [
        record('clean'),record('old-only',active=False),
        record('erase adverse fact',erase=True),record('relabel only',active=False),
        record('remove impulse',scale=0),
        record('reverse impulse',scale=-1,calibrated=False),
        record('zero gain',gain=0),record('cubic drift on linear design',drift=(0,0,0,-1)),
        record('read error',loss=9,bound=9),record('missing reading',missing=True),
        record('failed restoration',broken=True),record('conflicting local signs',conflict=True),
        record('undetected reverse impulse',scale=-1),record('undeclared error',loss=9),
        record('offset only, linear drift',d=0,drift=(0,5)),
        record('matched cubic design',d=3,drift=(0,0,0,-1))]


if __name__=='__main__':
    print(json.dumps(fixtures(),indent=2))
