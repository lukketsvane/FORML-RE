import Formlaere.Choice
import Formlaere.Agent

/-!
Avviket for heile prøva er ei minste øvre grense. Skil mellom eit
tidsrom som kan veljast kor langt ein vil, og éin politikk som held
utan ende. Eit brot kan avhenge av nett dei svara ein gav undervegs.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Horizon

variable {E P D O A : Type}

/-- Eitt element av E kan vere eit par av tidspunkt og forstyrring. -/
def worst (err : E → ℝ) : ℝ := ⨆ i, err i

--@ 5.21 5.213 | P | For ei ikkje-tom og avgrensa prøve er heile avviket innanfor toleransen nett når kvart avvik er det. Ein treng ikkje eit tidspunkt då den øvre grensa er nådd.
theorem within [Nonempty E] {err : E → ℝ} (h : BddAbove (Set.range err)) (tol : ℝ) :
    worst err ≤ tol ↔ ∀ i, err i ≤ tol := ciSup_le_iff h

--@ 5.21 5.213 | P | Kvar streng overskriding av toleransen ved den minste øvre grensa har eit vitne i prøva.
theorem breach [Nonempty E] {err : E → ℝ} (h : BddAbove (Set.range err)) (tol : ℝ) :
    tol < worst err ↔ ∃ i, tol < err i := lt_ciSup_iff h

--@ 5.213 | D | Avvika kan alle liggje strengt under 1 sjølv om den minste øvre grensa er 1.
theorem sharp_open : ∃ f : ℕ → ℝ, BddAbove (Set.range f) ∧ worst f = 1 ∧
    ∀ n, 0 ≤ f n ∧ f n < 1 := by
  let f (n : ℕ) := 1 - 1 / ((n : ℝ) + 1)
  have interval (n : ℕ) : 0 ≤ f n ∧ f n < 1 := by
    have e : 0 < (n : ℝ) + 1 := by positivity
    exact ⟨sub_nonneg.mpr (by rw [div_le_iff₀ e]; simp), sub_lt_self _ (by positivity)⟩
  have b : BddAbove (Set.range f) := ⟨1,by rintro _ ⟨j,rfl⟩; exact (interval j).2.le⟩
  refine ⟨f,b,le_antisymm ((within b 1).2 (fun n => (interval n).2.le)) ?_, interval⟩
  by_contra! h
  obtain ⟨n, hn⟩ := exists_nat_one_div_lt (sub_pos.mpr h)
  have hv : f n ≤ worst f := le_ciSup b n
  unfold f at hv
  linarith

def Until (ok : P → D → ℕ → Prop) (n : ℕ) (p : P) :=
  ∀ d t, t ≤ n → ok p d t

def Always (ok : P → D → ℕ → Prop) (p : P) := ∀ d t, ok p d t

--@ 5.11321 5.1144 5.2313 | P | For eitt krav til hald eller føreseiing og éin regel, er det nok å prøve alle endelege horisontar.
theorem all_times (ok : P → D → ℕ → Prop) (p : P) :
    Always ok p ↔ ∀ n, Until ok n p :=
  ⟨fun h _ d t _ => h d t,fun h d t => h t d t le_rfl⟩

--@ 5.1132 5.11321 5.11323 | D | Ein einaste naturleg parameter kan avgjere kor mange steg regelen held. Då kan kvart endeleg tidsrom dekkjast utan at nokon av reglane dekkjer alle.
theorem finite_only :
    ∃ ok : ℕ → Unit → ℕ → Prop, (∀ n, ∃ p, Until ok n p) ∧ ¬ ∃ p, Always ok p := by
  refine ⟨fun p _ t => t ≤ p, fun n => ⟨n,fun _ _ h => h⟩, ?_⟩
  rintro ⟨p,hp⟩
  exact Nat.not_succ_le_self p (hp () (p+1))

--@ 5.11321 5.11322 5.11324 | P | I ei kompakt mengd politikkar med lukka krav for kvart tidspunkt og kvar forstyrring er éin politikk nok for alle tider om kvar endeleg horisont kan haldast.
theorem compact [TopologicalSpace P] [T2Space P] {available : Set P} {ok : P → D → ℕ → Prop}
    (c : IsCompact available) (closed : ∀ d t, IsClosed {p | ok p d t})
    (holds : ∀ n, ∃ p ∈ available, Until ok n p) :
    ∃ p ∈ available, Always ok p := by
  let S (n : ℕ) := available ∩ {p | Until ok n p}
  have showClosed (n : ℕ) : IsClosed {p | Until ok n p} := by
    have eq : {p | Until ok n p} = ⋂ d, ⋂ t, ⋂ _ : t ≤ n, {p | ok p d t} := by
      ext p
      simp only [Set.mem_setOf_eq,Until,Set.mem_iInter]
    rw [eq]
    exact isClosed_iInter (fun d => isClosed_iInter (fun t => isClosed_iInter fun _ => closed d t))
  have small (i : ℕ) : S (i+1) ⊆ S i :=
    fun p h => ⟨h.1,fun d t ht => h.2 d t (Nat.le_succ_of_le ht)⟩
  have ne (i : ℕ) : (S i).Nonempty := by
    obtain ⟨p,hp,h⟩ := holds i
    exact ⟨p,hp,h⟩
  obtain ⟨p,h⟩ := IsCompact.nonempty_iInter_of_sequence_nonempty_isCompact_isClosed S small ne
    (c.inter_right (showClosed 0)) (fun n => c.isClosed.inter (showClosed n))
  have h' := Set.mem_iInter.mp h
  exact ⟨p,(h' 0).1,(all_times ok p).mpr (fun i => (h' i).2)⟩

--@ 5.11322 5.11324 | P | Med endeleg mange tilgjengelege politikkar treng me inga føresetnad om kva samanheng det er mellom dei.
theorem finite_rules {available : Set P} {ok : P → D → ℕ → Prop}
    (c : available.Finite) (holds : ∀ n, ∃ p ∈ available, Until ok n p) :
    ∃ p ∈ available, Always ok p := by
  letI : TopologicalSpace P := ⊥
  letI : DiscreteTopology P := ⟨rfl⟩
  exact compact c.isCompact (fun _ _ => isClosed_discrete _) holds

/-- Alle som svarar likt på dei oppgjevne stadene, gjer den same feilen. -/
def Witnessed (ok : (O → A) → D → ℕ → Prop) : Prop :=
  ∀ p d t, ¬ ok p d t → ∃ s : Finset O, ∀ q, (∀ o ∈ s, q o = p o) → ¬ ok q d t

theorem closed_by_answers [TopologicalSpace A] [DiscreteTopology A]
    {ok : (O → A) → D → ℕ → Prop} (localFail : Witnessed ok) (d : D) (t : ℕ) :
    IsClosed {p | ok p d t} := by
  rw [← isOpen_compl_iff,isOpen_iff_forall_mem_open]
  intro p h
  obtain ⟨s,w⟩ := localFail p d t h
  let U (o : O) := {q : O → A | q o = p o}
  refine ⟨⋂ o ∈ s, U o,?_,isOpen_biInter_finset (fun o _ => ?_),?_⟩
  · intro q e
    exact w q (fun o ho => Set.mem_iInter.mp (Set.mem_iInter.mp e o) ho)
  · exact (isOpen_discrete ({p o} : Set A)).preimage (continuous_apply (π := fun _ : O => A) o)
  · exact Set.mem_iInter.mpr (fun _ => Set.mem_iInter.mpr fun _ => rfl)

--@ 5.11322 5.11324 5.11325 | P | Det kan vere uendeleg mange reglar. Med endeleg mange svar, alle reglar tilgjengelege og kvart brot vitna av endeleg mange svar, finst det éin regel for alle tidsrom når det finst ein for kvart endeleg tidsrom.
theorem full_table [Finite A] {ok : (O → A) → D → ℕ → Prop}
    (localFail : Witnessed ok) (holds : ∀ n, ∃ p, Until ok n p) :
    ∃ p, Always ok p := by
  letI : TopologicalSpace A := ⊥
  letI : DiscreteTopology A := ⟨rfl⟩
  have h (n : ℕ) : ∃ p ∈ (Set.univ : Set (O → A)), Until ok n p := by
    obtain ⟨p,hp⟩ := holds n
    exact ⟨p,Set.mem_univ _,hp⟩
  obtain ⟨p,_,hp⟩ := compact isCompact_univ (closed_by_answers localFail) h
  exact ⟨p,hp⟩

--@ 5.11323 5.11325 | D | To svar er nok til eit motdøme når berre reglar som ein gong stoggar, er tilgjengelege. Kvart brot er synleg i eitt svar.
theorem must_stop :
    ∃ (ok : (ℕ → Bool) → Unit → ℕ → Prop) (available : Set (ℕ → Bool)),
      Witnessed ok ∧ (∀ n, ∃ p ∈ available, Until ok n p) ∧
      ¬ ∃ p ∈ available, Always ok p := by
  refine ⟨fun p _ t => p t = false,{p | ∃ t, p t = true},?_,?_,?_⟩
  · intro p _ t h
    exact ⟨{t},fun q same e => h ((same t (by simp)).symm.trans e)⟩
  · intro n
    exact ⟨fun t => decide (n < t),⟨n+1,by simp⟩,fun _ t ht => by simp [Nat.not_lt.mpr ht]⟩
  · rintro ⟨p,⟨t,stop⟩,h⟩
    exact Bool.false_ne_true ((h () t).symm.trans stop)

--@ 5.11326 | P | Når ingen regel held, kan ei endeleg fast liste over prøver og svarstader vere nok til å felle kvar regel. Kva prøve som feller ein regel, kan avhenge av svara hans.
theorem finite_refutation [Finite A] {ok : (O → A) → D → ℕ → Prop}
    (localFail : Witnessed ok) (failure : ¬ ∃ p, Always ok p) :
    ∃ (trials : Finset (D × ℕ)) (places : Finset O),
    ∀ p : O → A, ∃ e ∈ trials, ∀ q, (∀ o ∈ places, q o = p o) → ¬ ok q e.1 e.2 := by
  classical
  letI : TopologicalSpace A := ⊥
  letI : DiscreteTopology A := ⟨rfl⟩
  have pick (p : O → A) : ∃ (e : D × ℕ) (s : Finset O),
      ∀ q, (∀ o ∈ s, q o = p o) → ¬ ok q e.1 e.2 := by
    have h : ¬ Always ok p := fun w => failure ⟨p,w⟩
    unfold Always at h
    push_neg at h
    obtain ⟨d,t,no⟩ := h
    exact ⟨(d,t),localFail p d t no⟩
  choose e s hs using pick
  let U (p : O → A) := ⋂ o ∈ s p, {q : O → A | q o = p o}
  have opened (p : O → A) : IsOpen (U p) := by
    apply isOpen_biInter_finset
    intro o _
    exact (isOpen_discrete ({p o} : Set A)).preimage (continuous_apply (π := fun _ : O => A) o)
  have covers : Set.univ ⊆ ⋃ p, U p := by
    intro p _
    exact Set.mem_iUnion.mpr ⟨p,Set.mem_iInter.mpr fun _ => Set.mem_iInter.mpr fun _ => rfl⟩
  obtain ⟨policies,all⟩ := isCompact_univ.elim_finite_subcover U opened covers
  refine ⟨policies.image e,policies.biUnion s,?_⟩
  intro p
  obtain ⟨r,hr,inU⟩ := Set.mem_iUnion₂.mp (all (Set.mem_univ p))
  refine ⟨e r,Finset.mem_image_of_mem e hr,?_⟩
  intro q hq
  apply hs r q
  intro o ho
  exact (hq o (Finset.mem_biUnion.mpr ⟨r,hr,ho⟩)).trans
    (Set.mem_iInter.mp (Set.mem_iInter.mp inU o) ho)

end Horizon
end Formlaere
