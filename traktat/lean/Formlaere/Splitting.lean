import Formlaere.Channels

/-! Eit forsøkssystem med to svar. Kvar ny rad ut over ein potens av to
treng to nye prøver for å skiljast frå ei rad med same første svar. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

abbrev Word (k : ℕ) := Fin k → Bool
variable {k : ℕ} (d : Finset (Word k))
abbrev Rows := Word k ⊕ ↥d

def w : Rows d → Word k
  | .inl a => a
  | .inr a => a.val

def splitRows : Trials (Rows d) (Option (Fin k)) where
  sites r := if w d r ∈ d then univ else univ.erase none
  out r x := match x with
    | some j => w d r j
    | none => r.isRight

theorem words (j : ℕ) : Fintype.card (Word j) = 2^j := by
  simp [Word,Fintype.card_fun]

theorem number : Fintype.card (Rows d) = 2^k + d.card := by
  rw [Fintype.card_sum,words,Fintype.card_coe]

theorem first (f : Rows d → Option (Fin k) → Bool) (p : Fits (splitRows d) f)
    (r : Rows d) (j : Fin k) : f r (some j) = w d r j := by
  apply p r
  by_cases q : w d r ∈ d <;> simp [splitRows,q]

theorem last (f : Rows d → Option (Fin k) → Bool) (p : Fits (splitRows d) f)
    (a : ↥d) : f (.inl a.val) ≠ f (.inr a) := by
  have x := p (.inl a.val) none (by simp [splitRows,w,a.property])
  have y := p (.inr a) none (by simp [splitRows,w,a.property])
  intro e
  exact Bool.false_ne_true (x.symm.trans ((congrFun e none).trans y))

--@ 5.15223 | P | For kvar av dei opphavlege rekkjene som me kløyver i to, prøver me begge halvdelane i éi stilling til. Dette skil alle rekkjene, også etter ei vilkårleg utfylling.
theorem distinct : Forces (splitRows d) (2^k + d.card) := by
  intro f p
  have inj : Function.Injective f := by
    intro a b e
    have same : w d a = w d b := by
      funext j
      exact (first d f p a j).symm.trans ((congrFun e _).trans (first d f p b j))
    cases a with
    | inl a =>
      cases b with
      | inl b => exact congrArg Sum.inl same
      | inr b =>
        change a = b.val at same
        subst a
        exact absurd e (last d f p b)
    | inr a =>
      cases b with
      | inr b => exact congrArg Sum.inr (Subtype.ext same)
      | inl b =>
        change a.val = b at same
        subst b
        exact absurd e.symm (last d f p a)
  have e := card_image_of_injective univ inj
  rw [card_univ,number] at e
  exact e.ge

theorem price : cost (splitRows d) = (2^k+d.card)*k + 2*d.card := by
  have left (a : Word k) :
      ((splitRows d).sites (.inl a)).card = k + (if a ∈ d then 1 else 0) := by
    by_cases h : a ∈ d
    · simp [splitRows,w,h]
    · have e := card_erase_add_one (mem_univ (none : Option (Fin k)))
      rw [card_univ,Fintype.card_option,Fintype.card_fin] at e
      simp only [splitRows,w,h,if_false,add_zero]
      exact Nat.add_right_cancel e
  have right (a : ↥d) :
      ((splitRows d).sites (.inr a)).card = k + 1 := by
    simp [splitRows,w,a.property]
  unfold cost
  rw [Fintype.sum_sum_type]
  simp only [left,right,sum_add_distrib]
  rw [sum_ite_mem _ d (fun _ => 1),univ_inter]
  simp only [sum_const,nsmul_eq_mul,Nat.cast_id,card_univ,words,Fintype.card_coe]
  ring

--@ 5.15223 | P | Med n lik to i k-te potens pluss l, der l er mellom null og to i k-te, finst det ei prøve med n gonger k pluss to gonger l svar som krev n ulike meldingar.
theorem exhibit (j l : ℕ) (h : l ≤ 2^j) :
    ∃ a : Finset (Word j), Forces (splitRows a) (2^j+l) ∧
      cost (splitRows a) = (2^j+l)*j + 2*l := by
  obtain ⟨a,_,p⟩ := exists_subset_card_eq
    (show l ≤ (univ : Finset (Word j)).card by rwa [card_univ,words])
  refine ⟨a,?_,?_⟩
  · rw [← p]; exact distinct a
  · rw [price,p]

end Channel
end Formlaere
