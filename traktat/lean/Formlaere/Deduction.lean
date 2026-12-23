import Formlaere.Threshold

/-! Skil kor mykje som må gå gjennom koplinga frå kor mykje
me veit om alle dei uprøvde kombinasjonane. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

variable {R S : Type}

--@ 5.15225 5.15226 | P | Er svaret elles fritt, kan me fastsetje alle svara nett når kvar einaste rute er prøvd. I ei open rute kan me snu svaret utan å endre noko av det me såg.
theorem everything (t : Trials R S) :
    (∀ g, Fits t g → g = t.out) ↔ ∀ r x, x ∈ t.sites r := by
  constructor
  · intro h r x
    by_contra miss
    let g (i : R) (j : S) := if i = r ∧ j = x then !(t.out i j) else t.out i j
    have p : Fits t g := by
      intro i j e
      unfold g
      apply if_neg
      rintro ⟨rfl,rfl⟩
      exact miss e
    have z := congrFun (congrFun (h g p) r) x
    simp [g] at z
  · intro h g p
    funext r x
    exact p r x (h r x)

--@ 5.15225 5.15226 | P | Skal alle binære svar vere fastlagde utan vidare vilkår, er talet på prøvde ruter produktet av talet på merke og talet på breidder.
theorem all_sites [Fintype R] [Fintype S] (t : Trials R S)
    (h : ∀ g, Fits t g → g = t.out) :
    cost t = Fintype.card R * Fintype.card S := by
  have full (r : R) : t.sites r = univ := eq_univ_of_forall ((everything t).mp h r)
  rw [cost,sum_const_nat (m := Fintype.card S) (fun r _ => by rw [full,card_univ]),card_univ]

--@ 5.15224 5.15225 5.15226 5.15228 | P | Med den gjevne retninga på svaret fastset dei to forsøka ved kvar breidd alle svara på alle prøvde breidder, også frå merke som aldri vart prøvde ved akkurat denne breidda.
theorem unique_ordered {n : ℕ} (f : Fin (n+1) → Fin n → Bool)
    (h : Fits (near n) f) (p : ∀ r, downward (f r)) :
    f = threshold n := by
  funext r x
  by_cases q : x.val < r.val
  · let y : Fin n := ⟨r.val-1,by omega⟩
    have he : r = y.succ := by apply Fin.ext; simp [y]; omega
    have a := h r y (mem_filter.mpr ⟨mem_univ _,Or.inr he⟩)
    have b : f r y = true := a.trans (decide_eq_true (show r.val-1 < r.val by omega))
    exact (p r x y (show x.val ≤ r.val-1 by omega) b).trans (decide_eq_true q).symm
  · let y : Fin n := ⟨r.val,by omega⟩
    have a := h r y (mem_filter.mpr ⟨mem_univ _,Or.inl rfl⟩)
    have b : f r y = false := a.trans (decide_eq_false (lt_irrefl r.val))
    suffices f r x = false from this.trans (decide_eq_false q).symm
    cases e : f r x with
    | false => rfl
    | true => exact (p r y x (le_of_not_gt q) e).symm.trans b

end Channel
end Formlaere
