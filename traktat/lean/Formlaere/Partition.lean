import Formlaere.Agent
import Formlaere.Knowledge
import Formlaere.Form

/-!
Melding før éi handling. Ein veit på førehand kva som duger i kvart tilfelle.
Berre sendaren ser tilfellet. Mottakaren ser meldinga, og ingenting anna.
Innbyrdes orden på meldingane kjem av kva tilfelle dei skil frå kvarandre.
-/
set_option autoImplicit false
namespace Formlaere
namespace Message
open Access Agent
variable {D A U V : Type} {ok : D → A → Prop}

/-- Kva tilfelle kan eitt og same grep møte? -/
def Together (ok : D → A → Prop) (x y : D) := ∃ a, ok x a ∧ ok y a

def Refines (f : D → U) (g : D → V) := ∀ x y, f x = f y → g x = g y

def Least (ok : D → A → Prop) (g : D → V) :=
  Control g ok ∧ ∀ {U : Type} (f : D → U), Control f ok → Refines f g

def Repertoire (ok : D → A → Prop) (U : Type) := ∃ f : D → U, Control f ok

--@ 5.21021 6.123 6.1231 6.1232 6.1235 6.1236 | P | Så mange meldingar er nok nett når ein like stor familie av grep, med gjentaking tillaten, har minst eitt brukande grep for kvart tilfelle.
theorem cover : Repertoire ok U ↔ ∃ act : U → A, ∀ x, ∃ i, ok x (act i) := by
  constructor
  · rintro ⟨f,act,h⟩
    exact ⟨act,fun x => ⟨f x,h x⟩⟩
  · rintro ⟨act,h⟩
    exact ⟨fun x => (h x).choose, act, fun x => (h x).choose_spec⟩

--@ 5.21021 6.123 6.1232 6.1233 6.1234 6.1236 | P | Utan noka opplysning om tilfellet må eitt og same grep duge i alle.
theorem silent : Repertoire ok Unit ↔ ∃ a, ∀ x, ok x a := by
  rw [cover]
  constructor
  · rintro ⟨act,h⟩
    exact ⟨act (),fun x => (h x).elim (fun i hi => hi)⟩
  · rintro ⟨a,h⟩
    exact ⟨fun _ => a,fun x => ⟨(),h x⟩⟩

theorem common {f : D → U} (h : Control f ok) {x y : D} (he : f x = f y) :
    Together ok x y := by
  obtain ⟨act,w⟩ := h
  exact ⟨act (f y),he ▸ w x,w y⟩

--@ 1.01 5.21021 6.1231 6.1232 6.1233 6.1237 | P | Når kvart tilfelle kan møtast, kan ei tilstrekkeleg melding la to av dei gå i eitt nett når eit grep duger i begge.
theorem may_hide (feasible : ∀ x, ∃ a, ok x a) (x y : D) :
    (∃ f : D → A, Control f ok ∧ f x = f y) ↔ Together ok x y := by
  constructor
  · rintro ⟨f,h,e⟩
    exact common h e
  · rintro ⟨a,hx,hy⟩
    classical
    let choose (d : D) := if ok d a then a else (feasible d).choose
    have valid (d : D) : ok d (choose d) := by
      unfold choose
      split
      · assumption
      · exact (feasible d).choose_spec
    exact ⟨choose,⟨id,valid⟩,by simp [choose,hx,hy]⟩

--@ 6.1231 6.1232 6.1233 6.1237 | P | Ei melding som berre gjer dei ufråvikelege skilja, må la to tilfelle med sams grep få same melding. Dette gjeld òg langs ei kjede av slike par.
theorem chain {g : D → V} (least : Least ok g) {x y : D}
    (path : Path (Together ok) x y) : g x = g y := by
  have feasible : ∀ d, ∃ a, ok d a := by
    obtain ⟨act,h⟩ := least.1
    exact fun d => ⟨_,h d⟩
  induction path with
  | here => rfl
  | @next v w _ step ih =>
    obtain ⟨f,h,e⟩ := (may_hide feasible v w).mpr step
    exact ih.trans (least.2 f h v w e)

def cluster (ok : D → A → Prop) (x : D) := Path (Together ok) x

theorem joint {x y : D} (h : Together ok x y) : cluster ok x = cluster ok y := by
  obtain ⟨a,hx,hy⟩ := h
  funext z
  exact propext ⟨fun p => append (.next .here ⟨a,hy,hx⟩) p,
    fun p => append (.next .here ⟨a,hx,hy⟩) p⟩

--@ 6.1231 6.1232 6.1237 | P | Om det finst ei grovaste tilstrekkeleg inndeling, er ho eintydig opp til namn. To tilfelle får same melding nett når dei kan bindast saman med par som har eit sams grep.
theorem canonical {g : D → V} (least : Least ok g) (x y : D) :
    g x = g y ↔ Path (Together ok) x y :=
  ⟨fun e => .next .here (common least.1 e),chain least⟩

--@ 6.1231 6.1232 6.1233 6.1237 | P | Det finst ei grovaste tilstrekkeleg inndeling nett når kvar samling av tilfelle bundne saman av slike par har eitt grep som duger i heile samlinga.
theorem coarsest [Nonempty A] :
    (∃ (V : Type) (g : D → V), Least ok g) ↔
      ∀ x, ∃ a, ∀ y, Path (Together ok) x y → ok y a := by
  constructor
  · rintro ⟨V,g,l⟩ x
    obtain ⟨act,h⟩ := l.1
    exact ⟨act (g x), fun y path => (chain l path).symm ▸ h y⟩
  · intro h
    classical
    refine ⟨D → Prop,cluster ok,?_,?_⟩
    · apply (common_action _ _).mpr
      intro c
      by_cases existsX : ∃ x, cluster ok x = c
      · obtain ⟨x,hx⟩ := existsX
        obtain ⟨a,ha⟩ := h x
        refine ⟨a, fun y hy => ha y ?_⟩
        change cluster ok x y
        rw [hx,← hy]
        exact .here
      · exact ⟨Classical.choice ‹Nonempty A›,fun x hx => False.elim (existsX ⟨x,hx⟩)⟩
    · exact fun f hf _ _ eq => joint (common hf eq)

--@ 6.1231 6.1232 6.1237 | P | Skal ein føreseie ein bestemt verdi heilt rett, finst ei grovaste tilstrekkeleg inndeling. Ho samlar nett dei tilfella som har same verdi.
theorem predict (f : D → A) : Least (fun d a => a = f d) f := by
  refine ⟨⟨id,fun _ => rfl⟩,?_⟩
  rintro U g ⟨policy,h⟩ x y e
  exact (h x).symm.trans ((congrArg policy e).trans (h y))

end Message
end Formlaere
