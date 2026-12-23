import Formlaere.Choice
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.LinearCombination

/-!
Eit glatt landskap på halvaksen x ≥ −1. Eit lokalt minimum og
eit lokalt maksimum møtest i null. Ein regel som held på den
høgre dalen så lenge han finst, må då flytte seg.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Fold
open Real Filter Topology

def energy (t x : ℝ) := x^3 - 3*t*x
def rest (t : ℝ) := if 0 < t then √t else -1

--@ 4.101 4.11 | M | Landskapet er glatt i rørsleretninga. Eit fast punkt har òg ei kontinuerleg spenning som funksjon av parameteren t.
theorem smooth (x t : ℝ) :
    HasDerivAt (energy t) (3*(x^2-t)) x ∧ Continuous (fun t => energy t x) := by
  constructor
  · have h := ((hasDerivAt_id' x).pow 3).sub ((hasDerivAt_id' x).const_mul (3*t))
    convert h using 1
    norm_num
    ring
  · unfold energy
    fun_prop

--@ 4.101 4.11 | D | For kvar positiv parameter finst eit strengt lokalt minimum ved den positive rota og eit strengt lokalt maksimum ved den negative. Ved små positive parameter ligg begge i det tillatne området.
theorem two {t : ℝ} (h : 0 < t) :
    (∀ x, -2*√t < x → x ≠ √t → energy t (√t) < energy t x) ∧
    (∀ x, x < 2*√t → x ≠ -√t → energy t x < energy t (-√t)) := by
  have a := sq_sqrt h.le
  constructor
  · intro x l n
    have e : energy t x - energy t (√t) = (x - √t)^2*(x+2*√t) := by
      unfold energy
      linear_combination 3*(x - √t)*a
    exact sub_pos.mp (e.symm ▸ (mul_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr n))
      (show 0 < x+2*√t by linarith)))
  · intro x l n
    have e : energy t (-√t) - energy t x = (x - -√t)^2*(2*√t-x) := by
      unfold energy
      linear_combination 3*(-√t - x)*a
    rw [← sub_pos,e]
    exact mul_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr n)) (sub_pos.mpr l)

--@ 4.11 | D | Ved og etter samanfall er spenninga strengt veksande. På x ≥ −1 er venstre endepunkt då det einaste minimumet.
theorem gone {t : ℝ} (h : t ≤ 0) : StrictMono (energy t) := by
  intro x y he
  have a : 0 < x^2+x*y+y^2-3*t := by
    nlinarith [sq_pos_of_pos (sub_pos.mpr he),sq_nonneg (x+y)]
  have k := mul_pos (sub_pos.mpr he) a
  unfold energy
  linarith

--@ 3.122 3.21 4.11 | D | Kvar posisjon regelen vel er eit strengt lokalt minimum på halvaksen.
theorem local_min (t : ℝ) : -1 ≤ rest t ∧
    ∃ r : ℝ, 0 < r ∧ ∀ x, -1 ≤ x → |x-rest t| < r → x ≠ rest t →
      energy t (rest t) < energy t x := by
  unfold rest
  split
  next h =>
    have p := sqrt_pos.2 h
    refine ⟨by linarith,√t,p,?_⟩
    intro x _ lt ne
    exact (two h).1 x (by linarith [(abs_lt.mp lt).1]) ne
  next h =>
    refine ⟨le_rfl,1,zero_lt_one,?_⟩
    intro x hx _ ne
    exact gone (not_lt.mp h) (lt_of_le_of_ne hx (Ne.symm ne))

--@ 4.11 | D | Dei to stasjonære posisjonane går saman ved null, medan den valde kvileposisjonen gjer eit sprang. Her er regelen for kva dal som vert følgd ein del av dømet.
theorem jump :
    Tendsto rest (𝓝[>] (0:ℝ)) (𝓝 0) ∧ rest 0 = -1 ∧ ¬ ContinuousAt rest 0 := by
  have h : Tendsto rest (𝓝[>] (0:ℝ)) (𝓝 0) := by
    have q : Tendsto Real.sqrt (𝓝[>] (0:ℝ)) (𝓝 0) := by
      simpa using (Real.continuous_sqrt.continuousWithinAt
        (x := (0:ℝ)) (s := Set.Ioi 0)).tendsto
    apply q.congr'
    filter_upwards [self_mem_nhdsWithin] with x hx
    exact (if_pos (show 0 < x from hx)).symm
  have zero : rest 0 = -1 := by simp [rest]
  refine ⟨h,zero,?_⟩
  intro bad
  have e := tendsto_nhds_unique h (bad.continuousWithinAt (s := Set.Ioi (0:ℝ))).tendsto
  linarith

end Fold
end Formlaere
