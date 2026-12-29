import Std

/- PARALLAX-025. A coordinate system survives a new instrument exactly when
   its code for each mode stays fixed, assuming a calibrated bijection.
   Codex (GPT-6), requested by Deep Prasad, 2026-12-26. -/
namespace Representation

theorem transfer {Raw Mode Code : Type} (encode : Raw → Code)
    (reference : Mode → Code) (decode : Code → Mode)
    (left : ∀ m, decode (reference m) = m)
    (right : ∀ c, reference (decode c) = c)
    (panel : List (Raw × Mode)) :
    (∀ r ∈ panel, decode (encode r.1) = r.2) ↔
    (∀ r ∈ panel, encode r.1 = reference r.2) := by
  constructor
  · intro good r hr
    rw [← good r hr, right]
  · intro stable r hr
    rw [stable r hr, left]

theorem collision {Raw Mode : Type} {x : Raw} {a b : Mode}
    {panel : List (Raw × Mode)} (ha : (x,a) ∈ panel) (hb : (x,b) ∈ panel)
    (hne : a ≠ b) (predict : Raw → Mode) :
    ¬ ∀ r ∈ panel, predict r.1 = r.2 := by
  intro ok
  exact hne ((ok _ ha).symm.trans (ok _ hb))

-- Channels A to F are encoded from the most to the least significant bit.
abbrev Row := Nat × Nat
inductive Expr where
  | R (a : Nat)
  | X (a b : Nat)
  | P (a b c : Nat)
  | M (a b c : Nat)
  | S (a b c : Nat)

open Expr

def bit (raw i : Nat) := raw / (2 ^ (5 - i)) % 2

def eval (raw : Nat) : Expr → Nat
  | R a => bit raw a
  | X a b => (bit raw a + bit raw b) % 2
  | P a b c => (bit raw a + bit raw b + bit raw c) % 2
  | M a b c => (bit raw a + bit raw b + bit raw c) / 2
  | S a b c => if bit raw a = 1 then bit raw b else bit raw c

-- The list contains the calibrated mode for each of 00, 01, 10 and 11.
abbrev Program := Expr × Expr × List Nat

def run (p : Program) (raw : Nat) : Nat :=
  p.2.2[2 * eval raw p.1 + eval raw p.2.1]?.getD 4

def hits (p : Option Program) (rows : List Row) : Nat :=
  match p with
  | none => 0
  | some q => (rows.filter fun r => run q r.1 == r.2).length

-- Generated panel
set_option maxRecDepth 8000
set_option maxHeartbeats 3000000
def dawn_0 : List Row := [(0, 0), (9, 0), (18, 0), (27, 0), (4, 1), (13, 1), (22, 1), (31, 1), (32, 2), (41, 2), (50, 2), (59, 2), (36, 3), (45, 3), (54, 3), (63, 3)]
def dawn_1 : List Row := [(1, 0), (10, 0), (19, 0), (24, 0), (5, 1), (14, 1), (23, 1), (28, 1), (33, 2), (42, 2), (51, 2), (56, 2), (37, 3), (46, 3), (55, 3), (60, 3)]
def dawn_2 : List Row := [(2, 0), (11, 0), (16, 0), (25, 0), (6, 1), (15, 1), (20, 1), (29, 1), (34, 2), (43, 2), (48, 2), (57, 2), (38, 3), (47, 3), (52, 3), (61, 3)]
def dawn_3 : List Row := [(3, 0), (8, 0), (17, 0), (26, 0), (7, 1), (12, 1), (21, 1), (30, 1), (35, 2), (40, 2), (49, 2), (58, 2), (39, 3), (44, 3), (53, 3), (62, 3)]
def dawn_panel := [dawn_0, dawn_1, dawn_2, dawn_3]
theorem possible_dawn :
    dawn_panel.map (hits (some ((R 0), (R 3), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_dawn_private :
    dawn_panel.map (hits (some ((P 1 3 4), (X 0 3), [0, 2, 3, 1]))) = [16, 8, 0, 8] :=
  by decide +kernel
theorem check_dawn_shared :
    dawn_panel.map (hits (some ((P 1 3 4), (R 0), [0, 2, 1, 3]))) = [16, 8, 0, 8] :=
  by decide +kernel
def drift_0 : List Row := [(0, 0), (17, 0), (14, 0), (31, 0), (2, 1), (19, 1), (12, 1), (29, 1), (32, 2), (49, 2), (46, 2), (63, 2), (34, 3), (51, 3), (44, 3), (61, 3)]
def drift_1 : List Row := [(16, 0), (7, 0), (30, 0), (9, 0), (18, 1), (5, 1), (28, 1), (11, 1), (48, 2), (39, 2), (62, 2), (41, 2), (50, 3), (37, 3), (60, 3), (43, 3)]
def drift_2 : List Row := [(6, 0), (23, 0), (8, 0), (25, 0), (4, 1), (21, 1), (10, 1), (27, 1), (38, 2), (55, 2), (40, 2), (57, 2), (36, 3), (53, 3), (42, 3), (59, 3)]
def drift_3 : List Row := [(22, 0), (1, 0), (24, 0), (15, 0), (20, 1), (3, 1), (26, 1), (13, 1), (54, 2), (33, 2), (56, 2), (47, 2), (52, 3), (35, 3), (58, 3), (45, 3)]
def drift_panel := [drift_0, drift_1, drift_2, drift_3]
theorem possible_drift :
    drift_panel.map (hits (some ((R 0), (X 3 4), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_drift_private :
    drift_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_drift_shared :
    drift_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
def relay_0 : List Row := [(0, 0), (9, 0), (54, 0), (63, 0), (2, 1), (11, 1), (52, 1), (61, 1), (16, 2), (25, 2), (38, 2), (47, 2), (18, 3), (27, 3), (36, 3), (45, 3)]
def relay_1 : List Row := [(8, 0), (7, 0), (62, 0), (49, 0), (10, 1), (5, 1), (60, 1), (51, 1), (24, 2), (23, 2), (46, 2), (33, 2), (26, 3), (21, 3), (44, 3), (35, 3)]
def relay_2 : List Row := [(6, 0), (15, 0), (48, 0), (57, 0), (4, 1), (13, 1), (50, 1), (59, 1), (22, 2), (31, 2), (32, 2), (41, 2), (20, 3), (29, 3), (34, 3), (43, 3)]
def relay_3 : List Row := [(14, 0), (1, 0), (56, 0), (55, 0), (12, 1), (3, 1), (58, 1), (53, 1), (30, 2), (17, 2), (40, 2), (39, 2), (28, 3), (19, 3), (42, 3), (37, 3)]
def relay_panel := [relay_0, relay_1, relay_2, relay_3]
theorem possible_relay :
    relay_panel.map (hits (some ((X 0 1), (X 3 4), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_relay_private :
    relay_panel.map (hits (some ((X 0 1), (X 0 4), [0, 1, 2, 3]))) = [16, 8, 0, 8] :=
  by decide +kernel
theorem check_relay_shared :
    relay_panel.map (hits (some ((X 0 1), (X 0 4), [0, 1, 2, 3]))) = [16, 8, 0, 8] :=
  by decide +kernel
def current_0 : List Row := [(0, 0), (25, 0), (46, 0), (55, 0), (2, 1), (27, 1), (44, 1), (53, 1), (8, 2), (17, 2), (38, 2), (63, 2), (10, 3), (19, 3), (36, 3), (61, 3)]
def current_1 : List Row := [(1, 0), (30, 0), (47, 0), (48, 0), (3, 1), (28, 1), (45, 1), (50, 1), (9, 2), (22, 2), (39, 2), (56, 2), (11, 3), (20, 3), (37, 3), (58, 3)]
def current_2 : List Row := [(6, 0), (31, 0), (40, 0), (49, 0), (4, 1), (29, 1), (42, 1), (51, 1), (14, 2), (23, 2), (32, 2), (57, 2), (12, 3), (21, 3), (34, 3), (59, 3)]
def current_3 : List Row := [(7, 0), (24, 0), (41, 0), (54, 0), (5, 1), (26, 1), (43, 1), (52, 1), (15, 2), (16, 2), (33, 2), (62, 2), (13, 3), (18, 3), (35, 3), (60, 3)]
def current_panel := [current_0, current_1, current_2, current_3]
theorem possible_current :
    current_panel.map (hits (some ((P 0 1 2), (X 3 4), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_current_private :
    current_panel.map (hits (some ((X 0 4), (P 1 2 4), [0, 2, 3, 1]))) = [16, 8, 0, 8] :=
  by decide +kernel
theorem check_current_shared :
    current_panel.map (hits (some ((X 0 4), (P 1 2 4), [0, 2, 3, 1]))) = [16, 8, 0, 8] :=
  by decide +kernel
def arc_0 : List Row := [(0, 0), (11, 0), (21, 0), (38, 0), (1, 1), (10, 1), (20, 1), (39, 1), (24, 2), (43, 2), (53, 2), (62, 2), (25, 3), (42, 3), (52, 3), (63, 3)]
def arc_1 : List Row := [(3, 0), (13, 0), (22, 0), (32, 0), (2, 1), (12, 1), (23, 1), (33, 1), (27, 2), (45, 2), (54, 2), (56, 2), (26, 3), (44, 3), (55, 3), (57, 3)]
def arc_2 : List Row := [(5, 0), (14, 0), (16, 0), (35, 0), (4, 1), (15, 1), (17, 1), (34, 1), (29, 2), (46, 2), (48, 2), (59, 2), (28, 3), (47, 3), (49, 3), (58, 3)]
def arc_3 : List Row := [(6, 0), (8, 0), (19, 0), (37, 0), (7, 1), (9, 1), (18, 1), (36, 1), (30, 2), (40, 2), (51, 2), (61, 2), (31, 3), (41, 3), (50, 3), (60, 3)]
def arc_panel := [arc_0, arc_1, arc_2, arc_3]
theorem possible_arc :
    arc_panel.map (hits (some ((M 0 1 2), (P 3 4 5), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_arc_private :
    arc_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_arc_shared :
    arc_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
def shutter_0 : List Row := [(0, 0), (17, 0), (34, 0), (44, 0), (3, 1), (21, 1), (38, 1), (47, 1), (8, 2), (25, 2), (50, 2), (60, 2), (11, 3), (29, 3), (54, 3), (63, 3)]
def shutter_1 : List Row := [(1, 0), (18, 0), (36, 0), (40, 0), (5, 1), (22, 1), (39, 1), (43, 1), (9, 2), (26, 2), (52, 2), (56, 2), (13, 3), (30, 3), (55, 3), (59, 3)]
def shutter_2 : List Row := [(2, 0), (20, 0), (32, 0), (41, 0), (6, 1), (23, 1), (35, 1), (45, 1), (10, 2), (28, 2), (48, 2), (57, 2), (14, 3), (31, 3), (51, 3), (61, 3)]
def shutter_3 : List Row := [(4, 0), (16, 0), (33, 0), (42, 0), (7, 1), (19, 1), (37, 1), (46, 1), (12, 2), (24, 2), (49, 2), (58, 2), (15, 3), (27, 3), (53, 3), (62, 3)]
def shutter_panel := [shutter_0, shutter_1, shutter_2, shutter_3]
theorem possible_shutter :
    shutter_panel.map (hits (some ((S 0 1 2), (M 3 4 5), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_shutter_private :
    shutter_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_shutter_shared :
    shutter_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
def tilt_0 : List Row := [(0, 0), (3, 0), (44, 0), (58, 0), (5, 1), (19, 1), (60, 1), (63, 1), (8, 2), (11, 2), (36, 2), (50, 2), (13, 3), (27, 3), (52, 3), (55, 3)]
def tilt_1 : List Row := [(1, 0), (6, 0), (56, 0), (42, 0), (17, 1), (22, 1), (61, 1), (47, 1), (9, 2), (14, 2), (48, 2), (34, 2), (25, 3), (30, 3), (53, 3), (39, 3)]
def tilt_2 : List Row := [(4, 0), (18, 0), (40, 0), (43, 0), (20, 1), (23, 1), (45, 1), (59, 1), (12, 2), (26, 2), (32, 2), (35, 2), (28, 3), (31, 3), (37, 3), (51, 3)]
def tilt_3 : List Row := [(16, 0), (2, 0), (41, 0), (46, 0), (21, 1), (7, 1), (57, 1), (62, 1), (24, 2), (10, 2), (33, 2), (38, 2), (29, 3), (15, 3), (49, 3), (54, 3)]
def tilt_panel := [tilt_0, tilt_1, tilt_2, tilt_3]
theorem possible_tilt :
    tilt_panel.map (hits (some ((X 0 2), (M 1 3 5), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_tilt_private :
    tilt_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_tilt_shared :
    tilt_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
def echo_0 : List Row := [(0, 0), (11, 0), (44, 0), (54, 0), (8, 1), (3, 1), (36, 1), (62, 1), (16, 2), (27, 2), (45, 2), (55, 2), (24, 3), (19, 3), (37, 3), (63, 3)]
def echo_1 : List Row := [(10, 0), (41, 0), (38, 0), (20, 0), (2, 1), (33, 1), (46, 1), (28, 1), (26, 2), (57, 2), (39, 2), (21, 2), (18, 3), (49, 3), (47, 3), (29, 3)]
def echo_2 : List Row := [(40, 0), (35, 0), (4, 0), (30, 0), (32, 1), (43, 1), (12, 1), (22, 1), (56, 2), (51, 2), (5, 2), (31, 2), (48, 3), (59, 3), (13, 3), (23, 3)]
def echo_3 : List Row := [(34, 0), (1, 0), (14, 0), (60, 0), (42, 1), (9, 1), (6, 1), (52, 1), (50, 2), (17, 2), (15, 2), (61, 2), (58, 3), (25, 3), (7, 3), (53, 3)]
def echo_panel := [echo_0, echo_1, echo_2, echo_3]
theorem possible_echo :
    echo_panel.map (hits (some ((S 3 5 1), (P 0 4 2), [0,1,2,3]))) = [16,16,16,16] := by decide +kernel
theorem check_echo_private :
    echo_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_echo_shared :
    echo_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
def sealed_0 : List Row := [(0, 0), (17, 0), (14, 0), (31, 0), (0, 1), (17, 1), (14, 1), (31, 1), (32, 2), (49, 2), (46, 2), (63, 2), (32, 3), (49, 3), (46, 3), (63, 3)]
def sealed_1 : List Row := [(16, 0), (7, 0), (30, 0), (9, 0), (16, 1), (7, 1), (30, 1), (9, 1), (48, 2), (39, 2), (62, 2), (41, 2), (48, 3), (39, 3), (62, 3), (41, 3)]
def sealed_2 : List Row := [(6, 0), (23, 0), (8, 0), (25, 0), (6, 1), (23, 1), (8, 1), (25, 1), (38, 2), (55, 2), (40, 2), (57, 2), (38, 3), (55, 3), (40, 3), (57, 3)]
def sealed_3 : List Row := [(22, 0), (1, 0), (24, 0), (15, 0), (22, 1), (1, 1), (24, 1), (15, 1), (54, 2), (33, 2), (56, 2), (47, 2), (54, 3), (33, 3), (56, 3), (47, 3)]
def sealed_panel := [sealed_0, sealed_1, sealed_2, sealed_3]
theorem blocked_0 (f : Nat → Nat) :
    ¬ ∀ r ∈ sealed_0, f r.1 = r.2 :=
  collision (x := 0) (a := 0) (b := 1) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) f
theorem blocked_1 (f : Nat → Nat) :
    ¬ ∀ r ∈ sealed_1, f r.1 = r.2 :=
  collision (x := 16) (a := 0) (b := 1) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) f
theorem blocked_2 (f : Nat → Nat) :
    ¬ ∀ r ∈ sealed_2, f r.1 = r.2 :=
  collision (x := 6) (a := 0) (b := 1) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) f
theorem blocked_3 (f : Nat → Nat) :
    ¬ ∀ r ∈ sealed_3, f r.1 = r.2 :=
  collision (x := 22) (a := 0) (b := 1) (by decide +kernel)
    (by decide +kernel) (by decide +kernel) f
theorem check_sealed_private :
    sealed_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel
theorem check_sealed_shared :
    sealed_panel.map (hits none) = [0, 0, 0, 0] :=
  by decide +kernel

-- Post hoc comparison of two recorded first coordinates.
theorem dawn_alias :
    (dawn_0.all fun r => eval r.1 (P 1 3 4) == eval r.1 (R 3)) = true ∧
    (dawn_2.all fun r => eval r.1 (P 1 3 4) != eval r.1 (R 3)) = true ∧
    dawn_panel.map (hits (some (R 3, R 0, [0,2,1,3]))) = [16,16,16,16] :=
  by decide +kernel

end Representation
