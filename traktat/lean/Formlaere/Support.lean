import Mathlib.Data.Set.Finite.Basic
import Mathlib.Data.Fintype.Powerset

/-! Skil mellom eit sett høve som er tilstrekkeleg og kva høve som
faktisk vert nytta. Kvar tilgjengeleg veg kan stå ubrukt. -/
set_option autoImplicit false
namespace Formlaere
namespace Upkeep
open Set
variable {I P : Type}

def possible (uses : P → Set I) (works : P → Prop) (s : Set I) :=
  ∃ p, works p ∧ uses p ⊆ s

--@ 5.1151 5.21 | M | Gjer me fleire vegar tilgjengelege og kan la dei stå ubruka, kan kvar vellukka politikk enno nyttast. Kva som vil verte valt, kan likevel skifte.
theorem availability (uses : P → Set I) (works : P → Prop) :
    Monotone (possible uses works) := by
  rintro _ _ h ⟨p,hp,u⟩
  exact ⟨p,hp,Subset.trans u h⟩

def cut (f : Set I → Prop) (s : Set I) := ¬ f sᶜ
def exactSet (f : Set I → Prop) (s : Set I) :=
  f s ∧ ∀ t, t ⊆ s → f t → s ⊆ t
def touches (s t : Set I) := ∃ i, i ∈ s ∧ i ∈ t
def matters (f : Set I → Prop) (i : I) := ∃ s, ¬ f s ∧ f (insert i s)

variable {f g : Set I → Prop} {s t : Set I} {i : I}

theorem dual (hf : Monotone f) : Monotone (cut f) :=
  fun _ _ h small large => small (hf (compl_subset_compl.mpr h) large)

theorem twice (f : Set I → Prop) : cut (cut f) = f := by
  funext t
  simp [cut]

theorem meet (hf : Monotone f) (hs : f s) (ht : cut f t) : touches s t := by
  by_contra no
  exact ht (hf (show s ⊆ tᶜ from fun j hj hj' => no ⟨j,hj,hj'⟩) hs)

theorem core [Finite I] (hs : f s) :
    ∃ t, exactSet f t ∧ t ⊆ s := by
  let good := {t : Set I | t ⊆ s ∧ f t}
  have ok : good.Nonempty := ⟨s,Subset.rfl,hs⟩
  obtain ⟨t,⟨sub,works⟩,minimal⟩ :=
    Set.Finite.exists_minimal_wrt id good (Set.toFinite _) ok
  exact ⟨t,⟨works,fun u us wu =>
    (show t = u from minimal u ⟨Subset.trans us sub,wu⟩ us).subset⟩,sub⟩

theorem sufficient [Finite I] (hf : Monotone f) :
    f s ↔ ∃ t, exactSet f t ∧ t ⊆ s := by
  refine ⟨core,?_⟩
  rintro ⟨t,h,u⟩
  exact hf u h.1

--@ 5.1152 5.11523 5.21 | P | I ei endeleg samling er eit bortfall nok til at haldet sviktar nett når det tek minst éin veg frå kvar gruppe som er akkurat nok.
theorem hits_all [Finite I] (hf : Monotone f) :
    cut f s ↔ ∀ t, exactSet f t → touches t s := by
  refine ⟨fun h t ht => meet hf ht.1 h,?_⟩
  intro hit fail
  obtain ⟨t,ht,u⟩ := core fail
  obtain ⟨x,hx,c⟩ := hit t ht
  exact u hx c

--@ 5.1152 5.11523 5.21 | P | Eit utval er nok til å halde nett når det møter kvart av dei minste bortfalla som kunne ha brote haldet. Kvar av dei to listene avgjer heile den andre.
theorem hits_all_cuts [Finite I] (hf : Monotone f) :
    f s ↔ ∀ t, exactSet (cut f) t → touches t s := by
  have h := hits_all (s := s) (dual hf)
  rw [twice] at h
  exact h

theorem fires (hf : Monotone f) (hs : exactSet f s) (hi : i ∈ s) :
    ¬ f (s \ {i}) ∧ f (insert i (s \ {i})) := by
  constructor
  · intro h
    have q := hs.2 _ diff_subset h hi
    exact q.2 rfl
  · apply hf _ hs.1
    intro x hx
    by_cases h : x = i
    · exact Or.inl h
    · exact Or.inr ⟨hx,h⟩

--@ 5.1151 5.1152 5.11524 | P | Ein veg kan gjere utslaget i ei eller anna prøve nett når han er med i ei gruppe som er akkurat nok.
theorem essential [Finite I] (hf : Monotone f) :
    matters f i ↔ ∃ t, exactSet f t ∧ i ∈ t := by
  constructor
  · rintro ⟨s,no,yes⟩
    obtain ⟨t,ht,u⟩ := core yes
    refine ⟨t,ht,?_⟩
    by_contra out
    apply no
    apply hf _ ht.1
    intro j hj
    rcases u hj with e|a
    · exact False.elim (out (e ▸ hj))
    · exact a
  · rintro ⟨s,hs,h⟩
    exact ⟨_,fires hf hs h⟩

--@ 5.1151 5.1152 5.11524 | P | Til kvar veg i ei gruppe som er akkurat nok til å halde, finst eit minste brot som råkar gruppa berre i denne eine vegen.
theorem single_meeting [Finite I] (hf : Monotone f) (hs : exactSet f s) (hi : i ∈ s) :
    ∃ t, exactSet (cut f) t ∧ s ∩ t = {i} := by
  have no := (fires hf hs hi).1
  have b : cut f (s \ {i})ᶜ := by simpa [cut] using no
  obtain ⟨t,ht,u⟩ := core b
  have only (x : I) (hx : x ∈ s) (tx : x ∈ t) : x = i := by
    by_contra h
    exact u tx ⟨hx,h⟩
  obtain ⟨x,hx,tx⟩ := meet hf hs.1 ht.1
  have eq := only x hx tx
  subst x
  exact ⟨t,ht,Set.Subset.antisymm (fun j hj => only j hj.1 hj.2)
    (singleton_subset_iff.mpr ⟨hi,tx⟩)⟩

--@ 5.1151 5.1152 5.11524 | P | Kva vegar som i det heile kan gjere utslaget, er det same om me går ut frå det som held eller frå det som kan få haldet til å breste.
theorem dual_essential [Finite I] (hf : Monotone f) : matters f i ↔ matters (cut f) i := by
  have one (g : Set I → Prop) (hg : Monotone g) : matters g i → matters (cut g) i := by
    intro h
    obtain ⟨s,hs,a⟩ := (essential hg).mp h
    obtain ⟨t,ht,e⟩ := single_meeting hg hs a
    have b : i ∈ s ∩ t := e.symm ▸ (mem_singleton i)
    exact (essential (dual hg)).mpr ⟨t,ht,b.2⟩
  refine ⟨one f hf,?_⟩
  simpa only [twice] using one (cut f) (dual hf)

end Upkeep
end Formlaere
