import Formlaere.Tuning

/-!
Kan me forme ei prøve med rom for avvising på kvar side og for
å skilje minst to av vurderingane som står att? Feilen gjeld eit
sannsyn som vert lese av. Ei enkelt hending er noko anna.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Experiment
open Reading Cycle
variable {V : Type} {R : Net V} {x y : V} {ε : ℝ} (T : Device)

def Local (s : ℝ) := ∃ d, output T d = s
def Three (R : Net V) (x y : V) (ε : ℝ) :=
  Lower (Local T) (SharedAt T R x y) ε ∧
  Middle (SharedAt T R x y) ε ∧
  Upper (Local T) (SharedAt T R x y) ε

theorem endpoints (sym : BothWays R) (ok : Test R) (j : Joined R x y) :
    -Cycle.dist R y x ≤ Cycle.dist R x y := by
  obtain ⟨f,fit⟩ := (iff_cycles sym).2 ok
  linarith [upper j fit,upper (symmetric sym j) fit]

--@ 7.3213 7.3214 | P | Etter ei bestemt avlesing av eit sannsyn finst ei sams vurdering nett når avlesinga ligg i det utvida bandet.
theorem after_reading (h : Active T) (sym : BothWays R) (ok : Test R)
    (j : Joined R x y) (e : 0 ≤ ε) (r : ℝ) :
    (∃ f, Fits R f ∧ Reading.Possible ε (output T (f y-f x)) r) ↔
    output T (-Cycle.dist R y x) - ε ≤ r ∧ r ≤ output T (Cycle.dist R x y) + ε := by
  rw [← report e ((monotone T h).monotone (endpoints sym ok j))]
  constructor
  · rintro ⟨f,fit,close⟩
    exact ⟨_,(closed_range T h sym ok j).1 ⟨f,fit,rfl⟩,close⟩
  · rintro ⟨s,hs,near⟩
    obtain ⟨f,fit,rfl⟩ := (closed_range T h sym ok j).2 hs
    exact ⟨f,fit,near⟩

--@ 7.3213 7.3214 7.3215 | P | For ein fast kropp med kjende eigenskapar er alle tre oppgåvene moglege nett når to gongar feilgrensa er mindre enn den smalaste av dei tre strekningane.
theorem three_iff (h : Active T) (sym : BothWays R) (ok : Test R)
    (j : Joined R x y) (e : 0 ≤ ε) :
    Three T R x y ε ↔ 2*ε < margin T (-Cycle.dist R y x) (Cycle.dist R x y) := by
  have bounds := Reading.widths (free := Local T) (shared := SharedAt T R x y)
    e (inside T h _).1 ((monotone T h).monotone (endpoints sym ok j))
      (inside T h _).2 (fun _ => open_range T h) (fun _ => closed_range T h sym ok j)
  rw [Three,bounds.1,bounds.2.1,bounds.2.2,margin,narrow,lt_min_iff,lt_min_iff]

--@ 7.3211 7.3214 | P | Utan gamal veg finst aldri rom for alle tre. Då er det likevel mogleg å skilje to attverande vurderingar når gjennomføringa gjev nok utslag.
theorem unjoined (h : Active T) (sym : BothWays R) (ok : Test R)
    (j : ¬ Joined R x y) (e : 0 ≤ ε) :
    ¬ Three T R x y ε ∧ (Middle (SharedAt T R x y) ε ↔ 2*ε < T.a-T.b) := by
  refine ⟨?_,Reading.open_width e (fun _ => full_range T h sym ok j)⟩
  rintro ⟨⟨s,hl,w⟩,_⟩
  have same := (full_range T h sym ok j).mpr ((open_range T h).mp hl)
  exact lt_irrefl s (w s same).1

--@ 7.3215 7.3216 | P | Med fast gjennomføring og fri positiv styrke og frie positive grunnvekter finst ei prøve for alle tre oppgåver nett når endane er bundne saman, fleire skilnader står opne og feilen er strengt mindre enn ein sjettedel av spennet.
theorem existence (ab : T.b < T.a) (sym : BothWays R) (ok : Test R) (e : 0 ≤ ε) :
    (∃ S : Device, S.a = T.a ∧ S.b = T.b ∧ 0 < S.β ∧ Three S R x y ε) ↔
    Joined R x y ∧ -Cycle.dist R y x < Cycle.dist R x y ∧ ε < (T.a-T.b)/6 := by
  constructor
  · rintro ⟨S,ha,hb,hβ,w⟩
    have h : Active S := ⟨hβ,by rwa [ha,hb]⟩
    have j : Joined R x y := by
      by_contra n
      exact (unjoined S h sym ok n e).1 w
    have v := (three_iff S h sym ok j e).1 w
    refine ⟨j,?_,?_⟩
    · have lt := (lt_min_iff.mp (lt_min_iff.mp v).2).1
      exact (monotone S h).lt_iff_lt.mp (by linarith)
    · have limit := v.trans_le (ceiling S _ _)
      rw [ha,hb] at limit
      linarith
  · rintro ⟨j,lt,k⟩
    have w := reaches T ab lt
    refine ⟨tune T lt,rfl,rfl,w.1.1,(three_iff _ w.1 sym ok j e).2 ?_⟩
    rw [w.2]
    linarith

end Experiment
end Formlaere
