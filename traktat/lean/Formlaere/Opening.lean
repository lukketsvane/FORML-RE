import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-! Eit fast tverrsnitt gjennom to parallelle kantar.
Alle forflyttingar har den same positive retninga. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Opening

def width (l r : ℝ) := r - l
def centre (l r : ℝ) := (l + r) / 2

--@ 1.2111 2.004 2.0041 5.151 5.1511 7.3301 | P | Endringane i breidd og midtpunkt fylgjer av dei to forskyvingane, uavhengig av utgangsstillinga.
theorem displacement (l r u v : ℝ) :
    width (l+u) (r+v) - width l r = v-u ∧
    centre (l+u) (r+v) - centre l r = (u+v)/2 := by
  unfold width centre
  constructor <;> ring

--@ 1.2111 2.004 2.0041 3.0031 5.151 5.1511 | P | Breidda står fast nett ved like forskyvingar. Midten står fast nett ved motsette forskyvingar.
theorem holding (l r u v : ℝ) :
    (width (l+u) (r+v) = width l r ↔ v = u) ∧
    (centre (l+u) (r+v) = centre l r ↔ v = -u) := by
  unfold width centre
  constructor <;> constructor <;> intro h <;> linarith

--@ 1.322 1.3221 1.3223 2.004 2.0041 | P | To fastlagde mål bestemmer begge kantane.
theorem both (l r l' r' : ℝ) (hw : width l r = width l' r')
    (hc : centre l r = centre l' r') : l = l' ∧ r = r' := by
  unfold width at hw
  unfold centre at hc
  constructor <;> linarith

--@ 1.22311 1.322 1.3223 2.004 2.0041 | D | Me kan halda breidda og endre midten. Ein stiv sambandsdel gjev ikkje ei endring av breidda.
theorem slide (l r u : ℝ) (h : u ≠ 0) :
    width (l+u) (r+u) = width l r ∧ centre (l+u) (r+u) ≠ centre l r := by
  refine ⟨(holding l r u u).1.mpr rfl, ?_⟩
  intro c
  apply h
  linarith [(holding l r u u).2.mp c]

--@ 4.51 | P | Kvar sams føreseiing bommar med minst halve avstanden i eitt tilfelle.
theorem half_gap (a b p : ℝ) :
    |a-b|/2 ≤ |p-a| ∨ |a-b|/2 ≤ |p-b| := by
  have t : |a-b| ≤ |p-a| + |p-b| := by
    rw [abs_sub_comm p a]
    exact abs_sub_le a p b
  by_cases h : |a-b|/2 ≤ |p-a|
  · exact Or.inl h
  · exact Or.inr (by linarith)

--@ 4.51 | P | Midtpunktet når grensa i begge tilfelle. Ingen større universell nedre grense går an.
theorem best_common (a b : ℝ) :
    |(a+b)/2-a| = |a-b|/2 ∧ |(a+b)/2-b| = |a-b|/2 := by
  rw [show (a+b)/2-a = -((a-b)/2) by ring, show (a+b)/2-b = (a-b)/2 by ring]
  simp [abs_div]

/-- Første krav held venstre kant, andre held breidda,
tredje flytter høgre kant a. Ulik toleranse for kvart krav. -/
def fits (a l w r u v : ℝ) :=
  |u| ≤ l ∧ |v-u| ≤ w ∧ |a-v| ≤ r

--@ 5.2101 5.21011 5.21013 | P | Kva to som helst av dei tre krava kan oppfyllast med null avvik. Når høgre kant skal flyttast, kan ikkje alle tre oppfyllast med null avvik.
theorem pairwise (a : ℝ) (ha : a ≠ 0) :
    (∃ u v : ℝ, u = 0 ∧ v-u = 0) ∧
    (∃ u v : ℝ, v-u = 0 ∧ v = a) ∧
    (∃ u v : ℝ, u = 0 ∧ v = a) ∧
    ¬ ∃ u v, fits a 0 0 0 u v := by
  refine ⟨⟨0,0,rfl,sub_self _⟩,⟨a,a,sub_self _,rfl⟩,⟨0,a,rfl,rfl⟩,?_⟩
  rintro ⟨u,v,h⟩
  simp [fits] at h
  exact ha (by obtain ⟨l,w,r⟩ := h; linarith)

--@ 5.2101 5.21012 5.210131 5.210132 | P | Tre krav til ei opning er sameinlege nett når flyttinga er høgst summen av toleransane. Den løysinga me bygg, let aldri kantane krysse kvarandre.
theorem tolerances {a l w r : ℝ} (ha : 0 ≤ a) (hl : 0 ≤ l) (hw : 0 ≤ w) (hr : 0 ≤ r) :
    (∃ u v, 0 ≤ u ∧ u ≤ v ∧ v ≤ a ∧ fits a l w r u v) ↔ a ≤ l+w+r := by
  constructor
  · rintro ⟨u,v,_,_,_,h1,h2,h3⟩
    linarith [(abs_le.mp h1).2,(abs_le.mp h2).2,(abs_le.mp h3).2]
  · intro h
    by_cases h1 : a ≤ l
    · exact ⟨a,a,ha,le_rfl,le_rfl,by simpa [fits, abs_of_nonneg ha, hw, hr] using h1⟩
    by_cases h2 : a ≤ l+w
    · refine ⟨l,a,hl,by linarith,le_rfl,?_⟩
      simp only [fits, abs_le]
      constructor
      · constructor <;> linarith
      · constructor <;> constructor <;> linarith
    · refine ⟨l,l+w,hl,by linarith,by linarith,?_⟩
      simp only [fits, abs_le]
      constructor
      · constructor <;> linarith
      · constructor <;> constructor <;> linarith

--@ 5.2101 5.21012 5.210131 5.210132 | P | Utan ekstra avgrensing på rørslene er a/3 den minste felles toleransen. Ved grensa er begge kantane eintydig fastlagde.
theorem thirds (a : ℝ) (ha : 0 ≤ a) :
    fits a (a/3) (a/3) (a/3) (a/3) (2*a/3) ∧
    (∀ e u v, fits a e e e u v → a/3 ≤ e) ∧
    (∀ u v, fits a (a/3) (a/3) (a/3) u v → u = a/3 ∧ v = 2*a/3) := by
  constructor
  · simp only [fits, abs_le]
    constructor
    · constructor <;> linarith
    · constructor <;> constructor <;> linarith
  constructor
  · rintro e u v ⟨h1,h2,h3⟩
    linarith [(abs_le.mp h1).2,(abs_le.mp h2).2,(abs_le.mp h3).2]
  · rintro u v ⟨h1,h2,h3⟩
    constructor <;> linarith [(abs_le.mp h1).2,(abs_le.mp h2).2,(abs_le.mp h3).2]

--@ 5.21011 5.21012 5.21013 5.210131 5.210132 | P | Ved flytting tre er minst eitt av dei absolutte avvika minst éin. Ei eining på kvart krav gjev nett løysinga (1, 2). Alle tre par av nullkrav kan møtast.
theorem three :
    (∀ u v : ℝ, u + (v-u) + (3-v) = 3 ∧ (1 ≤ |u| ∨ 1 ≤ |v-u| ∨ 1 ≤ |3-v|)) ∧
    (∀ u v : ℝ, fits 3 1 1 1 u v ↔ u = 1 ∧ v = 2) ∧
    (∃ u v : ℝ, u = 0 ∧ v-u = 0) ∧
    (∃ u v : ℝ, u = 0 ∧ 3-v = 0) ∧
    (∃ u v : ℝ, v-u = 0 ∧ 3-v = 0) := by
  refine ⟨?_,?_,⟨0,0,rfl,sub_self _⟩,⟨0,3,rfl,sub_self _⟩,⟨3,3,sub_self _,sub_self _⟩⟩
  · intro u v
    refine ⟨by ring,?_⟩
    by_cases h : 1 ≤ |u|
    · exact .inl h
    by_cases j : 1 ≤ |v-u|
    · exact .inr (.inl j)
    exact .inr (.inr (by linarith [le_abs_self u,le_abs_self (v-u),le_abs_self (3-v)]))
  · intro u v
    constructor
    · have h := (thirds 3 (by norm_num)).2.2 u v
      norm_num at h
      exact h
    · rintro ⟨rfl,rfl⟩
      norm_num [fits]

--@ 5.151 5.1511 | P | Ved forskyving av den eine kanten med d og fast midtpunkt er det rom att nett når den opphavlege breidda er meir enn to gonger d.
theorem remaining (l r d : ℝ) :
    l + d < r - d ↔ 2*d < width l r := by
  unfold width
  constructor <;> intro h <;> linarith

--@ 3.303 3.3031 | P | Eit positivt fast forhold gjer at ei lengd skiftar nett når den andre gjer det.
theorem ratio {a b k : ℝ} (hk : k ≠ 0) : k*a ≠ k*b ↔ a ≠ b :=
  not_congr (mul_right_inj' hk)

end Opening
end Formlaere
