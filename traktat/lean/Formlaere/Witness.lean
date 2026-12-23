import Formlaere.Support

/-! Eit svar er om ei mengd opne vegar er nok til at ei grense kan haldast.
Det er gjeve at ein open veg får stå ubrukt. Resten av svara er ukjende.
Kor mykje viser dei prøvene som alt er gjorde, om ei gruppe av vegar? -/
set_option autoImplicit false
namespace Formlaere
namespace Upkeep
open Set

variable {I : Type} {f g : Set I → Prop} {S : Set (Set I)}
variable {s t B : Set I} {i : I}

def agrees (S : Set (Set I)) (f g : Set I → Prop) : Prop :=
  Monotone g ∧ ∀ s ∈ S, g s ↔ f s
def enough (S : Set (Set I)) (f : Set I → Prop) (s : Set I) :=
  ∃ t ∈ S, f t ∧ t ⊆ s
def openTo (S : Set (Set I)) (f : Set I → Prop) (s : Set I) :=
  ∀ t ∈ S, s ⊆ t → f t
def determined (S : Set (Set I)) (f : Set I → Prop) :=
  ∀ g, agrees S f g → g = f

theorem lower_mono (S : Set (Set I)) (f : Set I → Prop) : Monotone (enough S f) := by
  rintro _ _ h ⟨t,a,b,c⟩
  exact ⟨t,a,b,Subset.trans c h⟩

theorem upper_mono (S : Set (Set I)) (f : Set I → Prop) : Monotone (openTo S f) :=
  fun _ _ h k t a b => k t a (Subset.trans h b)

theorem agree_low (hf : Monotone f) (S : Set (Set I)) : agrees S f (enough S f) := by
  refine ⟨lower_mono S f,fun s a => ⟨?_,fun h => ⟨s,a,h,Subset.rfl⟩⟩⟩
  rintro ⟨t,_,b,c⟩
  exact hf c b

theorem agree_high (hf : Monotone f) (S : Set (Set I)) : agrees S f (openTo S f) :=
  ⟨upper_mono S f, fun _ a => ⟨fun h => h _ a Subset.rfl,fun h _ _ k => hf k h⟩⟩

--@ 5.1152 5.11521 5.11523 5.21 | P | Eit halde tilfelle avgjer alle med fleire høve. Ei svikt avgjer alle med færre. Utan andre føresetnader er dette alle grensene som dei kjende svara legg på eit einskilt nytt svar.
theorem bounds (h : agrees S f g) : enough S f ≤ g ∧ g ≤ openTo S f := by
  constructor
  · rintro _ ⟨t,known,w,y⟩
    exact h.1 y ((h.2 t known).mpr w)
  · intro s hs t seen sub
    exact (h.2 t seen).mp (h.1 sub hs)

theorem total (hf : Monotone f) : determined S f ↔ openTo S f ≤ enough S f := by
  constructor
  · intro h
    rw [h _ (agree_high hf S),h _ (agree_low hf S)]
  · intro h g hg
    have self : agrees S f f := ⟨hf,fun _ _ => Iff.rfl⟩
    exact le_antisymm (le_trans (bounds hg).2 (le_trans h (bounds self).1))
      (le_trans (bounds self).2 (le_trans h (bounds hg).1))

def swing (f : Set I → Prop) (B : Set I) :=
  ∃ s, ¬ f s ∧ f (s ∪ B)
def pair (S : Set (Set I)) (f : Set I → Prop) (B : Set I) :=
  ∃ t ∈ S, ∃ s ∈ S, f t ∧ ¬ f s ∧ t ⊆ s ∪ B

/-- Sjå bort frå kvart bidrag frå B. -/
def outside (S : Set (Set I)) (f : Set I → Prop) (B : Set I) (s : Set I) :=
  ∃ t ∈ S, f t ∧ t ⊆ s ∪ B

theorem freely (S : Set (Set I)) (f : Set I → Prop) (B : Set I) :
    Monotone (outside S f B) ∧ ¬ swing (outside S f B) B := by
  constructor
  · rintro _ _ h ⟨t,a,b,c⟩
    exact ⟨t,a,b,Subset.trans c (union_subset_union_left _ h)⟩
  · rintro ⟨s,no,t,a,b,c⟩
    exact no ⟨t,a,b,by simpa only [union_assoc,union_self] using c⟩

--@ 5.1151 5.1152 5.11524 | P | Alle forklaringar av dei kjende svara krev at gruppa kan gjere utslaget nett når to av prøvene viser det. Utanfor gruppa kan den vellukka prøva ha færre vegar opne enn den mislukka.
theorem certificate :
    (∀ g, agrees S f g → swing g B) ↔ pair S f B := by
  constructor
  · intro h
    by_contra no
    apply (freely S f B).2
    apply h
    refine ⟨(freely S f B).1,fun s known => ⟨?_,fun y =>
      ⟨s,known,y,subset_union_left⟩⟩⟩
    rintro ⟨t,ok,yes,u⟩
    by_contra fail
    exact no ⟨t,ok,s,known,yes,fail,u⟩
  · rintro ⟨t,ok,s,known,yes,fail,u⟩ g h
    exact ⟨s,fun v => fail ((h.2 s known).mp v),h.1 u ((h.2 t ok).mpr yes)⟩

def vary (S : Set (Set I)) (f : Set I → Prop) (i : I) (s : Set I) :=
  enough S f s ∨ i ∈ s ∧ openTo S f s

theorem mixed (hf : Monotone f) (S : Set (Set I)) (i : I) : agrees S f (vary S f i) := by
  constructor
  · intro s t sub q
    rcases q with yes|⟨a,y⟩
    · exact Or.inl (lower_mono S f sub yes)
    · exact Or.inr ⟨sub a,upper_mono S f sub y⟩
  · intro s known
    rw [vary,(agree_low hf S).2 s known,(agree_high hf S).2 s known]
    exact ⟨fun h => h.elim id And.right, Or.inl⟩

--@ 5.1151 5.1152 | P | Står svaret ope for eitt utval, kan me peike på ein vilkårleg veg. Det finst ei forklaring som stemmer med alle svara og der nett denne vegen kan gjere utslaget.
theorem undecided (hf : Monotone f) (h : ¬ determined S f) (i : I) :
    ∃ g, agrees S f g ∧ matters g i := by
  have gap : ∃ s, openTo S f s ∧ ¬ enough S f s := by
    by_contra no
    apply h
    apply (total hf).mpr
    intro s u
    by_contra k
    exact no ⟨s,u,k⟩
  obtain ⟨s,y,n⟩ := gap
  refine ⟨_,mixed hf S i,s \ {i},?_,Or.inr ⟨mem_insert i _,upper_mono S f ?_ y⟩⟩
  · rintro (a|⟨b,_⟩)
    · exact n (lower_mono S f diff_subset a)
    · exact b.2 rfl
  · intro x hx
    by_cases e : x = i
    · exact Or.inl e
    · exact Or.inr ⟨hx,e⟩

theorem in_group (hf : Monotone f) (a : matters f i) (hi : i ∈ B) : swing f B := by
  obtain ⟨s,no,yes⟩ := a
  exact ⟨s,no,hf (insert_subset (Or.inr hi) subset_union_left) yes⟩

--@ 5.1151 5.1152 5.11525 | P | Kan me slutte at ei ikkje-tom gruppe aldri kan gjere utslaget, er svaret for kvart utval av vegar avgjort. Dette gjeld også når me berre spør om éin veg.
theorem silence (hf : Monotone f) (ne : B.Nonempty) :
    (∀ g, agrees S f g → ¬ swing g B) ↔ determined S f ∧ ¬ swing f B := by
  refine ⟨fun no => ⟨?_,no f ⟨hf,fun _ _ => Iff.rfl⟩⟩,?_⟩
  · by_contra h
    obtain ⟨j,hj⟩ := ne
    obtain ⟨g,agree,a⟩ := undecided hf h j
    exact no g agree (in_group agree.1 a hj)
  · rintro ⟨d,k⟩ g h
    rwa [d g h]

end Upkeep
end Formlaere
