"""Use only the registered version of the validator and schemas."""
from contextlib import contextmanager
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .identity import PIN, git, tree


@contextmanager
def validator():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, (mode, oid) in tree(PIN, 'schemas', 'tools/validate.py').items():
            if mode not in (b'100644', b'100755'):
                raise ValueError(name)
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git('cat-file', 'blob', oid))
        spec = importlib.util.spec_from_file_location('_pr20_pinned', root/'tools/validate.py')
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        try:
            spec.loader.exec_module(module)
            yield root, module
        finally:
            del sys.modules[spec.name]
