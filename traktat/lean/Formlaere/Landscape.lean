import Formlaere.Knowledge
import Formlaere.Choice

/-!
Forbod, fordeling og veg. I eitt døme er vegen frå fyrste til siste
form aldri stengd. Med eit ekstra steg kan ein likevel sleppe eit stort mellombels
avvik utan å flytte spenninga i nokon av formene.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Landscape
open Choice Real Access

variable {X I : Type}

--@ 2.01 3.005 3.01 3.11 | P | Kvar positiv fordeling på eit endeleg sett kan skrivast med kva positiv grunnvekt som helst og ei fritt vald spenning for kvar form. Slik tilpassing legg ingen band på neste forsøk.
theorem fit [Fintype X] {μ p : X → ℝ} (hm : ∀ i, 0 < μ i) (hp : ∀ i, 0 < p i)
    (one : ∑ i, p i = 1) :
    prob μ (fun x => -log (p x / μ x)) 1 = p := by
  have r (x : X) : raw μ (fun i => -log (p i / μ i)) 1 x = p x := by
    unfold raw
    dsimp only
    rw [neg_mul_neg,one_mul,exp_log (div_pos (hp _) (hm _)),mul_div_cancel₀ _ (hm x).ne']
  funext x
  simp only [prob,Z,r,one,div_one]

--@ 2.01 3.005 | D | To positive fordelingar kan ha nøyaktig dei same tillatne formene og gje motsett svar på kva form som er vanlegast.
theorem support :
    ∃ p q : Bool → ℝ, (∀ i, 0 < p i ∧ 0 < q i) ∧ (∑ i, p i) = 1 ∧
      (∑ i, q i) = 1 ∧ p false < p true ∧ q true < q false := by
  refine ⟨fun i => if i then 2/3 else 1/3,fun i => if i then 1/3 else 2/3,?_,?_⟩
  · intro i
    cases i <;> norm_num
  · norm_num [Fintype.sum_bool]

--@ 3.01 3.1 | P | Produktet av ei vilkårleg endeleg mengd positive faktorar er eksponentialfunksjonen av den negative summen av dei tilsvarande spenningane.
theorem product [Fintype I] (w : I → ℝ) (hw : ∀ i, 0 < w i) :
    exp (-(∑ i, -log (w i))) = ∏ i, w i := by
  rw [Finset.sum_neg_distrib,neg_neg,Real.exp_sum]
  exact Finset.prod_congr rfl fun i _ => exp_log (hw i)

--@ 2.121 3.1215 3.122 3.21 7.22 | D | Same samla vurdering kan både kome frå to drag i same retning og frå to som strir mot kvarandre. Dei to delfunksjonane i det siste tilfellet har kvart sitt strenge minimum.
theorem opposed :
    ∃ a b c : Bool → ℝ, (∀ i, a i + b i = c i + c i) ∧
    a false < a true ∧ b true < b false ∧ c false < c true := by
  refine ⟨fun i => if i then 4 else 0,fun i => if i then 0 else 2,
    fun i => if i then 2 else 1,?_,?_⟩
  · intro i
    cases i <;> norm_num
  · norm_num

theorem ordinal {estimate actual : X → ℝ}
    (order : ∀ x y, estimate x ≤ estimate y → actual x ≤ actual y)
    {x : X} (hx : ∀ y, estimate x ≤ estimate y) : ∀ y, actual x ≤ actual y :=
  fun y => order x y (hx y)

theorem lost_tie :
    ∃ a b : Bool → ℝ, (∀ x y, a x < a y → b x < b y) ∧
      (∀ y, a true ≤ a y) ∧ b false < b true := by
  exact ⟨fun _ => 0, fun i => if i then 1 else 0,
    fun _ _ h => False.elim (lt_irrefl _ h), fun _ => le_rfl, zero_lt_one⟩

abbrev Site := Option Bool
def cost (h : ℝ) : Site → ℝ
  | none => h+1
  | some false => 1
  | some true => 0

def step (x y : Site) := (x = none ∨ y = none) ∧ x ≠ y
def under (s : Site → Site → Prop) (h r : ℝ) (x y : Site) := s x y ∧ cost h y ≤ r

--@ 3.12 3.1215 3.123 3.2 4.42 5.132 | D | Eitt landskap har to strenge lokale minimum. Med dei fyrste stega krev kvar veg til det lågaste eit mellombels avvik minst h større enn utgangspunktet. Eitt nytt steg fjernar heile kostnaden.
theorem pass {h : ℝ} (pos : 0 < h) :
    (∀ i : Bool, ∀ z, step (some i) z → cost h (some i) < cost h z) ∧
    cost h (some true) < cost h (some false) ∧
    (∀ r, Path (under step h r) (some false) (some true) ↔ h+1 ≤ r) ∧
    Path (under (fun x y => x ≠ y) h 1) (some false) (some true) := by
  refine ⟨?_,by norm_num [cost],?_,?_⟩
  · intro i z e
    have hz : z = none := e.1.resolve_left (by simp)
    rw [hz]
    cases i <;> simp only [cost] <;> linarith
  · intro r
    constructor
    · intro p
      obtain ⟨a,b,_,ha,e,_,_⟩ := enter (fun i => i ≠ some false) p
        (fun k => k rfl) (by simp)
      have aa := not_not.mp ha
      have bb := e.1.1.resolve_left (by simp [aa])
      simpa only [bb,cost] using e.2
    · intro le
      exact .next (x := none) (.next .here ⟨by simp [step], le⟩)
        ⟨by simp [step],by simp only [cost];linarith⟩
  · exact .next .here ⟨by simp,by simp [cost]⟩

--@ 3.1215 3.122 3.21 | D | To ulike spenningar kan ha eitt og same strenge minimum. Den eine kan til dømes vere kvadratet av den andre.
theorem common :
    ∃ a b : ℝ → ℝ, a ≠ b ∧ ∀ x, x ≠ 0 → a 0 < a x ∧ b 0 < b x ∧ a 0 + b 0 < a x + b x := by
  refine ⟨fun x => x^2,fun x => x^4,?_,?_⟩
  · intro e
    have h := congrFun e 2
    norm_num at h
  · intro x hx
    simp only [ne_eq,OfNat.ofNat_ne_zero,not_false_eq_true,zero_pow,zero_add]
    exact ⟨by positivity,by positivity,by positivity⟩

end Landscape
end Formlaere
