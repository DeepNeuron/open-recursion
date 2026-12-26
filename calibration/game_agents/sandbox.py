"""Run reviewed fixture skills in a short-lived, fail-closed Linux process.

The worker interprets only literal action lists and one optional substring
test. No source compilation to bytecode, dynamic imports or user code calls.
"""
import ast
import ctypes
import errno
import json
import os
from pathlib import Path
import socket
import subprocess
import sys


def _restrict():
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (1, 1))
    resource.setrlimit(resource.RLIMIT_AS, (128 << 20, 128 << 20))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    lib = ctypes.CDLL("libseccomp.so.2")
    ptr, uint, integer = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int
    lib.seccomp_init.restype = ptr
    lib.seccomp_init.argtypes = [uint]
    lib.seccomp_rule_add.argtypes = [ptr, uint, integer, uint]
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_load.argtypes = [ptr]
    ctx = lib.seccomp_init(0x00050000 | errno.EPERM)
    if not ctx:
        raise RuntimeError("seccomp unavailable")
    for name in (b"read", b"write", b"exit", b"exit_group", b"brk", b"mmap", b"munmap",
                 b"mremap", b"futex", b"rt_sigreturn", b"clock_gettime", b"madvise"):
        nr = lib.seccomp_syscall_resolve_name(name)
        if nr < 0 or lib.seccomp_rule_add(ctx, 0x7fff0000, nr, 0):
            raise RuntimeError("seccomp rule failure")
    if lib.seccomp_load(ctx):
        raise RuntimeError("seccomp load failure")


def _actions(node):
    if not isinstance(node, ast.List) or not 1 <= len(node.elts) <= 8:
        raise ValueError("expected a short action list")
    if not all(isinstance(a, ast.Constant) and type(a.value) is str for a in node.elts):
        raise ValueError("literal names only")
    return [a.value for a in node.elts]


def _parse(source):
    tree = ast.parse(source)
    match tree.body:
        case [ast.FunctionDef(name="skill", args=args, body=[ast.Return(value=out)],
                              decorator_list=[], returns=None) as func]:
            if (getattr(func, "type_params", []) or args.posonlyargs or args.kwonlyargs
                    or args.vararg or args.kwarg or args.defaults or len(args.args) != 1
                    or args.args[0].arg != "obs" or args.args[0].annotation):
                raise ValueError("bad signature")
        case _:
            raise ValueError("expected def skill(obs) with one return")
    match out:
        case ast.IfExp(test=ast.Compare(left=ast.Constant(value=str() as text),
                                        ops=[ast.In()], comparators=[ast.Name(id="obs")]),
                       body=yes, orelse=no):
            return text, _actions(yes), _actions(no)
        case _:
            return "", _actions(out), []


def _worker():
    _restrict()
    # Confirm kernel denials independently of the grammar.
    for probe in (lambda: os.open("/dev/null", os.O_WRONLY), socket.socket):
        try:
            probe()
        except PermissionError:
            continue
        raise RuntimeError("unexpected permission")
    source, obs, actions = json.loads(sys.stdin.buffer.read(131072))
    needle, yes, no = _parse(source)
    if any(a not in actions for a in yes + no):
        raise ValueError("unknown action")
    print(json.dumps(yes if needle in obs else no))


def run_fixture(source, obs, actions):
    if len(source.encode()) > 2048 or len(obs.encode()) > 32768:
        raise ValueError("oversized input")
    data = json.dumps([source, obs, list(actions)], ensure_ascii=False).encode()
    if len(data) >= 131072:
        raise ValueError("oversized request")
    worker = subprocess.run([sys.executable, "-I", "-S", str(Path(__file__).resolve())],
                            input=data, env={}, cwd="/", close_fds=True,
                            capture_output=True, timeout=3)
    if worker.returncode:
        raise ValueError("skill rejected or isolation unavailable")
    return json.loads(worker.stdout)


if __name__ == "__main__":
    _worker()
