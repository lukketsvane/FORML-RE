import Formlaere.Spread
import Mathlib.MeasureTheory.Integral.Pi

/-! Eit produkt av normerte kvadratiske tettleikar. I koordinatane som
gjer det lokale kvadratet til ein sum av kvadrat, er denne tettleiken
grensa etter skalering. Me reknar alle blanda moment av grad to. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Bell
open MeasureTheory Real Finset Spread

variable {I : Type} [Fintype I] {b : ℝ}

def square (z : I → ℝ) : ℝ := ∑ i, (z i)^2
def shape (b : ℝ) (z : I → ℝ) : ℝ := exp (-b * square z)
def size (I : Type) [Fintype I] (b : ℝ) : ℝ := mass 2 b ^ Fintype.card I
def bell (b : ℝ) (z : I → ℝ) : ℝ := ∏ i, density 2 b (z i)

theorem size_pos (I : Type) [Fintype I] (hb : 0 < b) : 0 < size I b :=
  pow_pos (mass_pos zero_lt_two hb) _

theorem product (hb : 0 < b) (z : I → ℝ) :
    shape b z = size I b * bell b z := by
  simp only [bell,density,prod_div_distrib,kernel,rpow_two,sq_abs,
    ← Real.exp_sum,← Finset.mul_sum,square,Finset.prod_const,card_univ,shape,size]
  have h := (size_pos I hb).ne'
  exact (mul_div_cancel₀ _ h).symm

theorem basic (hb : 0 < b) :
    Integrable (density 2 b) ∧ Integrable (fun x => x * density 2 b x) ∧
      Integrable (fun x => x * x * density 2 b x) := by
  have z := (finite zero_lt_two hb (by norm_num : -(1:ℝ) < 0)).div_const (mass 2 b)
  have w := (finite zero_lt_two hb (by norm_num : -(1:ℝ) < 2)).div_const (mass 2 b)
  refine ⟨?_,(centred zero_lt_two hb).1,?_⟩
  · simpa only [rpow_zero,one_mul,density] using z
  · simp only [rpow_two,sq_abs] at w
    simpa only [pow_two,density,mul_div_assoc] using w

theorem full (I : Type) [Fintype I] (hb : 0 < b) :
    Integrable (@bell I _ b) ∧ (∫ z : I → ℝ, bell b z) = 1 := by
  refine ⟨Integrable.fintype_prod (f := fun _ : I => density 2 b)
    (fun _ => (basic hb).1),?_⟩
  unfold bell
  rw [integral_fintype_prod_eq_pow I (density 2 b),(law zero_lt_two hb).2,one_pow]

variable [DecidableEq I]

def pick (i k : I) (x : ℝ) : ℝ := if i=k then x else 1

--@ 3.1212 | M | Kvar einskild koordinat i produktet av dei sentrerte, kvadratiske tettleikane har middel null.
theorem single (hb : 0 < b) (i : I) :
    Integrable (fun z : I → ℝ => z i * bell b z) ∧
    (∫ z : I → ℝ, z i * bell b z) = 0 := by
  let f := fun (k : I) (x : ℝ) => pick i k x * density 2 b x
  have e : (fun z : I → ℝ => z i * bell b z) = fun z => ∏ k, f k (z k) := by
    funext z
    simp only [f,pick,prod_mul_distrib,Fintype.prod_ite_eq,bell]
  rw [e,integral_fintype_prod_eq_prod I (E := fun _ => ℝ) f]
  constructor
  · apply Integrable.fintype_prod
    intro k
    by_cases c : i=k
    · simpa only [f,pick,if_pos c] using (basic hb).2.1
    · simpa only [f,pick,if_neg c,one_mul] using (basic hb).1
  · apply prod_eq_zero (mem_univ i)
    simpa only [f,pick,if_true,mean] using (centred zero_lt_two hb).2

--@ 3.1212 | M | For produktet av like sentrerte normalfordelingar er det andre momentet for to ulike koordinatar null. Langs diagonalen står variansen på den eine aksen.
theorem cross (hb : 0 < b) (i j : I) :
    Integrable (fun z : I → ℝ => z i * z j * bell b z) ∧
    (∫ z : I → ℝ, z i * z j * bell b z) =
      if i=j then variance 2 b else 0 := by
  let f := fun (k : I) (x : ℝ) => pick i k x * pick j k x * density 2 b x
  have e : (fun z : I → ℝ => z i * z j * bell b z) = fun z => ∏ k, f k (z k) := by
    funext z
    simp only [f,pick,prod_mul_distrib,Fintype.prod_ite_eq,bell]
  rw [e,integral_fintype_prod_eq_prod I (E := fun _ => ℝ) f]
  constructor
  · apply Integrable.fintype_prod
    intro k
    by_cases c : i=k <;> by_cases d : j=k
    · simpa only [f,pick,if_pos c,if_pos d] using (basic hb).2.2
    · simpa only [f,pick,if_pos c,if_neg d,mul_one] using (basic hb).2.1
    · simpa only [f,pick,if_neg c,if_pos d,one_mul] using (basic hb).2.1
    · simpa only [f,pick,if_neg c,if_neg d,one_mul] using (basic hb).1
  · by_cases same : i=j
    · subst j
      rw [if_pos rfl,Finset.prod_eq_single_of_mem i (mem_univ _)]
      · simp only [f,pick,if_true,variance,(centred zero_lt_two hb).2,sub_zero,pow_two]
      · intro k _ h
        simp only [f,pick,if_neg (Ne.symm h),one_mul,(law zero_lt_two hb).2]
    · rw [if_neg same]
      apply prod_eq_zero (mem_univ i)
      simpa only [f,pick,if_true,if_neg (Ne.symm same),mul_one,mean] using
        (centred zero_lt_two hb).2

--@ 3.1212 | M | Med ein halv som koeffisient i det kvadratiske uttrykket får me varians éin.
theorem unit_variance : variance 2 (1/2) = 1 := by
  have h := quadratic (by norm_num : (0:ℝ) < 1) (by norm_num : (0:ℝ) < 1)
  norm_num at h
  exact h

end Bell
end Formlaere
