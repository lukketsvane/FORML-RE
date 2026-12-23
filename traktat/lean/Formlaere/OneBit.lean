import Formlaere.Opening
import Formlaere.Partition

/-! Eitt krav gjeld om gongen. Berre sendaren kjenner kravet.
Mottakaren har eitt grep. Alle tre flyttingane i 5.21011 er opne.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace OneBit
open Agent Message Opening
inductive Goal | left | width | right deriving DecidableEq

def fitsOne (a l w r : ℝ) (g : Goal) (z : ℝ × ℝ) :=
  0 ≤ z.1 ∧ z.1 ≤ z.2 ∧ z.2 ≤ a ∧
  match g with
  | .left => |z.1| ≤ l
  | .width => |z.2-z.1| ≤ w
  | .right => |a-z.2| ≤ r

def ask (q g : Goal) := decide (g = q)
def move (a : ℝ) : Goal → Bool → ℝ × ℝ
  | .left, true => (0,0)
  | .left, false => (a,a)
  | .width, true => (0,0)
  | .width, false => (0,a)
  | .right, true => (a,a)
  | .right, false => (0,0)

variable {a l w r : ℝ}

--@ 5.21011 6.1233 | P | Kva krav me enn spør om, er eitt ja eller nei nok. Det gjeld alle ikkje-negative toleransar og kvar flytting mot høgre.
theorem one_question (ha : 0 ≤ a) (hl : 0 ≤ l) (hw : 0 ≤ w) (hr : 0 ≤ r) (q : Goal) :
    Control (ask q) (fitsOne a l w r) := by
  refine ⟨move a q,?_⟩
  intro g
  cases g <;> cases q <;> simp [ask,move,fitsOne,ha,hl,hw,hr]

--@ 5.2101 5.21012 5.210131 6.1233 6.1234 | P | Behovet for ei melding fell bort nett når summen av dei tre toleransane når den kravde flyttinga.
theorem threshold (ha : 0 ≤ a) (hl : 0 ≤ l) (hw : 0 ≤ w) (hr : 0 ≤ r) :
    Repertoire (fitsOne a l w r) Unit ↔ a ≤ l+w+r := by
  rw [silent,← tolerances ha hl hw hr]
  constructor
  · rintro ⟨⟨u,v⟩,h⟩
    exact ⟨u,v,(h .left).1,(h .left).2.1,(h .left).2.2.1,(h .left).2.2.2,
      (h .width).2.2.2,(h .right).2.2.2⟩
  · rintro ⟨u,v,hu,hv,ha',hl',hw',hr'⟩
    refine ⟨(u,v),fun g => ⟨hu,hv,ha',?_⟩⟩
    cases g
    · exact hl'
    · exact hw'
    · exact hr'

--@ 5.21013 6.1233 6.1234 | P | For kvart par av krav finst ei ja-eller-nei-melding som lèt paret gå i eitt og likevel løyser oppgåva for alle tre krava.
theorem any_pair (ha : 0 ≤ a) (hl : 0 ≤ l) (hw : 0 ≤ w) (hr : 0 ≤ r) (i j : Goal) :
    ∃ q, Control (ask q) (fitsOne a l w r) ∧ ask q i = ask q j := by
  have third : ∃ q, ask q i = ask q j := by
    cases i <;> cases j <;> first | exact ⟨.width,by decide⟩ | exact ⟨.left,by decide⟩ | exact ⟨.right,by decide⟩
  obtain ⟨q,h⟩ := third
  exact ⟨q,one_question ha hl hw hr q,h⟩

--@ 6.1233 6.1234 6.1237 | P | Det finst ei grovaste tilstrekkeleg melding for desse tre krava nett når ingen skilnad er nødvendig.
theorem least_iff (ha : 0 ≤ a) (hl : 0 ≤ l) (hw : 0 ≤ w) (hr : 0 ≤ r) :
    (∃ (V : Type) (g : Goal → V), Least (fitsOne a l w r) g) ↔ a ≤ l+w+r := by
  rw [← threshold ha hl hw hr]
  constructor
  · rintro ⟨V,g,h⟩
    have same (i j : Goal) : g i = g j := by
      obtain ⟨q,c,e⟩ := any_pair ha hl hw hr i j
      exact h.2 _ c _ _ e
    obtain ⟨act,hact⟩ := h.1
    exact silent.mpr ⟨act (g .width), fun i => by rw [← same i .width];exact hact i⟩
  · rintro ⟨f,h⟩
    exact ⟨Unit,f,h,fun _ _ _ _ _ => Subsingleton.elim _ _⟩

--@ 5.210132 6.1233 6.1234 | P | Ved flytting tre og like toleransar er éi eining den nøyaktige grensa. Ved grensa er det berre eitt grep som kan ta plassen til meldinga.
theorem opening (e : ℝ) (he : 0 ≤ e) :
    (Repertoire (fitsOne 3 e e e) Unit ↔ 1 ≤ e) ∧
    (∀ q, Control (ask q) (fitsOne 3 e e e)) ∧
    (∀ z, (∀ g, fitsOne 3 1 1 1 g z) ↔ z = (1,2)) := by
  refine ⟨?_,one_question (by norm_num) he he he,?_⟩
  · rw [threshold (by norm_num) he he he]
    constructor <;> intro h <;> linarith
  · rintro ⟨u,v⟩
    constructor
    · intro h
      obtain ⟨hu,hv⟩ := (three.2.1 u v).mp
        ⟨(h .left).2.2.2,(h .width).2.2.2,(h .right).2.2.2⟩
      exact Prod.ext hu hv
    · intro hz
      rw [hz]
      intro g
      cases g <;> norm_num [fitsOne]

end OneBit
end Formlaere
