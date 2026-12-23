import Formlaere.Choice
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse

/-!
For to oppgjevne sannsyn, kor like er fordelingane av heile rekkjer
av forsøk? Me summerer det geometriske middelet av massane, rekkje for
rekkje. Kvar einskild prøve får to koordinatar på ein kvart sirkel.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Arc
open Real

def law (s : ℝ) (i : Bool) := if i then s else 1-s
def joint (n : ℕ) (s : ℝ) (xs : Fin n → Bool) := ∏ k, law s (xs k)
def overlap (n : ℕ) (s t : ℝ) :=
  ∑ xs, √(joint n s xs) * √(joint n t xs)
def angle (s : ℝ) := arcsin (√s)
def point (x : ℝ) := sin x ^ 2
def Prob (x : ℝ) := x ∈ Set.Icc (0:ℝ) 1
def Quarter (x : ℝ) := x ∈ Set.Icc (0:ℝ) (π/2)

variable {s t x y : ℝ}

theorem nonneg (hs : Prob s) (i : Bool) : 0 ≤ law s i := by
  cases i
  · exact sub_nonneg.mpr hs.2
  · exact hs.1

theorem product (n : ℕ) (g : Bool → ℝ) :
    (∑ xs : Fin n → Bool, ∏ k, g (xs k)) = (g true + g false)^n := by
  have eq := Fintype.prod_sum (κ := fun _ : Fin n => Bool) (fun _ i => g i)
  simpa only [Fintype.sum_bool,Finset.prod_const,Finset.card_univ,Fintype.card_fin] using eq.symm

--@ 7.3217 | M | For uavhengige forsøk med same sannsyn har kvar ordna rekkje ikkje-negativ masse. Dei summerer seg til éin, også når talet på forsøk er null.
theorem probability (hs : Prob s) (n : ℕ) :
    (∀ xs, 0 ≤ joint n s xs) ∧ ∑ xs, joint n s xs = 1 := by
  refine ⟨fun _ => Finset.prod_nonneg (fun _ _ => nonneg hs _),?_⟩
  simpa [joint,law] using product n (law s)

theorem root (hs : Prob s) (n : ℕ) (xs : Fin n → Bool) :
    √(joint n s xs) = ∏ i, √(law s (xs i)) := by
  have h : 0 ≤ ∏ i, √(law s (xs i)) := Finset.prod_nonneg (fun _ _ => sqrt_nonneg _)
  have e : (∏ i, √(law s (xs i)))^2 = joint n s xs := by
    rw [← Finset.prod_pow]
    exact Finset.prod_congr rfl fun _ _ => sq_sqrt (nonneg hs _)
  rw [← e,sqrt_sq h]

--@ 7.3217 | P | For n uavhengige gjentakingar vert summen av dei geometriske middela den tilsvarande summen for eitt forsøk i n-te potens.
theorem iid (hs : Prob s) (ht : Prob t) (n : ℕ) :
    overlap n s t = (√s * √t + √(1-s) * √(1-t))^n := by
  simp only [overlap,root hs,root ht,← Finset.prod_mul_distrib]
  exact product n (fun i => √(law s i) * √(law t i))

theorem in_arc (s : ℝ) : Quarter (angle s) :=
  ⟨arcsin_nonneg.mpr (sqrt_nonneg _),arcsin_le_pi_div_two _⟩

theorem coords (hs : Prob s) : sin (angle s) = √s ∧ cos (angle s) = √(1-s) := by
  have h : √s ≤ 1 := sqrt_le_iff.mpr ⟨by norm_num,by simpa using hs.2⟩
  exact ⟨sin_arcsin (by linarith [sqrt_nonneg s]) h, by rw [angle,cos_arcsin,sq_sqrt hs.1]⟩

theorem increasing : StrictMonoOn angle (Set.Icc (0:ℝ) 1) := by
  have r {q : ℝ} (h : q ∈ Set.Icc (0:ℝ) 1) : √q ∈ Set.Icc (-1:ℝ) 1 :=
    ⟨by linarith [sqrt_nonneg q],sqrt_le_iff.mpr ⟨by norm_num,by simpa using h.2⟩⟩
  exact fun _ ha _ hb lt => strictMonoOn_arcsin (r ha) (r hb) (sqrt_lt_sqrt ha.1 lt)

theorem turn (hs : Prob s) : point (angle s) = s := by
  rw [point,(coords hs).1,sq_sqrt hs.1]

theorem back (h : Quarter x) : angle (point x) = x := by
  rw [angle,point,sqrt_sq (sin_nonneg_of_nonneg_of_le_pi h.1 (by linarith [h.2,pi_pos]))]
  exact arcsin_sin (by linarith [h.1,pi_pos]) h.2

--@ 7.3217 7.3218 | P | Eit utfallssannsyn gjev eit punkt på ein kvart sirkel. Likskapen mellom dei to fordelingane av rekkjer er cosinus til mellomvinkelen i n-te potens.
theorem cosine (hs : Prob s) (ht : Prob t) (n : ℕ) :
    overlap n s t = cos (angle t - angle s)^n := by
  rw [iid hs ht,cos_sub,(coords hs).1,(coords hs).2,(coords ht).1,(coords ht).2]
  congr 1
  ring

--@ 7.3217 7.3218 | P | Ved kvart positivt tal på forsøk gjev større mellomvinkel strengt mindre likskap i fordelinga av rekkjer.
theorem declines {n : ℕ} (hn : 0 < n) :
    StrictAntiOn (fun x => cos x ^ n) (Set.Icc 0 (π/2)) := by
  intro x hx y hy lt
  have h : cos y < cos x := strictAntiOn_cos
    ⟨hx.1,by linarith [hx.2,pi_pos]⟩ ⟨hy.1,by linarith [hy.2,pi_pos]⟩ lt
  exact pow_lt_pow_left₀ h (cos_nonneg_of_mem_Icc ⟨by linarith [hy.1,pi_pos],hy.2⟩) hn.ne'

--@ 7.3217 7.3218 | P | Summen av dei minste massane gjev den minste moglege samla feilsjansen over to like vegne framlegg, før deling på to. Han er høgst summen av dei geometriske middela.
theorem error_bound (hs : Prob s) (ht : Prob t) (n : ℕ) :
    (∑ xs, min (joint n s xs) (joint n t xs)) ≤ overlap n s t := by
  apply Finset.sum_le_sum
  intro xs _
  have ps := (probability hs n).1 xs
  have pt := (probability ht n).1 xs
  rcases le_total (joint n s xs) (joint n t xs) with le|le
  · rw [min_eq_left le]
    exact (mul_self_sqrt ps).symm.le.trans
      (mul_le_mul_of_nonneg_left (sqrt_le_sqrt le) (sqrt_nonneg _))
  · rw [min_eq_right le]
    exact (mul_self_sqrt pt).symm.le.trans
      (mul_le_mul_of_nonneg_right (sqrt_le_sqrt le) (sqrt_nonneg _))

end Arc
end Formlaere
