import Formlaere.Route

/-! Eit oppslag med to kolonnar per namn. Utrekninga gjeld ved
kjende eigne profilar og omsorg i eitt ledd. Utanfor dette er
både talet på agentar og talet på aksar fritt og endeleg. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Direct
open Finset Transport
variable {I K : Type} [Fintype I] [Fintype K]
variable (s : Setting I K) (v : Outcome I K)

def give (i : I) := s.w i - cap s v i
def take (i : I) := gets v i - cap s v i
def entries := insert (∑ i, give s v i) (Set.range (fun i => give s v i + take s v i))
def surplus := insert 0 (Set.range (fun i => both s v i - 1))
def least := sSup (entries s v)
def most := 1 - sSup (surplus s v)

--@ 6.7044 6.7046 | P | Etter frådraget er alle tala ikkje-negative, og kolonnane har lik sum. Summen er éin minus alle frådraga.
theorem equal_columns :
    (∀ i, 0 ≤ give s v i ∧ 0 ≤ take s v i) ∧
    (∑ i, give s v i) = (∑ i, take s v i) ∧
    (∑ i, give s v i) = 1 - (∑ i, cap s v i) := by
  constructor
  · intro i
    have q := (cap_iff s v i _).mp le_rfl
    have a := sum_le_sum (s := univ) (fun k _ => q.2 k)
    rw [← mul_sum,s.rule,mul_one] at a
    exact ⟨sub_nonneg.mpr q.1,sub_nonneg.mpr a⟩
  · simp only [give,take,gets,sum_sub_distrib,v.norm,s.norm,and_self]

theorem entry_bounds (t : ℝ) :
    t ∈ upperBounds (entries s v) ↔
      0 ≤ t ∧ 1 - (∑ i, cap s v i) ≤ t ∧ ∀ i, both s v i - 2*cap s v i ≤ t := by
  have eq := (equal_columns s v).2.2
  have n : 0 ≤ ∑ i, give s v i := sum_nonneg fun i _ => ((equal_columns s v).1 i).1
  constructor
  · intro p
    have a := p (a := ∑ i, give s v i) (Or.inl rfl)
    refine ⟨n.trans a,eq ▸ a,fun i => ?_⟩
    have l := p (a := give s v i + take s v i) (Or.inr ⟨i,rfl⟩)
    unfold give take at l
    unfold both
    linarith
  · rintro ⟨_,u,f⟩ x hx
    rcases hx with rfl|⟨i,rfl⟩
    · exact eq.le.trans u
    · have h := f i
      unfold both at h
      change give s v i + take s v i ≤ t
      unfold give take
      linarith

theorem surplus_bounds (t : ℝ) :
    1-t ∈ upperBounds (surplus s v) ↔ t ≤ 1 ∧ ∀ i, t ≤ 2-both s v i := by
  constructor
  · intro h
    exact ⟨by linarith [h (a := 0) (Or.inl rfl)],
      fun i => by linarith [h (a := both s v i - 1) (Or.inr ⟨i,rfl⟩)]⟩
  · rintro ⟨u,f⟩ x hx
    rcases hx with rfl|⟨i,rfl⟩
    · linarith
    · change both s v i - 1 ≤ 1 - t
      linarith [f i]

--@ 6.7044 6.7045 6.7046 | P | Den største av kolonnesummen og radsummane etter frådraget er den minste moglege overføringa. Éin minus det største overskotet over éin i ei opphavleg rad, eller éin dersom ingen går over, er den største. Kvar verdi mellom dei er mogleg.
theorem all_and_only (t : ℝ) :
    Realised s v t ↔ least s v ≤ t ∧ t ≤ most s v := by
  have e : (entries s v).Nonempty := ⟨_,Set.mem_insert _ _⟩
  have u : (surplus s v).Nonempty := ⟨_,Set.mem_insert _ _⟩
  have be : BddAbove (entries s v) := (Set.finite_range _).insert _ |>.bddAbove
  have bu : BddAbove (surplus s v) := (Set.finite_range _).insert _ |>.bddAbove
  have a : least s v ≤ t ↔ t ∈ upperBounds (entries s v) :=
    ⟨fun h _ p => (le_csSup be p).trans h,fun h => csSup_le e (fun _ q => h q)⟩
  have b : t ≤ most s v ↔ 1-t ∈ upperBounds (surplus s v) := by
    unfold most
    rw [le_sub_comm]
    exact ⟨fun h _ p => (le_csSup bu p).trans h,fun h => csSup_le u (fun _ q => h q)⟩
  rw [possible,a,b,entry_bounds,surplus_bounds]
  constructor
  · rintro ⟨l,u,g,h⟩
    exact ⟨⟨l,g,fun i => (h i).1⟩,u,fun i => (h i).2⟩
  · rintro ⟨⟨l,g,m⟩,u,n⟩
    exact ⟨l,u,g,fun i => ⟨m i,n i⟩⟩

--@ 6.7045 6.7046 | P | Når tala kan ha kome frå ei slik fordeling, finst det to fordelingar som når kvar si grense. Fell grensene saman, er den samla overføringa fastlagd.
theorem endpoints (ok : ∃ t, Realised s v t) :
    Realised s v (least s v) ∧ Realised s v (most s v) ∧
    ((∃! t, Realised s v t) ↔ least s v = most s v) := by
  obtain ⟨t,h⟩ := ok
  have e := (all_and_only s v t).mp h
  have a := (all_and_only s v _).mpr ⟨le_rfl,e.1.trans e.2⟩
  have b := (all_and_only s v _).mpr ⟨e.1.trans e.2,le_rfl⟩
  refine ⟨a,b,?_,?_⟩
  · rintro ⟨z,_,u⟩
    exact (u _ a).trans (u _ b).symm
  · intro eq
    refine ⟨_,a,?_⟩
    intro q r
    obtain ⟨l,p⟩ := (all_and_only s v q).mp r
    exact le_antisymm (p.trans eq.ge) l

theorem combined : (∑ i, both s v i) = 2 := by
  simp only [both,gets,sum_add_distrib,s.norm,v.norm]
  norm_num

--@ 6.7045 | P | Høgst éi rad kan ha sum større enn éin før frådraget. Då er det overskotet på denne rada som avgrensar overføringa ovanfrå.
theorem alone {a b : I} (u : 1 < both s v a) (h : 1 < both s v b) : a = b := by
  classical
  by_contra ne
  have p (i : I) : 0 ≤ both s v i :=
    add_nonneg (s.pos _) (sum_nonneg fun _ _ => v.nn _ _)
  have e := sum_le_sum_of_subset_of_nonneg (subset_univ ({a,b} : Finset I))
    (f := both s v) (fun i _ _ => p i)
  rw [combined,sum_insert (by simpa using ne),sum_singleton] at e
  linarith

--@ 6.7045 | P | Når inga rad går over éin, er den øvre grensa éin. Dersom tala er foreinlege, kan all vekta gå til andre.
theorem full (p : ∀ i, both s v i ≤ 1) : most s v = 1 := by
  have b : BddAbove (surplus s v) := (Set.finite_range _).insert _ |>.bddAbove
  have l := le_csSup b (show 0 ∈ surplus s v from Or.inl rfl)
  have h : sSup (surplus s v) ≤ 0 := by
    refine csSup_le ⟨0,Or.inl rfl⟩ ?_
    intro z hz
    rcases hz with rfl|⟨i,rfl⟩
    · exact le_rfl
    · exact sub_nonpos.mpr (p i)
  unfold most
  linarith

--@ 6.7045 | P | Går ei rad over éin, er den øvre grensa éin minus overskotet på den rada. Tala må vere foreinlege for at grensa skal vere oppnåeleg.
theorem remainder {a : I} (p : 1 < both s v a) : most s v = 2 - both s v a := by
  have b : BddAbove (surplus s v) := (Set.finite_range _).insert _ |>.bddAbove
  have l := le_csSup b (show both s v a - 1 ∈ surplus s v from Or.inr ⟨a,rfl⟩)
  have h : sSup (surplus s v) ≤ both s v a - 1 := by
    refine csSup_le ⟨0,Or.inl rfl⟩ ?_
    intro z hz
    rcases hz with rfl|⟨i,rfl⟩
    · linarith
    · change both s v i - 1 ≤ _
      by_cases q : 1 < both s v i
      · rw [alone s v q p]
      · linarith
  unfold most
  linarith

--@ 6.7045 | P | For kvar opphavleg rad må summen av dei to tala, med frådraget trekt frå éin gong, vere høgst éin. Dette er òg nok. Høgst éi rad kan krevje eit positivt frådrag.
theorem consistent :
    (∃ t, Realised s v t) ↔ ∀ i, both s v i - 1 ≤ cap s v i := by
  classical
  have p (i : I) : 0 ≤ both s v i :=
    add_nonneg (s.pos _) (sum_nonneg fun _ _ => v.nn _ _)
  have nn := cap_nonneg s v
  constructor
  · rintro ⟨t,h⟩ i
    have e := ((possible s v t).mp h).2.2.2 i
    linarith
  · intro h
    by_cases q : ∀ i, both s v i ≤ 1
    · refine ⟨1,(possible s v 1).mpr ⟨zero_le_one,le_rfl,?_,?_⟩⟩
      · exact sub_le_self _ (sum_nonneg fun i _ => nn i)
      · intro i
        constructor <;> linarith [q i,nn i]
    · push_neg at q
      obtain ⟨i,u⟩ := q
      have up := single_le_sum (f := both s v) (fun j _ => p j) (mem_univ i)
      rw [combined] at up
      have lo := single_le_sum (f := cap s v) (fun j _ => nn j) (mem_univ i)
      refine ⟨2 - both s v i,(possible s v _).mpr
        ⟨sub_nonneg.mpr up,by linarith,by linarith [h i],?_⟩⟩
      intro j
      by_cases e : i = j
      · subst j
        exact ⟨by linarith [h i],le_rfl⟩
      · have d := sum_le_sum_of_subset_of_nonneg (subset_univ ({i,j} : Finset I))
          (f := both s v) (fun l _ _ => p l)
        rw [combined,sum_insert (by simpa using e),sum_singleton] at d
        constructor <;> linarith [nn j]

end Direct
end Formlaere
