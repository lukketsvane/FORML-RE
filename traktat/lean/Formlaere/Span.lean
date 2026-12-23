import Formlaere.Gauge

/-! Eit steg på h gjev eit band om kvar stad k·h. Når det samla
utslaget får vere høgst r, er det r-k att etter k steg. Det første
opne mellomrommet mellom banda set ei skarp grense. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Gauge

def Linked (h r : ℝ) (n : ℕ) := n = 0 ∨ h + 2*n ≤ 2*r + 1
def Gap (h r : ℝ) (n : ℕ) := 2*r < h + 2*n + 1
def span (h r : ℝ) (n : ℕ) := r + n*(h-1)

variable {h T r x y : ℝ} {n : ℕ} {f : ℝ → ℝ}

theorem continuous_band (p : Meets h f) (n : ℕ) (joins : Linked h r n)
    (dx : 0 ≤ y-x) (near : y-x ≤ span h r n) : |f y-f x| ≤ r := by
  induction n with
  | zero =>
    simp only [span,Nat.cast_zero,zero_mul,add_zero] at near
    exact (p.slope x y).trans ((abs_of_nonneg dx).le.trans near)
  | succ k ih =>
    have j : h+2*((k:ℝ)+1) ≤ 2*r+1 := by simpa [Linked] using joins
    by_cases still : y-x ≤ span h r k
    · exact ih (.inr (by linarith)) still
    have b := budget p x y (↑(k+1:ℕ))
    rw [cone,Int.cast_natCast,abs_of_nonneg (Nat.cast_nonneg (k+1) : (0:ℝ) ≤ _),
        Nat.cast_succ] at b
    apply b.trans
    unfold span at near still
    rw [Nat.cast_succ] at near
    rw [← le_sub_iff_add_le',abs_le]
    constructor <;> nlinarith

--@ 5.1517 | P | Kjem me med n steg så langt at banda fram til og med det siste steget heng i hop, er alle avstandar fram til enden av det siste bandet sikra.
theorem enough (joins : Linked h r n) (near : T ≤ span h r n) : Safe h T r := by
  intro f p x y e
  rcases le_total x y with q|q
  · exact continuous_band p n joins (sub_nonneg.mpr q)
      ((le_abs_self _).trans (e.trans near))
  · rw [abs_sub_comm] at e ⊢
    exact continuous_band p n joins (sub_nonneg.mpr q)
      ((le_abs_self _).trans (e.trans near))

theorem below (one : 1 ≤ h) (t : ℝ) (n : ℕ) :
    min (t-n*(h-1)) (((n:ℝ)+1)*(h+1)-t) ≤ edge h t := by
  apply le_ciInf
  intro z
  unfold cone
  by_cases c : z ≤ (n:ℤ)
  · apply (min_le_left _ _).trans
    have q : (z:ℝ) ≤ n := by exact_mod_cast c
    nlinarith [le_abs_self (z:ℝ),le_abs_self (t-z*h),
      mul_nonneg (sub_nonneg.mpr q) (sub_nonneg.mpr one)]
  · apply (min_le_right _ _).trans
    have q : (n:ℝ)+1 ≤ z := by exact_mod_cast Int.add_one_le_of_lt (lt_of_not_ge c)
    nlinarith [le_abs_self (z:ℝ),neg_le_abs (t-z*h),
      mul_nonneg (sub_nonneg.mpr q) (show 0 ≤ h+1 by linarith)]

--@ 5.1517 5.1518 | P | Kvar stad i eit ope mellomrom mellom to band gjev større utslag enn grensa i målet av alle dei lågaste overslaga.
theorem exceeds (one : 1 ≤ h) (left : span h r n < x)
    (right : x < ((n:ℝ)+1)*(h+1)-r) : r < edge h x := by
  unfold span at left
  exact lt_of_lt_of_le (lt_min (by linarith) (by linarith)) (below one x n)

theorem necessary (one : 1 ≤ h) (p : 0 ≤ r) (gap : Gap h r n)
    (safe : Safe h T r) : T ≤ span h r n := by
  by_contra! hT
  have less : span h r n < ((n:ℝ)+1)*(h+1)-r := by
    unfold Gap at gap
    unfold span
    nlinarith
  obtain ⟨x,l,b⟩ := exists_between (lt_min hT less)
  have nx := le_trans (show 0 ≤ span h r n from add_nonneg p
    (mul_nonneg (Nat.cast_nonneg _) (sub_nonneg.mpr one))) l.le
  obtain ⟨t,u⟩ := lt_min_iff.mp b
  exact (not_le_of_gt (exceeds one l u)) ((universal h T r).mp safe x (by rw [abs_of_nonneg nx]; exact t.le))

theorem break_exists (h r : ℝ) : ∃ n, Linked h r n ∧ Gap h r n := by
  classical
  have any : ∃ n, Gap h r n := by
    obtain ⟨k,hk⟩ := exists_nat_gt (2*r-h)
    exact ⟨k,by unfold Gap; linarith [(Nat.cast_nonneg k : (0:ℝ) ≤ _)]⟩
  refine ⟨Nat.find any,?_,Nat.find_spec any⟩
  generalize e : Nat.find any = n
  cases n with
  | zero => exact Or.inl rfl
  | succ k =>
    have a := Nat.find_min any (m := k) (by rw [e]; exact k.lt_succ_self)
    unfold Gap at a
    right
    rw [Nat.cast_succ]
    linarith

--@ 5.1515 5.1517 | P | Ved steglengd minst éin og tillate utslag r er enden av siste samanhengande band lik r + n(h − 1). Større avstandar kan ikkje sikrast gjennom heile stykket.
theorem range_iff (one : 1 ≤ h) (p : 0 ≤ r)
    (j : Linked h r n) (b : Gap h r n) : Safe h T r ↔ T ≤ span h r n :=
  ⟨necessary one p b,enough j⟩

theorem short (hh : 0 ≤ h) (one : h ≤ 1) (p : 0 ≤ r) :
    Safe h T r ↔ T ≤ r := by
  constructor
  · intro s
    by_contra! gt
    have a : Meets h id := ⟨fun _ _ => le_rfl,fun x => by
      simpa [abs_of_nonneg hh] using one⟩
    have u := s id a 0 T (by simp [abs_of_nonneg (p.trans gt.le)])
    simp [abs_of_nonneg (p.trans gt.le)] at u
    exact (not_le_of_gt gt) u
  · exact fun b _ f x y q => (f.slope x y).trans (q.trans b)

end Gauge
end Formlaere
