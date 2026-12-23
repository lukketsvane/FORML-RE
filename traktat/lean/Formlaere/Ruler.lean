import Mathlib.Analysis.Normed.Group.AddCircle
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! Eit mål som les av stoda på ein linjal. Ved næraste strek er
utslaget null. Midt mellom to strekar er det éin. Me måler avstanden
på sirkelen med omkrins éin, etter å ha valt målestokken. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Ruler
open Filter Topology

def read (n x : ℝ) := 2 * ‖((n*x : ℝ) : UnitAddCircle)‖

theorem smooth_enough (n : ℝ) : Continuous (read n) := by
  have p : Continuous (fun x : ℝ => (x : UnitAddCircle)) := AddCircle.continuous_mk' 1
  exact continuous_const.mul (p.comp (continuous_const.mul continuous_id)).norm

theorem range (n x : ℝ) : 0 ≤ read n x ∧ read n x ≤ 1 := by
  have t := AddCircle.norm_le_half_period 1
    (x := ((n*x : ℝ) : UnitAddCircle)) one_ne_zero
  rw [abs_one] at t
  unfold read
  constructor
  · exact mul_nonneg (by norm_num) (norm_nonneg _)
  · linarith

theorem shift (n x d : ℝ) :
    |read n (x+d) - read n x| ≤ 2 * ‖((n*d : ℝ) : UnitAddCircle)‖ := by
  unfold read
  rw [← mul_sub,abs_mul,abs_of_pos (by norm_num : (0:ℝ) < 2),mul_add,AddCircle.coe_add]
  have h := abs_norm_sub_norm_le ((↑(n*x) : UnitAddCircle) + ↑(n*d)) ↑(n*x)
  rw [add_sub_cancel_left] at h
  exact mul_le_mul_of_nonneg_left h (by norm_num)

theorem endpoints {n : ℝ} (p : 0 < n) :
    read n 0 = 0 ∧ read n (1/(2*n)) = 1 := by
  constructor
  · simp [read]
  · have eq : n * (1/(2*n)) = 1/2 := by field_simp; ring
    rw [read,eq,AddCircle.norm_half_period_eq,abs_one]
    norm_num

theorem period {n d : ℝ} (eq : n*d = 1) : Function.Periodic (read n) d := by
  intro x
  have t := shift n x d
  rw [eq,show ((1:ℝ) : UnitAddCircle) = 0 from AddCircle.coe_period 1,
    norm_zero,mul_zero] at t
  exact sub_eq_zero.mp (abs_nonpos_iff.mp t)

--@ 5.1512 | D | Avstanden frå venstre kant til næraste strek, målt i halve mellomrom, står fast ved kvart steg på éi eining. På eit halvt steg går han frå null til éin.
theorem one_mark : Continuous (read 1) ∧ Function.Periodic (read 1) 1 ∧
    read 1 0 = 0 ∧ read 1 (1/2) = 1 := by
  refine ⟨smooth_enough 1,?_,by simpa using endpoints (show (0:ℝ) < 1 by norm_num)⟩
  exact period (by norm_num)

variable {I : Type} [Fintype I]

--@ 5.1514 | P | For ei endeleg liste med flytteavstandar og ei vilkårleg lita positiv grense finst ein felles målestokk der alle flyttingane kjem så nær heile strektal. Målestokken kan veljast så stor me vil.
theorem return_near (h : I → ℝ) {ε : ℝ} (p : 0 < ε) (K : ℕ) :
    ∃ n : ℕ, K < n ∧ ∀ i, ‖(((n:ℝ) * h i : ℝ) : UnitAddCircle)‖ < ε := by
  let seq : ℕ → I → UnitAddCircle := fun n i => ((n:ℝ) * h i : ℝ)
  obtain ⟨a,φ,hφ,t⟩ := CompactSpace.tendsto_subseq seq
  obtain ⟨N,hN⟩ := Metric.cauchySeq_iff'.mp t.cauchySeq ε p
  let m := φ N + K + 1
  have hn : N ≤ m := (show N ≤ φ N from hφ.id_le N).trans (show φ N ≤ m by unfold m; omega)
  have hl : m ≤ φ m := hφ.id_le m
  have hlt : φ N + K < φ m := hl
  refine ⟨φ m - φ N, by omega, ?_⟩
  intro i
  have near := (dist_le_pi_dist (seq (φ m)) (seq (φ N)) i).trans_lt (hN m hn)
  rw [dist_eq_norm] at near
  unfold seq at near
  rw [Nat.cast_sub (show φ N ≤ φ m by omega),sub_mul,AddCircle.coe_sub]
  exact near

--@ 5.1514 | P | Same kor mange faste flyttingar me prøver, så lenge dei er endeleg mange og me toler eit positivt avvik, kan ein kontinuerleg storleik gå frå null til éin mellom strekane og likevel stå fast innanfor toleransen ved alle prøvene frå alle utgangsstader.
theorem unseen (h : I → ℝ) {ε δ : ℝ} (p : 0 < ε) (q : 0 < δ) :
    ∃ n : ℕ, 0 < n ∧ Continuous (read n) ∧
      (∀ x, 0 ≤ read n x ∧ read n x ≤ 1) ∧
      (∀ x i, |read n (x+h i) - read n x| < ε) ∧
      ∃ x : ℝ, 0 < x ∧ x < δ ∧ read n 0 = 0 ∧ read n x = 1 := by
  obtain ⟨K,hK⟩ := exists_nat_gt (1/δ)
  obtain ⟨n,hk,t⟩ := return_near h (half_pos p) K
  have hn : 0 < n := Nat.zero_lt_of_lt hk
  have nr : 0 < (n : ℝ) := by exact_mod_cast hn
  refine ⟨n,hn,smooth_enough n,range n,?_,1/(2*(n:ℝ)),by positivity,?_,endpoints nr⟩
  · exact fun x i => (shift n x (h i)).trans_lt (by linarith [t i])
  · apply (div_lt_iff₀ (by positivity : 0 < 2*(n:ℝ))).mpr
    have hh := (div_lt_iff₀ q).mp (hK.trans (by exact_mod_cast hk : (K:ℝ) < n))
    nlinarith

end Ruler
end Formlaere
