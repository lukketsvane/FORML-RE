import Std

/-! Eit krav kan gje rom for fleire svar. Det er då snittet av
svara som avgjer om ein politikk finst. Ingen medvitspåstand er føresett. -/
set_option autoImplicit false
namespace Formlaere
namespace Agent

variable {K P D T O A X : Type}

def Works (available : P → Prop) (meets : P → K → D → T → Prop)
    (needs : K → Prop) (disturb : D → Prop) (times : T → Prop) : Prop :=
  ∃ p, available p ∧ ∀ k, needs k → ∀ d, disturb d → ∀ t, times t → meets p k d t

def Single (available : P → Prop) (meets : P → K → D → T → Prop) (k : K)
    (disturb : D → Prop) (times : T → Prop) :=
  ∃ p, available p ∧ ∀ d, disturb d → ∀ t, times t → meets p k d t

variable {available : P → Prop} {meets : P → K → D → T → Prop}
  {needs : K → Prop} {disturb : D → Prop} {times : T → Prop}

--@ 5.21 5.2101 | P | Kvar del av ei samling ein politikk held, kan haldast av den same politikken, også under færre forstyrringar og i kortare tid.
theorem restrict (h : Works available meets needs disturb times)
    {ks : K → Prop} {ds : D → Prop} {ts : T → Prop}
    (hk : ∀ k, ks k → needs k) (hd : ∀ d, ds d → disturb d) (ht : ∀ t, ts t → times t) :
    Works available meets ks ds ts := by
  obtain ⟨p,hp,w⟩ := h
  exact ⟨p,hp,fun k k' d d' t t' => w k (hk k k') d (hd d d') t (ht t t')⟩

--@ 5.113 5.21 | P | Eit omsyn i ei samling som kan haldast, kan òg haldast åleine.
theorem each (h : Works available meets needs disturb times) (k : K) (hk : needs k) :
    Single available meets k disturb times := by
  obtain ⟨p,hp,w⟩ := h
  exact ⟨p,hp,w k hk⟩

--@ 2.122 2.1221 5.2101 | D | To politikkar kan halde kvart sitt omsyn utan at nokon av dei kan halde begge.
theorem individual_not_joint :
    ∃ r : Bool → Bool → Unit → Unit → Prop,
      (∀ k, Single (fun _ => True) r k (fun _ => True) (fun _ => True)) ∧
      ¬ Works (fun _ => True) r (fun _ => True) (fun _ => True) (fun _ => True) := by
  refine ⟨fun p k _ _ => p = k, fun k => ⟨k, trivial, fun _ _ _ _ => rfl⟩, ?_⟩
  rintro ⟨p,_,h⟩
  have a : p = false := h false trivial () trivial () trivial
  have b : p = true := h true trivial () trivial () trivial
  exact Bool.false_ne_true (a.symm.trans b)

--@ 5.21 5.2102 | P | Når kvar vellukka politikk er utilgjengeleg, fell omsynet utanfor kapasiteten.
theorem unavailable (k : K)
    (none : ∀ p, (∀ d, disturb d → ∀ t, times t → meets p k d t) → ¬ available p) :
    ¬ Single available meets k disturb times := by
  rintro ⟨p,hp,h⟩
  exact none p h hp

--@ 2.122 2.1221 5.21 | P | Når ingen tilgjengeleg politikk held alt, kan ein peike på eit brot for kvar slik politikk.
theorem missed (h : ¬ Works available meets needs disturb times) (p : P) (hp : available p) :
    ∃ k, needs k ∧ ∃ d, disturb d ∧ ∃ t, times t ∧ ¬ meets p k d t := by
  classical
  exact Classical.byContradiction fun no =>
    h ⟨p,hp,fun k hk d hd t ht => Classical.byContradiction
      fun hm => no ⟨k,hk,d,hd,t,ht,hm⟩⟩

/-- Éi avgjerd. 'seen' omfattar alt politikken kan lese i augneblinken. -/
def Control (seen : D → O) (ok : D → A → Prop) :=
  ∃ policy : O → A, ∀ d, ok d (policy (seen d))

--@ 1.3221 5.152 5.21 | P | I ei avgjerd finst ein politikk nett når kvar samling av forstyrringar som ser like ut, har minst eitt sams brukande svar.
theorem common_action (seen : D → O) (ok : D → A → Prop) :
    Control seen ok ↔ ∀ o, ∃ a, ∀ d, seen d = o → ok d a := by
  constructor
  · rintro ⟨p,h⟩ o
    exact ⟨p o, fun d eq => eq ▸ h d⟩
  · intro h
    exact ⟨fun o => (h o).choose, fun d => (h (seen d)).choose_spec d rfl⟩

--@ 5.1133 5.21 | P | Eit skilje er naudsynt når to forstyrringar krev uforeinlege svar og politikken må verke ved begge.
theorem need_signal {seen : D → O} {ok : D → A → Prop} {x y : D}
    (control : Control seen ok) (incompat : ∀ a, ok x a → ¬ ok y a) : seen x ≠ seen y := by
  rintro eq
  obtain ⟨a,h⟩ := (common_action _ _).1 control (seen y)
  exact incompat a (h x eq) (h y rfl)

--@ 5.21 5.2101 | D | For kvar forstyrring kan det finnast ei berging sjølv om ingen politikk på dei tilgjengelege signala bergar alle.
theorem each_disturbance :
    (∀ d : Bool, ∃ a : Bool, a = d) ∧ ¬ Control (fun _ : Bool => ()) (fun d a => a = d) := by
  refine ⟨fun d => ⟨d,rfl⟩, ?_⟩
  rintro ⟨p,h⟩
  exact Bool.false_ne_true ((h false).symm.trans (h true))

--@ 5.2101 | D | Sjølv om kvart par av tre krav har eit svar, kan det mangle eit svar på alle tre.
theorem all_pairs :
    ∃ r : Fin 3 → Fin 3 → Prop,
      (∀ i j, ∃ a, r i a ∧ r j a) ∧ ¬ ∃ a, ∀ i, r i a := by
  refine ⟨fun i a => i ≠ a, ?_, ?_⟩
  · intro i j
    by_cases h : i ≠ 0 ∧ j ≠ 0
    · exact ⟨0,h⟩
    by_cases g : i ≠ 1 ∧ j ≠ 1
    · exact ⟨1,g⟩
    exact ⟨2,by omega⟩
  · rintro ⟨a,h⟩
    exact h a rfl

--@ 5.113 5.1133 | D | Ein kan halde noko med eit sams svar utan å kunne føreseie forstyrringa. Ein kan òg kjenne henne fullt ut og mangle ei verkande handling.
theorem predict_and_hold :
    (Control (fun _ : Bool => ()) (fun _ a => a = true) ∧
      ¬ Control (fun _ : Bool => ()) (fun d a => a = d)) ∧
    (Control (fun d : Bool => d) (fun d a => a = d) ∧
      ¬ Control (fun d : Bool => d) (fun d (_ : Unit) => d = false)) := by
  refine ⟨⟨⟨fun _ => true, fun _ => rfl⟩,each_disturbance.2⟩,
    ⟨id,fun _ => rfl⟩,?_⟩
  rintro ⟨p,h⟩
  exact (Ne.symm Bool.false_ne_true) (h true)

--@ 5.1131 5.1133 | D | Ein fast politikk på eitt bit kan halde ved lag eit mål i alle endelege tidsrom. Det same minnet kan gje ein annan politikk som sviktar med ein gong.
theorem one_bit :
    ∃ p q : Bool → Bool, (∀ d : Nat → Bool, ∀ t, p (d t) = d t) ∧
      ∃ d : Nat → Bool, q (d 0) ≠ d 0 :=
  ⟨id,fun _ => false, fun _ _ => rfl, fun _ => true, Bool.false_ne_true⟩

--@ 5.112 5.152 | D | To reglar gjev same rørsle når signalet svarar til tilstanden. Endrar ein signalet åleine, vert svara ulike.
theorem feedback_test :
    ∃ controller linkage : Bool → Bool → Bool,
      (∀ x, controller x x = linkage x x) ∧
      (∀ x r, r ≠ x → controller x r ≠ linkage x r) ∧
      (∀ x y r, controller x r = controller y r) ∧
      (∀ x r q, linkage x r = linkage x q) :=
  ⟨fun _ r => r, fun x _ => x, fun _ => rfl, fun _ _ h => h, fun _ _ _ => rfl, fun _ _ _ => rfl⟩

--@ 5.142 5.143 | D | Eit stille signal er foreinleg både med oppfylt mål og med broten måling.
theorem quiet :
    ∃ signal : Bool → Bool → Bool, signal false true = signal true false ∧
      signal true true ≠ signal false true :=
  ⟨fun offTarget measuring => offTarget && measuring, rfl, (Ne.symm Bool.false_ne_true)⟩

--@ 5.74 | D | To ulike agentar kan ha same regel. Eit utfall kan gje ein ny agent retten til neste steg.
theorem new_agent :
    ∃ canAct : List Bool → Bool → Prop, ∃ rule : Bool → Bool → Bool,
      canAct [] false ∧ ¬ canAct [] true ∧ canAct [true] true ∧
      canAct [true] ≠ canAct [] ∧ rule true = rule false := by
  refine ⟨fun h a => a = false ∨ a ∈ h, fun _ x => x, .inl rfl, by simp, .inr (by simp), ?_, rfl⟩
  intro e
  have hx := congrFun e true
  simp at hx

end Agent
end Formlaere
