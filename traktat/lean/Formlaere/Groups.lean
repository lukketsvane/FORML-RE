import Formlaere.Absorption

/-! Skil to tidsskalaer. Den raske, interne overgangen er den same når
vekta som går ut og vekta som stansar går mot null. Grupper kan ha ulik
storleik. Ingen delgrense eller semje er føresett. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Groups
open Access Filter Topology
variable {I H : Type} [Fintype I]

def act (P : I → I → ℝ) (z : I → ℝ) (i : I) := ∑ j, P i j * z j

structure Fast (I H : Type) [Fintype I] where
  group : I → H
  rep : H → I
  repr : ∀ h, group (rep h) = h
  P : I → I → ℝ
  pos : ∀ i j, 0 ≤ P i j
  rows : ∀ i, ∑ j, P i j = 1
  stays : ∀ i j, 0 < P i j → group i = group j
  each : ∀ i j, group i = group j → Path (fun i j => 0 < P i j) i j
  π : H → I → ℝ
  pi_pos : ∀ h i, 0 ≤ π h i
  support : ∀ h i, π h i ≠ 0 → group i = h
  steady : ∀ h j, ∑ i, π h i * P i j = π h j

variable (b : Fast I H)

def average (h : H) (z : I → ℝ) := ∑ i, b.π h i * z i

theorem stationary (h : H) (z : I → ℝ) :
    average b h (act b.P z) = average b h z := by
  simp only [average,act,Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro j _
  simp_rw [← mul_assoc,← Finset.sum_mul,b.steady]

--@ 6.741 6.742 | P | Kvar funksjon som er lik sitt eige middel ved det faste interne steget, er konstant på kvar gruppe som er bunden saman i begge retningar.
theorem consensus {z : I → ℝ} (harmonic : ∀ i, z i = act b.P z i)
    (u v : I) (same : b.group u = b.group v) : z u = z v := by
  classical
  let members := Finset.univ.filter (fun i => b.group i = b.group u)
  have mem (i : I) (h : b.group i = b.group u) : i ∈ members := by simp [members,h]
  obtain ⟨i,hi,top⟩ := Finset.exists_max_image members z ⟨u,mem u rfl⟩
  have gi := (Finset.mem_filter.mp hi).2
  have follow : ∀ a c, b.group a = b.group u ∧ z a = z i → 0 < b.P a c →
      b.group c = b.group u ∧ z c = z i := by
    rintro a c ⟨ga,eq⟩ step
    have gc := (b.stays a c step).symm.trans ga
    refine ⟨gc,?_⟩
    by_contra ne
    have lt := lt_of_le_of_ne (top c (mem c gc)) ne
    have less : act b.P z a < ∑ j, b.P a j * z i := by
      apply Finset.sum_lt_sum
      · intro j _
        rcases (b.pos a j).eq_or_lt with e|p
        · rw [← e,zero_mul,zero_mul]
        exact mul_le_mul_of_nonneg_left (top j (mem j ((b.stays a j p).symm.trans ga))) p.le
      · exact ⟨c,Finset.mem_univ _,mul_lt_mul_of_pos_left lt step⟩
    rw [← Finset.sum_mul,b.rows,one_mul,← harmonic a,eq] at less
    exact (lt_irrefl _ less)
  have all (j : I) (gj : b.group j = b.group u) : z j = z i :=
    (invariant (fun k => b.group k = b.group u ∧ z k = z i) ⟨gi,rfl⟩ follow
      (b.each i j (gi.trans gj.symm))).2
  exact (all u rfl).trans (all v same.symm).symm

def rate (s : I → ℝ) (U : I → I → ℝ) (i : I) := s i + ∑ j, U i j

def Step (s : I → ℝ) (U : I → I → ℝ) (a : I → ℝ) (t : ℝ) (z : I → ℝ) :=
  ∀ i, z i = (1-t*rate s U i) * act b.P z i + t * (s i*a i + act U z i)

variable {s : I → ℝ} {U : I → I → ℝ} {a z : I → ℝ}

--@ 6.741 6.742 | P | Ved kvar positiv skala fell det interne leddet bort etter vekting med den stasjonære fordelinga. Før grensa står eit eksakt balanserekneskap att.
theorem averaging {t : ℝ} (pos : 0 < t) (eq : Step b s U a t z) (h : H) :
    average b h (fun i => rate s U i * act b.P z i) =
    average b h (fun i => s i * a i) + average b h (act U z) := by
  apply mul_left_cancel₀ pos.ne'
  have k : average b h z = average b h (act b.P z) -
      t * average b h (fun i => rate s U i * act b.P z i) +
      t * (average b h (fun i => s i * a i) + average b h (act U z)) := by
    unfold average
    rw [Finset.mul_sum,← Finset.sum_sub_distrib,← Finset.sum_add_distrib,
      Finset.mul_sum,← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    have e := congrArg (fun x => b.π h i * x) (eq i)
    dsimp only at e ⊢
    linarith only [e]
  rw [stationary] at k
  linarith

variable {N : Type} {L : Filter N} [L.NeBot] {t : N → ℝ} {F : N → I → ℝ}

omit [L.NeBot] in
theorem act_limit (P : I → I → ℝ) (conv : Tendsto F L (𝓝 z)) (i : I) :
    Tendsto (fun n => act P (F n) i) L (𝓝 (act P z i)) :=
  tendsto_finset_sum Finset.univ fun j _ =>
    ((tendsto_pi_nhds.mp conv) j).const_mul (P i j)

--@ 6.741 6.742 | P | Kvar delgrense løyser den interne middellikninga. Når skalaen minkar, krev me inga bestemt fart.
theorem limit_internal (zero : Tendsto t L (𝓝 0)) (conv : Tendsto F L (𝓝 z))
    (eq : ∀ n, Step b s U a (t n) (F n)) (i : I) : z i = act b.P z i := by
  have k := (((zero.mul_const (rate s U i)).const_sub 1).mul (act_limit b.P conv i)).add
    (zero.mul ((act_limit U conv i).const_add (s i*a i)))
  have eqn : (fun n => (1-t n*rate s U i)*act b.P (F n) i +
      t n*(s i*a i + act U (F n) i)) = (fun n => F n i) := funext fun n => (eq n i).symm
  rw [eqn] at k
  simpa only [zero_mul,sub_zero,one_mul,add_zero] using
    tendsto_nhds_unique ((tendsto_pi_nhds.mp conv) i) k

--@ 6.742 | P | Balansen i gjennomsnitt overlever grenseovergangen. Ho avgjer kva for eit felles tal gruppa nærmar seg.
theorem limit_average (pos : ∀ n, 0 < t n) (conv : Tendsto F L (𝓝 z))
    (eq : ∀ n, Step b s U a (t n) (F n)) (h : H) :
    average b h (fun i => rate s U i * act b.P z i) =
    average b h (fun i => s i * a i) + average b h (act U z) := by
  have fwd : Tendsto (fun n => average b h (fun i => rate s U i * act b.P (F n) i)) L
      (𝓝 (average b h (fun i => rate s U i * act b.P z i))) :=
    tendsto_finset_sum Finset.univ (fun i _ =>
      ((act_limit b.P conv i).const_mul (rate s U i)).const_mul (b.π h i))
  have back : Tendsto (fun n => average b h (act U (F n))) L (𝓝 (average b h (act U z))) :=
    tendsto_finset_sum Finset.univ fun i _ => (act_limit U conv i).const_mul (b.π h i)
  apply tendsto_nhds_unique fwd
  exact (back.const_add (average b h (fun i => s i * a i))).congr'
    (Filter.Eventually.of_forall fun n => (averaging b (pos n) (eq n) h).symm)

end Groups
end Formlaere
