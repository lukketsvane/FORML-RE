import Formlaere.Choice
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.BigOperators

/-! Eit tal for prisen på ei prøve. Ei markering av prikkane kan
skrivast med eitt bit ved start og eitt bit for kvar strek. I eit
samanhengande nett kan markeringa lesast att. Også fleire prøver
mellom same par får kvar sin plass i teljinga. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Chain
variable {V E : Type}

def Connected (l r : E → V) :=
  ∀ c : V → Bool, (∀ e, c (l e) = c (r e)) → ∀ u v, c u = c v

def bits (l r : E → V) (x : V) (c : V → Bool) : Bool × (E → Bool) :=
  (c x,fun e => xor (c (l e)) (c (r e)))

theorem reconstruct (l r : E → V) (x : V) (conn : Connected l r) :
    Function.Injective (bits l r x) := by
  intro f g h
  have eq : f x = g x := congrArg Prod.fst h
  let c := fun v => xor (f v) (g v)
  have hc : ∀ e, c (l e) = c (r e) := by
    intro e
    have d : xor (f (l e)) (f (r e)) = xor (g (l e)) (g (r e)) :=
      congrFun (congrArg Prod.snd h) e
    dsimp [c]
    generalize f (l e) = a, f (r e) = b, g (l e) = s, g (r e) = t at *
    cases a <;> cases b <;> cases s <;> cases t <;> first | rfl | contradiction
  funext v
  have hv := conn c hc v x
  dsimp [c] at hv
  rw [eq] at hv
  cases a : f v <;> cases b : g v <;> simp [a,b] at hv ⊢

theorem at_least [Fintype V] [Fintype E] [Nonempty V] (l r : E → V)
    (conn : Connected l r) : Fintype.card V ≤ Fintype.card E + 1 := by
  classical
  obtain ⟨x⟩ := ‹Nonempty V›
  have bound := Fintype.card_le_of_injective _ (reconstruct l r x conn)
  rw [Fintype.card_fun,Fintype.card_prod,Fintype.card_fun,Fintype.card_bool,
    mul_comm,← pow_succ] at bound
  exact Nat.le_of_not_gt fun h => Nat.not_le_of_lt (Nat.pow_lt_pow_right (by decide : (1:ℕ) < 2) h) bound

variable {n : ℕ}

theorem line (n : ℕ) : Connected (@Fin.castSucc n) (@Fin.succ n) := by
  intro c h u v
  have all (i : Fin (n+1)) : c 0 = c i := by
    induction i using Fin.induction with
    | zero => rfl
    | succ i ih => exact ih.trans (h i)
  exact (all u).symm.trans (all v)

/-- Summering fram til ein prikk i ei open kjede. -/
def follow (d : Fin n → ℝ) : Fin (n+1) → ℝ :=
  Fin.induction 0 (fun i a => a + d i)

--@ 6.6153 6.6431 | P | Kva skilnader ein enn legg inn i ei open kjede, finst det ei vurdering med nett dei skilnadene.
theorem realise (d : Fin n → ℝ) :
    ∃ φ : Fin (n+1) → ℝ, ∀ i : Fin n, φ i.succ - φ i.castSucc = d i := by
  refine ⟨follow d,fun i => ?_⟩
  unfold follow
  rw [Fin.induction_succ]
  exact add_sub_cancel_left _ _

--@ 6.6431 | P | Kvar strek i ei open kjede kan tildelast ein vilkårleg verdi medan alle dei andre held sine verdiar.
theorem free_edge (d : Fin n → ℝ) (i : Fin n) (a : ℝ) :
    ∃ φ : Fin (n+1) → ℝ, φ i.succ - φ i.castSucc = a ∧
      ∀ j : Fin n, j ≠ i → φ j.succ - φ j.castSucc = d j := by
  obtain ⟨φ,h⟩ := realise (fun j => if j = i then a else d j)
  exact ⟨φ,by simpa using h i,fun j hj => by simpa [hj] using h j⟩

--@ 6.616 6.6431 | P | Skilnaden mellom endepunkta er summen langs kjeda.
theorem telescope (φ : Fin (n+1) → ℝ) :
    ∑ i : Fin n, (φ i.succ - φ i.castSucc) = φ (Fin.last n) - φ 0 := by
  have eq : φ 0 + ∑ i : Fin n, φ i.succ =
      (∑ i : Fin n, φ i.castSucc) + φ (Fin.last n) := by
    rw [← Fin.sum_univ_succ,← Fin.sum_univ_castSucc]
  rw [Finset.sum_sub_distrib]
  linarith

--@ 6.615 6.6431 | P | Lèt me éin strek stå open i den lukka kjeda, får han éin mogleg verdi av alle dei andre.
theorem leave_one_out (d : Fin n → ℝ) (i : Fin n) (h : ∑ j, d j = 0) :
    d i = -∑ j ∈ Finset.univ.erase i, d j := by
  linarith [Finset.sum_erase_add _ d (Finset.mem_univ i)]

--@ 6.6431 | P | Ei open rekkje med éin ekstra strek frå siste til fyrste prikk har ei sams vurdering nett når heile summen er null.
theorem close (d : Fin n → ℝ) (last : ℝ) :
    (∃ φ : Fin (n+1) → ℝ, (∀ i : Fin n, φ i.succ - φ i.castSucc = d i)
      ∧ φ 0 - φ (Fin.last n) = last) ↔ (∑ i, d i) + last = 0 := by
  constructor
  · rintro ⟨φ,h,k⟩
    have e := telescope φ
    simp_rw [h] at e
    linarith
  · intro h
    obtain ⟨φ,k⟩ := realise d
    have e := telescope φ
    simp_rw [k] at e
    exact ⟨φ,k,by linarith⟩

end Chain
end Formlaere
