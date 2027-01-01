import Formlaere.BestStep

/-! Den nøyaktige kurva mellom to påfølgjande steg og skilnaden
mellom å stogge på endepunktet og å sikre heile vegen. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Gauge

--@ 5.1517 5.1518 | P | Mellom to steg er det nok å rekne frå dei to stadene på kvar side. Det lågaste av dei to overslaga er oppnåeleg. Dette gjev heile kurva frå strek til strek.
theorem between {h x : ℝ} (one : 1 ≤ h) (n : ℕ)
    (l : n*h ≤ x) (u : x ≤ ((n:ℝ)+1)*h) :
    edge h x = min (x-n*(h-1)) (((n:ℝ)+1)*(h+1)-x) := by
  refine le_antisymm (le_min ?_ ?_) (below one _ n)
  · have a := upper h x (n:ℤ)
    rw [cone,Int.cast_natCast,abs_of_nonneg (Nat.cast_nonneg n : (0:ℝ) ≤ _),
        abs_of_nonneg (sub_nonneg.mpr l)] at a
    linarith
  · have a := upper h x ((n+1:ℕ):ℤ)
    rw [cone,Int.cast_natCast,abs_of_nonneg (Nat.cast_nonneg (n+1) : (0:ℝ) ≤ _),
        Nat.cast_succ,abs_of_nonpos (sub_nonpos.mpr u)] at a
    linarith

--@ 5.1518 5.1519 | P | Det største moglege utslaget på akkurat sytten er fem ved steg på fem og sju. Ved steg på seks er det fire.
theorem last :
    edge 5 17 = 5 ∧ edge 6 17 = 4 ∧ edge 7 17 = 5 := by
  rw [between (h := 5) (x := 17) (by norm_num) 3 (by norm_num) (by norm_num),
      between (h := 6) (x := 17) (by norm_num) 2 (by norm_num) (by norm_num),
      between (h := 7) (x := 17) (by norm_num) 2 (by norm_num) (by norm_num)]
  norm_num

--@ 5.1516 5.1519 | P | Ved steglengd seks går kurva over fem på heile det opne stykket frå femten til seksten. Midt i dette stykket er utslaget fem og ein halv.
theorem lost :
    edge 6 (31/2) = 11/2 ∧
    ∀ x : ℝ, 0 ≤ x → x ≤ 17 → (5 < edge 6 x ↔ 15 < x ∧ x < 16) := by
  constructor
  · rw [between (h := 6) (x := 31/2) (by norm_num) 2 (by norm_num) (by norm_num)]
    norm_num
  intro x l u
  by_cases a : x ≤ 15
  · have b := (universal 6 15 5).mp ((six 15).mpr le_rfl) x (by rwa [abs_of_nonneg l])
    exact iff_of_false (not_lt.mpr b) (fun q => (not_lt.mpr a) q.1)
  have c := between (h := 6) (x := x) (by norm_num) 2
    (by norm_num; linarith) (by norm_num; linarith)
  rw [c,lt_min_iff]
  norm_num
  constructor <;> rintro ⟨_,_⟩ <;> constructor <;> linarith

end Gauge
end Formlaere
