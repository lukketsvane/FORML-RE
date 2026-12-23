import Formlaere.Marks
import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Algebra.BigOperators.Fin

/-! Den same opninga. For å tvinge fram alle meldingane utan å bruke
monotoni, finn me for kvart par av merke minst éi faktisk prøvd breidd
mellom dei. Me skiftar berre kva ruter me prøver. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Channel
namespace Tree
open Finset
open scoped Classical
variable {N a m z c d : ℕ}

def ExistsPlan (N a z c : ℕ) :=
  ∃ q : ℕ → Finset (Fin N),
    (∑ i ∈ Ico a z, (q i).card) ≤ c ∧
    ∀ i j : ℕ, a ≤ i → i < j → j < z →
      ∃ x ∈ q i, x ∈ q j ∧ i ≤ x.val ∧ x.val < j

theorem leaf (N a : ℕ) : ExistsPlan N a (a+1) 0 := by
  refine ⟨fun _ => ∅,by simp,?_⟩
  intro i j h e q
  omega

theorem join (am : a < m) (mz : m < z) (fit : z ≤ N+1)
    (l : ExistsPlan N a m c) (r : ExistsPlan N m z d) :
    ExistsPlan N a z (c+d+(z-a)) := by
  obtain ⟨p,hp,xp⟩ := l
  obtain ⟨q,hq,xq⟩ := r
  let x : Fin N := ⟨m-1,by omega⟩
  let old (i : ℕ) := if i < m then p i else q i
  have bound : ∑ i ∈ Ico a z, (old i).card ≤ c+d := by
    have left : ∑ i ∈ Ico a m, (old i).card = ∑ i ∈ Ico a m, (p i).card := by
      exact sum_congr rfl fun i h => congrArg card (if_pos (mem_Ico.mp h).2)
    have right : ∑ i ∈ Ico m z, (old i).card = ∑ i ∈ Ico m z, (q i).card := by
      exact sum_congr rfl fun i h => congrArg card (if_neg (not_lt.mpr (mem_Ico.mp h).1))
    rw [← sum_Ico_consecutive _ am.le mz.le,left,right]
    exact Nat.add_le_add hp hq
  refine ⟨fun i => insert x (old i),?_,?_⟩
  · have t := sum_le_sum (s := Ico a z) (fun i _ => card_insert_le x (old i))
    rw [sum_add_distrib,sum_const_nat (m := 1) (fun _ _ => rfl),mul_one,Nat.card_Ico] at t
    exact t.trans (Nat.add_le_add_right bound _)
  · intro i j ai ij jz
    change ∃ y ∈ insert x (old i), y ∈ insert x (old j) ∧ i ≤ y.val ∧ y.val < j
    by_cases h : j < m
    · obtain ⟨y,u,v,w⟩ := xp i j ai ij h
      rw [show old i = p i from if_pos (ij.trans h),show old j = p j from if_pos h]
      exact ⟨y,mem_insert_of_mem u,mem_insert_of_mem v,w⟩
    by_cases g : i < m
    · exact ⟨x,mem_insert_self _ _,mem_insert_self _ _,show i ≤ m-1 by omega,
        show m-1 < j by omega⟩
    · obtain ⟨y,u,v,w⟩ := xq i j (le_of_not_gt g) ij jz
      rw [show old i = q i from if_neg g,show old j = q j from if_neg h]
      exact ⟨y,mem_insert_of_mem u,mem_insert_of_mem v,w⟩

theorem tree (N k : ℕ) (l a : ℕ) (small : l ≤ 2^k) (fit : a+(2^k+l) ≤ N+1) :
    ExistsPlan N a (a+(2^k+l)) ((2^k+l)*k + 2*l) := by
  induction k generalizing l a with
  | zero =>
    have cases : l = 0 ∨ l = 1 := by rw [pow_zero] at small; omega
    rcases cases with rfl|rfl
    · simpa using leaf N a
    · have h := join (a := a) (m := a+1) (z := a+1+1)
        (by omega) (by omega) (by simpa [add_assoc] using fit) (leaf N a) (leaf N (a+1))
      simpa [add_assoc] using h
  | succ k ih =>
    let u := min l (2^k)
    let v := l-u
    have lu : u ≤ 2^k := min_le_right _ _
    have lv : v ≤ 2^k := by rw [pow_succ] at small; unfold v u; omega
    have h : 2^(k+1)+l = (2^k+u)+(2^k+v) := by rw [pow_succ]; unfold v u; omega
    have e : u+v = l := by unfold v u; omega
    have ls := ih u a lu (by omega)
    have rs := ih v (a+(2^k+u)) lv (by omega)
    have m := Nat.two_pow_pos k
    have z := join (by omega) (by omega) (by omega) ls rs
    rw [h,← add_assoc a]
    convert z using 1
    rw [show a + (2^k+u) + (2^k+v) - a = (2^k+u)+(2^k+v) by omega]
    rw [← e]
    ring

--@ 5.15225 5.15226 | P | Begge grensene kan nåast på akkurat den same opninga. Utan å føresetje retninga legg me forsøka i eit tre av delingar. Kvart par merke vert prøvd ved ei breidd som skil dei.
theorem same_body (k l : ℕ) (small : l ≤ 2^k) (e : N+1 = 2^k+l) :
    ∃ t : Trials (Fin (N+1)) (Fin N), t.out = threshold N ∧
      Forces t (N+1) ∧ cost t = (N+1)*k + 2*l := by
  obtain ⟨q,h,p⟩ := tree N k l 0 small (by omega)
  rw [← e,zero_add,Nat.Ico_zero_eq_range] at h
  rw [← e,zero_add] at p
  let t : Trials (Fin (N+1)) (Fin N) := ⟨fun i => q i.val,threshold N⟩
  have bound : cost t ≤ (N+1)*k + 2*l := by
    rw [← Fin.sum_univ_eq_sum_range (fun i => (q i).card)] at h
    exact h
  have sep (f) (ok : Fits t f) {i j : Fin (N+1)} (a : i < j) : f i ≠ f j := by
    obtain ⟨x,xi,xj,u,v⟩ := p i.val j.val (Nat.zero_le _) a j.isLt
    have r : f i x = false := (ok _ _ xi).trans (decide_eq_false (not_lt.mpr u))
    have s : f j x = true := (ok _ _ xj).trans (decide_eq_true v)
    intro eq
    rw [eq,s] at r
    contradiction
  have need : Forces t (N+1) := by
    intro f ok
    have inj : Function.Injective f := by
      intro i j eq
      rcases lt_trichotomy i j with u|u|u
      · exact absurd eq (sep _ ok u)
      · exact u
      · exact absurd eq.symm (sep _ ok u)
    rw [card_image_of_injective _ inj,card_univ,Fintype.card_fin]
  refine ⟨t,rfl,need,le_antisymm bound ?_⟩
  have exactBound := (least_unrestricted k l small).1
  rw [← e] at exactBound
  exact exactBound _ _ t need

end Tree
end Channel
end Formlaere
