"""Run two isolated upstream methods in a disposable headless Godot project."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile


def source(name, oid):
    raw = (Path(sys.argv[1])/name).read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(raw)+raw).hexdigest() != oid:
        raise ValueError(name)
    return raw.decode()


gut = source('awaiter.gd', '0f9b1ef5df0acbafa14adc7cf9cd72ebe543b31a')
gdu = source('GdObjects.gd', '29707a49c4ca5b6d827ea05fa5977104f18a6427')



def extract(name):
    chunk = gdu.split('static func '+name+'(', 1)[1].split('\nstatic func ', 1)[0]
    return 'static func '+name+'('+chunk.split('\n@', 1)[0].expandtabs(4)


program = """extends SceneTree
class Inner extends RefCounted:
    var value := 1
class Single extends RefCounted:
    var first := Inner.new()
class Double extends RefCounted:
    var first := Inner.new()
    var second := Inner.new()
class Counter extends Node:
    var n := 0
    func _physics_process(_delta):
        n += 1

func _initialize():
    call_deferred("check")

func check():
    var cmp = load("res://cmp.gd")
    var x = Double.new()
    var y = Double.new()
    print("objects ", cmp.equals(Single.new(), Single.new()), " ", cmp.equals(x,y))
    print("shared mismatch ", cmp.equals([x.first,x.first], [y.first,changed()]))
    print("fresh mismatch ", cmp.equals([x.first,x.second], [y.first,changed()]))
    var timer = load("res://wait.gd").new()
    root.add_child(timer)
    var counter = Counter.new()
    root.add_child(counter)
    await physics_frame
    for n in [1, 2, 4]:
        var series = []
        for i in 4:
            var before = counter.n
            timer.wait_physics_frames(n)
            await timer.timeout
            series.append(counter.n - before)
        print("chained ", n, " ", series)
    var before = counter.n
    for i in 4:
        await physics_frame
    print("four raw ", counter.n - before)
    quit()

func changed():
    var x = Inner.new()
    x.value = 2
    return x
"""

with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p/'project.godot').write_text('config_version=5\n')
    (p/'wait.gd').write_text(gut.replace('GutUtils.get_logger()', 'null')
                            .replace('var disabled = false', 'var disabled = true'))
    (p/'cmp.gd').write_text("""extends RefCounted
enum CompareMode { OBJECT_REFERENCE, PARAMETER_DEEP_TEST }
class GdUnitArgumentMatcher extends RefCounted:
    func is_match(_value): return false
class GdUnitSettings:
    static func is_strict_number_type_compare(): return true
""" + '\n\n'.join(extract(k) for k in ('obj2dict', 'equals', '_equals', '_is_type_equivalent')))
    (p/'check.gd').write_text(program)
    result = subprocess.run(['godot', '--headless', '--path', tmp, '--script', 'check.gd',
                    '--quit-after', '600'], check=True, timeout=18, text=True, capture_output=True)

    print(result.stdout)
    if 'ERROR:' in result.stderr or 'four raw 4' not in result.stdout:
        raise RuntimeError(result.stderr or 'incomplete frame probe')
    for line in ('objects true false', 'shared mismatch true', 'fresh mismatch false',
                 'chained 1 [2, 2, 2, 2]', 'chained 2 [3, 3, 3, 3]', 'chained 4 [5, 5, 5, 5]'):
        assert line in result.stdout, line
