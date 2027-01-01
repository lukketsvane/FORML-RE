import Mathlib.Data.Real.Basic
import Mathlib.Data.Real.Archimedean
import Mathlib.Tactic.Linarith

/-!
Skilnader med toleransar. Ei line frå x til y krev at f y - f x ligg
mellom d-r og d+r. To krav til same par får godt vere ulike. Motsett
leseretning skifter forteiknet til d, og held r fast.

Det vanlege vilkåret for differanseulikskapar er fråvær av negative
krinsar. Her fører me skilnaden og toleransen kvar for seg. Kvar lukka
vandring får si eiga prøve. Provet nyttar eit infimum, så me treng
ikkje føresetje at grafen er endeleg eller at ein kortaste veg finst.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Cycle

variable {V : Type}
abbrev Net (V : Type) := V → V → ℝ → ℝ → Prop

def BothWays (R : Net V) := ∀ ⦃x y d r⦄, R x y d r → R y x (-d) r
def Fits (R : Net V) (f : V → ℝ) :=
  ∀ ⦃x y d r⦄, R x y d r → |(f y - f x) - d| ≤ r

inductive Walk (R : Net V) (x : V) : V → ℝ → ℝ → Prop
  | stay : Walk R x x 0 0
  | add {y z : V} {d r e s : ℝ} :
    Walk R x y d r → R y z e s → Walk R x z (d+e) (r+s)

def Test (R : Net V) := ∀ ⦃x d r⦄, Walk R x x d r → |d| ≤ r
def Joined (R : Net V) (x y : V) := ∃ d r, Walk R x y d r
def Costs (R : Net V) (x y : V) : Set ℝ :=
  {u | ∃ d r, Walk R x y d r ∧ d+r = u}

variable {R : Net V} {x y z : V} {d r e s : ℝ} {f g : V → ℝ}

theorem one (h : R x y d r) : Walk R x y d r := by
  simpa only [zero_add] using Walk.add Walk.stay h

theorem append (a : Walk R x y d r) (b : Walk R y z e s) :
    Walk R x z (d+e) (r+s) := by
  induction b with
  | stay => simpa only [add_zero] using a
  | add _ h ih => simpa only [add_assoc] using Walk.add ih h

theorem reverse (sym : BothWays R) (a : Walk R x y d r) :
    Walk R y x (-d) r := by
  induction a with
  | stay => rw [neg_zero]; exact .stay
  | @add a b t u v w _ h ih =>
    have q := append (one (sym h)) ih
    rw [show -(t+v) = -v + -t by linarith,add_comm u w]
    exact q

--@ 6.615 6.6152 6.6153 6.616 | P | Kvar veg gjev eit intervall for den samla skilnaden. Radiusen er summen av toleransane.
theorem along (fit : Fits R f) (p : Walk R x y d r) :
    |(f y - f x) - d| ≤ r := by
  induction p with
  | stay => simp
  | add _ h ih =>
    rw [abs_le] at ih ⊢
    obtain ⟨hl,hu⟩ := abs_le.mp (fit h)
    constructor <;> linarith

--@ 6.615 6.6152 | P | Eit brot på éin lukka veg utelukkar kvar sams tildeling av verdiar innanfor toleransane.
theorem necessary (h : Fits R f) : Test R := by
  intro u a b p
  simpa using along h p

theorem symmetric (sym : BothWays R) (h : Joined R x y) : Joined R y x := by
  obtain ⟨d,r,w⟩ := h
  exact ⟨-d,r,reverse sym w⟩

theorem transitive (a : Joined R x y) (b : Joined R y z) : Joined R x z := by
  obtain ⟨d,r,p⟩ := a
  obtain ⟨e,s,q⟩ := b
  exact ⟨d+e,r+s,append p q⟩

def components (sym : BothWays R) : Setoid V where
  r := Joined R
  iseqv := ⟨fun _ => ⟨0,0,.stay⟩,fun h => symmetric sym h,fun a b => transitive a b⟩

/-- Vel eit felles nullpunkt i kvar samanhengande del. -/
def root (sym : BothWays R) (x : V) : V := (Quotient.mk (components sym) x).out

theorem root_connected (sym : BothWays R) (x : V) : Joined R (root sym x) x :=
  @Quotient.exact _ (components sym) _ _ (Quotient.out_eq _)

theorem root_same (sym : BothWays R) (h : Joined R x y) : root sym x = root sym y :=
  congrArg Quotient.out (@Quotient.sound _ (components sym) x y h)

theorem populated (h : Joined R x y) : (Costs R x y).Nonempty := by
  obtain ⟨d,r,w⟩ := h
  exact ⟨d+r,d,r,w,rfl⟩

theorem bounded (sym : BothWays R) (test : Test R) (h : Joined R x y) :
    BddBelow (Costs R x y) := by
  obtain ⟨e,s,back⟩ := symmetric sym h
  refine ⟨-(e+s), ?_⟩
  rintro _ ⟨d,r,p,rfl⟩
  linarith [(abs_le.mp (test (append p back))).1]

def dist (R : Net V) (x y : V) := sInf (Costs R x y)

theorem triangle (sym : BothWays R) (test : Test R)
    (connected : Joined R x y) (edge : R y z d r) :
    dist R x z - (d+r) ≤ dist R x y := by
  refine le_csInf (populated connected) ?_
  rintro _ ⟨e,s,p,rfl⟩
  have q := Walk.add p edge
  have k : dist R x z ≤ (e+d)+(s+r) :=
    csInf_le (bounded sym test ⟨_,_,q⟩) ⟨_,_,q,rfl⟩
  linarith

--@ 6.615 6.6152 6.6153 | P | Frå eit fast utgangspunkt i kvar del gjev infimum av øvre grenser ei vurdering som møter alle intervalla samtidig.
theorem build (sym : BothWays R) (test : Test R)
    (base : V → V) (h : ∀ a, Joined R (base a) a)
    (eq : ∀ ⦃a b⦄, Joined R a b → base a = base b) :
    Fits R (fun a => dist R (base a) a) := by
  intro a b d r edge
  have same := eq (show Joined R a b from ⟨_,_,one edge⟩)
  have fwd := triangle sym test (h a) edge
  have back := triangle sym test (h b) (sym edge)
  dsimp only
  rw [← same] at back ⊢
  rw [abs_le]
  constructor <;> linarith

--@ 6.615 6.6152 6.6153 | P | Ei sams vurdering finst nett når absoluttverdien av summen rundt kvar lukka vandring er høgst summen av toleransane. For null toleranse må kvar sum vere null.
theorem iff_cycles (sym : BothWays R) : (∃ f, Fits R f) ↔ Test R := by
  constructor
  · rintro ⟨f,fit⟩
    exact necessary fit
  · intro test
    exact ⟨_,build sym test (root sym) (root_connected sym) (fun _ _ h => root_same sym h)⟩

--@ 6.615 6.616 6.643 6.64302 | P | Når toleransen på vegen er null, er skilnaden tvinga. To vurderingar har då same avstand mellom verdiane sine ved båe endar.
theorem exact_path (a : Fits R f) (b : Fits R g) (p : Walk R x y d 0) :
    f y - f x = d ∧ g y - f y = g x - f x := by
  have h := abs_le.mp (along a p)
  have k := abs_le.mp (along b p)
  constructor <;> linarith

--@ 6.615 6.6152 6.6153 | P | I ein tillaten krins er infimum for å kome tilbake null, sidan ein kan stå i ro.
theorem dist_self (test : Test R) (a : V) : dist R a a = 0 := by
  have b : ∀ u ∈ Costs R a a, 0 ≤ u := by
    rintro u ⟨d,r,h,rfl⟩
    linarith [(abs_le.mp (test h)).1]
  apply le_antisymm
  · exact csInf_le ⟨0,b⟩ ⟨0,0,.stay,add_zero _⟩
  · exact le_csInf (populated (show Joined R a a from ⟨0,0,.stay⟩)) b

--@ 6.6153 | P | Den trongaste øvre grensa ein kan få ved å leggje saman grenser langs vegar, gjeld kvar mogleg vurdering.
theorem upper (h : Joined R x y) (fit : Fits R f) : f y - f x ≤ dist R x y := by
  refine le_csInf (populated h) ?_
  rintro _ ⟨d,r,p,rfl⟩
  linarith [(abs_le.mp (along fit p)).2]

--@ 6.6153 | P | Grensa er skarp. Ei sams vurdering kan nå henne, også om ingen einskild veg gjev det trongaste intervallet.
theorem sharp (sym : BothWays R) (test : Test R) (h : Joined R x y) :
    ∃ f, Fits R f ∧ f y - f x = dist R x y := by
  classical
  let base : V → V := fun a => if Joined R x a then x else root sym a
  have atBase (a : V) : Joined R (base a) a := by
    dsimp [base]
    split
    · assumption
    · exact root_connected sym a
  have equal : ∀ ⦃a b⦄, Joined R a b → base a = base b := by
    intro a b hab
    have e : Joined R x a ↔ Joined R x b :=
      ⟨fun k => transitive k hab,fun k => transitive k (symmetric sym hab)⟩
    simp only [base,e,root_same sym hab]
  refine ⟨_,build sym test base atBase equal,?_⟩
  have xx : Joined R x x := ⟨0,0,.stay⟩
  simp [base,h,xx,dist_self test]

--@ 6.615 6.6152 6.6153 | P | Fråværet av ei sams vurdering gjev ein endeleg lukka veg som vitne, også for uendelege nett.
theorem witness (sym : BothWays R) (bad : ¬ ∃ f, Fits R f) :
    ∃ a d r, Walk R a a d r ∧ r < |d| := by
  classical
  exact Classical.byContradiction fun none =>
    bad ((iff_cycles sym).2 fun a d r p => le_of_not_gt fun h => none ⟨a,d,r,p,h⟩)

end Cycle
end Formlaere
