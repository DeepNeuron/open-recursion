"""Bind Python's language extension sets to Lean replay and decision checks."""
import verify


def literal(tree):
    if type(tree) is bool:
        return "(.stop " + str(tree).lower() + ")"
    q, lo, hi = tree
    return f"(.ask {q} {literal(lo)} {literal(hi)})"


def main():
    # Bit i denotes the response word 2*i. All outputs at zero are low.
    languages = {}
    for world in verify.WORLDS:
        indices = [sum(b << k for k, b in enumerate(f))//2 for f in verify.language(world)]
        languages[verify.index(world)] = sum(1 << i for i in indices)
    distinct = sorted(set(languages.values()))
    buckets = [sum(1 << w for w in range(64) if languages[w] == lang) for lang in distinct]
    print("""import License
open Forgetting
set_option maxRecDepth 5000
set_option maxHeartbeats 2000000
inductive Audit where
  | stop (yes : Bool)
  | ask (q : Nat) (low high : Audit)

def walk (w : Nat) : Audit → Bool × Nat
  | .stop b => (b, 0)
  | .ask q l r =>
    let result := if w.testBit q then walk w r else walk w l
    (result.1, result.2+1)

def correct (tree : Audit) (good : Nat) :=
  (List.range 64).all fun w => (walk w tree).1 == good.testBit w

def total (tree : Audit) := ((List.range 64).map fun w => (walk w tree).2).sum

def column (r : Nat) := (List.range 128).foldl (fun mask i =>
  if (2*i).testBit (r/2) == (r%2 == 1) then mask + 2^i else mask) 0
""")
    columns = [sum(1 << i for i in range(128) if ((2*i >> (r//2)) & 1) == r % 2)
               for r in range(16)]
    print(f"def cols : List Nat := {columns}")
    print("theorem masks : (List.range 16).map column = cols := by decide")
    print("def groups : List (Nat × Nat) := [" +
          ", ".join(f"({lang},{b})" for lang, b in zip(distinct, buckets, strict=True))+"]")
    print("""
def compatible (rows : List Nat) :=
  rows.foldl (fun x r => x &&& cols[r]!) (2^128-1)
def safeWorlds (archive kept : List Nat) :=
  groups.foldl (fun result g =>
    if g.1 &&& compatible archive == g.1 &&& compatible kept
    then result + g.2 else result) (0 : Nat)
""")
    packet = verify.frozen()
    for i, (key, entry) in enumerate(packet["policies"].items()):
        print(f'def tree{i} : Audit := {literal(verify.parse(entry["tree"]))}')
        print(f'theorem plan{i} : correct tree{i} {int(key,16)} = true ∧ '
              f'total tree{i} = {entry["total"]} := by decide')

    def rows(seq):
        return [2*x+b for x, b in seq]
    for (full, kept), key in zip(verify.panel(), packet["keys"], strict=True):
        print(f"example : safeWorlds {rows(full)} {rows(kept)} = {int(key,16)} := by decide")
    for name in ("conjunction exclude spike interpolate expansionBreaks criterion shrink "
                 "noLicense liftMono twoAnswers shortCertificate universal oneAnswer "
                 "masks plan0 plan1").split():
        print(f"#print axioms {name}")


if __name__ == "__main__":
    main()
