import Formlaere.Opening
import Formlaere.Form

/-!
Malen og bogen. Kvar har éi målt høgd. Ved tid t står d t att av
det opphavlege avviket g, med forteikn. Ein fast del w av endringa
fell på bogen. Dei to reine tilfella er w = 0 og w = 1.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Style
variable {T Y : Type}

def arch (h g w z : ℝ) := h + w*(g-z)
def model (h g w z : ℝ) := h + g - (1-w)*(g-z)
def read (a b h g w z : ℝ) := a*model h g w z + b*arch h g w z

--@ 6.3 6.301 6.3011 | M | Begge arbeida tek til med dei same to høgdene. Når avviket er borte, er den sams høgda avgjord av korleis arbeidet vart delt.
theorem ends (h g w : ℝ) :
    model h g w g = h+g ∧ arch h g w g = h ∧
    model h g w 0 = h+w*g ∧ arch h g w 0 = h+w*g := by
  refine ⟨?_,?_,?_,?_⟩ <;> simp [model,arch]
  ring

--@ 6.3 6.301 6.3011 | D | Me kan halde bogen fast eller halde malen fast. Avviket til kvar tid vert det same, medan dei to ferdige bogane er ulike ved ein innleiande skilnad.
theorem swap (h g : ℝ) (hg : g ≠ 0) :
    (∀ z, model h g 1 z = h+g ∧ arch h g 0 z = h ∧
      model h g 1 z - arch h g 1 z = model h g 0 z - arch h g 0 z) ∧
    arch h g 1 0 ≠ arch h g 0 0 := by
  constructor
  · intro z
    unfold arch model
    refine ⟨?_,?_,?_⟩ <;> ring
  · simpa [arch] using hg

--@ 1.2122 6.301 6.3011 6.3012 | P | Eit mål på to høgder mistar alle sams forskyvingar nett når det er ein funksjon av skilnaden åleine.
theorem factors (f : ℝ → ℝ → Y) :
    (∀ x y c : ℝ, f (x+c) (y+c) = f x y) ↔
    ∃ r : ℝ → Y, ∀ x y, f x y = r (x-y) := by
  constructor
  · intro inv
    refine ⟨fun z => f z 0, fun x y => ?_⟩
    simpa [sub_eq_add_neg] using (inv x y (-y)).symm
  · rintro ⟨r,rule⟩ x y c
    rw [rule,rule,show (x+c)-(y+c) = x-y by ring]

--@ 6.301 6.3011 6.3012 | P | Heile tidsrekkja av målingar som berre samanliknar dei to høgdene, er uavhengig av fordelinga av rettinga. Rekkjene kan vere endelege eller uendelege.
theorem concealed (h g w v : ℝ) (d : T → ℝ) (f : ℝ → ℝ → Y)
    (inv : ∀ x y c, f (x+c) (y+c) = f x y) :
    (fun t => f (model h g w (d t)) (arch h g w (d t))) =
    (fun t => f (model h g v (d t)) (arch h g v (d t))) := by
  obtain ⟨r,rule⟩ := (factors f).mp inv
  funext t
  rw [rule,rule]
  congr 1
  unfold model arch
  ring

theorem difference (a b h g w z : ℝ) :
    read a b h g w z - read a b h g w g = ((a+b)*w - a)*(g-z) := by
  unfold read model arch
  ring

--@ 6.301 6.3011 6.3012 | P | Eitt tilleggsmål med faste koeffisientar a og b skil alle fordelingar når avviket har endra seg og a + b er ulik null. Det trengst inga opplysning om opphavleg høgd.
theorem recover (a b h g w z : ℝ) (hab : a+b ≠ 0) (hz : z ≠ g) :
    w = ((read a b h g w z - read a b h g w g)/(g-z) + a)/(a+b) := by
  rw [difference, mul_div_cancel_right₀ _ (sub_ne_zero.mpr (Ne.symm hz)),sub_add_cancel]
  exact (mul_div_cancel_left₀ w hab).symm

def identifies (a b g : ℝ) (d : T → ℝ) :=
  ∀ h k w v : ℝ, 0 ≤ w → w ≤ 1 → 0 ≤ v → v ≤ 1 →
    (∀ t, read a b h g w (d t) - read a b h g w g =
      read a b k g v (d t) - read a b k g v g) → w = v

--@ 6.3012 | P | Nøyaktig vilkår for å finne den faste delen av rettinga som fell på bogen, når avvika er kjende og me ser kor mykje eitt mål på høgdene endrar seg frå starten.
theorem test (a b g : ℝ) (d : T → ℝ) :
    identifies a b g d ↔ a+b ≠ 0 ∧ ∃ t, d t ≠ g := by
  constructor
  · intro id
    classical
    have witnesses := id 0 0 0 1 le_rfl zero_le_one zero_le_one le_rfl
    constructor
    · intro he
      apply (zero_ne_one : (0:ℝ) ≠ 1)
      apply witnesses
      intro t
      simp only [difference,he,zero_mul]
    · by_contra hn
      apply (zero_ne_one : (0:ℝ) ≠ 1)
      apply witnesses
      intro t
      have fixed : d t = g := Classical.byContradiction fun ht => hn ⟨t,ht⟩
      simp only [fixed,sub_self]
  · rintro ⟨ab,t,ht⟩ h k w v _ _ _ _ obs
    exact (recover a b h g w _ ab ht).trans (by rw [obs t]; exact (recover a b k g v _ ab ht).symm)

--@ 6.3012 | P | Følgjer me høgda på bogen mot ei fast line, kan me også finne korleis rettinga er delt, nett når spriket har endra seg.
theorem fixed_line (g : ℝ) (d : T → ℝ) :
    identifies 0 1 g d ↔ ∃ t, d t ≠ g := by
  simp [test]

--@ 6.31 6.311 | D | Eit innlært teikn kan gje rette svar på begge uttrykka i den gamle samlinga og gale svar på begge i den nye. Uttrykka er uendra.
theorem shift :
    ∃ code old new : Bool → Bool,
      (∀ x, code x = old x) ∧ (∀ x, code x ≠ new x) ∧
      Function.Bijective old ∧ Function.Bijective new := by
  refine ⟨id,id,Bool.not,fun _ => rfl,?_,Function.bijective_id,?_⟩
  · intro x
    cases x <;> decide
  · exact (show Function.Involutive Bool.not from Bool.not_not).bijective

--@ 6.3012 | P | Endeleg høgd mot eit fast merke gjev heile nettoendringa til både bogen og malen. Korleis arbeidet har vore delt på vegen, er fritt.
theorem wall (h g m b : ℝ) (fit : m - b = 0) :
    (b-h) + ((h+g)-m) = g ∧ ∀ x : ℝ, (b-h) + x = g ↔ (h+g)-m = x := by
  constructor
  · linarith
  · intro x
    constructor <;> intro e <;> linarith

--@ 3.31 6.31 6.311 | D | Sjølv ei fullstendig liste over ei samling med to uttrykk og kva dei hittil har gjort, er foreinleg med motsette svar på ei ny prøve. Ingen statistikk av den gamle samlinga kan åleine skilje dei.
theorem past_only :
    ∃ f g : Bool → Bool → Bool, f false = g false ∧
      (∀ x, f true x ≠ g true x) ∧
      (∀ statistic : (Bool → Bool) → Y, statistic (f false) = statistic (g false)) := by
  refine ⟨fun _ x => x, fun t x => if t then !x else x,rfl,?_,fun _ => rfl⟩
  intro x
  cases x <;> decide

--@ 3.302 3.31 | D | Ein kan trekkje eit periodeskilje mellom to uttrykk som ligg nærare kvarandre enn ei kva som helst oppgjeven positiv grense. På kvar side kan rekkja halde fram med same vesle steg.
theorem cut (e : ℝ) (he : 0 < e) :
    ∃ x : ℤ → ℝ, (∀ i, |x (i+1) - x i| < e) ∧
      (∀ i, x i < 0 ↔ i ≤ 0) ∧ (∀ i j, i < j → x i < x j) := by
  refine ⟨fun i => (i:ℝ)*(e/2) - e/4,?_,?_,?_⟩
  · intro i
    push_cast
    rw [abs_lt]
    constructor <;> linarith
  · intro i
    constructor
    · intro hi
      by_contra ht
      have hh : (1:ℝ) ≤ (i:ℝ) := by exact_mod_cast (show 1 ≤ i by omega)
      linarith [mul_le_mul_of_nonneg_right hh he.le]
    · intro hi
      have hh : (i:ℝ) ≤ 0 := by exact_mod_cast hi
      linarith [mul_nonpos_of_nonpos_of_nonneg hh he.le]
  · intro i j ij
    have hh : (i:ℝ) < (j:ℝ) := by exact_mod_cast ij
    linarith [mul_lt_mul_of_pos_right hh he]

end Style
end Formlaere
