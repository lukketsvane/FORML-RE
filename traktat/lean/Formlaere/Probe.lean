import Formlaere.Cycle

/-!
Kva kan ei ny samanlikning lære oss? Ein veg kan gje ei øvre og ei
nedre grense. Alt mellom dei skarpaste grensene kan verkeleg hende.
Av dei gamle samanlikningane kan ei ny berre verte motsagd dersom
endane alt er bundne saman.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Cycle

variable {V : Type} {R : Net V} {x y : V} {f g : V → ℝ} {d r : ℝ}

def Possible (R : Net V) (x y : V) (d : ℝ) :=
  ∃ f, Fits R f ∧ f y - f x = d

theorem shift (h : Fits R f) (c : ℝ) : Fits R (fun z => f z + c) := by
  intro a b d r e
  simpa only [add_sub_add_right_eq_sub] using h e

theorem min_fits (hf : Fits R f) (hg : Fits R g) :
    Fits R (fun z => min (f z) (g z)) := by
  intro a b d r e
  obtain ⟨fl,fu⟩ := abs_le.mp (hf e)
  obtain ⟨gl,gu⟩ := abs_le.mp (hg e)
  dsimp only
  rw [abs_le]
  have la := min_le_left (f a) (g a)
  have ra := min_le_right (f a) (g a)
  have lb := min_le_left (f b) (g b)
  have rb := min_le_right (f b) (g b)
  constructor
  · have k : min (f a) (g a) + d - r ≤ min (f b) (g b) :=
      le_min (by linarith) (by linarith)
    linarith
  · have k : min (f b) (g b) - d - r ≤ min (f a) (g a) :=
      le_min (by linarith) (by linarith)
    linarith

--@ 6.6153 6.64313 | P | Kvar mellomverdi kan realiserast. To moglege vurderingar er nok til å byggje ei tredje ved hjelp av forskyving og punktvis minimum.
theorem between {u v : ℝ} (low : Possible R x y u) (high : Possible R x y v)
    (hu : u ≤ d) (hv : d ≤ v) : Possible R x y d := by
  obtain ⟨f,hf,ef⟩ := low
  obtain ⟨g,hg,eg⟩ := high
  refine ⟨_, min_fits (shift hf (d - f y)) (shift hg (-g x)), ?_⟩
  dsimp only
  rw [min_eq_left (by linarith : f y + (d - f y) ≤ g y + -g x),
    min_eq_right (by linarith : g x + -g x ≤ f x + (d - f y))]
  linarith

--@ 6.6152 6.6153 6.64313 | P | For to samanbundne former er heile det lukka intervallet frå den stramaste nedre til den stramaste øvre grensa mogleg. Nettet kan vere uendeleg.
theorem interval (sym : BothWays R) (ok : Test R) (j : Joined R x y) :
    Possible R x y d ↔ -dist R y x ≤ d ∧ d ≤ dist R x y := by
  have k := symmetric sym j
  constructor
  · rintro ⟨f, fit, rfl⟩
    exact ⟨by linarith [upper k fit], upper j fit⟩
  · rintro ⟨lo,hi⟩
    obtain ⟨f,hf,e⟩ := sharp sym ok k
    exact between ⟨f,hf,by linarith⟩ (sharp sym ok j) lo hi

--@ 6.6153 6.643 6.64302 6.6431 | P | Mellom to skilde delar kan den fyrste samanlikninga få kva endeleg verdi som helst utan å velte dei andre. Ein heil del kan flyttast under eitt.
theorem free (sym : BothWays R) (ok : Test R) (hj : ¬ Joined R x y) (d : ℝ) :
    Possible R x y d := by
  classical
  obtain ⟨f,fit⟩ := (iff_cycles sym).2 ok
  let c := d - (f y - f x)
  let a := fun z => if Joined R z y then c else 0
  refine ⟨fun z => f z + a z,?_,?_⟩
  · intro s t e u edge
    have j : Joined R s t := ⟨_,_,one edge⟩
    have h : Joined R s y ↔ Joined R t y :=
      ⟨fun p => transitive (symmetric sym j) p,fun p => transitive j p⟩
    simpa only [a,h,add_sub_add_right_eq_sub] using fit edge
  · have yy : Joined R y y := ⟨0,0,.stay⟩
    simp only [a,if_pos yy,if_neg hj,c]
    linarith

--@ 5.7314 6.6153 6.6431 | P | Ei samanlikning med feilgrense r kan felle ei elles mogleg sams vurdering nett når endane alt heng saman. Her kan den nye verdien variere fritt i dei reelle tala.
theorem can_refute (sym : BothWays R) (ok : Test R) (hr : 0 ≤ r) :
    (∃ d : ℝ, ¬ ∃ f, Fits R f ∧ |(f y - f x) - d| ≤ r) ↔ Joined R x y := by
  constructor
  · rintro ⟨d,h⟩
    by_contra n
    obtain ⟨f,hf,e⟩ := free sym ok n d
    exact h ⟨f,hf,by simpa only [e,sub_self,abs_zero] using hr⟩
  · intro j
    refine ⟨dist R x y + r + 1,?_⟩
    rintro ⟨f,hf,w⟩
    linarith [(abs_le.mp w).1,upper j hf]

--@ 6.6152 6.6153 | P | Ei ny måling med tosidig toleranse passar nett når intervallet hennar møter intervallet frå alle dei gamle vegane under eitt.
theorem overlaps (sym : BothWays R) (ok : Test R) (j : Joined R x y) (hr : 0 ≤ r) :
    (∃ f, Fits R f ∧ |(f y - f x) - d| ≤ r) ↔
      d - r ≤ dist R x y ∧ -dist R y x ≤ d + r := by
  constructor
  · rintro ⟨f,hf,k⟩
    obtain ⟨l,u⟩ := abs_le.mp k
    constructor <;> linarith [upper j hf,upper (symmetric sym j) hf]
  · rintro ⟨h₁,h₂⟩
    obtain ⟨g,hg⟩ := (iff_cycles sym).2 ok
    have ord : -dist R y x ≤ dist R x y := by
      linarith [upper j hg,upper (symmetric sym j) hg]
    have w := (interval sym ok j (d := max (-dist R y x) (d-r))).2
      ⟨le_max_left _ _,max_le ord h₁⟩
    obtain ⟨f,hf,e⟩ := w
    refine ⟨f,hf,?_⟩
    rw [e,abs_le]
    have a : max (-dist R y x) (d-r) ≤ d+r := max_le h₂ (by linarith)
    have b := le_max_right (-dist R y x) (d-r)
    constructor <;> linarith

end Cycle
end Formlaere
