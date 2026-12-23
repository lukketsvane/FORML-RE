import Formlaere.Ordered

/-! Eitt merke på kvar side av kvar prøvd breidd. Me prøver berre
dei to næraste merka. Kjenner me retninga, skil dette alle merka. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
open Finset
open scoped Classical

def threshold (n : ℕ) (r : Fin (n+1)) (x : Fin n) : Bool := decide (x.val < r.val)

def near (n : ℕ) : Trials (Fin (n+1)) (Fin n) where
  sites r := univ.filter (fun x => r = x.castSucc ∨ r = x.succ)
  out := threshold n

theorem on_each_side {n : ℕ} (x : Fin n) :
    (univ.filter (fun r : Fin (n+1) => r = x.castSucc ∨ r = x.succ)).card = 2 := by
  have a : (univ.filter (fun r : Fin (n+1) => r = x.castSucc ∨ r = x.succ)) =
      {x.castSucc,x.succ} := by ext; simp
  have e : x.castSucc ≠ x.succ := by
    intro h
    have p : x.val = x.val+1 := congrArg Fin.val h
    omega
  rw [a,card_insert_of_not_mem (by simpa using e),card_singleton]

--@ 5.15224 5.15225 5.15226 | P | Med ei breidd mellom kvart par av grannmerke prøver me dei to merka på kvar si side av henne. Dette tek to forsøk per mellomrom.
theorem near_cost (n : ℕ) : cost (near n) = 2*n := by
  unfold cost
  simp only [near,card_eq_sum_ones,sum_filter]
  rw [sum_comm]
  have h (x : Fin n) : ∑ r : Fin (n+1),
      (if r = x.castSucc ∨ r = x.succ then 1 else 0 : ℕ) = 2 := by
    rw [← sum_filter _ (fun _ => 1),← card_eq_sum_ones]
    exact on_each_side x
  rw [sum_const_nat (m := 2) (fun x _ => h x),card_univ,Fintype.card_fin,Nat.mul_comm]

theorem ordered {n : ℕ} (r : Fin (n+1)) : downward (threshold n r) := by
  intro i j le h
  exact decide_eq_true (lt_of_le_of_lt (show i.val ≤ j.val from le) (of_decide_eq_true h))

theorem apart {n : ℕ} (f : Fin (n+1) → Fin n → Bool)
    (fit : Fits (near n) f) (law : ∀ i, downward (f i))
    {a b : Fin (n+1)} (lt : a < b) : f a ≠ f b := by
  let x : Fin n := ⟨a.val,by omega⟩
  let y : Fin n := ⟨b.val-1,by omega⟩
  have left : a = x.castSucc := rfl
  have right : b = y.succ := by apply Fin.ext; simp [y]; omega
  have h := fit a x (mem_filter.mpr ⟨mem_univ _,Or.inl left⟩)
  have p := fit b y (mem_filter.mpr ⟨mem_univ _,Or.inr right⟩)
  have l : f a x = false := h.trans (decide_eq_false (lt_irrefl a.val))
  have u : f b y = true := p.trans (decide_eq_true (show b.val-1 < b.val by omega))
  intro e
  have eq := law b x y (show a.val ≤ b.val-1 by omega) u
  rw [e,eq] at l
  contradiction

--@ 5.15224 5.15225 5.15226 | P | Same kva dei uprøvde svara er, så lenge dei følgjer regelen om trongare opningar, må merka skiljast to og to. Kostnaden er difor den lågaste moglege.
theorem near_forces (n : ℕ) : Within (near n) downward (n+1) := by
  refine ⟨⟨threshold n,fun _ _ _ => rfl,ordered⟩,?_⟩
  intro f fit law
  have h : Function.Injective f := by
    intro a b e
    rcases lt_trichotomy a b with less|same|more
    · exact absurd e (apart f fit law less)
    · exact same
    · exact absurd e.symm (apart f fit law more)
  rw [card_image_of_injective _ h,card_univ,Fintype.card_fin]

end Channel
end Formlaere
