import Formlaere.Choice

/-! Eit feilband er ei kjend grense for feilen i ei avlesing av eit
sannsyn. Det er strengt skilt frå eit endeleg tal på val. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Reading

variable {low high a b ε x y : ℝ} {free shared : ℝ → Prop}

def Possible (ε : ℝ) (x r : ℝ) := |r-x| ≤ ε
def Apart (ε : ℝ) (x y : ℝ) := ¬ ∃ r, Possible ε x r ∧ Possible ε y r

--@ 6.631 7.3214 | P | Kvar sams avlesing er utelukka nett når avstanden er strengt større enn to gongar feilgrensa. Elles duger midtpunktet.
theorem exact_threshold (x y ε : ℝ) : Apart ε x y ↔ 2*ε < |x-y| := by
  constructor
  · intro h
    by_contra! e
    rw [abs_le] at e
    exact h ⟨(x+y)/2,abs_le.mpr ⟨by linarith, by linarith⟩,
      abs_le.mpr ⟨by linarith, by linarith⟩⟩
  · rintro h ⟨r,hx,hy⟩
    obtain ⟨l,r'⟩ := abs_le.mp hx
    obtain ⟨k,s⟩ := abs_le.mp hy
    exact (not_le_of_gt h) (abs_le.mpr ⟨by linarith,by linarith⟩)

theorem ordered (e : 0 ≤ ε) : (x < y ∧ Apart ε x y) ↔ x+2*ε < y := by
  rw [exact_threshold]
  constructor
  · rintro ⟨l,r⟩
    rw [abs_of_neg (sub_neg.mpr l)] at r
    linarith
  · intro h
    refine ⟨by linarith,?_⟩
    rw [abs_of_neg (by linarith : x-y < 0)]
    linarith

--@ 7.3213 7.3214 | P | Eit avlese tal kan sameinast med eit lukka intervall nett når talet ligg i intervallet utvida med éi feilgrense på kvar side.
theorem report (e : 0 ≤ ε) (le : low ≤ high) (r : ℝ) :
    (∃ z, (low ≤ z ∧ z ≤ high) ∧ Possible ε z r) ↔
      low-ε ≤ r ∧ r ≤ high+ε := by
  constructor
  · rintro ⟨z,⟨l,h⟩,ok⟩
    rw [Possible,abs_le] at ok
    constructor <;> linarith
  · rintro ⟨l,h⟩
    rcases lt_or_ge r low with h'|h'
    · exact ⟨low,⟨le_rfl,le⟩,abs_le.mpr ⟨by linarith,by linarith⟩⟩
    rcases lt_or_ge high r with h''|h''
    · exact ⟨high,⟨le,le_rfl⟩,abs_le.mpr ⟨by linarith,by linarith⟩⟩
    exact ⟨r,⟨h',h''⟩,by simpa [Possible] using e⟩

def Lower (free shared : ℝ → Prop) (ε : ℝ) :=
  ∃ x, free x ∧ ∀ y, shared y → x < y ∧ Apart ε x y
def Middle (shared : ℝ → Prop) (ε : ℝ) :=
  ∃ x y, shared x ∧ shared y ∧ Apart ε x y
def Upper (free shared : ℝ → Prop) (ε : ℝ) :=
  ∃ y, free y ∧ ∀ x, shared x → x < y ∧ Apart ε x y

--@ 7.3214 | P | Eitt og same feilmål må duge for to sams vurderingar og for å felle alle frå kvar si side. Dei tre strenge ulikskapane er kvar for seg nødvendige og tilstrekkelege.
theorem widths (e : 0 ≤ ε) (l : b < low) (order : low ≤ high) (r : high < a)
    (openI : ∀ t, free t ↔ b < t ∧ t < a)
    (closedI : ∀ t, shared t ↔ low ≤ t ∧ t ≤ high) :
    (Lower free shared ε ↔ 2*ε < low-b) ∧
    (Middle shared ε ↔ 2*ε < high-low) ∧
    (Upper free shared ε ↔ 2*ε < a-high) := by
  have min_mem := (closedI low).2 ⟨le_rfl,order⟩
  have max_mem := (closedI high).2 ⟨order,le_rfl⟩
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩,⟨?_,?_⟩⟩
  · rintro ⟨x,hx,w⟩
    linarith [(ordered e).1 (w low min_mem),((openI x).1 hx).1]
  · intro h
    let x := (b+low-2*ε)/2
    refine ⟨x,(openI x).2 ⟨?_,?_⟩,fun y hy => (ordered e).2 ?_⟩
    · unfold x; linarith
    · unfold x; linarith
    · unfold x; linarith [((closedI y).1 hy).1]
  · rintro ⟨x,y,hx,hy,w⟩
    rw [exact_threshold] at w
    obtain ⟨m,n⟩ := (closedI x).1 hx
    obtain ⟨p,q⟩ := (closedI y).1 hy
    exact w.trans_le (abs_le.mpr ⟨by linarith,by linarith⟩)
  · intro h
    exact ⟨high,low,max_mem,min_mem,(exact_threshold _ _ _).mpr
      (by rw [abs_of_nonneg (sub_nonneg.mpr order)]; exact h)⟩
  · rintro ⟨y,hy,w⟩
    linarith [(ordered e).1 (w high max_mem),((openI y).1 hy).2]
  · intro h
    let y := (a+high+2*ε)/2
    refine ⟨y,(openI y).2 ⟨?_,?_⟩,fun x hx => (ordered e).2 ?_⟩
    · unfold y; linarith
    · unfold y; linarith
    · unfold y; linarith [((closedI x).1 hx).2]

--@ 7.3211 7.3214 | P | Med berre eit ope intervall finst to sikkert skilde vurderingar nett når heile breidda er større enn det doble feilmålet.
theorem open_width (e : 0 ≤ ε) (op : ∀ s, shared s ↔ b < s ∧ s < a) :
    Middle shared ε ↔ 2*ε < a-b := by
  constructor
  · rintro ⟨x,y,hx,hy,w⟩
    rw [exact_threshold] at w
    obtain ⟨m,n⟩ := (op x).1 hx
    obtain ⟨p,q⟩ := (op y).1 hy
    exact w.trans_le (abs_le.mpr ⟨by linarith,by linarith⟩)
  · intro h
    have H := (ordered e (x := b+(a-b-2*ε)/4) (y := a-(a-b-2*ε)/4)).2 (by linarith)
    exact ⟨_,_,(op _).2 ⟨by linarith,by linarith⟩,(op _).2 ⟨by linarith,by linarith⟩,H.2⟩

def narrow (b low high a : ℝ) := min (low-b) (min (high-low) (a-high))

--@ 7.3215 | P | Den smalaste av tre strekningar er høgst ein tredel av heile stykket. Likskap krev og er nok til at begge delingspunkta ligg ved tredelane.
theorem thirds (b low high a : ℝ) :
    narrow b low high a ≤ (a-b)/3 ∧
    (narrow b low high a = (a-b)/3 ↔ low = (2*b+a)/3 ∧ high = (b+2*a)/3) := by
  have x : narrow b low high a ≤ low-b := min_le_left _ _
  have y : narrow b low high a ≤ high-low := le_trans (min_le_right _ _) (min_le_left _ _)
  have z : narrow b low high a ≤ a-high := le_trans (min_le_right _ _) (min_le_right _ _)
  refine ⟨by linarith,⟨fun h => ⟨by linarith,by linarith⟩,?_⟩⟩
  rintro ⟨rfl,rfl⟩
  unfold narrow
  rw [show (2*b+a)/3-b = (a-b)/3 by ring, show (b+2*a)/3-(2*b+a)/3 = (a-b)/3 by ring,
      show a-(b+2*a)/3 = (a-b)/3 by ring,min_self,min_self]

end Reading
end Formlaere
