import Formlaere.Nesting

/-!
Fire innstillingar frå låst på den eine sida til låst på den andre.
Oppgåva er å skilje eit kjent nabopar. Me vel begge mellommerka før me
får vite kva par. Det er den høgaste av tre minste feilsjansar som tel.
Det er ikkje føresett at merka må stå symmetrisk.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc

def worst (n : ℕ) (u v : ℝ) :=
  max (twice n 0 u) (max (twice n u v) (twice n v 1))

def Balanced (n : ℕ) (p : ℝ) :=
  0 < p ∧ p < 1/2 ∧ twice n p (1-p) = (1-p)^n

def Optimal (n : ℕ) (u v : ℝ) :=
  Prob u ∧ u ≤ v ∧ Prob v ∧
  ∀ x y, Prob x → x ≤ y → Prob y → worst n u v ≤ worst n x y

variable {p q u v : ℝ} {n : ℕ}

theorem continuous_pair (n : ℕ) : Continuous (fun p => twice n p (1-p)) := by
  have one (xs : Fin n → Bool) : Continuous (fun p => joint n p xs) := by
    unfold joint
    apply continuous_finset_prod
    intro i _
    unfold law
    cases xs i <;> simp <;> fun_prop
  unfold twice common
  apply continuous_finset_sum
  intro xs _
  exact (one xs).min ((one xs).comp (continuous_const.sub continuous_id))

--@ 6.64318 6.643181 | P | For kvart positivt tal på forsøk finst eit merke strengt mellom 0 og ein halv som jamnar ut dei tre feilsjansane.
theorem crossing (hn : 0 < n) : ∃ p, Balanced n p := by
  let g (p : ℝ) := twice n p (1-p) - (1-p)^n
  have cont : Continuous g := (continuous_pair n).sub (by fun_prop)
  have starting : g 0 < 0 := by
    unfold g
    rw [sub_zero,(anchored (s := 1) (by norm_num [Prob]) n).1,sub_self,zero_pow hn.ne',one_pow]
    norm_num
  have ending : 0 < g (1/2) := by
    unfold g
    rw [show (1:ℝ)-1/2 = 1/2 by norm_num,diagonal (by norm_num [Prob])]
    exact sub_pos.mpr (pow_lt_one₀ (by norm_num) (by norm_num) hn.ne')
  obtain ⟨p,hp,e⟩ := intermediate_value_Icc (show (0:ℝ) ≤ 1/2 by norm_num)
    cont.continuousOn ⟨starting.le,ending.le⟩
  have l := lt_of_le_of_ne hp.1 (fun eq => ne_of_lt starting ((congrArg g eq).trans e))
  have r := lt_of_le_of_ne hp.2 (fun eq => ne_of_lt ending (e.symm.trans (congrArg g eq)))
  exact ⟨p,l,r,sub_eq_zero.mp e⟩

theorem mem (balanced : Balanced n p) :
    Prob p ∧ p < 1-p ∧ Prob (1-p) := by
  obtain ⟨h,g,_⟩ := balanced
  exact ⟨⟨h.le,by linarith⟩,by linarith,by constructor <;> linarith⟩

--@ 6.64318 | P | Dei tre vanskegradene er like ved den løysinga. Den doble feilsjansen er (1 − p) i n-te potens.
theorem value (balanced : Balanced n p) : worst n p (1-p) = (1-p)^n := by
  obtain ⟨l,_,u⟩ := mem balanced
  simp only [worst,(anchored l n).1,(anchored u n).2,balanced.2.2,max_self]

--@ 6.64318 6.643181 | P | Alle andre plasseringar av merka, også usymmetriske, aukar den største av dei tre feilsjansane strengt.
theorem strict_best (hn : 0 < n) (balanced : Balanced n p)
    (hu : Prob u) (ord : u ≤ v) (hv : Prob v) (other : ¬ (u = p ∧ v = 1-p)) :
    worst n p (1-p) < worst n u v := by
  rw [value balanced,worst,(anchored hu n).1,(anchored hv n).2]
  obtain ⟨l,_,r⟩ := mem balanced
  rcases lt_or_ge u p with h|h
  · exact lt_of_lt_of_le (pow_lt_pow_left₀ (by linarith : 1-p < 1-u) r.1 hn.ne') (le_max_left _ _)
  rcases lt_or_ge (1-p) v with k|k
  · exact lt_of_lt_of_le (pow_lt_pow_left₀ k r.1 hn.ne')
      (le_trans (le_max_right _ _) (le_max_right _ _))
  have ne : p < u ∨ v < 1-p := by
    by_contra! no
    exact other ⟨le_antisymm no.1 h,le_antisymm k no.2⟩
  have inner := nesting l r hn h ord k ne
  rw [balanced.2.2] at inner
  exact lt_of_lt_of_le inner (le_trans (le_max_left _ _) (le_max_right _ _))

theorem optimum (hn : 0 < n) (balanced : Balanced n p) : Optimal n p (1-p) := by
  obtain ⟨l,k,r⟩ := mem balanced
  refine ⟨l,k.le,r,?_⟩
  intro a b ha le hb
  by_cases e : a=p ∧ b=1-p
  · obtain ⟨rfl,rfl⟩ := e
    exact le_rfl
  · exact (strict_best hn balanced ha le hb e).le

--@ 6.64318 6.643181 | P | For kvart positivt tal på forsøk er dei to beste merka eintydige. Dei står symmetrisk og er gjevne av éi likning.
theorem characterize (hn : 0 < n) : Optimal n u v ↔ Balanced n u ∧ v = 1-u := by
  constructor
  · obtain ⟨p,hp⟩ := crossing hn
    rintro ⟨hu,ord,hv,smallest⟩
    obtain ⟨l,k,r⟩ := mem hp
    have e : u=p ∧ v=1-p := by
      by_contra h
      exact (not_lt_of_ge (smallest p (1-p) l k.le r)) (strict_best hn hp hu ord hv h)
    rw [e.1,e.2]
    exact ⟨hp,rfl⟩
  · rintro ⟨h,rfl⟩
    exact optimum hn h

--@ 6.64318 | P | Eit og berre eitt par er best blant alle ordna merke, også om ein kunne ha valt samanfallande merke.
theorem unique (hn : 0 < n) : ∃! pair : ℝ × ℝ, Optimal n pair.1 pair.2 := by
  obtain ⟨p,hp⟩ := crossing hn
  refine ⟨(p,1-p),optimum hn hp,?_⟩
  rintro ⟨u,v⟩ ⟨hu,ord,hv,best⟩
  obtain ⟨l,k,r⟩ := mem hp
  have e : u=p ∧ v=1-p := by
    by_contra h
    exact (not_lt_of_ge (best p (1-p) l k.le r)) (strict_best hn hp hu ord hv h)
  exact Prod.ext e.1 e.2

end Risk
end Formlaere
