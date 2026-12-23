import Formlaere.Ruler
import Mathlib.Topology.Instances.AddCircle.DenseSubgroup

/-! Eit mål F w x vert lese når opninga har breidd w og venstre
kant står i x. Ein prøveavstand gjeld frå kvar tenkjeleg plass.
Tilbake og fram langs slike avstandar gjev ei additiv undergruppe. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Ruler
open Set Function Real

def accepts (H : Set ℝ) (F : ℝ → ℝ → ℝ) :=
  ∀ w : ℝ, 0 < w → Continuous (F w) ∧ ∀ h ∈ H, Periodic (F w) h

def widthOnly (F : ℝ → ℝ → ℝ) :=
  ∃ g : ℝ → ℝ, ∀ w : ℝ, 0 < w → ∀ x, F w x = g w

variable {H : Set ℝ}

theorem extend_period {f : ℝ → ℝ} (p : ∀ h ∈ H, Periodic f h)
    {h : ℝ} (e : h ∈ AddSubgroup.closure H) : Periodic f h := by
  exact AddSubgroup.closure_induction (p := fun h _ => Periodic f h) p
    (periodic_with_period_zero f) (fun _ _ _ _ u v => u.add_period v)
      (fun _ _ u => u.neg) e

theorem sufficient (d : Dense (AddSubgroup.closure H : Set ℝ))
    {F : ℝ → ℝ → ℝ} (ok : accepts H F) : widthOnly F := by
  refine ⟨fun w => F w 0,?_⟩
  intro w pw x
  obtain ⟨c,p⟩ := ok w pw
  have eq : Set.EqOn (F w) (fun _ => F w 0) (AddSubgroup.closure H : Set ℝ) :=
    fun _ e => (extend_period p e).eq
  exact eq.closure c continuous_const (d x)

theorem common_unit (d : ¬ Dense (AddSubgroup.closure H : Set ℝ)) :
    ∃ a : ℝ, 0 < a ∧ ∀ h ∈ H, ∃ z : ℤ, z • a = h := by
  obtain ⟨a,e⟩ := (AddSubgroup.dense_or_cyclic (AddSubgroup.closure H)).resolve_left d
  rw [← AddSubgroup.zmultiples_eq_closure] at e
  have mul (h : ℝ) (m : h ∈ H) : ∃ z : ℤ, z • a = h := by
    have t : h ∈ AddSubgroup.closure H := AddSubgroup.subset_closure m
    rw [e] at t
    exact t
  rcases lt_trichotomy a 0 with l|l|l
  · refine ⟨-a,neg_pos.mpr l,?_⟩
    intro h m
    obtain ⟨z,rfl⟩ := mul h m
    exact ⟨-z,by simp⟩
  · refine ⟨1,one_pos,?_⟩
    intro h m
    obtain ⟨z,rfl⟩ := mul h m
    exact ⟨0,by simp [l]⟩
  · exact ⟨a,l,mul⟩

--@ 5.1512 5.1513 | P | Kvar kontinuerleg storleik som står fast ved flyttingane, er ein funksjon av breidda åleine nett når ein med desse flyttingane fram og attende kan kome så nær kvar stad ein vil.
theorem complete (H : Set ℝ) :
    (∀ F, accepts H F → widthOnly F) ↔ Dense (AddSubgroup.closure H : Set ℝ) := by
  refine ⟨?_,fun d _ ok => sufficient d ok⟩
  intro all
  by_contra d
  obtain ⟨a,p,m⟩ := common_unit d
  have k : Periodic (read a⁻¹) a := period (inv_mul_cancel₀ p.ne')
  have ok : accepts H (fun _ => read a⁻¹) := by
    intro w _
    refine ⟨smooth_enough _,fun h e => ?_⟩
    obtain ⟨z,rfl⟩ := m h e
    exact k.zsmul z
  obtain ⟨g,b⟩ := all _ ok
  have u := endpoints (inv_pos.mpr p)
  have f := b 1 one_pos
  exact zero_ne_one (u.1.symm.trans ((f 0).trans ((f _).symm.trans u.2)))

--@ 5.1513 | P | For to flyttingar er eit irrasjonalt forhold mellom avstandane naudsynt og tilstrekkeleg. Storleiken treng berre vere kontinuerleg langs kvar fast breidd.
theorem two (a b : ℝ) :
    (∀ F, accepts {a,b} F → widthOnly F) ↔ Irrational (a/b) :=
  (complete _).trans dense_addSubgroupClosure_pair_iff

--@ 5.1513 | P | Sida og diagonalen i eit kvadrat med side éin er nok når likskap gjeld nøyaktig ved kvar utgangsstad.
theorem side_and_diagonal {F : ℝ → ℝ → ℝ} (ok : accepts {√2,1} F) :
    widthOnly F :=
  (two (√2) 1).2 (by simpa using irrational_sqrt_two) F ok

end Ruler
end Formlaere
