import Formlaere.Freedom

/-! Eit forsøk er avtala på førehand om heile lista av utval er fast
før me får eitt svar. Svara for ingen vegar og alle vegar kan vere kjende
på førehand. Me kan likevel måtte prøve kvart einaste anna utval for å
få ei slik liste som alltid avgjer spørsmålet om berre éin veg. -/
set_option autoImplicit false
namespace Formlaere
namespace Upkeep
open Set
variable {I : Type} {S : Set (Set I)} {f g : Set I → Prop} {s : Set I} {i : I}

def normal (f : Set I → Prop) := Monotone f ∧ ¬ f ∅ ∧ f univ
def decides (S : Set (Set I)) (i : I) := ∀ f g : Set I → Prop,
  normal f → normal g → agrees S f g → (matters f i ↔ matters g i)
def allProper (S : Set (Set I)) := ∀ s : Set I, s ≠ ∅ → s ≠ univ → s ∈ S

theorem dual_normal (hf : normal f) : normal (cut f) :=
  ⟨dual hf.1,by simpa [cut] using hf.2.2,by simpa [cut] using hf.2.1⟩

theorem turn {f : Set I → Prop} (yes : matters f i) : matters (cut f) i := by
  obtain ⟨s,no,ok⟩ := yes
  refine ⟨(insert i s)ᶜ,?_,?_⟩
  · simpa [cut] using ok
  · have c : (insert i (insert i s)ᶜ)ᶜ = s := by
      have out : i ∉ s := fun h => no (by rw [insert_eq_of_mem h] at ok; exact ok)
      ext j
      by_cases e : j = i
      · simp [e,out]
      · simp [e]
    rwa [cut,c]

theorem turn_iff : matters (cut f) i ↔ matters f i := by
  refine ⟨fun h => ?_,turn⟩
  simpa only [twice] using turn h

theorem dual_plan (d : decides S i) :
    decides {s : Set I | sᶜ ∈ S} i := by
  intro f g hf hg a
  have v : agrees S (cut f) (cut g) := by
    refine ⟨dual hg.1,fun t known => not_congr (a.2 _ ?_)⟩
    change tᶜᶜ ∈ S
    simpa
  simpa only [turn_iff] using d _ _ (dual_normal hf) (dual_normal hg) v

--@ 5.11525 | D | Held me att eit ikkje-tomt utval som vegen ligg utanfor, er det to moglege reglar som berre skil seg på det utvalet. I den eine gjer vegen aldri utslaget, i den andre kan han gjere det.
theorem one_missing (ne : s ≠ ∅) (out : i ∉ s) :
    ∃ f g : Set I → Prop, normal f ∧ normal g ∧
      (∀ a, a ≠ s → (g a ↔ f a)) ∧ ¬ matters f i ∧ matters g i := by
  refine ⟨fun a => s ⊆ a, fun a => s ⊆ a ∧ a ≠ s, ?_, ?_, ?_, ?_, ?_⟩
  · exact ⟨fun _ _ h x => Subset.trans x h,fun e => ne (Subset.antisymm e (empty_subset _)),
      subset_univ s⟩
  · refine ⟨?_,fun h => ne (Subset.antisymm h.1 (empty_subset _)),subset_univ s,?_⟩
    · rintro a b h ⟨sa,diff⟩
      refine ⟨Subset.trans sa h,fun e => diff (Subset.antisymm ?_ sa)⟩
      rwa [e] at h
    · exact fun e => out (e ▸ mem_univ i)
  · intro a h
    exact ⟨And.left,fun sub => ⟨sub,h⟩⟩
  · rintro ⟨t,no,yes⟩
    apply no
    intro j h
    rcases yes h with e|a
    · exact False.elim (out (e ▸ h))
    · exact a
  · exact ⟨s,fun v => v.2 rfl,subset_insert i s,fun e => out (e ▸ mem_insert i s)⟩

theorem must_ask (d : decides S i) (ne : s ≠ ∅) (out : i ∉ s) : s ∈ S := by
  by_contra absent
  obtain ⟨f,g,a,b,same,no,yes⟩ := one_missing ne out
  exact no ((d f g a b ⟨b.1,fun t h => same t (fun e => absent (e ▸ h))⟩).mpr yes)

--@ 5.11525 | P | Skal ei liste vald før svara alltid avgjere om ein bestemt veg kan gjere utslaget, må og kan ho ta med kvart utval utanom ingen og alle. Her kjenner me svaret på dei to siste frå før.
theorem full_plan : decides S i ↔ allProper S := by
  constructor
  · intro d s ne part
    by_cases h : i ∈ s
    · have step := must_ask (dual_plan d) (s := sᶜ) (by simpa using part) (by simp [h])
      change sᶜᶜ ∈ S at step
      simpa using step
    · exact must_ask d ne h
  · intro all f g hf hg a
    have e : g = f := by
      ext t
      by_cases n : t = ∅
      · subst t
        exact iff_of_false hg.2.1 hf.2.1
      by_cases k : t = univ
      · subst t
        exact iff_of_true hg.2.2 hf.2.2
      exact a.2 t (all t n k)
    rw [e]

--@ 5.11525 5.115251 | P | Held ein veg åleine og sviktar det med alle dei andre i lag, er kvart svar avgjort. Nøyaktig dei utvala der vegen er open, gjev ja.
theorem two_can_settle_all (hf : Monotone f) (suff : f {i}) (rest : ¬ f {i}ᶜ) :
    (∀ a, f a ↔ i ∈ a) ∧ determined {{i},{i}ᶜ} f ∧
    ∀ j, matters f j ↔ i = j := by
  have eqn (g : Set I → Prop) (hg : Monotone g) (y : g {i}) (n : ¬ g {i}ᶜ) (a : Set I) :
      g a ↔ i ∈ a := by
    refine ⟨fun h => ?_,fun hi => hg (singleton_subset_iff.mpr hi) y⟩
    by_contra no
    apply n
    apply hg _ h
    intro x hx ex
    exact no ((show x=i from ex) ▸ hx)
  have e := eqn f hf suff rest
  refine ⟨e,?_,?_⟩
  · intro g ag
    have y := (ag.2 {i} (by simp)).mpr suff
    have n : ¬ g {i}ᶜ := fun h => rest ((ag.2 _ (by simp)).mp h)
    ext a
    exact (eqn g ag.1 y n a).trans (e a).symm
  · intro j
    constructor
    · rintro ⟨s,no,yes⟩
      rcases (e _).mp yes with k|k
      · exact k
      · exact False.elim (no ((e s).mpr k))
    · rintro rfl
      exact ⟨∅,fun h => (e _).mp h,(e _).mpr (mem_insert i _)⟩

def usesOnly (g : Set I → Prop) (b : Set I) := ∀ a, g a ↔ g (a ∩ b)

--@ 5.11524 | P | Ei forklaring som berre treng dei utpeika vegane, finst nett når det for kvart ja og kvart nei finst ein utpeika veg som er open ved ja og stengd ved nei.
theorem support_iff (b : Set I) :
    (∃ h, agrees S f h ∧ usesOnly h b) ↔
      ∀ t ∈ S, ∀ s ∈ S, f t → ¬ f s → ∃ j ∈ b, j ∈ t ∧ j ∉ s := by
  constructor
  · rintro ⟨h,ok,localize⟩ t a s d y n
    by_contra miss
    have sub : t ∩ b ⊆ s := by
      intro j v
      by_contra out
      exact miss ⟨j,v.2,v.1,out⟩
    exact n ((ok.2 s d).mp (ok.1 sub ((localize t).mp ((ok.2 t a).mpr y))))
  · intro hit
    let h := fun v : Set I => ∃ t ∈ S, f t ∧ t ∩ b ⊆ v
    refine ⟨h,⟨?_,?_⟩,?_⟩
    · rintro _ _ sub ⟨t,a,y,x⟩
      exact ⟨t,a,y,Subset.trans x sub⟩
    · intro s seen
      refine ⟨?_,fun v => ⟨s,seen,v,inter_subset_left⟩⟩
      rintro ⟨t,k,y,sub⟩
      by_contra n
      obtain ⟨j,u,v,w⟩ := hit t k s seen y n
      exact w (sub ⟨v,u⟩)
    · intro s
      constructor
      · rintro ⟨t,k,y,sub⟩
        exact ⟨t,k,y,subset_inter sub inter_subset_right⟩
      · rintro ⟨t,k,y,sub⟩
        exact ⟨t,k,y,Subset.trans sub inter_subset_left⟩

end Upkeep
end Formlaere
