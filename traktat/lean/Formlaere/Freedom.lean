import Formlaere.Witness

/-! Det me enno står fritt til å svare. Ei utfylling må halde saman
på tvers av alle dei uavgjorde utvala. -/
set_option autoImplicit false
namespace Formlaere
namespace Upkeep
open Set
variable {I : Type} {S : Set (Set I)} {f g : Set I → Prop} {s : Set I} {i : I}

def undecidedAt (S : Set (Set I)) (f : Set I → Prop) (s : Set I) :=
  openTo S f s ∧ ¬ enough S f s

--@ 5.11514 | P | Eit svar står ope nett når det finst to fullstendige utfyllingar av dei kjende svara, ei med ja og ei med nei i det aktuelle tilfellet.
theorem gap_iff (hf : Monotone f) :
    undecidedAt S f s ↔ (∃ h, agrees S f h ∧ h s) ∧ (∃ k, agrees S f k ∧ ¬ k s) := by
  refine ⟨fun h => ⟨⟨_,agree_high hf S,h.1⟩,⟨_,agree_low hf S,h.2⟩⟩,?_⟩
  rintro ⟨⟨_,u,y⟩,⟨_,v,n⟩⟩
  exact ⟨(bounds u).2 _ y,fun h => n ((bounds v).1 _ h)⟩

--@ 5.11514 | P | På dei uavgjorde utvala kan me bruke ein vilkårleg regel så lenge eit ja framleis gjeld når fleire vegar opnar seg. Dei kjende svara gjev ingen andre band.
theorem fill (hf : Monotone f)
    (compatible : ∀ a b, undecidedAt S f a → undecidedAt S f b → a ⊆ b → g a → g b) :
    ∃ h, agrees S f h ∧ ∀ a, undecidedAt S f a → (h a ↔ g a) := by
  let h := fun a => enough S f a ∨ (openTo S f a ∧ g a)
  refine ⟨h,⟨?_,?_⟩,?_⟩
  · intro a b sub v
    by_cases ea : enough S f a
    · exact Or.inl (lower_mono S f sub ea)
    by_cases eb : enough S f b
    · exact Or.inl eb
    obtain ⟨u,yes⟩ := v.resolve_left ea
    have ub := upper_mono S f sub u
    exact Or.inr ⟨ub,compatible a b ⟨u,ea⟩ ⟨ub,eb⟩ sub yes⟩
  · intro t known
    simp only [h,(agree_low hf S).2 t known,(agree_high hf S).2 t known]
    exact ⟨fun k => k.elim id And.left,Or.inl⟩
  · intro t a
    exact ⟨fun k => (k.resolve_left a.2).2,fun b => Or.inr ⟨a.1,b⟩⟩

theorem show_change (hf : Monotone f) (i : I) (S : Set (Set I)) :
    agrees S f (vary S f i) ∧
    ∀ a, undecidedAt S f a →
      (vary S f i a ↔ i ∈ a) ∧ ¬ vary S f i (a \ {i}) ∧ vary S f i (insert i a) := by
  refine ⟨mixed hf S i,?_⟩
  intro a h
  refine ⟨⟨fun k => (k.resolve_left h.2).1,fun v => Or.inr ⟨v,h.1⟩⟩,?_,
    Or.inr ⟨mem_insert i _,upper_mono S f (subset_insert i _) h.1⟩⟩
  rintro (v|⟨u,_⟩)
  · exact h.2 (lower_mono S f diff_subset v)
  · exact u.2 rfl

theorem singleton_swing : swing f {i} ↔ matters f i := by
  simp only [swing,matters,union_singleton]

--@ 5.11515 5.11516 | P | For éin namngjeven veg er to svar alltid nok når dei kjende svara i det heile viser at han kan gjere utslaget.
theorem two_answers : (∀ g, agrees S f g → matters g i) ↔
    ∃ t ∈ S, ∃ s ∈ S, f t ∧ ¬ f s ∧ t ⊆ insert i s := by
  simpa only [singleton_swing,pair,union_singleton] using
    (certificate (B := {i}) (S := S) (f := f))

--@ 5.11516 | P | Dei kjende svara viser at ein veg aldri kan gjere utslaget, nett når dei avgjer svaret for kvart utval og vegen ikkje gjer utslaget der. Eit svar treng ikkje vere prøvd, det er nok at det følgjer av dei prøvene som alt er gjorde.
theorem all_answers (hf : Monotone f) :
    (∀ g, agrees S f g → ¬ matters g i) ↔
      (∀ a, ¬ undecidedAt S f a) ∧ ¬ matters f i := by
  have k := silence (S := S) hf (singleton_nonempty i)
  have e : determined S f ↔ ∀ a, ¬ undecidedAt S f a := by
    rw [total hf]
    refine ⟨fun v a gap => gap.2 (v a gap.1),?_⟩
    intro no a h
    by_contra n
    exact no a ⟨h,n⟩
  simpa only [e,singleton_swing] using k

theorem tested_positive [Finite I] :
    (∀ a, f a → enough S f a) ↔ ∀ a, exactSet f a → a ∈ S := by
  constructor
  · intro h a ha
    obtain ⟨t,seen,yes,sub⟩ := h a ha.1
    rwa [Subset.antisymm (ha.2 _ sub yes) sub]
  · intro h a ha
    obtain ⟨t,ht,sub⟩ := core ha
    exact ⟨t,h t ht,ht.1,sub⟩

--@ 5.11514 5.11516 | P | For endeleg mange vegar er alle svara avgjorde nett når me har prøvd kvar minste gruppe som held, og kvar minste gruppe av bortfall som bryt haldet.
theorem enough_tests (hf : Monotone f) [Finite I] :
    determined S f ↔
    (∀ a, exactSet f a → a ∈ S) ∧ (∀ b, exactSet (cut f) b → bᶜ ∈ S) := by
  rw [← tested_positive]
  have self : agrees S f f := ⟨hf,fun _ _ => Iff.rfl⟩
  rw [total hf]
  constructor
  · intro h
    refine ⟨fun a x => h a ((bounds self).2 a x),?_⟩
    intro b hb
    have no : ¬ openTo S f bᶜ := fun u => hb.1 ((bounds self).1 _ (h _ u))
    have opp : ∃ t ∈ S, bᶜ ⊆ t ∧ ¬ f t := by
      by_contra miss
      apply no
      intro t k x
      by_contra y
      exact miss ⟨t,k,x,y⟩
    obtain ⟨t,seen,sub,k⟩ := opp
    have c : tᶜ ⊆ b := by simpa using compl_subset_compl.mpr sub
    have e : b = tᶜ := Subset.antisymm (hb.2 _ c (by simpa [cut] using k)) c
    simpa [e] using seen
  · rintro ⟨force,fail⟩ s possible
    apply force
    by_contra n
    have c : cut f sᶜ := by simpa [cut] using n
    obtain ⟨b,hb,u⟩ := core c
    exact hb.1 (possible _ (fail b hb) (by simpa using compl_subset_compl.mpr u))

end Upkeep
end Formlaere
