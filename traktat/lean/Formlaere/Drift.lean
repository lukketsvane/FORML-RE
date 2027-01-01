import Formlaere.Choice
import Mathlib.Analysis.Calculus.Deriv.Slope

/-!
Symmetriske forslag står i par ±h vᵢ. Paret har vekt pᵢ, kvar retning
halvparten. Ved avslag står ein i ro. Me tek grensa når h minkar mot
null, fører begge halvdelane av kvart par gjennom akseptregelen og
reknar med alle koordinatane.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Drift
open Filter Topology Real

def accept (β : ℝ) (f : ℝ → ℝ) (t : ℝ) := min 1 (exp (-β * (f t - f 0)))

theorem right {f : ℝ → ℝ} {a : ℝ} (h : HasDerivAt f a 0) (β : ℝ) :
    Tendsto (fun t => (accept β f t - 1) / t) (𝓝[>] 0) (𝓝 (min 0 (-β*a))) := by
  have der : HasDerivAt (fun t => exp (-β * (f t - f 0))) (-β*a) 0 := by
    simpa only [sub_self,mul_zero,exp_zero,one_mul] using
      ((h.sub_const (f 0)).const_mul (-β)).exp
  have s := der.tendsto_slope_zero_right
  simp only [zero_add,sub_self,mul_zero,exp_zero,smul_eq_mul] at s
  apply (tendsto_const_nhds.min s).congr'
  filter_upwards [self_mem_nhdsWithin] with x hx
  have hx' : (0:ℝ) < x := hx
  unfold accept
  rw [← min_sub_sub_right,sub_self,div_eq_inv_mul,mul_min_of_nonneg _ _ (inv_pos.mpr hx').le,mul_zero]

--@ 5.702 | P | Har vurderinga ein derivert langs retninga, har skilnaden mellom akseptsannsyna framover og bakover ein høgrederivert i null, lik minus styrken gonger den deriverte. Det gjeld også når dei to avkorta funksjonane har knekk der.
theorem pair {f : ℝ → ℝ} {a : ℝ} (h : HasDerivAt f a 0) (β : ℝ) :
    Tendsto (fun t => (accept β f t - accept β f (-t)) / t) (𝓝[>] 0) (𝓝 (-β*a)) := by
  have e : HasDerivAt (fun t => f (-t)) (-a) 0 := by
    have d := (hasDerivAt_id' (0:ℝ)).neg
    have u : HasDerivAt f a (-(0:ℝ)) := by simpa
    simpa only [Function.comp_def,mul_neg,mul_one] using u.comp (0:ℝ) d
  have m := (right h β).sub (right e β)
  have eq : min 0 (-β*a) - min 0 (-β * -a) = -β*a := by
    have p : -β * -a = -(-β*a) := by ring
    rw [p]
    rcases le_total (-β*a) 0 with l|l
    · rw [min_eq_right l,min_eq_left (neg_nonneg.mpr l),sub_zero]
    · rw [min_eq_left l,min_eq_right (neg_nonpos.mpr l)]
      ring
  rw [eq] at m
  apply m.congr'
  exact Eventually.of_forall fun t => by simp only [accept,neg_zero];ring

variable {I K : Type} [Fintype I] [Fintype K]

def ray (φ : (K → ℝ) → ℝ) (x v : K → ℝ) (t : ℝ) := φ (fun k => x k + t*v k)
def motion (p : I → ℝ) (v : I → K → ℝ) (φ : (K → ℝ) → ℝ) (x : K → ℝ)
    (β h : ℝ) (k : K) :=
  ∑ i, p i / 2 * (h*v i k*accept β (ray φ x (v i)) h +
                      (-h)*v i k*accept β (ray φ x (v i)) (-h))
def cov (p : I → ℝ) (v : I → K → ℝ) (j k : K) := ∑ i, p i*v i j*v i k

--@ 5.702 | P | For eit endeleg utval av retningspar får me grensa for middelsteget delt på h² i kvar koordinat. Grensa er −β/2 gonger kovariansmatrisa for dei uskalerte forslaga gonger gradienten. Me føreset dei oppgjevne retningsderiverte.
theorem limit (p : I → ℝ) (v : I → K → ℝ) (φ : (K → ℝ) → ℝ) (x g : K → ℝ)
    (smooth : ∀ i, HasDerivAt (ray φ x (v i)) (∑ j, v i j*g j) 0) (β : ℝ) (k : K) :
    Tendsto (fun h => motion p v φ x β h k / h^2) (𝓝[>] 0)
      (𝓝 (-β/2 * ∑ j, cov p v k j * g j)) := by
  have e : -β/2 * ∑ j, cov p v k j * g j =
      ∑ i, (p i/2*v i k) * (-β * (∑ j, v i j*g j)) := by
    simp only [cov,Finset.sum_mul,Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro j _
    ring
  rw [e]
  have z := tendsto_finset_sum (s := Finset.univ)
    (fun i _ => (pair (smooth i) β).const_mul (p i/2*v i k))
  apply z.congr'
  filter_upwards [self_mem_nhdsWithin] with h hh
  have hpos : (0:ℝ) < h := hh
  unfold motion
  rw [div_eq_mul_inv,Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  field_simp
  ring

--@ 5.7201 | P | For kvart endeleg β er aksepten ved r lik éin strengt positiv, også ved eit steg med større avvik.
theorem positive (β : ℝ) (f : ℝ → ℝ) (h : ℝ) : 0 < accept β f h :=
  lt_min zero_lt_one (exp_pos _)

end Drift
end Formlaere
