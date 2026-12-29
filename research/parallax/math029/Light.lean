namespace Joint

/-- Bias and signed evaluation weight, each in hundredths. -/
def probes : List (Int × Int) := [(56,2508),(76,-9856),(88,13300),(96,-5852)]

def expense (x c j : Nat) :=
  c * (100+x)^j * 100^33 * 10^9 / (100 * (100-x)^j * (100+x)^33) + 1

theorem light :
    ((List.range 4).all fun j =>
      (probes.map fun (x,c) => c*x^j).sum == (if j == 0 then 100 else 0)) = true ∧
    (probes.map fun (x,c) => (c:Int)*((100:Int)+x)^6).sum.natAbs < 14*100^7 ∧
    (probes.map fun (x,c) => (c:Int)*((100:Int)+x)^4*((100:Int)-x)^2).sum.natAbs < 4*100^7 ∧
    (probes.map fun (x,c) =>
       ((List.range 3).map (expense x.natAbs c.natAbs)).sum).sum < 295000 ∧
    (14*(13+12*128+23*4096)+4*8192)*10^6 < (5:Nat)*2^39 ∧
    295+5 = (300:Nat) := by decide +kernel

end Joint
#print axioms Joint.light
