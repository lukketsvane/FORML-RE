import Formlaere.Bell

/-! Det andre momentet etter ei vilkårleg lineær omforming. Middelet
og alle andreordensledda vert rekna frå dei faktiske integrala. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Bell
open MeasureTheory Real Finset Matrix
variable {I : Type} [Fintype I]

def Data (f : (I → ℝ) → ℝ) (v : ℝ) :=
  (∀ b : ℝ, 0 < b → Integrable (fun z => f z * bell b z)) ∧
  (∫ z, f z * bell (1/2) z) = v

theorem unit (I : Type) [Fintype I] : Data (I := I) (fun _ => 1) 1 := by
  simp only [Data,one_mul]
  exact ⟨fun _ h => (full I h).1,(full I (by norm_num)).2⟩

theorem scale {f : (I → ℝ) → ℝ} {a : ℝ} (h : Data f a) (c : ℝ) :
    Data (fun z => c * f z) (c*a) := by
  simp only [Data,mul_assoc]
  exact ⟨fun b hb => (h.1 b hb).const_mul c,by rw [integral_const_mul,h.2]⟩

theorem linear {J : Type} [Fintype J] {f : J → (I → ℝ) → ℝ} {v : J → ℝ}
    (h : ∀ i, Data (f i) (v i)) :
    Data (fun z => ∑ i, f i z) (∑ i, v i) := by
  have intg (b : ℝ) (hb : 0 < b) : ∀ i ∈ (univ : Finset J),
      Integrable (fun z => f i z * bell b z) := fun i _ => (h i).1 b hb
  simp only [Data,Finset.sum_mul]
  constructor
  · intro b hb
    exact integrable_finset_sum _ (intg b hb)
  · rw [integral_finset_sum _ (intg _ (by norm_num))]
    exact Finset.sum_congr rfl fun i _ => (h i).2

variable [DecidableEq I]

theorem coord (i : I) : Data (fun z : I → ℝ => z i) 0 :=
  ⟨fun _ hb => (single hb i).1,(single (by norm_num) i).2⟩

theorem mixed (i j : I) : Data (fun z : I → ℝ => z i * z j) (if i=j then 1 else 0) :=
  ⟨fun b hb => (cross hb i j).1,by rw [(cross (by norm_num : (0:ℝ) < 1/2) i j).2,unit_variance]⟩

--@ 3.1213 | M | Kvar lineær kombinasjon av dei sentrerte koordinatane er òg sentrert.
theorem projected (B : Matrix I I ℝ) (i : I) :
    Data (fun z => (B *ᵥ z) i) 0 := by
  have h := linear (fun k : I => scale (coord k) (B i k))
  simpa only [mul_zero,sum_const_zero,mulVec,dotProduct] using h

--@ 3.1213 | M | Etter eit vilkårleg lineært omskifte B er kovariansane mellom dei nye koordinatane elementa i B gonger den transponerte.
theorem transformed (B : Matrix I I ℝ) (i j : I) :
    Data (fun z => (B *ᵥ z) i * (B *ᵥ z) j) ((B * Bᵀ) i j) := by
  have h := linear (fun k : I => linear
    (fun l : I => scale (mixed k l) (B i k * B j l)))
  have e : (fun z => (B *ᵥ z) i * (B *ᵥ z) j) =
      fun z => ∑ k, ∑ l, B i k * B j l * (z k * z l) := by
    funext z
    simp only [mulVec,dotProduct,sum_mul,mul_sum]
    rw [Finset.sum_comm]
    apply sum_congr rfl
    intro k _
    apply sum_congr rfl
    intro l _
    ring
  rw [e]
  simpa only [mul_ite,mul_one,mul_zero,Finset.sum_ite_eq,mem_univ,if_true,
    Matrix.mul_apply,Matrix.transpose_apply] using h

omit [DecidableEq I] in
theorem unnormalized {f : (I → ℝ) → ℝ} {a b : ℝ} (h : Data f a) (hb : 0 < b) :
    Integrable (fun z => f z * shape b z) := by
  have e : (fun z => f z * shape b z) = fun z => size I b * (f z * bell b z) := by
    funext z
    rw [product hb]
    ring
  rw [e]
  exact (h.1 b hb).const_mul _

omit [DecidableEq I] in
theorem gaussian {f : (I → ℝ) → ℝ} {a : ℝ} (h : Data f a) :
    (∫ z, f z * shape (1/2) z) = size I (1/2) * a := by
  have e : (fun z => f z * shape (1/2) z) = fun z => size I (1/2) * (f z * bell (1/2) z) := by
    funext z
    rw [product (by norm_num : (0:ℝ) < 1/2)]
    ring
  rw [e,integral_const_mul,h.2]

end Bell
end Formlaere
