import Formlaere.Reciprocal

/-! Eininga er tverrmålet i ein sirkel. Frå det øvste punktet (0,1)
dreg me ei line til (x,0) på tangenten. Det andre skjeringspunktet har
koordinatane (u,v). Punktet er eintydig til og med ved x = 0. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reciprocal
open Real

def v (x : ℝ) := x^2/(1+x^2)
def hit (x a b : ℝ) := b < 1 ∧ a = x*(1-b) ∧ a^2+(b-1/2)^2=1/4

theorem height (x : ℝ) : 1 - v x = 1/(1+x^2) := by
  have p := (denom x).ne'
  unfold v
  field_simp

theorem crossing (x a b : ℝ) : hit x a b ↔ a=u x ∧ b=v x := by
  have p := (denom x).ne'
  constructor
  · rintro ⟨hb,rfl,e⟩
    have eq : x^2*(1-b) = b := by
      apply mul_right_cancel₀ (sub_pos.mpr hb).ne'
      linarith
    have k : b = v x := (eq_div_iff p).mpr (by linarith)
    exact ⟨by rw [k,height,u]; ring,k⟩
  · rintro ⟨rfl,rfl⟩
    refine ⟨(div_lt_iff₀ (denom x)).mpr (by linarith),?_,?_⟩
    · rw [height,u]
      ring
    · unfold u v
      field_simp
      ring

theorem same (x y : ℝ) : u x = u y ↔ x=y ∨ x*y=1 := by
  rw [u,u,div_eq_div_iff (denom x).ne' (denom y).ne']
  have e : x*(1+y^2) - y*(1+x^2) = (x-y)*(1-x*y) := by ring
  rw [← sub_eq_zero,e,mul_eq_zero,sub_eq_zero,sub_eq_zero,eq_comm (a := 1)]

theorem two_points :
    hit (1/2) (2/5) (1/5) ∧ hit 2 (2/5) (4/5) := by norm_num [hit]

theorem slope_v (x : ℝ) : HasDerivAt v (2*x*base x) x := by
  have h := (hasDerivAt_id' x).pow 2
  have t := h.div (h.const_add 1) (denom x).ne'
  convert t using 1
  unfold base
  ring

theorem speed (x : ℝ) :
    (deriv u x)^2 + (deriv v x)^2 = base x ∧ (1 - v x)^2 = base x := by
  have p := (denom x).ne'
  rw [(slope x).deriv,(slope_v x).deriv,height,base]
  constructor
  · field_simp
    ring
  · rw [div_pow,one_pow]

theorem reversed {x : ℝ} (p : x ≠ 0) : v x⁻¹ + v x = 1 ∧ cost x⁻¹ = cost x := by
  have a := (denom x).ne'
  have b := (denom x⁻¹).ne'
  refine ⟨?_,(paired p 0).2.1⟩
  unfold v
  field_simp
  ring

end Reciprocal
end Formlaere
