import Formlaere.Channels
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! Talet på binære rekkjer som står att etter ei rad med forsøk.
Me reknar i heiltal og tek òg med kostnaden ved tal som ligg mellom
to potensar av to. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical
variable {R S : Type} [Fintype R] [Fintype S]
variable (t : Trials R S) (f : R → S → Bool)

theorem space (a : S → Bool) :
    2 ^ (Fintype.card S - (asked t f a).card) ≤ (cells t f a).card := by
  let T := asked t f a
  let put (v : {x // x ∉ T} → Bool) (x : S) :=
    if h : x ∈ T then a x else v ⟨x,h⟩
  have yes (v) : put v ∈ cells t f a := by
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    intro x h
    exact dif_pos (show x ∈ T from h)
  let into := fun v => (⟨put v,yes v⟩ : ↥(cells t f a))
  have one : Function.Injective into := by
    intro u v e
    have d : put u = put v := congrArg Subtype.val e
    funext x
    have e' := congrFun d x.val
    simpa [put,x.property] using e'
  have bound := Fintype.card_le_of_injective into one
  rw [Fintype.card_fun,Fintype.card_bool,Fintype.card_subtype_compl,
    Fintype.card_coe,Fintype.card_coe] at bound
  exact bound

theorem single {u b q : ℕ} (h : u ≤ b) :
    (q+1) * 2^b ≤ u * 2^b + 2^q * 2^(b-u) := by
  rcases le_or_gt u q with p|p
  · have m : (q-u)+1 ≤ 2^(q-u) := Nat.lt_two_pow_self
    have e : (q-u)+1+u = q+1 := by omega
    rw [← e,add_mul,add_comm]
    apply Nat.add_le_add_left
    refine (Nat.mul_le_mul_right _ m).trans_eq ?_
    rw [← pow_add,← pow_add,show q-u+b = q+(b-u) by omega]
  · exact (Nat.mul_le_mul_right _ p).trans (Nat.le_add_right _ _)

theorem pack {A : Type} {Z : Finset A} {u v : A → ℕ} {n b q c : ℕ}
    (size : n ≤ Z.card) (charge : ∑ a ∈ Z, u a ≤ c)
    (bound : ∑ a ∈ Z, v a ≤ 2^b)
    (each : ∀ a, (q+1)*2^b ≤ u a * 2^b + 2^q * v a) :
    n * (q+1) ≤ c + 2^q := by
  have r := sum_le_sum (s := Z) (fun a _ => each a)
  rw [sum_const_nat (m := (q+1)*2^b) (fun _ _ => rfl),← mul_assoc,
    sum_add_distrib,← sum_mul,← mul_sum] at r
  have e := (Nat.mul_le_mul_right (2^b) (Nat.mul_le_mul_right (q+1) size)).trans r
  have z := e.trans (Nat.add_le_add (Nat.mul_le_mul_right (2^b) charge)
    (Nat.mul_le_mul_left (2^q) bound))
  rw [← add_mul] at z
  exact Nat.le_of_mul_le_mul_right z (Nat.pow_pos (by decide))

--@ 5.15223 | P | Kven som helst kan velje forsøk, også etter tidlegare svar. Tvingar dei registrerte svara fram minst n meldingar, krev dei for kvart heiltal q minst n gonger (q + 1) forsøk med frådrag av to i q-te potens.
theorem lower {n : ℕ} (p : Forces t n) (q : ℕ) :
    n * (q+1) ≤ cost t + 2^q := by
  obtain ⟨g,fits,m⟩ := smallest t
  let Z := univ.image g
  let b := Fintype.card S
  have one (a : S → Bool) : (q+1)*2^b ≤ (asked t g a).card * 2^b +
      2^q * (cells t g a).card := by
    refine (single (q:=q) (card_le_univ (asked t g a))).trans ?_
    exact Nat.add_le_add le_rfl (Nat.mul_le_mul_left (2^q) (space t g a))
  have small : ∑ a ∈ Z, (cells t g a).card ≤ 2^b := by
    rw [← card_biUnion (separate t g fits m)]
    apply (card_le_univ _).trans
    rw [Fintype.card_fun,Fintype.card_bool]
  exact pack (u := fun a => (asked t g a).card) (v := fun a => (cells t g a).card) (p g fits) (charges t g) small one

end Channel
end Formlaere
