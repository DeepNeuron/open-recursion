import Panel

/- Supplemental pair, designed after the registered comparison. -/
namespace OrbitLoop

theorem juniper : Goal := by
  exact close
    (link ⟨3,0,0,3⟩ (by decide))
    (link ⟨3,0,0,3⟩ (by decide))
    (link ⟨3,0,0,3⟩ (by decide))
    box (by unfold Lists; decide)

theorem elm : Goal := by
  exact close
    (link ⟨1,2,2,1⟩ (by decide))
    (link ⟨1,2,2,1⟩ (by decide))
    (link ⟨1,2,2,1⟩ (by decide))
    box (by unfold Lists; decide)

end OrbitLoop
