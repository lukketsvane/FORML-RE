import Formlaere.Threshold
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! Eit varsel om breidda på vegen attende. Noko av det hjulet
må avgjere, er alt avgjort når meldinga frå han går ut. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

variable {n b f : ℕ}

def Returns (n b f : ℕ) :=
  ∃ back : Fin n → Fin b, ∃ send : Fin b → Fin (n+1) → Fin (f+1),
  ∃ read : Fin n → Fin (f+1) → Bool, ∀ r x, read x (send (back x) r) = threshold n r x

variable (back : Fin n → Fin b) (send : Fin b → Fin (n+1) → Fin (f+1))
  (read : Fin n → Fin (f+1) → Bool)
  (ok : ∀ r x, read x (send (back x) r) = threshold n r x)

include ok in
theorem different {u : Fin b} {x : Fin n} {a c : Fin (n+1)}
    (p : back x = u) (l : a.val ≤ x.val) (h : x.val < c.val) : send u a ≠ send u c := by
  intro e
  have v := ok a x
  have w := ok c x
  rw [p,e] at v
  rw [p] at w
  have r : threshold n a x = false := decide_eq_false (not_lt.mpr l)
  have s : threshold n c x = true := decide_eq_true h
  rw [r] at v
  rw [s,v] at w
  contradiction

include ok in
--@ 5.15228 5.15229 | P | Kjem same varsel frå fleire opningsbreidder, må hjulet kunne sende minst éi melding meir enn det finst breidder som gjev nett det varselet. Dette gjeld når svaret skiftar ved kvart mellomrom.
theorem one_group (u : Fin b) : (univ.filter (fun x => back x = u)).card ≤ f := by
  let G := univ.filter (fun x => back x = u)
  let code (x : Fin n) := send u x.succ
  have inj : Set.InjOn code ↑G := by
    intro x hx y hy e
    have vx := (mem_filter.mp hx).2
    have vy := (mem_filter.mp hy).2
    rcases lt_trichotomy x y with p|rfl|p
    · exact absurd e (different back send read ok vy
        (show x.succ.val ≤ y.val from p) (show y.val < y.succ.val from Nat.lt_succ_self _))
    · rfl
    · exact absurd e.symm (different back send read ok vx
        (show y.succ.val ≤ x.val from p) (show x.val < x.succ.val from Nat.lt_succ_self _))
  have extra : send u 0 ∉ G.image code := by
    intro e
    obtain ⟨x,hx,eq⟩ := mem_image.mp e
    exact different back send read ok (mem_filter.mp hx).2
      (show (0 : Fin (n+1)).val ≤ x.val from Nat.zero_le _)
      (show x.val < x.succ.val from Nat.lt_succ_self _) eq.symm
  have m := card_le_univ (insert (send u 0) (G.image code))
  rw [card_insert_of_not_mem extra,card_image_of_injOn inj,Fintype.card_fin] at m
  exact Nat.le_of_succ_le_succ m

--@ 5.15229 | P | Med b moglege varsel om breidda og f pluss éi melding frå hjulet kan det vere høgst b gonger f mellomrom mellom merka.
theorem return_limit (p : Returns n b f) : n ≤ b*f := by
  obtain ⟨v,h,s,w⟩ := p
  have r := sum_le_sum (s := univ) (fun u _ => one_group v h s w u)
  have l := sum_fiberwise (univ : Finset (Fin n)) v (fun _ => (1 : ℕ))
  simp only [sum_const,nsmul_eq_mul,Nat.cast_id,mul_one,card_univ,Fintype.card_fin] at l r
  exact l.ge.trans r

--@ 5.15228 5.15229 | P | Er talet på mellomrom høgst b gonger f, er b varsel og f pluss éi melding nok. Del dei moglege breiddene i samanhengande grupper, varsle kva gruppe breidda høyrer til, og svar kor mange breidder i den gruppa som ligg under det innstilte merket.
theorem groups (h : n ≤ b*f) : Returns n b f := by
  by_cases z : n = 0
  · subst n
    exact ⟨Fin.elim0,fun _ _ => 0,fun _ _ => false,fun _ x => Fin.elim0 x⟩
  have pos : 0 < f := by
    by_contra! p
    have e : f = 0 := by omega
    rw [e,Nat.mul_zero] at h
    omega
  let v (x : Fin n) : Fin b := ⟨x.val / f,(Nat.div_lt_iff_lt_mul pos).mpr (x.isLt.trans_le h)⟩
  let msg (u : Fin b) (r : Fin (n+1)) : Fin (f+1) :=
    ⟨min f (r.val-u.val*f),Nat.lt_succ_of_le (min_le_left _ _)⟩
  refine ⟨v,msg,fun x m => decide (x.val % f < m.val),?_⟩
  intro r x
  have eq : x.val % f + x.val / f * f = x.val := by
    rw [Nat.mul_comm, Nat.mod_add_div]
  have lt := Nat.mod_lt x.val pos
  change decide (x.val % f < min f (r.val-x.val/f*f)) = decide (x.val < r.val)
  apply decide_eq_decide.mpr
  rw [lt_min_iff]
  omega

--@ 5.15228 5.15229 | P | For n mellomrom, b moglege varsel og f pluss éi mogleg melding fram er n høgst b gonger f både nødvendig og nok.
theorem return_iff : Returns n b f ↔ n ≤ b*f := ⟨return_limit,groups⟩

--@ 5.15228 5.15229 | P | To varsel og to meldingar fram greier tre merke. Med sju mellomrom og to varsel kan hjulet trenge fem meldingar. Fire er då for lite.
theorem examples_return : Returns 2 2 1 ∧ Returns 7 2 4 ∧ ¬ Returns 7 2 3 := by
  rw [return_iff,return_iff,return_iff]
  decide

end Channel
end Formlaere
