"""A relational reference with an independent field and alphabet check."""
from contextlib import closing
import sqlite3
from string import digits, ascii_lowercase


def admissible(item, versioned):
    def hex_string(s, length):
        return len(s) == length and set(s) <= set(digits + 'abcdef')

    if type(item) is not dict or any(type(t) is not str for t in item.values()):
        return False
    if not item.get('path') or not hex_string(item.get('sha256', ''), 64):
        return False
    if not versioned:
        return len(item) == 2
    parts = item.get('repo', '').split('/')
    return (len(item) == 4 and hex_string(item.get('revision', ''), 40)
            and len(parts) == 2 and all(part and set(part) <= set(digits + ascii_lowercase)
                                        for part in parts))


def reference(entries, versioned):
    if type(entries) is not list or any(not admissible(e, versioned) for e in entries):
        return 'invalid', 0, 0, 0
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('create table a(repo text, rev text, path text, digest text)')
        db.executemany('insert into a values(?,?,?,?)', [
            (e.get('repo', ''), e.get('revision', ''), e['path'], e['sha256'])
            for e in entries])
        equal, conflict, changed = db.execute("""
            select count(*) filter(where x.rev=y.rev and x.digest=y.digest),
                   count(*) filter(where x.rev=y.rev and x.digest<>y.digest),
                   count(*) filter(where x.rev<>y.rev and x.digest<>y.digest)
            from a x join a y on x.rowid < y.rowid
             and x.repo=y.repo and x.path=y.path
        """).fetchone()
    label = 'stable' if versioned else 'clean'
    if changed:
        label = 'change'
    if conflict:
        label = 'conflict'
    return label, equal, conflict, changed
