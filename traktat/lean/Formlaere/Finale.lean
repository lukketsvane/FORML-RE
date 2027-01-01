import Formlaere.Transfer
import Formlaere.Opening

/-! Dei tre opningane. U og V er forskyvingar av kantane.
Me held grunnvekta fast i kvar samanlikning. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Opening
open Real Choice

abbrev Pair := ℝ × ℝ
def right (p : Pair) : ℝ := p.2^2
def bothEdges (p : Pair) : ℝ := (p.2-p.1)^2/2 + (p.2+p.1)^2/2
def score (k : ℝ) (p : Pair) : ℝ := p.2^2 + k * p.1^2

--@ 6.64401 | P | Eit halvt kvadrat av endringa i breidda og eit halvt kvadrat av den doble endringa i midten har summen u²+v².
theorem square_sum (p : Pair) : bothEdges p = right p + p.1^2 := by
  unfold bothEdges right
  ring

--@ 6.64 6.641 6.644 6.64401 | P | I kvar endeleg prøve der venstre kant er fast, er dei to fordelingsfunksjonane identiske, uavhengig av styrke, fastpunkt og grunnvekt.
theorem fixed_left {I : Type} [Fintype I] (μ : I → ℝ) (β : ℝ)
    (trials : I → Pair) (u : ℝ) (fixed : ∀ i, (trials i).1 = u) :
    prob μ (bothEdges ∘ trials) β = prob μ (right ∘ trials) β := by
  apply shift μ β (u^2)
  intro x
  simp only [Function.comp_apply,square_sum,fixed]

--@ 6.64401 6.64402 | P | Same resultat gjeld alle tilleggsledd som berre ser på den feste venstrekanten, også når kvar prøve festar han ein annan stad.
theorem arbitrary_hidden {I : Type} [Fintype I] (μ : I → ℝ) (β : ℝ)
    (φ : Pair → ℝ) (g : ℝ → ℝ) (trials : I → Pair) (u : ℝ) (fixed : ∀ i, (trials i).1 = u) :
    prob μ (fun i => φ (trials i) + g (trials i).1) β = prob μ (φ ∘ trials) β := by
  apply shift μ β (g u)
  intro i
  simp only [fixed, Function.comp_apply]

def X : Pair := (0,0)
def Y : Pair := (0,1)
def Z' : Pair := (1,1)
def ratioAt (φ : Pair → ℝ) (β : ℝ) (x y : Pair) : ℝ :=
  exp (β * (φ y - φ x))

--@ 6.64402 | P | Under båe vurderingane tvingar to mot éin i fyrste opning fram styrken ln 2. Den positive løysinga er eintydig.
theorem first (β : ℝ) :
    (ratioAt right β X Y = 2 ↔ β = log 2) ∧
    (ratioAt bothEdges β X Y = 2 ↔ β = log 2) := by
  have k : exp β = 2 ↔ β = log 2 := by
    constructor
    · intro h
      rw [← h,log_exp]
    · rintro rfl
      exact exp_log (by norm_num)
  norm_num [ratioAt,right,bothEdges,X,Y,k]

--@ 6.644 6.64402 | P | Ved fast høgre kant gjev dei to vurderingane 1 og 2 i det andre valet. Ingen av dei gjev 3.
theorem second :
    ratioAt right (log 2) Y Z' = 1 ∧ ratioAt bothEdges (log 2) Y Z' = 2 ∧
    ratioAt right (log 2) Y Z' ≠ 3 ∧ ratioAt bothEdges (log 2) Y Z' ≠ 3 := by
  norm_num [ratioAt,right,bothEdges,Y,Z',Real.exp_log (by norm_num : (0:ℝ) < 2)]

--@ 6.616 6.6161 6.6162 6.64402 | D | Dei to oppgjevne vurderingane kan svikte utan at alle sams vurderingar sviktar. Ei tredje gjev 2, 3 og 6 i rekkjefølgje.
theorem other_score :
    ∃ φ : Pair → ℝ, ratioAt φ (log 2) X Y = 2 ∧ ratioAt φ (log 2) Y Z' = 3 ∧
      ratioAt φ (log 2) X Z' = 6 := by
  let f := score (log 3 / log 2)
  have a : ratioAt f (log 2) X Y = 2 := by
    norm_num [ratioAt,f,score,X,Y,Real.exp_log (by norm_num : (0:ℝ) < 2)]
  have b : ratioAt f (log 2) Y Z' = 3 := by
    have e : f Z' - f Y = log 3 / log 2 := by simp [f,score,Y,Z']
    rw [ratioAt,e,mul_div_cancel₀ _ (Real.log_pos (by norm_num : (1:ℝ) < 2)).ne']
    exact exp_log (by norm_num)
  refine ⟨f,a,b,?_⟩
  have eq : ratioAt f (log 2) X Z' = ratioAt f (log 2) X Y * ratioAt f (log 2) Y Z' :=
    (chain_odds (f X) (f Y) (f Z') (log 2)).symm
  rw [eq,a,b]
  norm_num

end Opening
end Formlaere
