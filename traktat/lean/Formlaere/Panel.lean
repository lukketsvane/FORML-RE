import Formlaere.Transfer
import Formlaere.Bridge

/-! Eit heilt nett av val. Ingen av dei lokale valmengdene treng
vere like. Ei form kan ha fleire realiseringar innanfor same kropp. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Panel
open Choice Cycle

structure Sample (V : Type) where
  X : Type
  finite : Fintype X
  nonempty : Nonempty X
  body : X → V
  μ : X → ℝ
  pos : ∀ i, 0 < μ i
  β : ℝ
  strength : 0 < β
  observed : X → ℝ
  positive : ∀ i, 0 < observed i
  total : letI : Fintype X := finite
          ∑ i, observed i = 1

variable {V B : Type}

def Predict (φ : V → ℝ) (s : Sample V) : Prop := by
  letI : Fintype s.X := s.finite
  exact s.observed = prob s.μ (φ ∘ s.body) s.β

def measured (s : Sample V) (x y : s.X) := diff s.observed s.μ s.β x y

--@ 6.6143 6.615 | P | I éin kropp er alle dei oppgjevne sannsyna rette nett når alle dei korrigerte parvise skilnadene er rette.
theorem all_pairs (φ : V → ℝ) (s : Sample V) :
    Predict φ s ↔ ∀ i j, measured s i j = φ (s.body j) - φ (s.body i) := by
  letI : Fintype s.X := s.finite
  letI : Nonempty s.X := s.nonempty
  change s.observed = prob s.μ (φ ∘ s.body) s.β ↔ _
  constructor
  · intro h i j
    rw [measured,h]
    exact carry s.pos s.strength s.body φ i j
  · intro h
    exact reconstruct s.positive s.total s.pos s.strength (φ ∘ s.body) h

def net (samples : B → Sample V) : Net V :=
  fun x y d r => ∃ b, ∃ i j : (samples b).X,
    (samples b).body i = x ∧ (samples b).body j = y ∧
    measured (samples b) i j = d ∧ r = 0

theorem all_bodies (samples : B → Sample V) (φ : V → ℝ) :
    (∀ b, Predict φ (samples b)) ↔ Fits (net samples) φ := by
  constructor
  · intro h x y d r e
    obtain ⟨b,i,j,rfl,rfl,rfl,rfl⟩ := e
    rw [(all_pairs _ _).1 (h b) i j]
    simp
  · intro h b
    rw [all_pairs]
    intro i j
    have e : net samples ((samples b).body i) ((samples b).body j)
        (measured (samples b) i j) 0 :=
      ⟨b,i,j,rfl,rfl,rfl,rfl⟩
    exact (sub_eq_zero.mp (abs_nonpos_iff.mp (h e))).symm

--@ 6.6143 6.615 6.6153 6.616 | P | Ei vurdering som gjev dei fullstendige valfordelingane i alle kroppane, finst nett når kvar lukka samanlikning går opp. Styrkar og grunnvekter kan variere frå kropp til kropp.
theorem global (samples : B → Sample V) :
    (∃ φ, ∀ b, Predict φ (samples b)) ↔ Test (paired (net samples)) :=
  (exists_congr (all_bodies samples)).trans (check_paired _)

theorem radius_zero {samples : B → Sample V} {x y : V} {d r : ℝ}
    (walk : Walk (paired (net samples)) x y d r) : r = 0 := by
  induction walk with
  | stay => rfl
  | add _ h ih =>
      have zero : ∀ ⦃x y d r⦄, paired (net samples) x y d r → r = 0 := by
        intro u v e s q
        rcases q with ⟨_,_,_,_,_,_,z⟩ | ⟨_,_,_,_,_,_,z⟩ <;> exact z
      rw [ih,zero h,add_zero]

--@ 6.6412 6.643 6.64302 | P | Kvar to sams vurderingar skil seg med ein konstant i kvar samanhengande del. Alle slike endringar er usynlege i vala.
theorem components_iff {samples : B → Sample V} {φ : V → ℝ} (ψ : V → ℝ)
    (h : ∀ b, Predict φ (samples b)) :
    (∀ b, Predict ψ (samples b)) ↔
    ∀ x y, Joined (paired (net samples)) x y → ψ y - φ y = ψ x - φ x := by
  constructor
  · intro h' x y p
    obtain ⟨d,r,w⟩ := p
    have zr := radius_zero w
    subst r
    have a := (fits_paired _ _).2 ((all_bodies samples φ).1 h)
    have b := (fits_paired _ _).2 ((all_bodies samples ψ).1 h')
    exact (exact_path a b w).2
  · intro same b
    apply (all_pairs ψ (samples b)).2
    intro i j
    rw [(all_pairs φ (samples b)).1 (h b) i j]
    have e : net samples ((samples b).body i) ((samples b).body j)
        (measured (samples b) i j) 0 := ⟨b,i,j,rfl,rfl,rfl,rfl⟩
    have k := same _ _ ⟨_,_,one (show paired (net samples) _ _ _ _ from Or.inl e)⟩
    linarith

--@ 6.643 6.64302 | P | Når to former ikkje heng saman, kan skilnaden mellom dei flyttast så mykje ein vil utan å flytte noko av vala.
theorem separate {samples : B → Sample V} {φ : V → ℝ} (h : ∀ b, Predict φ (samples b))
    {x y : V} (gap : ¬ Joined (paired (net samples)) x y) (c : ℝ) :
    ∃ ψ, (∀ b, Predict ψ (samples b)) ∧ ψ x = φ x + c ∧ ψ y = φ y := by
  classical
  let R := paired (net samples)
  let ψ := fun a => φ a + if Joined R x a then c else 0
  have xx : Joined R x x := ⟨0,0,.stay⟩
  refine ⟨ψ,(components_iff ψ h).2 ?_,by simp [ψ,xx],by simp [ψ,R,gap]⟩
  intro u v p
  have e : Joined R x u ↔ Joined R x v :=
    ⟨fun q => transitive q p,fun q => transitive q (symmetric (paired_both _) p)⟩
  simp [ψ,e]

end Panel
end Formlaere
