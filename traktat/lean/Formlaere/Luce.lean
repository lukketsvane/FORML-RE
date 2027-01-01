import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Topology.Instances.RealVectorSpace
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! Kvifor eksponentialforma i 6.6 ikkje er fritt vald. Vilkåra er to:
forholdet mellom sannsyna til to former kjem an på dei to åleine, og
utanom grunnvektene tel berre skilnaden i vurdering. Utvala er endelege.
Det er føresett at kvar vurdering finst hjå ei form, så `f` gjeld alle
skilnader. -/
set_option autoImplicit false
namespace Formlaere
namespace Luce
open Real
open scoped BigOperators
variable {X : Type}

/-- `P S x` er sannsynet for `x` når utvalet er `S`. -/
structure Follows (μ φ : X → ℝ) (P : Finset X → X → ℝ) (f : ℝ → ℝ) : Prop where
  base : ∀ x, 0 < μ x
  pos : ∀ S x, x ∈ S → 0 < P S x
  total : ∀ S : Finset X, S.Nonempty → ∑ x ∈ S, P S x = 1
  ratio : ∀ S x y, x ∈ S → y ∈ S → P S x / μ x = f (φ x - φ y) * (P S y / μ y)

variable {μ φ : X → ℝ} {P : Finset X → X → ℝ} {f : ℝ → ℝ}

theorem positive (h : Follows μ φ P f) (rich : ∀ r, ∃ x, φ x = r) (t : ℝ) : 0 < f t := by
  classical
  obtain ⟨x,hx⟩ := rich t
  obtain ⟨z,hz⟩ := rich 0
  have r := h.ratio {x,z} x z (by simp) (by simp)
  have a : 0 < P {x,z} x / μ x := div_pos (h.pos _ x (by simp)) (h.base x)
  have b : 0 < P {x,z} z / μ z := div_pos (h.pos _ z (by simp)) (h.base z)
  rw [hx,hz,sub_zero] at r
  rw [r] at a
  exact (pos_iff_pos_of_mul_pos a).mpr b

--@ 6.6 | P | Kjem forholdet mellom to sannsyn berre an på dei to og på skilnaden i vurdering, er faktoren for to steg etter kvarandre produktet av faktorane. Difor er han den same for kvar eining.
theorem multiplies (h : Follows μ φ P f) (rich : ∀ r, ∃ x, φ x = r) (s t : ℝ) :
    f (s + t) = f s * f t := by
  classical
  obtain ⟨x,hx⟩ := rich (s + t)
  obtain ⟨y,hy⟩ := rich t
  obtain ⟨z,hz⟩ := rich 0
  have a := h.ratio {x,y,z} x y (by simp) (by simp)
  have b := h.ratio {x,y,z} y z (by simp) (by simp)
  have c := h.ratio {x,y,z} x z (by simp) (by simp)
  have w : P {x,y,z} z / μ z ≠ 0 := (div_pos (h.pos _ z (by simp)) (h.base z)).ne'
  rw [hx,hy,add_sub_cancel_right,b,hy,hz,sub_zero] at a
  rw [hx,hz,sub_zero] at c
  apply mul_right_cancel₀ w
  rw [← c,a]
  ring

--@ 6.6 | P | Gjev små skilnader i vurdering òg små skilnader i sannsyn, er faktoren ein eksponentialfunksjon av skilnaden. Ingen annan funksjon oppfyller vilkåra.
theorem exponential (h : Follows μ φ P f) (rich : ∀ r, ∃ x, φ x = r) (cont : Continuous f) :
    ∃ β : ℝ, ∀ t, f t = exp (-β * t) := by
  have pos := positive h rich
  let g : ℝ →+ ℝ := AddMonoidHom.mk' (fun t => log (f t)) fun s t => by
    show log (f (s + t)) = log (f s) + log (f t)
    rw [multiplies h rich,log_mul (pos s).ne' (pos t).ne']
  have gc : Continuous g := cont.log fun t => (pos t).ne'
  refine ⟨-g 1,fun t => ?_⟩
  have e := map_real_smul g gc t 1
  rw [smul_eq_mul,mul_one,smul_eq_mul] at e
  rw [neg_neg,mul_comm,← e]
  exact (exp_log (pos t)).symm

--@ 6.6 6.613 | P | Av vilkåra følgjer heile fordelinga i 6.6, i kvart endeleg utval og med éin og same styrke i alle.
theorem forced (h : Follows μ φ P f) (rich : ∀ r, ∃ x, φ x = r) (cont : Continuous f) :
    ∃ β : ℝ, ∀ (S : Finset X) (x : X), x ∈ S →
      P S x = μ x * exp (-β * φ x) / ∑ y ∈ S, μ y * exp (-β * φ y) := by
  obtain ⟨β,hf⟩ := exponential h rich cont
  refine ⟨β,fun S x hx => ?_⟩
  have px := (h.pos S x hx).ne'
  have mx := (h.base x).ne'
  have key : ∀ y ∈ S, μ y * exp (-β * φ y) = P S y * (μ x * exp (-β * φ x) / P S x) := by
    intro y hy
    have my := (h.base y).ne'
    have r := h.ratio S x y hx hy
    have e : exp (-β * φ x) = exp (-β * (φ x - φ y)) * exp (-β * φ y) := by
      rw [← exp_add]
      congr 1
      ring
    rw [hf] at r
    have q : P S x = μ x * (exp (-β * (φ x - φ y)) * (P S y / μ y)) := by
      rw [← r]
      field_simp
    have ne := (exp_pos (-β * (φ x - φ y))).ne'
    have py := (h.pos S y hy).ne'
    rw [e,q]
    field_simp
    ring
  have total : ∑ y ∈ S, μ y * exp (-β * φ y) = μ x * exp (-β * φ x) / P S x := by
    rw [Finset.sum_congr rfl key,← Finset.sum_mul,h.total S ⟨x,hx⟩,one_mul]
  have top := (mul_pos (h.base x) (exp_pos (-β * φ x))).ne'
  rw [total]
  field_simp

--@ 6.6 | P | Vert ei form ikkje meir sannsynleg av at vurderinga stig, er styrken ikkje negativ.
theorem sign {β : ℝ} (hf : ∀ t, f t = exp (-β * t)) (worse : f 1 ≤ 1) : 0 ≤ β := by
  rw [hf,mul_one,exp_le_one_iff] at worse
  linarith

end Luce
end Formlaere
