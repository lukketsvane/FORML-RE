import Mathlib.MeasureTheory.Integral.Gamma
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
Målpunktet ligg i origo. Grunnmålet er Lebesgue-målet på heile
tallina. Begge endane, normeringa og dei to første momenta er
med i reknestykket. Ingen endeleg vegg er flytt 'langt nok bort'.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Spread
open MeasureTheory Real Set

def kernel (p b x : ℝ) := exp (-b * |x| ^ p)
def mass (p b : ℝ) := ∫ x : ℝ, kernel p b x
def density (p b x : ℝ) := kernel p b x / mass p b
def mean (p b : ℝ) := ∫ x : ℝ, x * density p b x
def variance (p b : ℝ) := ∫ x : ℝ, (x - mean p b)^2 * density p b x

variable {p b q : ℝ}

--@ 3.1212 | M | Det unormerte absolutte momentet av orden q er rekna som eit integral over heile den reelle aksen for kvar positiv eksponent og kvart q større enn −1.
theorem moment (hp : 0 < p) (hb : 0 < b) (hq : -1 < q) :
    (∫ x : ℝ, |x| ^ q * kernel p b x) =
    2 * (b ^ (-(q+1)/p) * (1/p) * Gamma ((q+1)/p)) := by
  unfold kernel
  rw [integral_comp_abs (f := fun x => x ^ q * exp (-b * x ^ p)),
    integral_rpow_mul_exp_neg_mul_rpow hp hq hb]

theorem finite (hp : 0 < p) (hb : 0 < b) (hq : -1 < q) :
    Integrable (fun x : ℝ => |x| ^ q * kernel p b x) := by
  by_contra bad
  have g : 0 < Gamma ((q+1)/p) := Gamma_pos_of_pos (div_pos (by linarith) hp)
  have e := moment hp hb hq
  rw [integral_undef bad] at e
  exact (ne_of_lt (by positivity)) e

theorem normalizer (hp : 0 < p) (hb : 0 < b) :
    mass p b = 2 * (b ^ (-(1:ℝ)/p) * (1/p) * Gamma (1/p)) := by
  simpa only [rpow_zero,one_mul,zero_add,mass] using moment hp hb neg_one_lt_zero

theorem mass_pos (hp : 0 < p) (hb : 0 < b) : 0 < mass p b := by
  rw [normalizer hp hb]
  have g := Gamma_pos_of_pos (one_div_pos.mpr hp)
  positivity

--@ 3.1212 | M | Med positiv styrke og eksponent er den normerte tettleiken overalt positiv og det samla sannsynet éin.
theorem law (hp : 0 < p) (hb : 0 < b) :
    (∀ x, 0 < density p b x) ∧ (∫ x : ℝ, density p b x) = 1 := by
  exact ⟨fun _ => div_pos (exp_pos _) (mass_pos hp hb),by
    unfold density
    rw [integral_div]
    exact div_self (mass_pos hp hb).ne'⟩

--@ 3.1212 | M | Fyrste moment er absolutt konvergent og middelet ligg i målpunktet.
theorem centred (hp : 0 < p) (hb : 0 < b) :
    Integrable (fun x : ℝ => x * density p b x) ∧ mean p b = 0 := by
  constructor
  · have h := (finite hp hb (by norm_num : -(1:ℝ) < 1)).div_const (mass p b)
    have ct : Continuous (fun x : ℝ => x * density p b x) := by
      unfold density kernel
      fun_prop (disch := first | positivity | linarith)
    refine h.mono' ct.aestronglyMeasurable ?_
    filter_upwards with x
    simp only [rpow_one,Real.norm_eq_abs,abs_mul,abs_of_pos ((law hp hb).1 x)]
    unfold density
    rw [mul_div_assoc]
  · have s := integral_neg_eq_self (fun x : ℝ => x * density p b x) volume
    have e : ∀ x : ℝ, -x * density p b (-x) = -(x * density p b x) := by
      intro x
      simp only [density,kernel,abs_neg,neg_mul]
    simp only [e,integral_neg] at s
    unfold mean
    linarith

theorem second (hp : 0 < p) (hb : 0 < b) :
    variance p b = (2 * (b ^ (-(3:ℝ)/p) * (1/p) * Gamma (3/p))) /
      (2 * (b ^ (-(1:ℝ)/p) * (1/p) * Gamma (1/p))) := by
  have s := moment hp hb (by norm_num : -(1:ℝ) < 2)
  simp only [rpow_two,sq_abs,show (2:ℝ)+1 = 3 by norm_num] at s
  unfold variance
  simp only [(centred hp hb).2,sub_zero,density,← mul_div_assoc]
  rw [integral_div,s,normalizer hp hb]
  simp only [mul_div_assoc]

theorem absolute {β W ε : ℝ} (hb : 0 < β) (hw : 0 < W) (he : 0 < ε) :
    variance 1 (β*W/ε) = 2*ε^2/(β*W)^2 := by
  let c := β*W/ε
  have hc : 0 < c := by unfold c; positivity
  have r : c ^ (-(3:ℝ)) = (c^3)⁻¹ := by
    rw [rpow_neg hc.le]
    norm_cast
  have g : Gamma 3 = 2 := by
    rw [show (3:ℝ) = 2+1 by norm_num,Gamma_add_one (by norm_num),
      show (2:ℝ) = 1+1 by norm_num,Gamma_add_one (by norm_num), Gamma_one]
    norm_num
  rw [second zero_lt_one hc]
  simp only [div_one,r,g,rpow_neg_one,Gamma_one]
  unfold c
  field_simp
  ring

--@ 3.1212 | M | For eksakt kvadratisk spenning med positiv krumming H på ein fri akse er variansen 1/(βH). Tilnærming av andre landskap med dette kvadratet er eit eige steg.
theorem quadratic {β H : ℝ} (hb : 0 < β) (hh : 0 < H) :
    variance 2 (β*H/2) = 1/(β*H) := by
  let c := β*H/2
  have hc : 0 < c := by unfold c; positivity
  have g := Gamma_pos_of_pos (by norm_num : (0:ℝ) < 1/2)
  have r := rpow_pos_of_pos hc ((-1:ℝ)/2)
  have e : c ^ ((-3:ℝ)/2) = c ^ ((-1:ℝ)/2) / c := by
    rw [show (-3:ℝ)/2 = -1/2 - 1 by norm_num,rpow_sub_one hc.ne']
  have s : Gamma (3/2) = 1/2 * Gamma (1/2) := by
    rw [show (3:ℝ)/2 = 1/2 + 1 by norm_num,Gamma_add_one (by norm_num)]
  rw [second zero_lt_two hc,e,s]
  have k : β*H = 2*c := by unfold c; ring
  change _ = 1 / (β*H)
  rw [k]
  field_simp
  ring

--@ 3.1212 | M | Dobla fri vekt på den eine aksen deler variansen på fire ved absolutt avvik og på to ved kvadratisk avvik. Dei andre frie vektene står fast.
theorem doubling {β W ε K : ℝ} (hb : 0 < β) (hw : 0 < W) (he : 0 < ε) (hk : 0 < K) :
    variance 1 (β*(2*W)/ε) = variance 1 (β*W/ε)/4 ∧
    variance 2 (β*((2*W)*K)/2) = variance 2 (β*(W*K)/2)/2 := by
  rw [absolute hb (by positivity) he,absolute hb hw he,quadratic hb (by positivity),
    quadratic hb (mul_pos hw hk)]
  constructor <;> field_simp <;> ring

end Spread
end Formlaere
