import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum

/-! Prøva brukar éi steglengd. Me vel einingane slik at utslaget
på det prøvde steget er høgst éin og at utslaget på kvart stykke
er høgst lengda av stykket. Den minste øvre grensa frå origo
kan sjølv nyttast som mål, for alle avstandar på ein gong. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Gauge

structure Meets (h : ℝ) (f : ℝ → ℝ) : Prop where
  slope : ∀ x y, |f y - f x| ≤ |y-x|
  step : ∀ x, |f (x+h) - f x| ≤ 1

def Safe (h T r : ℝ) :=
  ∀ f, Meets h f → ∀ x y, |y-x| ≤ T → |f y - f x| ≤ r

def cone (h t : ℝ) (z : ℤ) := |(z:ℝ)| + |t - z*h|
def edge (h t : ℝ) := ⨅ z : ℤ, cone h t z

variable {h T r x y : ℝ} {f : ℝ → ℝ}

theorem nonneg (h t : ℝ) : 0 ≤ edge h t :=
  le_ciInf fun _ => add_nonneg (abs_nonneg _) (abs_nonneg _)

theorem upper (h t : ℝ) (z : ℤ) : edge h t ≤ cone h t z := by
  apply ciInf_le
  refine ⟨0,?_⟩
  rintro _ ⟨k,rfl⟩
  exact add_nonneg (abs_nonneg _) (abs_nonneg _)

theorem zero (h : ℝ) : edge h 0 = 0 := by
  exact le_antisymm (by simpa [cone] using upper h 0 0) (nonneg h _)

theorem slope (h x y : ℝ) : edge h y - edge h x ≤ |y-x| := by
  rw [sub_le_comm]
  apply le_ciInf
  intro z
  have b := upper h y z
  unfold cone at b ⊢
  linarith [abs_sub_le y x (z*h)]

theorem forward (h x : ℝ) : edge h (x+h) - edge h x ≤ 1 := by
  rw [sub_le_comm]
  apply le_ciInf
  intro z
  have b := upper h (x+h) (z+1)
  unfold cone at b ⊢
  rw [Int.cast_add,Int.cast_one,show x+h-((z:ℝ)+1)*h=x-z*h by ring] at b
  linarith [abs_add_le (z:ℝ) 1,abs_one (α := ℝ)]

theorem backward (h x : ℝ) : edge h x - edge h (x+h) ≤ 1 := by
  rw [sub_le_comm]
  apply le_ciInf
  intro z
  have b := upper h x (z-1)
  unfold cone at b ⊢
  rw [Int.cast_sub,Int.cast_one,show x-((z:ℝ)-1)*h=x+h-z*h by ring] at b
  have p := abs_sub_le (z:ℝ) 0 1
  simp only [sub_zero,zero_sub,abs_neg,abs_one] at p
  linarith

--@ 5.1518 | P | Det lågaste overslaget i kvar stilling er sjølv eit mål som held begge grensene. Det er definert på heile lina.
theorem fits (h : ℝ) : Meets h (edge h) := by
  constructor
  · intro x y
    have q := slope h y x
    rw [abs_sub_comm x y] at q
    exact abs_le.mpr ⟨by linarith,slope h x y⟩
  · intro x
    exact abs_le.mpr ⟨by linarith [backward h x],forward h x⟩

theorem repeat_step (p : Meets h f) (x : ℝ) (k : ℕ) :
    |f (x+k*h) - f x| ≤ (k:ℝ) := by
  induction k with
  | zero => simp
  | succ k ih =>
    have t := abs_sub_le (f (x+k*h+h)) (f (x+k*h)) (f x)
    rw [Nat.cast_succ,add_mul,one_mul,← add_assoc]
    linarith [p.step (x+k*h)]

theorem signed (p : Meets h f) (x : ℝ) (k : ℤ) :
    |f (x+k*h) - f x| ≤ |(k:ℝ)| := by
  rcases k with z|z
  · simpa using repeat_step p x z
  · have hh := repeat_step p (x-((z+1:ℕ):ℝ)*h) (z+1)
    rw [sub_add_cancel,abs_sub_comm] at hh
    rw [show (↑(Int.negSucc z) : ℝ) = -((z+1:ℕ):ℝ) by
          simp only [Int.negSucc_eq,Int.cast_neg,Int.cast_add,Int.cast_natCast,
            Int.cast_one,Nat.cast_succ],
        neg_mul,← sub_eq_add_neg,abs_neg,abs_of_nonneg (show (0:ℝ) ≤ ((z+1:ℕ):ℝ) by positivity)]
    exact hh

--@ 5.1517 5.1518 | P | Ved k steg og eit reststykke kan utslaget høgst vere talet på steg pluss lengda av reststykket. Dette gjeld òg når me går attende.
theorem budget (p : Meets h f) (x y : ℝ) (z : ℤ) :
    |f y - f x| ≤ cone h (y-x) z := by
  have a := abs_sub_le (f y) (f (x+z*h)) (f x)
  have b := p.slope (x+z*h) y
  rw [show y-(x+z*h) = y-x-z*h by ring] at b
  unfold cone
  linarith [signed p x z]

theorem maximum (p : Meets h f) (x y : ℝ) :
    |f y - f x| ≤ edge h (y-x) := le_ciInf (budget p x y)

--@ 5.1515 5.1518 | P | Det er nok å finne kor langt eitt bestemt mål held seg under grensa. Alle andre mål som står prøva, held seg innanfor minst like langt frå kvar einaste utgangsstad.
theorem universal (h T r : ℝ) :
    Safe h T r ↔ ∀ t : ℝ, |t| ≤ T → edge h t ≤ r := by
  constructor
  · intro safe t ht
    have a := safe _ (fits h) 0 t (by simpa)
    rwa [zero,sub_zero,abs_of_nonneg (nonneg _ _)] at a
  · exact fun a f p x y hxy => (maximum p x y).trans (a _ hxy)

end Gauge
end Formlaere
