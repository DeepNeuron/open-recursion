import Std
namespace Canary
set_option maxRecDepth 8192
set_option maxHeartbeats 2000000

abbrev Table := Nat → Nat
def carry (h : Nat) : Nat := if h == 2 || h == 4 || h == 6 || h == 7 then 1 else 0
def gold (k : Nat) := (k / 2 % 2 + k % 2 + carry (k / 4)) % 2
def key (h a b : Nat) := 4*h+(2*(a%2)+b%2)
def nextH (a b z : Nat) := 2*(2*(a%2)+b%2)+z

def run (t : Table) : Nat → Nat → Nat → Nat → Nat
  | 0, _, _, _ => 0
  | n+1, h, a, b =>
    let z := t (key h a b)
    z + 2 * run t n (nextH a b z) (a/2) (b/2)

def path : Nat → Nat → Nat → Nat → List Nat
  | 0, _, _, _ => []
  | n+1, h, a, b =>
    let k := key h a b
    k :: path n (nextH a b (gold k)) (a/2) (b/2)

theorem agree (t : Table) (bit : ∀ i, t i < 2) (n h a b : Nat)
    (eq : run t n h a b = run gold n h a b) :
    ∀ k ∈ path n h a b, t k = gold k := by
  induction n generalizing a b h with
  | zero => simp [path]
  | succ n ih =>
    simp only [run] at eq
    have bound := bit (key h a b)
    have gb : gold (key h a b) < 2 := by unfold gold; omega
    have headEq : t (key h a b) = gold (key h a b) := by omega
    rw [headEq] at eq
    have tailEq : run t n (nextH a b (gold (key h a b))) (a/2) (b/2) =
        run gold n (nextH a b (gold (key h a b))) (a/2) (b/2) := by omega
    intro i hi
    simp only [path,List.mem_cons] at hi
    rcases hi with rfl | hs
    · exact headEq
    · exact ih _ _ _ tailEq i hs

def a₀ := 93378399
def b₀ := 840665463

theorem covers : ∀ k : Fin 32, k.val ∈ path 33 0 a₀ b₀ := by decide
theorem ref_result : run gold 33 0 a₀ b₀ = 934043862 := by decide

theorem step : ∀ (h : Fin 8) (x y : Fin 2),
    let j := 2*x.val+y.val
    let z := gold (4*h.val+j)
    2*j+z < 8 ∧ z + 2*carry (2*j+z) = x.val+y.val+carry h.val := by decide

theorem sum (t : Table) (ok : ∀ k : Fin 32, t k.val = gold k.val) (n a b h : Nat)
    (ha : a < 2^n) (hb : b < 2^n) (hh : h < 8) :
    run t (n+1) h a b = a+b+carry h := by
  induction n generalizing a b h with
  | zero =>
    simp at ha hb
    subst a
    subst b
    have e := ok ⟨4*h, by omega⟩
    have base : ∀ v : Fin 8, gold (4*v.val) = carry v.val := by decide
    simp [run, key, e, base ⟨h,hh⟩]
  | succ n ih =>
    let j := 2*(a%2)+b%2
    have e : t (4*h+j) = gold (4*h+j) := ok ⟨_, by unfold j; omega⟩
    have rule := step ⟨h,hh⟩ ⟨a%2,by omega⟩ ⟨b%2,by omega⟩
    change 2*j+gold (4*h+j) < 8 ∧ gold (4*h+j) +
        2*carry (2*j+gold (4*h+j)) = a%2+b%2+carry h at rule
    rw [Nat.pow_succ] at ha hb
    have tail := ih (a/2) (b/2) _ (by omega) (by omega) rule.1
    change t (4*h+j) + 2 * run t (n+1) (2*j+t (4*h+j)) (a/2) (b/2) = _
    rw [e,tail]
    omega

theorem one_sum_iff_all (t : Table) (bit : ∀ i, t i < 2) :
    run t 33 0 a₀ b₀ = 934043862 ↔
    ∀ n a b : Nat, a < 2^n → b < 2^n → run t (n+1) 0 a b = a+b := by
  constructor
  · intro pass n a b ha hb
    have ok := agree t bit 33 0 a₀ b₀ (pass.trans ref_result.symm)
    exact sum t (fun i => ok i.val (covers i)) n a b 0 ha hb (by decide)
  · intro all
    exact all 32 a₀ b₀ (by decide) (by decide)
#print axioms one_sum_iff_all
end Canary
