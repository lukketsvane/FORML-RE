import Std

/-!
Ei prøve på kva ein kan slutte frå ei form. Skildringa kan gløyme
skilnader i kroppen. Det avgjerande er om det gløymde kan verke på svaret.
-/
set_option autoImplicit false
namespace Formlaere
namespace Form

variable {X Y Z I B P : Type}

def Through (seen : X → Y) (response : X → Z) : Prop :=
  ∃ read : Y → Z, ∀ x, read (seen x) = response x

def SameFibre (seen : X → Y) (response : X → Z) : Prop :=
  ∀ x y, seen x = seen y → response x = response y

--@ 1.2122 1.3221 7.32 | M | Eit eintydig svar kan lesast av målet nett når det er likt på kvar fiber. Det er føresett eit mogleg svar også utanfor biletet.
theorem through_iff [Nonempty Z] (seen : X → Y) (response : X → Z) :
    Through seen response ↔ SameFibre seen response := by
  classical
  constructor
  · rintro ⟨read, hr⟩ x y h
    rw [← hr x, ← hr y, h]
  · intro h
    have existsAnswer (y : Y) : ∃ z, ∀ x, seen x = y → response x = z := by
      by_cases hy : ∃ x, seen x = y
      · obtain ⟨w, hw⟩ := hy
        exact ⟨response w, fun x hx => h x w (hx.trans hw.symm)⟩
      · exact ⟨Classical.choice (inferInstance : Nonempty Z), fun x hx => (hy ⟨x, hx⟩).elim⟩
    exact ⟨fun y => (existsAnswer y).choose, fun x =>
      ((existsAnswer (seen x)).choose_spec x rfl).symm⟩

theorem no_reader {seen : X → Y} {response : X → Z} {x y : X}
    (hs : seen x = seen y) (hr : response x ≠ response y) :
    ¬ Through seen response := by
  rintro ⟨read, h⟩
  apply hr
  rw [← h x, ← h y, hs]

--@ 1.22311 1.3221 | M | Ei finare måling kan gjere alle dei skilja den grovare gjer. Her tyder finare at den grove målinga kan reknast ut frå den fine.
theorem refine {fine : X → Y} {coarse : X → Z} {question : X → I}
    (forget : Through fine coarse) (answer : Through coarse question) :
    Through fine question := by
  obtain ⟨f, hf⟩ := forget
  obtain ⟨g, hg⟩ := answer
  exact ⟨g ∘ f, fun x => by simp [hf x, hg x]⟩

--@ 1.2121 | M | Ei eintydig omnemning med venstreinvers bevarer og speglar likskap i det relasjonsmålet ein har valt.
theorem faithful_change {r : X → Y} {f : Y → Z} (g : Z → Y)
    (inv : ∀ y, g (f y) = y) (x y : X) :
    (f (r x) = f (r y)) ↔ r x = r y := by
  constructor
  · intro h
    simpa only [inv] using congrArg g h
  · exact congrArg f

--@ 1.012 1.021 | M | Eit skilje på to verdiar legg kvart ledd på nett éi av to sider.
theorem sides (mark : X → Bool) (x : X) :
    (mark x = true ∨ mark x = false) ∧ ¬ (mark x = true ∧ mark x = false) := by
  cases mark x <;> simp

--@ 1.11 | D | Same to ledd i ulik orden. Det usorterte innhaldet er likt, medan rekkjefølgja er ulik.
theorem order_matters {x y : X} (h : x ≠ y) :
    (∀ z, z ∈ [x,y] ↔ z ∈ [y,x]) ∧ ([x,y] ≠ [y,x]) := by
  constructor
  · intro z
    simp [Or.comm]
  · simp [h]

--@ 1.142 | M | Er eit alternativ tillate, og er ikkje noko anna tillate i heile utvalet, er valet eintydig.
theorem unique_if_no_alternative (allowed : X → Prop) (x : X)
    (hx : allowed x) (h : ¬ ∃ y, allowed y ∧ y ≠ x) :
    ∀ y, allowed y ↔ y = x := by
  classical
  intro y
  constructor
  · intro hy
    exact Classical.byContradiction fun ne => h ⟨y, hy, ne⟩
  · rintro rfl
    exact hx

def Entails (R : B → P → Prop) (p q : P) : Prop :=
  (∃ b, R b p) ∧ ∀ b, R b p → R b q

def Feasible (R : B → P → Prop) (p q : P) : Prop :=
  ∃ b, R b p ∧ ¬ R b q

--@ 3.003 | P | Med minst eitt høve til p er det umogleg å tillate p og utelukke q nett når kvart høve til p òg gjev høve til q.
theorem access_iff {R : B → P → Prop} {p q : P} (existsP : ∃ b, R b p) :
    Entails R p q ↔ ¬ Feasible R p q := by
  classical
  constructor
  · rintro ⟨_, h⟩ ⟨b, hp, hnq⟩
    exact hnq (h b hp)
  · intro h
    exact ⟨existsP, fun b hp => Classical.byContradiction (fun hn => h ⟨b,hp,hn⟩)⟩

--@ 1.2222 | P | Følgjer q av p, og r av q, så følgjer r av p. Å følgje av krev her at p er med i minst eitt tilfelle, og at q er med i kvart tilfelle der p er med.
theorem entails_trans {R : B → P → Prop} {p q r : P}
    (h : Entails R p q) (k : Entails R q r) : Entails R p r :=
  ⟨h.1, fun b hb => k.2 b (h.2 b hb)⟩

--@ 2.001 3.001 3.002 | P | Ei mengd kroppar kan kvar bere alle mønstera i ei mengd nett når kvart mønster kan berast av alle desse kroppane.
theorem turn_relation (R : B → P → Prop) (bodies : B → Prop) (patterns : P → Prop) :
    (∀ b, bodies b → ∀ p, patterns p → R b p) ↔
    (∀ p, patterns p → ∀ b, bodies b → R b p) :=
  ⟨fun h p hp b hb => h b hb p hp, fun h b hb p hp => h p hp b hb⟩

--@ 3.003 | D | To samband kan vere like i tre ruter og ulike i den fjerde. Tre treff tvingar ikkje det fjerde.
theorem fourth_corner :
    ∃ R S : Bool → Bool → Prop,
      (∀ b p, b = false ∨ p = false → R b p ∧ S b p) ∧
      R true true ∧ ¬ S true true :=
  ⟨fun _ _ => True, fun b p => b = false ∨ p = false,
    fun _ _ h => ⟨trivial, h⟩, trivial, by simp⟩

--@ 2.0011 3.003 | D | Ei fullstendig liste over mønstera som verkar no, kan passe både med og utan eit ubrukt høve.
theorem unused_is_undecided :
    ∃ active R S : Bool → Prop,
      (∀ p, active p → R p ∧ S p) ∧ active false ∧ ¬ active true ∧ R true ∧ ¬ S true :=
  ⟨fun p => p = false, fun _ => True, fun p => p = false,
    fun _ h => ⟨trivial, h⟩, rfl, by simp, trivial, by simp⟩

def Allows (R : B → P → Prop) (conditions : P → Prop) (b : B) :=
  ∀ p, conditions p → R b p

def Implied (R : B → P → Prop) (conditions : P → Prop) (q : P) :=
  ∀ b, Allows R conditions b → R b q

theorem closed (R : B → P → Prop) (C : P → Prop) :
    Implied R (Implied R C) = Implied R C := by
  funext q
  apply propext
  constructor
  · intro h b hb
    exact h b (fun p hp => hp b hb)
  · intro h b hb
    exact hb q h

--@ 1.2222 1.2223 2.002 | M | Ein kan oppfylle alle følgjer av ei samling krav utan å ha ført kvar av dei opp som eit eige krav.
theorem consequence_without_extra_choice (R : B → P → Prop) (C : P → Prop) (b : B) :
    Allows R C b ↔ Allows R (Implied R C) b := by
  constructor
  · exact fun hb _ hp => hp b hb
  · exact fun hb p hp => hb p (fun w hw => hw p hp)

end Form
end Formlaere
