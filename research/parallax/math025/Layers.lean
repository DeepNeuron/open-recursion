/- Exact MATH-025 witness at n = 441. Positive and negative parts
   encode integers without machine rounding. All coefficients are
   in ascending odd monomials, with the specified common denominator.
   A true contact flag denotes saturation at -1. -/
namespace Layers
set_option maxRecDepth 16000
set_option maxHeartbeats 8000000

def oldDen : Nat := 882^21
def old (x : Nat) : Nat × Nat :=
  (1704476419463572869491258940972083611874897940598655623888896 * x^1 +
    4461406894606402575932276966283386793878068908785664 * x^5 +
    397553063459080369080880570819419483144192 * x^9 +
    4410176385121189222430791434240 * x^13 +
    7495766947113467904 * x^17 +
    1048576 * x^21,
   160677569309249588772200954940696175381518651749915688960 * x^3 +
    56803971919287239455752539480961933429574729728 * x^7 +
    1672506251431770302276747360398737408 * x^11 +
    7342913267527930066501632 * x^15 +
    4282490290176 * x^19)
def newDen : Nat := 154871408649058596409759647773687207116095594787704630511651863849954956279733284999547137794451282842528522340652551549530024752988972646400
def candidate (x : Nat) : Nat × Nat :=
  (3685266764453418770394157348915229410911440320987015096756652205565143305229343356435156614582493242668994400297991856225307940341750597360 * x^1 +
    9031677303417311117460792314084524043971193370221840200729576315033295434352129642519554479070336316586386055950384631550901798240 * x^5 +
    451653246156306598057608698701506686878144529257047656171743740971207161415248476611767897690421008471215230905302567600 * x^9,
   344783671779098720658065482113907396848857043374881575363619961421479292516938435720930858683143531479764332716792120382978728501616048 * x^3 +
    96562844053357991173984351809174440371430431828100204354908107672781322207486133764857288038299317178167972108963764510106464 * x^7 +
    768121076517043582766592146365272565976118292861577355459903609075523608736025944023090881651515961093610431829488 * x^11)
def contacts : List (Nat × Bool × Nat) := [
  (441, false, 6351768284955777851429133424554729157014660571708437226718161884669362030160570064804147398326834247508822783324835070396918075991200),
  (303, false, 189025122496556556153510502980248380802037700615961756809390361497139843853736729734926883043681457323240781531450490766765681780419000),
  (389, true, 36620876110007953852967432777420311237693496208766516658665474802934018513554294585700183646932400316250523167453196349297430050707200),
  (193, true, 1635587879396687564659832156023673583098113899053272411716001641440728093492921565546129931674064723280662195236973662630899390115727375),
  (65, false, 872441659693761439681240449507160736405376458381651563366556971683239090756196265802410057519433776380764815054967679067331004170941326375)]

abbrev Parts := Nat × Nat
def size (p : Parts) : Nat := (p.1 - p.2) + (p.2 - p.1)
def sub (a b : Parts) : Parts := (a.1 + b.2, a.2 + b.1)
def mult (a b : Parts) : Parts := (a.1*b.1+a.2*b.2, a.1*b.2+a.2*b.1)
def times (w : Nat) (a : Parts) : Parts := (w*a.1,w*a.2)
def total (xs : List Parts) : Parts := ((xs.map Prod.fst).sum, (xs.map Prod.snd).sum)
def zero (a : Parts) : Bool := a.1 == a.2

/-- Rows (positive sign sum, number of inputs on this layer).
    For edge energies we instead weight by binomial(440,i). -/
def rows (n : Nat) : List (Nat × Nat) :=
  ((List.range 221).foldl (fun (s : Nat × List (Nat × Nat)) i =>
    (s.1*(n-i)/(i+1), (441-2*i,s.1) :: s.2)) (1, [])).2

def integral (f : Nat → Parts) : Parts :=
  total ((rows 441).map fun t => times t.2 (f t.1))

def moment (j : Nat) : Nat := (integral fun x => (x^j,0)).1

def slope (p : Nat → Parts) : Parts := integral fun x => times x (p x)

theorem normalization : moment 0 = 2^440 ∧ moment 2 = 441*2^440 := by
  decide +kernel

theorem box : (rows 441).all (fun t =>
    size (candidate t.1) ≤ newDen && size (old t.1) ≤ oldDen) = true := by
  decide +kernel

theorem fixed : zero (sub (times oldDen (slope candidate))
    (times newDen (slope old))) = true := by decide +kernel

theorem aligned :
    let b := (slope candidate).1 - (slope candidate).2
    9269*(newDen*2^440) < 1000*b ∧ 1000*b < 9270*(newDen*2^440) := by
  decide +kernel

theorem tight : contacts.all (fun t =>
    t.2.2 > 0 && zero (sub (candidate t.1)
      (if t.2.1 then (0,newDen) else (newDen,0)))) = true := by decide +kernel

/-- Test the normal equation in all five first-moment-free directions. -/
def stationarity (j : Nat) : Bool :=
  let q := fun x => (moment 2 * x^j, moment (j+1) * x)
  let a := integral fun x => mult (candidate x) (q x)
  let b := total (contacts.map fun t =>
    let u := q t.1
    times t.2.2 (if t.2.1 then (u.2,u.1) else u))
  zero (sub a (times (2^440) (b.2,b.1)))

theorem kkt : [3,5,7,9,11].all stationarity = true := by decide +kernel

/-- Unnormalized variance numerator. -/
def energy (p : Nat → Parts) : Nat :=
  ((rows 441).map fun t => t.2 * (size (p t.1))^2).sum

/-- Sum over all 440-sign layers. Reflect positive midpoints, count
    the central edge once, and use half-differences later. -/
def edge (p : Nat → Parts) : Nat :=
  ((rows 440).map fun t =>
    if t.1 == 1 then t.2 * (2*size (p 1))^2
    else 2*t.2 * (size (sub (p t.1) (p (t.1-2))))^2).sum

theorem lower_energy :
    energy candidate * oldDen^2 < energy old * newDen^2 := by decide +kernel

theorem lower_influence :
    edge candidate * oldDen^2 < edge old * newDen^2 := by decide +kernel

def checkRatio (p : Nat → Parts) (d den lo hi : Nat) : Bool :=
  let num := d^2 * edge p * 2^440 * den^2
  let bot := 8 * (energy p)^2
  lo * bot < 100*num && 100*num < hi * bot

theorem ratios :
    checkRatio old 189 oldDen 20998 20999 = true ∧
    checkRatio candidate 99 newDen 5761 5762 = true := by decide +kernel

end Layers
#print axioms Layers.normalization
#print axioms Layers.box
#print axioms Layers.fixed
#print axioms Layers.aligned
#print axioms Layers.tight
#print axioms Layers.kkt
#print axioms Layers.lower_energy
#print axioms Layers.lower_influence
#print axioms Layers.ratios

/- Exploratory strengthening. The six weights bound all odd degree-11
   responses that have the required signs. The replacement has degree 13. -/
namespace Layers
set_option maxRecDepth 16000
set_option maxHeartbeats 8000000
def signDen : Nat := 16245555253714869390129246925311959745102457170482329457313952409037632812494794783659267203756384821123481600000
def preserve (x : Nat) : Parts :=
  (386733407429241368320372737363316927813946121809471029020879070723885837970461844449526877215069025424961011650 * x^1 +
    999055231260687473731263561983139508931244404006793343213466618097741705204672986895418748355837759769 * x^5 +
    75684301416370115738490752697697161649038404151008611621548404091487449251274831390595143252 * x^9 +
    297002579906189264962372926552004162283571834506908393745813401882939485908166529 * x^13,
   36388077522341348601432488419157506962723117906646327693391400382107903685169339866688870003877391008556539 * x^3 +
    12194832362611551268146222230125220539001155814310476270948288522974224120689819102059343626740862 * x^7 +
    236406662221276623715512745798742053354010946921549180941524623842298652607863155999799 * x^11)
def weightDen : Nat := 30881868807447690936874016615732309652746240
/-- Absolute node, negative node flag, negative weight flag, absolute numerator. -/
def nodes : List (Nat × Bool × Bool × Nat) := [
  (197, true, false, 268631352143189472301203060949464934429837650),
  (441, true, false, 7998090914198314344799770869520089433136512),
  (133, true, true, 330416979333649409047822678236469004524492050),
  (259, true, true, 105294198182072923621044125201914343824740693),
  (381, false, true, 33856600716030532884619179672082149300120555),
  (415, true, true, 28311199763203828386467966530983147736224000)]

def sameSign (x : Nat) : Bool :=
  let u := preserve x
  let v := old x
  (u.1 > u.2 && v.1 > v.2 || u.1 < u.2 && v.1 < v.2) &&
  size u ≤ signDen && 4 * size v * signDen ≤ 5 * size u * oldDen &&
  1000 * size (sub (times oldDen u) (times signDen v)) < 135 * signDen * oldDen

theorem signs : (rows 441).all (fun t => sameSign t.1) = true := by decide +kernel

theorem sign_fixed : zero (sub (times oldDen (slope preserve))
    (times signDen (slope old))) = true := by decide +kernel

theorem endpoint : zero (sub (preserve 441) (0,signDen)) = true ∧
    zero (sub (candidate 441) (newDen,0)) = true ∧
    zero (sub (old 441) (0,oldDen)) = true := by decide +kernel

theorem sign_ratio : checkRatio preserve 117 signDen 8046 8047 = true := by decide +kernel

def exactMoment (j : Nat) : Bool :=
  let u := total (nodes.map fun t =>
    let v := t.2.2.2 * t.1^j
    if t.2.1 == t.2.2.1 then (v,0) else (0,v))
  zero (sub (times (2^440) u) (weightDen * moment (j+1), 0))

theorem quadrature : [1,3,5,7,9,11].all exactMoment = true := by decide +kernel

theorem node_signs : nodes.all (fun t =>
    let v := old t.1
    if t.2.1 then decide (v.1 < v.2) else decide (v.1 > v.2)) = true := by
  decide +kernel

theorem positive_cap :
    ((nodes.map fun t => if t.2.2.1 then 0 else t.2.2.2).sum) < 9*weightDen := by
  decide +kernel

end Layers
#print axioms Layers.signs
#print axioms Layers.sign_fixed
#print axioms Layers.endpoint
#print axioms Layers.sign_ratio
#print axioms Layers.quadrature
#print axioms Layers.node_signs
#print axioms Layers.positive_cap
