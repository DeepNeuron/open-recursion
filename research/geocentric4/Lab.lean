import Std
namespace Lab

abbrev Site := Fin 3
abbrev World := Fin 4
def worlds : List World := [0,1,2,3]

/-- Literal hot cells of the three displayed tables, in north/east/west order. -/
def hot (l : Site) (w : World) (s : Site) : Bool :=
  if l == 0 then
    if s == 0 then w == 2 || w == 3 else if s == 1 then w == 1 else w == 3
  else if l == 1 then
    if s == 0 then w == 2 else if s == 1 then w == 1 || w == 3 else w != 3
  else
    if s == 0 then w != 2 else if s == 1 then w != 0 else w == 0 || w == 1

def obs (l first coldBranch hotBranch : Site) (w : World) : Bool × Bool :=
  let firstBit := hot l w first
  (firstBit, hot l w (if firstBit then hotBranch else coldBranch))

def identified (l a b c : Site) (w : World) : Bool :=
  worlds.all fun other => w == other || obs l a b c w != obs l a b c other

def count (l a b c : Site) := (worlds.filter (identified l a b c)).length

def coldSite (l : Site) : Site := if l == 0 then 1 else 0
def hotSite (l : Site) : Site := if l == 2 then 1 else 2

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000

theorem only_solution : ∀ l a b c : Site,
    count l a b c = 4 ↔ a = l ∧ b = coldSite l ∧ c = hotSite l := by decide

theorem fixed_limit : ∀ l a b : Site, count l a b b ≤ 2 := by decide

theorem swap_fails : ∀ l : Site, count l l (hotSite l) (coldSite l) = 0 := by decide

theorem all_sites_suffice : ∀ l : Site, ∀ u v : World,
    (hot l u 0 = hot l v 0 ∧ hot l u 1 = hot l v 1 ∧ hot l u 2 = hot l v 2) → u = v := by
  decide

/-- If a fixed pair gives the same readings, any deterministic claim
    based only on those readings must be wrong for at least one world. -/
theorem alias_bound (l a b : Site) (claim : Bool × Bool → World) :
    ∃ w : World, claim (obs l a b b w) ≠ w := by
  have bound : ∀ i j k : Site,
      ¬ (∀ x y : World, obs i j k k x = obs i j k k y → x = y) := by decide
  apply Classical.byContradiction
  intro no
  have right (w : World) : claim (obs l a b b w) = w :=
    Classical.byContradiction fun h => no ⟨w, h⟩
  apply bound l a b
  intro u v same
  exact (right u).symm.trans ((congrArg claim same).trans (right v))

#print axioms only_solution
#print axioms fixed_limit
#print axioms swap_fails
#print axioms all_sites_suffice
#print axioms alias_bound
end Lab
