import Formlaere.Markov

/-! Frå detaljert balanse til konvergens frå kvar startposisjon. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Markov
open Filter Topology Dynamics Choice
variable {X : Type} [Fintype X] [DecidableEq X] (m : Kernel X)

theorem effective {o : X} {d l u : ℝ} {n : ℕ} {f : X → ℝ}
    (minor : ∀ i, d ≤ iter m n (mark o) i) (h : ∀ i, l ≤ f i ∧ f i ≤ u)
    (k : ℕ) :
    ∃ a b, b-a = (1-d)^k*(u-l) ∧ ∀ i, a ≤ iter m (k*n) f i ∧ iter m (k*n) f i ≤ b := by
  induction k with
  | zero =>
    refine ⟨l,u,by ring,?_⟩
    simpa [iter] using h
  | succ k ih =>
    obtain ⟨a,b,len,kth⟩ := ih
    let y := iter m (k*n) f o
    refine ⟨a+(y-a)*d,b+(y-b)*d,?_,?_⟩
    · rw [pow_succ]
      calc
        _ = (1-d)*(b-a) := by ring
        _ = _ := by rw [len]; ring
    · rw [Nat.succ_mul, Nat.add_comm, append]
      exact shrink m minor kth

omit [DecidableEq X] in
theorem mean_bounds {f p : X → ℝ} {l u : ℝ} (pos : ∀ i, 0 ≤ p i)
    (one : ∑ i, p i = 1) (h : ∀ i, l ≤ f i ∧ f i ≤ u) :
    l ≤ mean p f ∧ mean p f ≤ u := by
  have a := Finset.sum_le_sum (s := Finset.univ)
    (fun i _ => mul_le_mul_of_nonneg_left (h i).1 (pos i))
  have b := Finset.sum_le_sum (s := Finset.univ)
    (fun i _ => mul_le_mul_of_nonneg_left (h i).2 (pos i))
  rw [← Finset.sum_mul,one,one_mul] at a b
  exact ⟨a,b⟩

--@ 6.623 | P | For kvar start, kvar endeleg røynleg funksjon og kvar stasjonær fordeling går middelverdien mot det stasjonære middelet. Eitt felles nåeleg punkt med positiv sløyfe er nok.
theorem mix {o : X} (hub : Hub m o) {p : X → ℝ} (pos : ∀ i, 0 ≤ p i)
    (one : ∑ i, p i = 1) (inv : Invariant m p) (f : X → ℝ) (i : X) :
    Tendsto (fun n => iter m n f i) atTop (𝓝 (mean p f)) := by
  obtain ⟨n,d,hd,le,minor⟩ := minorise m hub
  obtain ⟨x,_,a⟩ := Finset.exists_min_image (Finset.univ : Finset X) f ⟨o,Finset.mem_univ _⟩
  obtain ⟨y,_,b⟩ := Finset.exists_max_image (Finset.univ : Finset X) f ⟨o,Finset.mem_univ _⟩
  have bound (j : X) := And.intro (a j (Finset.mem_univ _)) (b j (Finset.mem_univ _))
  have decay : Tendsto (fun k : ℕ => (1-d)^k * (f y-f x)) atTop (𝓝 0) := by
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one (sub_nonneg.mpr le)
      (show 1-d < 1 by linarith)).mul_const (f y-f x)
  rw [Metric.tendsto_nhds]
  intro ε hep
  obtain ⟨k,small⟩ := (decay.eventually (gt_mem_nhds hep)).exists
  obtain ⟨l,u,len,ok⟩ := effective m minor bound k
  have exp := mean_bounds pos one ok
  rw [expectation m inv] at exp
  refine Filter.eventually_atTop.2 ⟨k*n,?_⟩
  intro t ht
  obtain ⟨t,rfl⟩ := Nat.exists_eq_add_of_le ht
  rw [Nat.add_comm,append,Real.dist_eq]
  have range := window m ok t i
  change (1-d)^k * (f y-f x) < ε at small
  rw [abs_lt]
  constructor <;> linarith

--@ 6.623 | P | Vel me ein indikator, får me konvergens av sannsynet for kvar einskild sluttposisjon.
theorem positions {o : X} (hub : Hub m o) {p : X → ℝ} (pos : ∀ i, 0 ≤ p i)
    (one : ∑ i, p i = 1) (inv : Invariant m p) (i j : X) :
    Tendsto (fun n => iter m n (mark j) i) atTop (𝓝 (p j)) := by
  simpa [mean,mark] using mix m hub pos one inv (mark j) i

variable {μ : X → ℝ} {q : X → X → ℝ}
def mh (p : X → ℝ) (hp : ∀ i, 0 ≤ p i) (hq : ∀ i j, 0 ≤ q i j)
    (rows : ∀ i, ∑ j, q i j ≤ 1) : Kernel X where
  q := hold (moved p q)
  pos := transition_nonnegative hp hq rows
  rows := hold_sum _

--@ 6.62 6.623 | P | På kvar gjensidig positiv forslagskant har kjeda positiv straum og difor eit positivt steg båe vegar.
theorem edge {p : X → ℝ} (hp : ∀ i, 0 < p i) (hq : ∀ i j, 0 ≤ q i j)
    (rows : ∀ i, ∑ j, q i j ≤ 1) {x y : X} (xy : 0 < q x y) (yx : 0 < q y x) :
    0 < (mh p (fun i => (hp i).le) hq rows).q x y := by
  have pos : 0 < moved p q x y :=
    mul_pos xy (lt_min zero_lt_one (div_pos (mul_pos (hp y) yx) (mul_pos (hp x) xy)))
  apply add_pos_of_pos_of_nonneg pos
  split
  · exact sub_nonneg.mpr (le_trans
      (Finset.sum_le_sum (fun z _ => (moved_range (fun i => (hp i).le) hq x z).2)) (rows x))
  · exact le_rfl

--@ 6.62 6.623 | P | Heile slutninga i 6.62 og 6.623 for ein fast endeleg grammatikk. Alle må nå eit punkt som kan stå i ro gjennom gjensidige positive framlegg.
theorem gibbs_limit [Nonempty X] (hm : ∀ i, 0 < μ i) (φ : X → ℝ) (β : ℝ)
    (hq : ∀ i j, 0 ≤ q i j) (rows : ∀ i, ∑ j, q i j ≤ 1) (o i j : X)
    (reach : ∀ x, Access.Path (fun a b => 0 < q a b ∧ 0 < q b a) o x)
    (stay : 0 < hold (moved (prob μ φ β) q) o o) :
    Tendsto (fun n => iter (mh (prob μ φ β) (fun k => (prob_pos hm φ β k).le) hq rows)
        n (mark j) i) atTop (𝓝 (prob μ φ β j)) := by
  let kernel := mh (prob μ φ β) (fun k => (prob_pos hm φ β k).le) hq rows
  have hub : Hub kernel o :=
    ⟨stay,fun x => Access.more_steps
      (fun _ _ h => edge (prob_pos hm φ β) hq rows h.2 h.1) (reach x)⟩
  exact positions kernel hub (fun k => (prob_pos hm φ β k).le) (sum_prob hm φ β)
    (gibbs_stationary hm φ β hq) i j

end Markov
end Formlaere
