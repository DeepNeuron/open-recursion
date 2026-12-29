"""Exercise the pinned MLflow numerical path on synthetic complete pairs."""
import ast
import hashlib
import json
import logging
from pathlib import Path
import sys
from types import SimpleNamespace
from typing import Literal

import numpy as np


def functions(name, oid, selected, env):
    raw = (Path(sys.argv[1])/name).read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(raw)+raw).hexdigest() != oid:
        raise ValueError(name)
    defs = [d for d in ast.parse(raw).body if isinstance(d, ast.FunctionDef)
            and d.name in selected]
    assert len(defs) == len(selected)
    exec(compile(ast.Module(defs, []), name, 'exec'), env)


scope = dict(Literal=Literal, ScorerComparison=SimpleNamespace, _MIN_PAIRS=6,
             _SMALL_SAMPLE_PAIRS=10, _MCNEMAR_EXACT_MAX_DISCORDANT=25,
             _logger=logging.getLogger('probe'))
functions('significance_tests.py', 'b06dd9f381b1b9d58a5e4f929de34669df84f52a',
          ['_mcnemar', '_paired_deltas'], scope)
functions('paired_comparison.py', 'dc15419a1d748cc9d420f756fd17e0942c8c62a2',
          ['_compare_paired_values'], scope)
# 10 observed gains and 11 baseline passes with missing candidate scores.
# The public comparison skips absent means in its paired loop.
row = scope['_compare_paired_values']('quality', np.zeros(10), np.ones(10), value_type='binary')
assert row.status == 'ok' and row.diff == 1 and row.n_paired == 10
lower, upper = (10-11)/21, 10/21
print('observed pairs', row.n_paired, row.diff, row.p_value, 'full mean bounds', lower, upper)

# Source vs destination in Frappe. Only serialize an action fixture.
scope = dict(frappe=SimpleNamespace(as_json=json.dumps))
functions('reference_flows.py', '8adfdd14d6db63ec96653d09a7401abff0c12b8f',
          ['action', 'step', 'flow'], scope)
values = dict(title='Follow up', status='Todo', priority='High',
              reference_doctype='CRM Lead', reference_docname='{{ doc.name }}')
action = scope['action'](1, 'follow_up', 'CreateDocument', dict(doctype='CRM Task', values=values))
flow = scope['flow']('Example', 'CRM Lead', 'Doc Created')
assert flow['enabled'] == 0 and flow['document_type'] == 'CRM Lead'
assert json.loads(action['params'])['doctype'] == 'CRM Task' and action['target'] == 'trigger'
print('Frappe draft action only', action)
