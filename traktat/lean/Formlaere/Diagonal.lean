import Formlaere.Choice

/-! Bestem kor mykje kvar kan leggja på sine eigne mål når den samla
vekta som skal flyttast til andre, er fast. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Transport
open Finset
variable {I : Type} [Fintype I]

theorem fill {l u : I → ℝ} {a : ℝ} (p : ∀ i, l i ≤ u i)
    (lo : ∑ i, l i ≤ a) (hi : a ≤ ∑ i, u i) :
    ∃ d : I → ℝ, (∀ i, l i ≤ d i ∧ d i ≤ u i) ∧ ∑ i, d i = a := by
  let L := ∑ i, l i
  let U := ∑ i, u i
  rcases lo.eq_or_lt with e|e
  · exact ⟨l,fun i => ⟨le_rfl,p i⟩,e⟩
  let t := (a-L)/(U-L)
  have pl : 0 < U-L := sub_pos.mpr (e.trans_le hi)
  have t0 : 0 ≤ t := div_nonneg (sub_nonneg.mpr lo) pl.le
  have t1 : t ≤ 1 := (div_le_one pl).mpr (sub_le_sub_right hi _)
  have eq : t*(U-L) = a-L := div_mul_cancel₀ _ pl.ne'
  refine ⟨fun i => l i + t*(u i - l i),?_,?_⟩
  · intro i
    have q := sub_nonneg.mpr (p i)
    exact ⟨le_add_of_nonneg_right (mul_nonneg t0 q),
      by change l i + t * (u i - l i) ≤ u i; linarith [mul_le_of_le_one_left q t1]⟩
  · rw [sum_add_distrib,← mul_sum,sum_sub_distrib]
    change L + t * (U-L) = a
    linarith

theorem lower_sum {m : I → ℝ} {t : ℝ}
    (p : ∀ i, 0 ≤ m i) (s : ∑ i, m i = 2)
    (tp : 0 ≤ t) (cap : t ≤ 1) (each : ∀ i, m i ≤ 2-t) :
    ∑ i, max 0 ((m i-t)/2) ≤ 1-t := by
  classical
  let A := univ.filter (fun i => t < m i)
  have e : ∑ i, max 0 ((m i-t)/2) = ∑ i ∈ A, (m i-t)/2 := by
    unfold A
    rw [sum_filter]
    refine sum_congr rfl fun i _ => ?_
    split
    · exact max_eq_right (by linarith)
    · exact max_eq_left (by linarith)
  rw [e]
  by_cases z : A = ∅
  · rw [z,sum_empty]
    linarith
  by_cases one : A.card = 1
  · obtain ⟨i,hi⟩ := card_eq_one.mp one
    rw [hi,sum_singleton]
    linarith [each i]
  have aa : 2 ≤ A.card := by have := card_pos.mpr (nonempty_iff_ne_empty.mpr z); omega
  have le : ∑ i ∈ A, m i ≤ 2 :=
    (sum_le_sum_of_subset_of_nonneg (subset_univ A) (fun i _ _ => p i)).trans_eq s
  simp only [div_eq_mul_inv,← sum_mul]
  rw [sum_sub_distrib,sum_const,nsmul_eq_mul]
  rw [← div_eq_mul_inv]
  have re : (2:ℝ) ≤ A.card := by exact_mod_cast aa
  linarith [mul_le_mul_of_nonneg_right re tp]

theorem double_bound {m d : I → ℝ} {t : ℝ}
    (p : ∀ i, 0 ≤ d i) (s : ∑ i, d i = 1-t)
    (share : ∀ i, m i - 2*d i ≤ t) (i : I) : m i ≤ 2-t := by
  have h := single_le_sum (f := d) (s := univ) (fun j _ => p j) (mem_univ i)
  linarith [share i]

def Limits (m u : I → ℝ) (t : ℝ) :=
  0 ≤ t ∧ t ≤ 1 ∧ 1 - (∑ i, u i) ≤ t ∧
  ∀ i, m i - 2*u i ≤ t ∧ t ≤ 2 - m i

def Left (m u : I → ℝ) (t : ℝ) :=
  ∃ d : I → ℝ, (∀ i, 0 ≤ d i ∧ d i ≤ u i ∧ m i - 2*d i ≤ t) ∧
    ∑ i, d i = 1-t

--@ 6.7045 6.7046 | P | Kvar mellomverdi innanfor dei nedre og øvre grensene kan fordelast på dei som held att eiga vekt. Ingen ekstra føresetnad om fordelinga av desse delane trengst.
theorem diagonal {m u : I → ℝ} {t : ℝ} (h : ∀ i, 0 ≤ m i)
    (s : ∑ i, m i = 2) (p : ∀ i, 0 ≤ u i) (q : ∑ i, u i ≤ 1) :
    Left m u t ↔ Limits m u t := by
  constructor
  · rintro ⟨d,r,total⟩
    have b := sum_le_sum (s := univ) fun i _ => (r i).2.1
    have a := sum_nonneg (s := univ) fun i _ => (r i).1
    refine ⟨by linarith,by linarith,by linarith,?_⟩
    intro i
    obtain ⟨_,x,y⟩ := r i
    have z := double_bound (fun j => (r j).1) total (fun j => (r j).2.2) i
    constructor <;> linarith
  · rintro ⟨tt,cap,bu,each⟩
    let l (i : I) := max 0 ((m i-t)/2)
    have cmp (i : I) : l i ≤ u i := max_le (p i) (by linarith [(each i).1])
    have lo := lower_sum h s tt cap (fun i => by linarith [(each i).2])
    obtain ⟨d,r,total⟩ := fill cmp lo (by linarith)
    refine ⟨d,fun i => ?_,total⟩
    obtain ⟨low,high⟩ := r i
    have q := max_le_iff.mp low
    exact ⟨q.1,high,by linarith [q.2]⟩

end Transport
end Formlaere
