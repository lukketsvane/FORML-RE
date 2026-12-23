import Formlaere.Route

/-! To personar med like mykje innverknad. Kvar har to mål.
Ein viss brøk av vekta vert flytt frå det eine målet til det
andre hjå den første. Kvar av dei to får same sum som før. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Direct
namespace Pair
open Transport

structure Case where
  q : ℝ
  r : ℝ
  pos : 0 < q
  below : q ≤ 1
  left : 0 ≤ r
  right : r ≤ 1

variable (m : Case)

def now := m.q * (1-m.r)

theorem in_range : 0 ≤ now m ∧ now m ≤ m.q :=
  ⟨mul_nonneg m.pos.le (sub_nonneg.mpr m.right),
    mul_le_of_le_one_right m.pos.le (sub_le_self _ m.left)⟩

def s : Setting Bool Bool where
  w _ := 1/2
  own a k := if a then if k then m.q else 1-m.q else 1/2
  pos _ := by norm_num
  norm := by simp [Fintype.sum_bool]
  share a k := by
    cases a <;> cases k <;> simp <;> linarith [m.pos,m.below]
  rule a := by cases a <;> simp [Fintype.sum_bool]

def v : Outcome Bool Bool where
  W a k := if a then if k then now m/2 else (1-now m)/2 else 1/4
  nn a k := by
    cases a <;> cases k <;> simp <;> linarith [m.below,(in_range m).1,(in_range m).2]
  norm := by simp [Fintype.sum_bool]; ring

theorem same (a : Bool) : gets (v m) a = 1/2 := by
  cases a <;> simp [gets,v,Fintype.sum_bool] <;> ring

theorem base (a : Bool) : both (s m) (v m) a = 1 := by
  rw [both,same]
  norm_num [s]

theorem cap_other : cap (s m) (v m) false = 1/2 := by
  refine le_antisymm ?_ ?_
  · exact ((cap_iff (s m) (v m) false _).mp le_rfl).1
  · rw [cap_iff]
    norm_num [s,v]

theorem cap_first : cap (s m) (v m) true = (1-m.r)/2 := by
  refine le_antisymm ?_ ?_
  · have a := ((cap_iff (s m) (v m) true _).mp le_rfl).2 true
    change cap (s m) (v m) true * m.q ≤ m.q*(1-m.r)/2 at a
    apply le_of_mul_le_mul_right _ m.pos
    linarith
  · rw [cap_iff]
    constructor
    · change (1-m.r)/2 ≤ 1/2
      linarith [m.left]
    · intro k
      cases k <;> simp [s,v,now] <;> linarith [m.left]

--@ 6.7042 6.70421 6.7043 6.70431 | P | Flyttar me brøken r av vekta frå det eine målet til det andre hjå den første, kan den samla overføringa til andre vere kvart tal frå r til éin, og berre desse. Den opphavlege delen på målet må vere positiv.
theorem interval (t : ℝ) :
    Realised (s m) (v m) t ↔ m.r ≤ t ∧ t ≤ 1 := by
  rw [possible,Limits,Fintype.sum_bool,cap_first,cap_other]
  constructor
  · rintro ⟨_,u,_,h⟩
    have e := (h true).1
    rw [base,cap_first] at e
    exact ⟨by linarith,u⟩
  · rintro ⟨lo,hi⟩
    have nn := m.left.trans lo
    refine ⟨nn,hi,by linarith,?_⟩
    intro i
    rw [base]
    cases i
    · rw [cap_other]; constructor <;> linarith
    · rw [cap_first]; constructor <;> linarith

--@ 6.7043 6.70432 | P | Ved heilt bortfall av målet må begge ha gjeve all si vekt til den andre. Det gjeld same kor lita den opphavlege delen på målet var, berre han var positiv.
theorem forced (gone : m.r = 1) (p : Plan Bool Bool)
    (h : weight (s m) p = (v m).W) : ∀ a, p.γ a = 1 := by
  have b := (interval m (passed (s m) p)).mp ⟨p,h,rfl⟩
  rw [gone] at b
  have z := b.1
  unfold passed at z
  rw [Fintype.sum_bool] at z
  change 1 ≤ 1/2*p.γ true + 1/2*p.γ false at z
  intro a
  cases a <;> linarith [p.limit false,p.limit true]

theorem positive_before : 0 < (s m).w true * (s m).own true true :=
  mul_pos (by norm_num [s]) m.pos

--@ 6.7042 6.70421 | D | Utan endring av målvektene er både inga overføring og full overføring mogleg. I begge tilfella er heile vurderinga lik ved sams bilete av kvart mål.
theorem endpoints (h : m.r = 0) :
    ∃ p q : Plan Bool Bool,
      weight (s m) p = (v m).W ∧ weight (s m) q = (v m).W ∧
      (∀ a, p.γ a = 0) ∧ (∀ a, q.γ a = 1) ∧
      ∀ u : Bool → Bool → ℝ,
      (∑ a, (s m).w a * judge (s m) p (fun _ => u) a) =
      (∑ a, (s m).w a * judge (s m) q (fun _ => u) a) := by
  obtain ⟨p,hp,u⟩ := (interval m 0).mpr ⟨h.le,zero_le_one⟩
  obtain ⟨q,hq,w⟩ := (interval m 1).mpr ⟨m.right,le_rfl⟩
  unfold passed at u w
  rw [Fintype.sum_bool] at u w
  change 1/2*p.γ true + 1/2*p.γ false = 0 at u
  change 1/2*q.γ true + 1/2*q.γ false = 1 at w
  refine ⟨p,q,hp,hq,?_,?_,?_⟩
  · intro a; cases a <;> linarith [gamma p false,gamma p true]
  · intro a; cases a <;> linarith [q.limit false,q.limit true]
  · intro d
    rw [common,common,hp,hq]

--@ 6.7042 6.70421 6.7043 6.70431 | P | Kvar person rår over halvparten og får halvparten til saman på sine eigne mål. Berre to av dei fire einskilde målvektene skiftar. Dei ligg hjå den same personen.
theorem shares : (∀ a, (s m).w a = 1/2 ∧ gets (v m) a = 1/2) ∧
    (v m).W true true = (1-m.r) * ((s m).w true * (s m).own true true) ∧
    (v m).W true false = (s m).w true * (s m).own true false +
      m.r * ((s m).w true * (s m).own true true) ∧
    (∀ k, (v m).W false k = (s m).w false * (s m).own false k) := by
  refine ⟨fun a => ⟨rfl,same m a⟩,?_,?_,?_⟩
  · simp [v,now,s]; ring
  · simp [v,now,s]; ring
  · intro k; norm_num [v,s]

--@ 6.70432 | D | Same kva positiv grense me set, kan ei flytting av mindre vekt enn dette mellom to mål hos éin person tvinge fram full overføring frå begge. Me varierer her den opphavlege delen på det første målet.
theorem small {δ : ℝ} (p : 0 < δ) :
    ∃ c : Case, c.r = 1 ∧ 0 < c.q/2 ∧ c.q/2 < δ ∧
      Realised (s c) (v c) 1 ∧
      ∀ a : Plan Bool Bool, weight (s c) a = (v c).W → ∀ i, a.γ i = 1 := by
  let c : Case := ⟨min δ (1/2),1,lt_min p (by norm_num),
    (min_le_right _ _).trans (by norm_num),zero_le_one,le_rfl⟩
  refine ⟨c,rfl,half_pos c.pos,?_,(interval c 1).2 ⟨le_rfl,le_rfl⟩,forced c rfl⟩
  have a : c.q ≤ δ := min_le_left _ _
  linarith

--@ 6.7042 6.70421 6.7043 6.70431 | P | Når to rår like mykje og måla til kvar får halvparten, har begge gjeve like stor del av innverknaden sin til den andre. Denne delen er lik den samla vekta som kryssar mellom dei.
theorem equal (p : Plan Bool Bool) (h : weight (s m) p = (v m).W) :
    ∀ a, p.γ a = passed (s m) p := by
  have g : (∑ k, weight (s m) p true k) = 1/2 := by rw [h]; exact same m _
  have j := p.norm false
  simp only [Fintype.sum_bool,p.diag,add_zero] at j
  simp only [weight,Fintype.sum_bool,given,part,p.diag,mul_zero,zero_add] at g
  simp only [s,if_true,Bool.false_eq_true,if_false] at g
  have e : p.γ false = p.γ true := by linarith
  intro a
  unfold passed
  rw [Fintype.sum_bool]
  cases a <;> simp only [s,e] <;> ring

--@ 6.70431 | P | Dei moglege delane ein og ein kan ha gjeve, er heilt dei same som for begge under eitt.
theorem each (t : ℝ) :
    (∃ p : Plan Bool Bool, weight (s m) p = (v m).W ∧ ∀ a, p.γ a = t) ↔
      m.r ≤ t ∧ t ≤ 1 := by
  rw [← interval]
  constructor
  · rintro ⟨p,h,z⟩
    exact ⟨p,h,(equal m p h true).symm.trans (z true)⟩
  · rintro ⟨p,h,z⟩
    exact ⟨p,h,fun a => (equal m p h a).trans z⟩

end Pair
end Direct
end Formlaere
