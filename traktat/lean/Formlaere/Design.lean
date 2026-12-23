import Std

/-!
Ei avgrensa prøve av 6.8 med to former. Dei to innspela til politikken
er biletet av kva form som er best for mottakaren, og kva form som løner
seg for den som vel. Dei kan endrast kvar for seg. Ei tilbakemelding
kan endre begge. Her prøver me det reine tilfellet der politikken
alltid følgjer det fyrste innspelet når dei to skil lag. Dette er
eit strengare krav enn å gje den andre noko vekt.
-/
set_option autoImplicit false
namespace Formlaere
namespace Design

structure Work where
  result : Bool → Bool
  policy : Bool → Bool → Bool
  report : Bool → Bool
  reward : Bool → Bool

def later (w : Work) (r : Bool) := w.policy (w.report r) (w.reward r)
def effect (w : Work) := w.result false ≠ w.result true
def follows (w : Work) := ∀ b a, w.policy b a = b
def canRevise (w : Work) := ∀ r, later w r = r
def full (w : Work) := effect w ∧ follows w ∧ canRevise w

def heed : Work := ⟨id,fun b _ => b,id,id⟩
def use : Work := ⟨id,fun _ a => a,id,id⟩
def fixed : Work := ⟨id,fun b _ => b,fun _ => false,id⟩
def stuck : Work := ⟨fun _ => false,fun b _ => b,id,id⟩

--@ 5.271 5.272 5.273 6.8 6.81 6.83 7.22 | D | To politikkar følgjer kvart einaste svar og gjev like utfall når interessene fell saman. Held me den eigne vinsten fast og endrar biletet av det den andre treng, kan me skilje dei.
theorem coincident :
    full heed ∧ ¬ follows use ∧
    (∀ r, later heed r = later use r ∧ heed.result (later heed r) = use.result (later use r)) ∧
    (∀ b a, b ≠ a → heed.policy b a ≠ use.policy b a) :=
  ⟨⟨Bool.false_ne_true,fun _ _ => rfl,fun _ => rfl⟩,
    fun h => Bool.false_ne_true (h true false),fun _ => ⟨rfl,rfl⟩,fun _ _ h => h⟩

--@ 6.8 6.8002 6.801 6.81 6.84 7.012 | D | Verknad, det å følgje biletet av mottakaren og det å kunne endre avgjerda etter svaret kan kvar for seg mangle når dei to andre er til stades.
theorem independent :
    (¬ effect stuck ∧ follows stuck ∧ canRevise stuck) ∧
    (effect use ∧ ¬ follows use ∧ canRevise use) ∧
    (effect fixed ∧ follows fixed ∧ ¬ canRevise fixed) :=
  ⟨⟨fun h => h rfl,fun _ _ => rfl,fun _ => rfl⟩,
    ⟨Bool.false_ne_true,coincident.2.1,fun _ => rfl⟩,
    ⟨Bool.false_ne_true,fun _ _ => rfl,fun h => Bool.false_ne_true (h true)⟩⟩

--@ 5.274 6.801 6.84 6.85 | D | Eit arbeid kan følgje biletet og ta imot retting, men likevel slå feil fyrste gongen. Med ei fastlåst melding kan same feil bli verande.
theorem correction :
    full heed ∧ heed.result (heed.policy false false) ≠ true ∧
      heed.result (later heed true) = true ∧ fixed.result (later fixed true) ≠ true :=
  ⟨coincident.1,Bool.false_ne_true,rfl,Bool.false_ne_true⟩

--@ 6.801 6.86 7.2 | D | Den same forma verkar på to mottakarar. Tilbakemeldinga frå berre den eine kan flytte den neste avgjerda, også når begge har vore råka.
theorem two_people :
    ∃ choice : Bool → Bool → Bool, ∃ left right : Bool → Bool,
      left false ≠ left true ∧ right false ≠ right true ∧
      (∀ a b c, choice a b = choice a c) ∧
      (∀ b, choice false b ≠ choice true b) :=
  ⟨fun a _ => a,id,Bool.not,Bool.false_ne_true,Ne.symm Bool.false_ne_true,
    fun _ _ _ => rfl,fun _ => Bool.false_ne_true⟩

variable {R A O : Type}

--@ 6.8002 6.862 7.24 | M | Dersom eit seinare svar skal kunne gjere ein skilnad for utfallet gjennom ei handling, må minst to ulike handlingar framleis vere tilgjengelege. Det må vere råd å få ulike utfall med dei.
theorem still_open {answer : R → A} {build : A → O} {allowed : A → Prop}
    (can : ∀ r, allowed (answer r))
    (different : ∃ r s, build (answer r) ≠ build (answer s)) :
    ∃ a b, allowed a ∧ allowed b ∧ a ≠ b ∧ build a ≠ build b := by
  obtain ⟨r,s,e⟩ := different
  exact ⟨_,_,can r,can s,fun h => e (congrArg build h),e⟩

def bell (line : Bool) : Option Bool → Bool
  | none => false
  | some bad => line && bad

--@ 5.142 5.143 7.201 | D | Eit oppfylt krav, eit brot på sambandet og fråvær av den som skulle ha svart, kan alle gje same stille signal. Eit faktisk avvik med ope samband gjev eit anna svar.
theorem silence :
    bell true (some false) = bell false (some true) ∧
    bell true (some false) = bell true none ∧
    bell true (some false) ≠ bell true (some true) :=
  ⟨rfl,rfl,Bool.false_ne_true⟩

--@ 5.703 6.861 6.862 7.011 7.012 | D | Ei avgjerd kan både gjere den andre til deltakar og la deltakinga hans få verknad på forma. Før avgjerda finst det i dette dømet ingen slik deltakar.
theorem new_voice :
    ∃ state : Bool → Bool → Option Bool,
      (∀ r, state false r = none) ∧
      (∀ r, state true r = some r) ∧ state true false ≠ state true true :=
  ⟨fun make r => if make then some r else none,fun _ => rfl,
    fun _ => rfl,fun h => Bool.false_ne_true (Option.some.inj h)⟩

--@ 5.223 6.641 6.86 7 7.012 | D | Det einaste som tel for valet kan vere uoppnåeleg, men likevel styre valet. Eit anna omsyn, som kunne ha vore halde, får ingen vekt og vert brote ved nett dette valet.
theorem opposite :
    ∃ aim outside : Bool → Nat, aim false < aim true ∧
      (∀ x, 0 < aim x) ∧ outside true = 0 ∧ 0 < outside false :=
  ⟨fun x => if x then 2 else 1,fun x => if x then 0 else 1,
    by decide,fun x => by cases x <;> decide,rfl,by decide⟩

--@ 7.02 7.03 7.12 | D | Eit aktivt svar, ein verknad gjennom eit anna omsyn, eit fast utfall og eit samanfall som avheng av steget kan vere like i grunnstillinga. Eigne endringar i avvik, det andre omsynet og steget skil alle fire parvis.
theorem four :
    ∃ result : Nat → Bool → Bool → Bool → Bool,
      (∀ k, result k false false false = false) ∧
      ∀ i j : Nat, i < j → j < 4 → ∃ a b c, result i a b c ≠ result j a b c := by
  refine ⟨fun k a b c => if k = 0 then a else if k = 1 then b else if k = 2 then false else c,
    fun k => by simp,?_⟩
  intro i j h lt
  have n : i = 0 ∨ i = 1 ∨ i = 2 := by omega
  have m : j = 1 ∨ j = 2 ∨ j = 3 := by omega
  rcases n with rfl | rfl | rfl <;> rcases m with rfl | rfl | rfl <;>
    first | omega | decide

end Design
end Formlaere
