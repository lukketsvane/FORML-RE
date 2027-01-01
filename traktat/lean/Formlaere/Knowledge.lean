import Std

/-! Eit steg har retning. Kvar veg er endeleg, og kan ha lengd null.
I det andre leddet av fila er det eit skilje mellom at eit kriterium er
oppfylt, at nokon har førestilt seg tilfellet, og at spørsmålet er avgjort. -/
set_option autoImplicit false
namespace Formlaere
namespace Access

variable {X : Type}
inductive Path (step : X → X → Prop) (s : X) : X → Prop
  | here : Path step s s
  | next {x y : X} : Path step s x → step x y → Path step s y

variable {R S : X → X → Prop} {x y z : X}

--@ 1.431 1.6102 | P | To endelege vegar som møtest, kan følgje etter kvarandre i den gjevne retninga.
theorem append (a : Path R x y) (b : Path R y z) : Path R x z := by
  induction b with
  | here => exact a
  | next _ step ih => exact .next ih step

--@ 1.223 1.621 | P | Når alle gamle steg vert ståande, vert kvar gammal veg ståande. Når stega står fast, står den endelege rekkjevidda fast.
theorem more_steps (inc : ∀ a b, R a b → S a b) (p : Path R x y) : Path S x y := by
  induction p with
  | here => exact .here
  | next _ step ih => exact .next ih (inc _ _ step)

--@ 1.4311 | P | På kvar veg frå utsida til innsida finst eit steg som kryssar grensa, med endane i same vegkjede.
theorem enter (inside : X → Prop) (p : Path R x y) (start : ¬ inside x) (finish : inside y) :
    ∃ a b, Path R x a ∧ ¬ inside a ∧ R a b ∧ inside b ∧ Path R b y := by
  classical
  induction p with
  | here => exact (start finish).elim
  | @next a b q h ih =>
    by_cases ha : inside a
    · obtain ⟨u,v,p1,hu,e,hv,p2⟩ := ih ha
      exact ⟨u, v, p1, hu, e, hv, .next p2 h⟩
    · exact ⟨a, b, q, ha, h, finish, .here⟩

--@ 1.4311 4.41 | D | To posisjonar i ein region kan nå kvarandre utan at ein kan nå nokon av dei frå startforma. Eitt nytt steg inn opnar båe.
theorem island :
    ∃ R S : Nat → Nat → Prop,
      Path R 1 2 ∧ Path R 2 1 ∧ ¬ Path R 0 2 ∧ Path S 0 2 ∧
        ∀ x y, S x y ↔ R x y ∨ (x = 0 ∧ y = 1) := by
  let R : Nat → Nat → Prop := fun x y => (x = 1 ∧ y = 2) ∨ (x = 2 ∧ y = 1)
  let S : Nat → Nat → Prop := fun x y => R x y ∨ (x = 0 ∧ y = 1)
  refine ⟨R, S, .next .here (.inl ⟨rfl,rfl⟩), .next .here (.inr ⟨rfl,rfl⟩), ?_,
    .next (.next .here (.inr ⟨rfl,rfl⟩)) (.inl (.inl ⟨rfl,rfl⟩)), fun _ _ => Iff.rfl⟩
  intro p
  obtain ⟨a,b,_,ha,h,_,_⟩ := enter (· ≠ 0) p (by simp) (by decide)
  have he : a = 0 := by simpa using ha
  simp [R, he] at h

--@ 1.422 | P | Eitt steg frå ein startposisjon gjev ein endeleg veg. Steget kan gå mellom vilkårlege ulike posisjonar.
theorem adjacent (h : R x y) : Path R x y :=
  .next .here h

--@ 1.4 1.41 1.42 1.43 | M | Ein posisjon er tillaten og ubusett nett når han korkje er forboden eller busett. Det opne er det som står att når dei to regionane er tekne bort.
theorem partition (occupied allowed : X → Prop) (p : X) :
    (allowed p ∧ ¬ occupied p) ↔ ¬ (¬ allowed p ∨ occupied p) := by
  classical
  simp

--@ 1.4 | D | Ein posisjon kan liggje i arkivet og vere forboden i dag. Han kan vere tillaten i går og forboden i dag.
theorem archive_not_permission :
    ∃ visited : Bool → Prop, ∃ allowed : Bool → Bool → Prop,
      visited true ∧ allowed false true ∧ ¬ allowed true true ∧ ¬ visited false ∧ allowed true false :=
  ⟨(· = true), fun t p => t = false ∨ p = false, rfl, .inl rfl, by simp, by simp, .inr rfl⟩

--@ 1.6101 | M | Ein regel definert på noverande form kan nyttast likt etter to ulike historier som endar i same form.
theorem same_end {H : Type} (state : H → X) (r : X → X → Prop)
    (h k : H) (eq : state h = state k) : ∀ z, r (state h) z ↔ r (state k) z := by
  rw [eq]
  intro z
  exact Iff.rfl

--@ 1.223 1.6102 | P | Når ein eigenskap gjeld startforma og vert halden ved lag av kvar regel, gjeld han heile språket.
theorem invariant (P : X → Prop) (start : P x)
    (keep : ∀ a b, P a → R a b → P b) (p : Path R x y) : P y := by
  induction p with
  | here => exact start
  | next _ step ih => exact keep _ _ ih step

--@ 1.6 1.631 | D | To steg kan gje ei form utanfor både eittstegsgrensa og mengda av førestilte former.
theorem two_steps :
    ∃ R : Nat → Nat → Prop, ∃ thought : Nat → Prop,
      thought 0 ∧ thought 1 ∧ ¬ thought 2 ∧ Path R 0 2 ∧ ¬ R 0 2 :=
  ⟨fun x y => y = x+1, (· < 2), by decide, by decide, by decide,
    .next (x := 1) (.next .here rfl) rfl, by decide⟩
end Access

namespace Knowledge
variable {W : Type}

/-- Eitt spørsmål på eitt tidspunkt. Ein verd er ei mogleg utfylling
av det undersøkjaren veit. 'aware' gjeld om spørsmålet er stilt. -/
structure View (W : Type) (actual : W) where
  aware : Prop
  live : W → Prop
  sound : live actual

variable {w : W}
def Yes (v : View W w) (g : W → Prop) := v.aware ∧ ∀ u, v.live u → g u
def No (v : View W w) (g : W → Prop) := v.aware ∧ ∀ u, v.live u → ¬ g u
def K (v : View W w) (g : W → Prop) := Yes v g ∨ No v g
def C (v : View W w) (g : W → Prop) := v.aware ∧ ¬ K v g
def U (v : View W w) := ¬ v.aware

--@ 1.501 | M | Når den faktiske verda er mellom dei opne utfyllingane, er kjende ja og kjende nei uforeinlege.
theorem consistent (v : View W w) (g : W → Prop) : ¬ (Yes v g ∧ No v g) :=
  fun h => h.2.2 w v.sound (h.1.2 w v.sound)

theorem known_yes (v : View W w) (g : W → Prop) : Yes v g ↔ K v g ∧ g w := by
  constructor
  · intro h
    exact ⟨.inl h, h.2 w v.sound⟩
  · rintro ⟨h | h, hg⟩
    · exact h
    · exact (h.2 w v.sound hg).elim

--@ 1.501 1.512 1.53 | P | K, C og U dekkjer alle tilfelle utan overlapping. Eit førestilt tilfelle kan aldri liggje i U.
theorem exhaustive (v : View W w) (g : W → Prop) :
    (K v g ∨ C v g ∨ U v) ∧ ¬ (K v g ∧ C v g) ∧ ¬ (U v ∧ (K v g ∨ C v g)) := by
  classical
  have seen : K v g → v.aware := fun h => Or.elim h (fun h => h.1) (fun h => h.1)
  refine ⟨?_, fun h => h.2.2 h.1, ?_⟩
  · by_cases a : v.aware
    · by_cases k : K v g
      · exact .inl k
      · exact .inr (.inl ⟨a, k⟩)
    · exact .inr (.inr a)
  · rintro ⟨u,h | h⟩
    · exact u (seen h)
    · exact u h.1

def before : View Bool true := ⟨False,fun _ => True,trivial⟩
def asked : View Bool true := ⟨True,fun _ => True,trivial⟩
def known : View Bool true := ⟨True,(· = true),rfl⟩
def good (w : Bool) := w = true

--@ 1.5 1.51 1.511 1.531 | D | Det same sanne utfallet kan vere utenkt, uavgjort eller kjent for tre ulike agentar. At kriteriet er oppfylt, er ikkje nok til at det er kjent.
theorem three_views :
    good true ∧ U before ∧ ¬ Yes before good ∧ C asked good ∧ Yes known good := by
  refine ⟨rfl, fun h => h, fun h => h.1, ⟨trivial, ?_⟩, trivial, fun _ h => h⟩
  rintro (h | h)
  · exact Bool.false_ne_true (h.2 false trivial)
  · exact h.2 true trivial rfl

--@ 1.5 1.522 | D | Held me agenten fast, kan det eine spørsmålet stå ope og det andre vere avgjort på dei same opplysningane.
theorem two_questions :
    C asked good ∧ Yes asked (fun _ => True) ∧ No asked (fun _ => False) :=
  ⟨three_views.2.2.2.1, ⟨trivial, fun _ _ => trivial⟩, trivial, fun _ _ h => h⟩

--@ 1.52 1.54 | P | Ei slutning som gjeld alle attståande utfyllingar, kan avgjere eit nytt spørsmål utan ny realisering.
theorem deduce {v : View W w} {f g : W → Prop} (hf : Yes v f)
    (imp : ∀ u, v.live u → f u → g u) : Yes v g :=
  ⟨hf.1, fun u hu => imp u hu (hf.2 u hu)⟩

--@ 1.54 | P | Så lenge spørsmålet står fast og ingen ny utfylling kjem til, går eit avgjort spørsmål ikkje attende til C.
theorem refine_known {v v' : View W w} (awake : v'.aware)
    (sub : ∀ u, v'.live u → v.live u) {g : W → Prop} (h : K v g) : ¬ C v' g := by
  intro c
  apply c.2
  rcases h with yes | no
  · exact .inl ⟨awake, fun u hu => yes.2 u (sub u hu)⟩
  · exact .inr ⟨awake, fun u hu => no.2 u (sub u hu)⟩

theorem subgroup {A : Type} (group small : A → Prop) (views : A → View W w)
    (g : W → Prop) (inc : ∀ a, small a → group a)
    (all : ∀ a, group a → K (views a) g) : ∀ a, small a → K (views a) g :=
  fun a h => all a (inc a h)

--@ 1.53 | D | Det kan vere kjent at eitt av to svar er rett, utan at noko av dei er kjent som det rette.
theorem exists_without_witness :
    Yes asked (fun u => ∃ a : Bool, a = u) ∧
    ¬ ∃ a : Bool, Yes asked (fun u => a = u) := by
  refine ⟨⟨trivial, fun u _ => ⟨u, rfl⟩⟩, ?_⟩
  rintro ⟨a,ha⟩
  exact Bool.false_ne_true ((ha.2 false trivial).symm.trans (ha.2 true trivial))

end Knowledge
end Formlaere
