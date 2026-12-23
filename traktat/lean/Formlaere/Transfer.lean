import Formlaere.Choice

/-! Frå val til skilnader og attende. Ein kropp kan ha sin eigen
alternativtype. Ved overføring må me opplyse korleis kvart alternativ
svarer til ei form i den felles samanlikninga. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Choice
open Real

variable {X Y V : Type} [Fintype X] [Nonempty X]
variable {μ φ ψ : X → ℝ} {β : ℝ}

def diff (p μ : X → ℝ) (β : ℝ) (x y : X) :=
  (1 / β) * log (p x * μ y / (p y * μ x))

--@ 6.6141 6.6142 | P | Korrigerer me for begge grunnvektene og deler på positiv styrke, står skilnaden i vurdering att.
theorem recover (hm : ∀ x, 0 < μ x) (hb : 0 < β) (φ : X → ℝ) (x y : X) :
    diff (prob μ φ β) μ β x y = φ y - φ x := by
  have a := (hm x).ne'
  have b := (hm y).ne'
  unfold diff
  rw [mul_div_mul_comm,odds hm, mul_right_comm,
    div_mul_div_cancel₀ b,div_self a, one_mul,log_exp]
  field_simp

omit [Fintype X] [Nonempty X] in
--@ 6.613 6.6142 | P | Korrigeringa har ein eintydig invers for kvart par positive valsannsyn.
theorem restore {p q l r : ℝ} (hp : 0 < p) (hq : 0 < q)
    (hl : 0 < l) (hr : 0 < r) (hb : 0 < β) :
    p / q = l / r * exp (β * ((1/β) * log (p*r/(q*l)))) := by
  rw [← mul_assoc β, mul_one_div_cancel hb.ne', one_mul,
    exp_log (div_pos (mul_pos hp hr) (mul_pos hq hl))]
  field_simp
  ring

--@ 6.613 7.31 | P | Like val tvingar fram same skilnad i vurdering for kvart par.
theorem same_gaps (hm : ∀ x, 0 < μ x) (hb : 0 < β)
    (eq : prob μ φ β = prob μ ψ β) (x y : X) :
    φ y - φ x = ψ y - ψ x := by
  rw [← recover hm hb φ x y, eq, recover hm hb ψ x y]

omit [Nonempty X] in
--@ 2.13 3.1 6.612 7.31 | P | Ein sams konstant i vurderinga fell heilt bort i fordelinga.
theorem shift (μ : X → ℝ) (β c : ℝ)
    (eq : ∀ x, ψ x = φ x + c) : prob μ ψ β = prob μ φ β := by
  have h (x : X) : raw μ ψ β x = raw μ φ β x * exp (-β*c) := by
    unfold raw
    rw [eq x,mul_add,exp_add,mul_assoc]
  have z : Z μ ψ β = Z μ φ β * exp (-β*c) := by
    simp only [Z,h,Finset.sum_mul]
  funext x
  rw [prob,prob,h,z,mul_div_mul_right _ _ (exp_pos _).ne']

--@ 6.612 7.31 | P | Med fast positiv styrke og faste positive grunnvekter er to heile valfordelingar like nett ved ein sams additiv konstant.
theorem identifiable (hm : ∀ x, 0 < μ x) (hb : 0 < β) :
    prob μ φ β = prob μ ψ β ↔ ∃ c, ∀ x, ψ x = φ x + c := by
  constructor
  · intro h
    obtain ⟨o⟩ := ‹Nonempty X›
    refine ⟨ψ o - φ o,fun x => ?_⟩
    linarith [same_gaps hm hb h o x]
  · rintro ⟨c,h⟩
    exact (shift μ β c h).symm

--@ 6.613 6.614 6.6142 | P | Når ei vurdering vert lesen i ein kropp, er den korrigerte skilnaden eit tal på dei to tilsvarande formene.
theorem carry (hm : ∀ x, 0 < μ x) (hb : 0 < β) (body : X → V)
    (value : V → ℝ) (x y : X) :
    diff (prob μ (value ∘ body) β) μ β x y = value (body y) - value (body x) :=
  recover hm hb (value ∘ body) x y

structure Trial (V : Type) where
  X : Type
  finite : Fintype X
  l : X
  r : X
  body : X → V
  μ : X → ℝ
  pos : ∀ x, 0 < μ x
  β : ℝ
  strength : 0 < β

namespace Trial
variable (t : Trial V)

def fromForm := t.body t.l
def toForm := t.body t.r

def reading (φ : V → ℝ) :=
  letI : Fintype t.X := t.finite
  diff (prob t.μ (φ ∘ t.body) t.β) t.μ t.β t.l t.r

theorem measure (φ : V → ℝ) :
    t.reading φ = φ t.toForm - φ t.fromForm := by
  letI : Fintype t.X := t.finite
  letI : Nonempty t.X := ⟨t.l⟩
  exact carry t.pos t.strength t.body φ t.l t.r

--@ 6.615 6.617 | P | Tre ulike kroppar med eigne valmengder, grunnvekter og styrkar. To målte skilnader tvingar fram den tredje ved sams vurdering.
theorem transfer (a b c : Trial V)
    (x : a.fromForm = c.fromForm) (y : a.toForm = b.fromForm)
    (z : b.toForm = c.toForm) (φ : V → ℝ) :
    c.reading φ = a.reading φ + b.reading φ := by
  rw [measure,measure,measure,x,y,z]
  ring

end Trial

--@ 6.6151 6.6152 | P | Ved lik grunnvekt innanfor kvart par og sams styrke multipliserer dei to oddsforholda seg til det tredje.
theorem chain_odds (x y z β : ℝ) :
    exp (β*(y-x)) * exp (β*(z-y)) = exp (β*(z-x)) := by
  rw [← exp_add]
  congr 1
  ring

--@ 6.6152 | P | To mot éin og tre mot éin fastset ved sams vurdering sannsynet seks sjudelar i eit tredje val mellom to former.
theorem six_sevenths {x y z β p q : ℝ}
    (a : exp (β*(y-x)) = 2) (b : exp (β*(z-y)) = 3)
    (c : p/q = exp (β*(z-x))) (hq : 0 < q) (total : p + q = 1) :
    p/q = 6 ∧ p = 6/7 ∧ q = 1/7 := by
  have eq : p/q = 6 := by rw [c,← chain_odds x y z β,a,b]; norm_num
  have h := (div_eq_iff hq.ne').mp eq
  exact ⟨eq,by linarith,by linarith⟩

omit [Nonempty X] in
--@ 6.613 6.616 7.31 | P | Positive fordelingar som summerer til éin er eintydig fastlagde av alle para av odds.
theorem determined {p q : X → ℝ} (hp : ∀ x, 0 < p x) (hq : ∀ x, 0 < q x)
    (sp : ∑ x, p x = 1) (sq : ∑ x, q x = 1)
    (h : ∀ x y, p x / p y = q x / q y) : p = q := by
  funext x
  have eq (y : X) : p x * q y = q x * p y :=
    (div_eq_div_iff (hp y).ne' (hq y).ne').mp (h x y)
  have summ : ∑ y, p x * q y = ∑ y, q x * p y := Finset.sum_congr rfl (fun y _ => eq y)
  simpa only [← Finset.mul_sum,sq,sp,mul_one] using summ

--@ 6.6142 6.616 7.31 | P | Har alle dei korrigerte skilnadene rett verdi, er heile den oppgjevne valfordelinga den føresagde. Dette er motsett retning av formelen for d.
theorem reconstruct {p : X → ℝ} (hp : ∀ x, 0 < p x) (h1 : ∑ x, p x = 1)
    (hm : ∀ x, 0 < μ x) (hb : 0 < β) (φ : X → ℝ)
    (eq : ∀ x y, diff p μ β x y = φ y - φ x) : p = prob μ φ β := by
  apply determined hp (prob_pos hm φ β) h1 (sum_prob hm φ β)
  intro x y
  rw [odds hm, ← eq x y]
  exact restore (hp x) (hp y) (hm x) (hm y) hb

--@ 2.13 | P | På ei gruppe der den vekta vurderinga er konstant, får me grunnfordelinga når begge fordelingar vert vilkåra på gruppa.
theorem tied_group (hm : ∀ x, 0 < μ x) (β : ℝ) (group : Finset X) (x : X)
    (same : ∀ y ∈ group, φ y = φ x) :
    prob μ φ β x / ∑ y ∈ group, prob μ φ β y = μ x / ∑ y ∈ group, μ y := by
  let k := exp (-β * φ x) / Z μ φ β
  have pos : 0 < k := div_pos (exp_pos _) (Z_pos hm φ β)
  have eq : ∑ y ∈ group, prob μ φ β y = (∑ y ∈ group, μ y) * k := by
    rw [Finset.sum_mul]
    refine Finset.sum_congr rfl ?_
    intro y hy
    simp only [prob,raw,same y hy,k,mul_div_assoc]
  have px : prob μ φ β x = μ x * k := mul_div_assoc _ _ _
  rw [eq,px,mul_div_mul_right _ _ pos.ne']

end Choice
end Formlaere
