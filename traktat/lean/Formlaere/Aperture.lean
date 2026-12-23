import Std

/-! An ideal regulator on an integer position grid. The target is the relation
measured at joining. The policy that retains that relation is supplied.
These consequences neither establish experience nor a nonphysical cause. -/
set_option autoImplicit false
namespace Formlaere
namespace Aperture

structure State where
  left : Int
  right : Int
  deriving DecidableEq

def gap (s : State) : Int := s.right-s.left
def total (s : State) : Int := s.left+s.right

/-- a is left's signed correction; right supplies the remaining correction. -/
def joined (target a : Int) (s : State) : State :=
  { left := s.left+a, right := s.right+a-(gap s-target) }

/-- Same sensors, memory, allocation and actuators, organised centrally. -/
def central (target a : Int) (s : State) : State :=
  let required := target-(s.right-s.left)
  { left := s.left+a, right := s.right+a+required }

def midpoint (target : Int) (s : State) : State :=
  { left := s.left, right := target-s.left }

def ownPosition (rightReference : Int) (s : State) : State :=
  { left := s.left, right := rightReference }

/-- At quiet joining the competing retained targets have identical responses. -/
--@ 6.1261 | M | På heiltalsrutenettet gjev tre mål tekne frå same startform same stilleståande svar før inngrepet.
theorem quiet_targets (initial : State) :
    joined (gap initial) 0 initial = initial ∧
    midpoint (total initial) initial = initial ∧
    ownPosition initial.right initial = initial := by
  cases initial with
  | mk l r =>
    simp [joined,gap,midpoint,total,ownPosition]
    omega

/-- Closed ideal feedback restores the captured relation for every allocation. -/
--@ 6.126 6.1261 6.1262 6.127 6.1274 | M | Den ideelle oppdateringa på heiltalsrutenettet held akkurat breidda som vart lesen av ved koplinga.
theorem joint_invariant (initial current : State) (a : Int) :
    gap (joined (gap initial) a current) = gap initial := by
  simp only [joined,gap]
  omega

/-- If left is clamped, right must follow its displacement, independently of
how much left would have preferred to contribute. -/
theorem clamped_response (l r delta : Int) :
    joined (r-l) 0 ⟨l+delta,r⟩ = ⟨l+delta,r+delta⟩ := by
  simp only [joined,gap,Int.add_zero]
  congr 1
  omega

/-- With sensing absent and the right servo holding its cached command,
a new left displacement changes width by the opposite amount. -/
--@ 6.126 6.1262 | M | Utan ny melding held høgre siste posisjon, og ei ny venstreforskyving endrar breidda.
theorem sensing_cut (l r delta : Int) :
    gap (ownPosition r ⟨l+delta,r⟩) = (r-l)-delta := by
  simp only [ownPosition,gap]
  omega

/-- A local right policy without the left reading cannot hold the same width
in both of two states with the same right reading and different left readings. -/
theorem local_reading_insufficient (policy : Int → Int) (right target : Int) :
    ¬ (gap ⟨0,policy right⟩ = target ∧
       gap ⟨1,policy right⟩ = target) := by
  simp only [gap]
  omega

/-- The equally informed central rival is extensionally identical. -/
theorem central_equal (target a : Int) (s : State) :
    central target a s = joined target a s := by
  cases s with
  | mk l r =>
    simp only [central,joined,gap]
    congr 1
    omega

/-- The correction has a measured allocation. A shape invariant does not
mean its contributors move equally. -/
theorem signed_burden (target a : Int) (s : State) :
    (joined target a s).left-s.left = a ∧
    (joined target a s).right-s.right = a-(gap s-target) := by
  simp only [joined,gap]
  omega

/-- For a nonnegative required correction, shared travel budgets can meet it
exactly when their sum is sufficient. This is feasibility, not preference. -/
theorem budget_feasible (e leftBudget rightBudget : Int)
    (hl : 0 ≤ leftBudget) (hr : 0 ≤ rightBudget) :
    (∃ a : Int, 0 ≤ a ∧ a ≤ leftBudget ∧
      0 ≤ e-a ∧ e-a ≤ rightBudget) ↔
    0 ≤ e ∧ e ≤ leftBudget+rightBudget := by
  constructor
  · rintro ⟨a,ha,hal,her,heb⟩
    omega
  · intro h
    by_cases he : e ≤ leftBudget
    · exact ⟨e,h.1,he,by omega,by omega⟩
    · exact ⟨leftBudget,hl,by omega,by omega,by omega⟩

end Aperture
end Formlaere
