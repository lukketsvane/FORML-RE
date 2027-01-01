import Formlaere.Laplace
import Mathlib.LinearAlgebra.Matrix.PosDef

/-! Eit vilkår på sjølve vurderinga. Positivt definitt krumming gjev
det omskiftet av koordinatar som integralprovet treng. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Laplace
open Matrix Real Filter Topology MeasureTheory
variable {I : Type} [Fintype I] [DecidableEq I]

--@ 3.1212 | M | Kvar positivt definitt reell krummingsmatrise tillèt eit omskifte som gjer den kvadratiske forma til summen av kvadrat. Ingen føresetnad om uavhengige aksar trengst.
theorem coordinates {H : Matrix I I ℝ} (pos : H.PosDef) :
    ∃ B : Matrix I I ℝ, Bᵀ * H * B = 1 := by
  obtain ⟨A,hA⟩ := Matrix.posSemidef_iff_eq_transpose_mul_self.mp pos.posSemidef
  have tr : Aᴴ = Aᵀ := by ext i j; simp
  rw [tr] at hA
  have nz : A.det ≠ 0 := by
    intro bad
    have q := pos.det_pos
    rw [hA,Matrix.det_mul,bad,mul_zero] at q
    exact (lt_irrefl _) q
  have e := Matrix.mul_nonsing_inv A (isUnit_iff_ne_zero.mpr nz)
  refine ⟨A⁻¹,?_⟩
  rw [hA,← Matrix.mul_assoc,← Matrix.transpose_mul,e,Matrix.transpose_one,one_mul,e]

--@ 3.1212 | M | Den lokale andreordensgrensa, ei global kvadratisk nedre grense og ein avgrensa og kontinuerleg grunntettleik som er positiv i minimumet, gjev kovariansgrensa for kvar akse og kvart par av aksar.
theorem covariance_limit (x : I → ℝ) (μ Φ : (I → ℝ) → ℝ) (H : Matrix I I ℝ)
    (hc : H.PosDef) (hcμ : Continuous μ) (hcΦ : Continuous Φ)
    (hμ : 0 < μ x) (h0 : ∀ y, 0 ≤ μ y) (bounded : ∃ K : ℝ, ∀ y, μ y ≤ K)
    (tail : ∃ c : ℝ, 0 < c ∧ ∀ u, c * quad H u ≤ Φ (x+u)-Φ x)
    (localShape : ∀ u, Tendsto (fun t : ℝ => (Φ (x+t • u)-Φ x) / t^2)
      (𝓝[>] 0) (𝓝 (quad H u / 2))) :
    let w := fun β y => μ y * exp (-β * (Φ y - Φ x))
    let E := fun β (f : (I → ℝ) → ℝ) => (∫ y, f y*w β y) / (∫ y, w β y)
    let d := fun (i : I) (y : I → ℝ) => y i - x i
    (∀ β, 0 < β → Integrable (w β) ∧ 0 < ∫ y, w β y) ∧
    ∀ i j, Tendsto (fun β => β *
      E β (fun y => (d i y - E β (d i)) * (d j y - E β (d j)))) atTop (𝓝 (H⁻¹ i j)) := by
  obtain ⟨B,hB⟩ := coordinates hc
  obtain ⟨cap,hcap⟩ := bounded
  obtain ⟨c,hc,hl⟩ := tail
  let q : Peak I := ⟨x,μ,Φ,H,B,cap,c,hμ,h0,hcap,hcμ,hcΦ,hB,hc,hl,localShape⟩
  exact ⟨fun _ h => law_exists q h,limiting_covariance q⟩

end Laplace
end Formlaere
