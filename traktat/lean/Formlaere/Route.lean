import Formlaere.Attribution
import Formlaere.Transport
import Formlaere.Diagonal

/-! Eit vilkår for bestemte delar som kvar held att. Først finn me ein
veg til kvar person. Deretter kan me dele den innkomne vekta på alle
aksane som står att. Ein null i nemnaren tyder at ingen veg skal brukast. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Direct
open Finset Transport
variable {I K : Type} [Fintype I] [Fintype K]
variable {s : Setting I K} {v : Outcome I K}
variable {d : I → ℝ} {Y : I → I → K → ℝ} {t : ℝ}

def inbox (s : Setting I K) (v : Outcome I K) (d : I → ℝ) (i : I) (k : K) :=
  v.W i k - d i * s.own i k

theorem inbox_sum (s : Setting I K) (v : Outcome I K) (d : I → ℝ) (i : I) :
    (∑ k, inbox s v d i k) = gets v i - d i := by
  simp only [inbox,sum_sub_distrib,← mul_sum,s.rule,mul_one,gets]

theorem aggregate (h : Allocation s v d Y) :
    Table (fun i => s.w i-d i) (fun i => gets v i-d i)
      (fun a b => ∑ k, Y a b k) := by
  refine ⟨fun _ _ => sum_nonneg fun _ _ => h.send _ _ _,?_,?_⟩
  · intro a
    change (∑ b, ∑ k, Y a b k) = s.w a-d a
    linarith [h.row a]
  · intro b
    change (∑ a, ∑ k, Y a b k) = gets v b - d b
    rw [sum_comm,← inbox_sum s v d]
    exact sum_congr rfl fun k _ => by unfold inbox; linarith [h.col b k]

theorem profile (h : Allocation s v d Y) (i : I) : d i ≤ cap s v i := by
  refine (cap_iff s v i _).mpr ⟨source_limit h i,?_⟩
  intro k
  have b : 0 ≤ ∑ j, Y j i k := sum_nonneg fun j _ => h.send j i k
  linarith [h.col i k]

theorem outgoing (s : Setting I K) (e : ∑ i, d i = 1-t) :
    ∑ i, (s.w i - d i) = t := by rw [sum_sub_distrib,s.norm,e]; ring

theorem incoming (v : Outcome I K) (e : ∑ i, d i = 1-t) :
    ∑ i, (gets v i - d i) = t := by unfold gets; rw [sum_sub_distrib,v.norm,e]; ring

theorem retained_bounds (h : Allocation s v d Y) (e : ∑ i, d i = 1-t) :
    ∀ i, 0 ≤ d i ∧ d i ≤ cap s v i ∧ both s v i - 2*d i ≤ t := by
  intro i
  have a := exclusion (aggregate h) (outgoing s e) (by simp [h.self]) i
  refine ⟨h.keep i,profile h i,?_⟩
  unfold both
  linarith

theorem split_axes {Z : I → I → ℝ} {r c : I → ℝ} {B : I → K → ℝ}
    (T : Table r c Z) (z : ∀ i, Z i i = 0)
    (p : ∀ i k, 0 ≤ B i k) (e : ∀ i, ∑ k, B i k = c i) :
    ∃ Y : I → I → K → ℝ, (∀ a b k, 0 ≤ Y a b k) ∧ (∀ i k, Y i i k = 0) ∧
      (∀ a, (∑ b, ∑ k, Y a b k) = r a) ∧ (∀ b k, (∑ a, Y a b k) = B b k) := by
  have nn (b : I) : 0 ≤ c b := by rw [← e b]; exact sum_nonneg fun _ _ => p _ _
  refine ⟨fun a b k => Z a b * (c b)⁻¹ * B b k,?_,?_,?_,?_⟩
  · exact fun a b k => mul_nonneg (mul_nonneg (T.nn _ _) (inv_nonneg.mpr (nn b))) (p _ _)
  · simp [z]
  · intro a
    rw [← T.rows a]
    refine sum_congr rfl fun b _ => ?_
    rw [← mul_sum,e b,mul_assoc]
    by_cases q : c b = 0
    · have h := single_le_sum (f := fun i => Z i b) (s := univ)
        (fun i _ => T.nn _ _) (mem_univ a)
      have dead : Z a b = 0 := le_antisymm (h.trans (T.cols b).le |>.trans q.le) (T.nn _ _)
      rw [dead,zero_mul]
    · rw [inv_mul_cancel₀ q,mul_one]
  · intro b k
    rw [← sum_mul,← sum_mul,T.cols]
    by_cases q : c b = 0
    · have h := single_le_sum (f := B b) (s := univ) (fun i _ => p b i) (mem_univ k)
      have dead : B b k = 0 := le_antisymm (h.trans ((e b).le.trans q.le)) (p _ _)
      rw [dead,mul_zero]
    · rw [mul_inv_cancel₀ q,one_mul]

--@ 6.7043 6.7044 | P | Når me set av det kvar skal halde att, er det nok å få den samla vekta fram til kvar mottakar. Me kan så dele ho på dei einskilde måla hans i nøyaktig dei delane det er rom for.
theorem route (s : Setting I K) (v : Outcome I K) (t : ℝ) :
    Realised s v t ↔ Left (both s v) (cap s v) t := by
  rw [accounting]
  constructor
  · rintro ⟨d,Y,h,e⟩
    exact ⟨d,retained_bounds h e,e⟩
  · rintro ⟨d,f,e⟩
    have low (i : I) := (cap_iff s v i _).mp (f i).2.1
    have p (i : I) (k : K) : 0 ≤ inbox s v d i k := sub_nonneg.mpr ((low i).2 k)
    have q (i : I) : 0 ≤ gets v i-d i := by
      rw [← inbox_sum s v d]
      exact sum_nonneg fun k _ => p i k
    have b := (off_diagonal (fun i => sub_nonneg.mpr (low i).1) q
      (outgoing s e) (incoming v e)).mpr (fun i => by
        have h := (f i).2.2
        unfold both at h
        linarith)
    obtain ⟨X,T,z⟩ := b
    obtain ⟨Y,nn,diag,row,col⟩ := split_axes T z p (inbox_sum _ _ _)
    refine ⟨d,Y,⟨fun i => (f i).1,nn,diag,?_,?_⟩,e⟩
    · intro a
      rw [row]
      ring
    · intro b k
      rw [col,inbox]
      ring

--@ 6.7045 6.7046 | P | Nøyaktig intervall for den samla vekta som må, eller kan, ha skift eigar i eitt ledd. Både endepunkta og alle mellomverdiane som oppfyller grensene, kan realiserast med omsorgsvektene i likninga.
theorem possible (s : Setting I K) (v : Outcome I K) (t : ℝ) :
    Realised s v t ↔ Limits (both s v) (cap s v) t := by
  refine (route s v t).trans (diagonal ?_ ?_ (cap_nonneg _ _) ?_)
  · intro i
    exact add_nonneg (s.pos _) (sum_nonneg fun _ _ => v.nn _ _)
  · simp only [both,gets,sum_add_distrib,s.norm,v.norm]
    norm_num
  · exact (sum_le_sum (s := univ) (fun i _ =>
      ((cap_iff s v i _).mp le_rfl).1)).trans_eq s.norm

end Direct
end Formlaere
