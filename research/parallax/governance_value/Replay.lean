import Governance
open GovernanceValue

private def outcome (n : Nat) : Outcome :=
  ⟨n / 27, n / 9 % 3, n / 3 % 3, n % 3⟩

private def profile (n : Nat) : Profile := fun i =>
  match i with
  | 1 => n / 9
  | 2 => n / 3 % 3
  | 3 => n % 3
  | _ => 0

def main : IO Unit := do
  for i in [:81] do
    for j in [:81] do
      let v := if Better (outcome i) (outcome j) then 1 else 0
      IO.println s!"pair {i} {j} {v}"
  for i in [:27] do
    for j in [:27] do
      for cap in [:4] do
        for limit in [:3] do
          let v := ceiling [profile i, profile j] cap limit
          IO.println s!"share {i} {j} {cap} {limit} {v}"
