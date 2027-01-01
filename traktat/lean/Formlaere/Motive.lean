import Formlaere.Testability

/-!
Kan ei samling prøver fastsetje kva vekt biletet av eit anna
menneske har i valet? Me tillèt eit ukjent bidrag frå alt anna.
To forsøk med same eigne vilkår må få same slike bidrag. Ut over
dette er det fritt. Styrkar, grunnvekter og gjennomføring kan
vere ulike frå forsøk til forsøk. Dei er kjende og faste i kvart.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Motive
open Experiment

variable {X S : Type}

structure Panel (X S : Type) where
  body : X → Device
  context : X → S
  gap : X → ℝ

variable (p : Panel X S)
def live (i : X) := 0 < (p.body i).β ∧ (p.body i).a ≠ (p.body i).b
def signal (other : S → ℝ) (c : ℝ) (i : X) :=
  other (p.context i) + c * p.gap i
def data (other : S → ℝ) (c : ℝ) (i : X) :=
  output (p.body i) (signal p other c i)

def Pair := ∃ i j, live p i ∧ live p j ∧ p.context i = p.context j ∧ p.gap i ≠ p.gap j
def Determines := ∀ (f g : S → ℝ) (c d : ℝ), c ∈ Set.Icc (0:ℝ) 1 →
    d ∈ Set.Icc (0:ℝ) 1 → data p f c = data p g d → c = d

--@ 6.704 6.7043 | P | Er bidraget frå alle andre omsyn kjent lik null i éi prøve, er skilnaden i vurdering delt på den kjende, ikkje-null skilnaden i biletet lik vekta.
theorem one {i : X} {f : S → ℝ} (z : f (p.context i) = 0)
    (diff : p.gap i ≠ 0) (c : ℝ) : signal p f c i / p.gap i = c := by
  rw [signal,z,zero_add,mul_div_cancel_right₀ _ diff]

--@ 6.7043 | P | I to forsøk med same bidrag frå dei andre omsyna gjev skilnaden mellom dei korrigerte måla, delt på endringa i biletet, vekta på biletet.
theorem read (f : S → ℝ) (c : ℝ) {i j : X} (eq : p.context i = p.context j)
    (diff : p.gap i ≠ p.gap j) :
    (signal p f c i - signal p f c j)/(p.gap i - p.gap j) = c := by
  rw [div_eq_iff (sub_ne_zero.mpr diff),signal,signal,eq]
  ring

theorem recover_signal {f g : S → ℝ} {c d : ℝ}
    (e : data p f c = data p g d) {i : X} (l : live p i) :
    signal p f c i = signal p g d i :=
  (separates _).2 l (congrFun e i)

--@ 5.7314 6.7041 | P | To forsøk med positiv styrke, skiljande gjennomføring, like eigne vilkår og ulike bilete er nok til å fastsetje vekta, sjølv om bidraget frå alle andre omsyn er ukjent og gjennomføringa er ulik i dei to.
theorem enough (pair : Pair p) : Determines p := by
  obtain ⟨i,j,hi,hj,eq,diff⟩ := pair
  intro f g c d _ _ e
  have r := read p f c eq diff
  rw [recover_signal p e hi,recover_signal p e hj,read p g d eq diff] at r
  exact r.symm

--@ 5.273 6.7041 | P | Finst det ikkje to forsøk med positiv styrke, skiljande gjennomføring, like eigne vilkår og ulike bilete, kan kvar annan vekt gje alle dei same utfallssannsyna. Ei endring i det ukjende bidraget tek opp heile skilnaden.
theorem arbitrary (none : ¬ Pair p) (f : S → ℝ) (c d : ℝ) :
    ∃ g : S → ℝ, data p g d = data p f c := by
  classical
  have factor : ∀ s, ∃ v, ∀ i, live p i → p.context i = s → p.gap i = v := by
    intro s
    by_cases h : ∃ i, live p i ∧ p.context i = s
    · obtain ⟨i,hi,ei⟩ := h
      refine ⟨p.gap i,?_⟩
      intro j hj ej
      exact Classical.byContradiction fun ne => none ⟨j,i,hj,hi,ej.trans ei.symm,ne⟩
    · exact ⟨0,fun j hj ej => False.elim (h ⟨j,hj,ej⟩)⟩
  let v : S → ℝ := fun s => (factor s).choose
  refine ⟨fun s => f s + (c-d)*v s,?_⟩
  funext i
  by_cases h : live p i
  · have eq : p.gap i = v (p.context i) := (factor _).choose_spec i h rfl
    unfold data
    apply congrArg (output (p.body i))
    unfold signal
    rw [eq]
    ring
  · exact Experiment.constant _ h _ _

--@ 5.272 5.273 5.7314 6.7041 | P | Positiv styrke og skiljande gjennomføring i to forsøk, like eigne vilkår og ulike bilete er saman nødvendige og tilstrekkelege for å identifisere éi fast vekt når det andre bidraget er fritt i kvar gruppe.
theorem exactly : Determines p ↔ Pair p := by
  refine ⟨?_,enough p⟩
  intro h
  by_contra n
  obtain ⟨g,e⟩ := arbitrary p n (fun _ => 0) 0 (1/2)
  have f := h g _ (1/2) 0 (by norm_num [Set.mem_Icc]) (by norm_num [Set.mem_Icc]) e
  norm_num at f

--@ 5.272 | D | To bidrag som verkar gjennom same bilete, kan flyttast frå éin bidragsytar til ein annan utan at ei einaste føreseiing skiftar.
theorem attribution (a b k : ℝ) (f : S → ℝ) :
    data p f ((a+k)+(b-k)) = data p f (a+b) := by
  rw [show (a+k)+(b-k) = a+b by ring]

end Motive
end Formlaere
