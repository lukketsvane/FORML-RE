import Formlaere.Direct
import Mathlib.Data.Finset.Max

/-! Ny rekonstruksjon 20. desember 2026 av den manglande Attribution-modulen.
Den opphavlege kjelda er ikkje attfunnen. API-et og dei åtte satsuttrykka
kjem frå den opphavlege kontrollrapporten; definisjonar og prov er skrivne på nytt.
Dette er ikkje ein byteidentisk kopi av den gamle fila.
Fire steg i prova vart retta 31. desember 2026. Då vart modulen kompilert for fyrste gong,
og dei åtte uttrykka vart samanlikna med rapporten: dei er like. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Direct
open Finset
variable {I K : Type} [Fintype I] [Fintype K]

structure Outcome (I K : Type) [Fintype I] [Fintype K] where
  W : I → K → ℝ
  nn : ∀ i k, 0 ≤ W i k
  norm : (∑ i, ∑ k, W i k) = 1

def gets (v : Outcome I K) (i : I) := ∑ k, v.W i k
def both (s : Setting I K) (v : Outcome I K) (i : I) := s.w i + gets v i

def cuts (s : Setting I K) (v : Outcome I K) (i : I) : Finset ℝ := by
  classical
  exact insert (s.w i) ((univ.filter fun k => 0 < s.own i k).image fun k => v.W i k / s.own i k)

def cap (s : Setting I K) (v : Outcome I K) (i : I) : ℝ :=
  (cuts s v i).min' ⟨s.w i, by unfold cuts; exact mem_insert_self _ _⟩

theorem cut_nonneg (s : Setting I K) (v : Outcome I K) (i : I) (z : ℝ)
    (h : z ∈ cuts s v i) : 0 ≤ z := by
  classical
  rcases mem_insert.mp h with rfl | h
  · exact s.pos i
  · obtain ⟨k, hk, rfl⟩ := mem_image.mp h
    exact div_nonneg (v.nn i k) (s.share i k)

theorem cap_nonneg (s : Setting I K) (v : Outcome I K) (i : I) :
    0 ≤ cap s v i := by
  exact cut_nonneg s v i _ (Finset.min'_mem _ _)

--@ 6.7044 6.7046 6.7047 | P | Skal agenten halde att ein viss del av innverknaden sin i den opphavlege fordelinga på eigne mål, må kvart bidrag få plass på målet. Den minste av grensene er den nøyaktige lokale øvre grensa.
theorem cap_iff (s : Setting I K) (v : Outcome I K) (i : I) (d : ℝ) :
    d ≤ cap s v i ↔ d ≤ s.w i ∧ ∀ k, d * s.own i k ≤ v.W i k := by
  classical
  unfold cap
  rw [Finset.le_min'_iff]
  constructor
  · intro h
    refine ⟨h _ (by simp [cuts]), fun k => ?_⟩
    rcases (s.share i k).eq_or_lt with z | p
    · simp [← z, v.nn]
    · have member : v.W i k / s.own i k ∈ cuts s v i := by
        unfold cuts
        apply mem_insert_of_mem
        exact mem_image_of_mem _ (mem_filter.mpr ⟨mem_univ k, p⟩)
      exact (le_div_iff₀ p).mp (h _ member)
  · rintro ⟨hw, hk⟩ z hz
    rcases mem_insert.mp hz with rfl | hz
    · exact hw
    · obtain ⟨k, hmem, rfl⟩ := mem_image.mp hz
      exact (le_div_iff₀ (mem_filter.mp hmem).2).mpr (hk k)

structure Allocation (s : Setting I K) (v : Outcome I K)
    (d : I → ℝ) (Y : I → I → K → ℝ) : Prop where
  keep : ∀ i, 0 ≤ d i
  send : ∀ a b k, 0 ≤ Y a b k
  self : ∀ i k, Y i i k = 0
  row : ∀ a, d a + (∑ b, ∑ k, Y a b k) = s.w a
  col : ∀ b k, d b * s.own b k + (∑ a, Y a b k) = v.W b k

def Realised (s : Setting I K) (v : Outcome I K) (t : ℝ) : Prop :=
  ∃ p : Plan I K, weight s p = v.W ∧ passed s p = t

variable {s : Setting I K} {v : Outcome I K}
variable {d : I → ℝ} {Y : I → I → K → ℝ}

theorem source_limit (h : Allocation s v d Y) (i : I) : d i ≤ s.w i := by
  have nn : 0 ≤ ∑ b, ∑ k, Y i b k := sum_nonneg fun b _ => sum_nonneg fun k _ => h.send i b k
  linarith [h.row i]

theorem unused (h : Allocation s v d Y) {a : I} (z : s.w a = 0)
    (b : I) (k : K) : Y a b k = 0 := by
  have q := single_le_sum (f := Y a b) (fun j _ => h.send a b j) (mem_univ k)
  have p := single_le_sum (f := fun j => ∑ l, Y a j l)
    (fun j _ => sum_nonneg fun l _ => h.send a j l) (mem_univ b)
  have u := h.row a
  rw [z] at u
  exact le_antisymm (by linarith [h.keep a]) (h.send a b k)

def toPlan (h : Allocation s v d Y) : Plan I K := by
  classical
  refine ⟨fun a => if s.w a = 0 then 0 else 1-d a/s.w a,
    fun a b k => Y a b k / s.w a,
    fun a b k => div_nonneg (h.send a b k) (s.pos a),
    fun a k => by show Y a a k / s.w a = 0; rw [h.self, zero_div], ?_, ?_⟩
  · intro a
    show (if s.w a = 0 then 0 else 1-d a/s.w a) ≤ 1
    split
    · exact zero_le_one
    · exact sub_le_self _ (div_nonneg (h.keep a) (s.pos a))
  · intro a
    by_cases z : s.w a = 0
    · simp [z]
    · have e : ∑ b, ∑ k, Y a b k / s.w a = (∑ b, ∑ k, Y a b k) / s.w a := by
        simp only [div_eq_mul_inv]
        rw [sum_mul]
        exact sum_congr rfl fun b _ => (sum_mul _ _ _).symm
      have r := h.row a
      show ∑ b, ∑ k, Y a b k / s.w a = if s.w a = 0 then 0 else 1-d a/s.w a
      rw [if_neg z, e, div_eq_iff z, sub_mul, div_mul_cancel₀ _ z]
      linarith

theorem retain_plan (h : Allocation s v d Y) : part s (toPlan h) = d := by
  funext a
  classical
  by_cases z : s.w a = 0
  · have da : d a = 0 := le_antisymm ((source_limit h a).trans_eq z) (h.keep a)
    simp [part, toPlan, z, da]
  · simp [part, toPlan, z]
    field_simp

theorem move_plan (h : Allocation s v d Y) : given s (toPlan h) = Y := by
  funext a b k
  classical
  by_cases z : s.w a = 0
  · simp [given, toPlan, z, unused h z b k]
  · simp [given, toPlan]
    exact mul_div_cancel₀ _ z

--@ 6.701 6.702 6.7045 | P | Kvar tillaten fordeling av den faktiske vekta på eigne og andre sine mål kan skrivast med omsorgsvektene i likninga. Ein agent utan innverknad kan takast med.
theorem accounting (s : Setting I K) (v : Outcome I K) (t : ℝ) :
    Realised s v t ↔ ∃ d Y, Allocation s v d Y ∧ (∑ i, d i) = 1-t := by
  constructor
  · rintro ⟨p, hw, ht⟩
    refine ⟨part s p, given s p, ?_, ?_⟩
    · refine ⟨part_nonneg s p, given_nonneg s p, ?_, account s p, ?_⟩
      · intro i k
        simp [given, p.diag]
      · intro b k
        exact congrFun (congrFun hw b) k
    · exact (retained s p).trans (by rw [ht])
  · rintro ⟨d, Y, h, hd⟩
    refine ⟨toPlan h, ?_, ?_⟩
    · funext b k
      change part s (toPlan h) b * s.own b k + (∑ a, given s (toPlan h) a b k) = v.W b k
      rw [retain_plan h, move_plan h]
      exact h.col b k
    · have r := retained s (toPlan h)
      rw [retain_plan h, hd] at r
      linarith

end Direct
end Formlaere
