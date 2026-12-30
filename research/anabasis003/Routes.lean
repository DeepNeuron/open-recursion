namespace Mutual

-- Evaluation only. These channel types are not visible to the dictionary solver.
theorem alpha (P Q R G : Prop) (pa : P) (_pb : Q) (_pc : R)
    (ra : P → G) (_rb : Q → G) (_rc : R → G) : G := ra pa

theorem beta (P Q R G : Prop) (_pa : P) (pb : Q) (_pc : R)
    (_ra : P → G) (rb : Q → G) (_rc : R → G) : G := rb pb

theorem gamma (P Q R G : Prop) (_pa : P) (_pb : Q) (pc : R)
    (_ra : P → G) (_rb : Q → G) (rc : R → G) : G := rc pc

end Mutual
