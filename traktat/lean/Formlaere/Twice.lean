import Formlaere.Four

/-! Same to innstillingar. Ved to forsøk kan dei to observasjonane
vere ulike. Då står dei to symmetriske framlegga likt. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Risk
open Arc Real

--@ 6.643181 | P | For éin observasjon er den doble feilsjansen éin minus avstanden mellom sannsyna, i rett orden.
theorem one {u v : ℝ} (le : u ≤ v) : twice 1 u v = 1-(v-u) := by
  let e : (Fin 1 → Bool) ≃ Bool :=
    ⟨fun f => f 0,fun j _ => j,by intro f; funext i; rw [Subsingleton.elim i (0:Fin 1)],fun _ => rfl⟩
  let f (i : Bool) := min (law u i) (law v i)
  unfold twice common
  rw [Fintype.sum_equiv e _ f (by intro xs; simp [f,e,joint]),Fintype.sum_bool]
  simp only [f,law,if_true,Bool.false_eq_true,if_false,min_eq_left le,
      min_eq_right (sub_le_sub_left le 1)]
  ring

--@ 6.643181 | P | Ved to observasjonar og to spegelvende sannsyn er den minste summen av dei to feilsannsyna nøyaktig den same som med éin observasjon.
theorem two_middle {p : ℝ} (small : p ≤ 1/2) : twice 2 p (1-p) = 2*p := by
  let f (x : Bool × Bool) :=
    min (law p x.1 * law p x.2) (law (1-p) x.1 * law (1-p) x.2)
  have e : twice 2 p (1-p) = ∑ x, f x := by
    unfold twice common
    apply Fintype.sum_equiv (piFinTwoEquiv (fun _ => Bool))
    intro xs
    simp only [joint,Fin.prod_univ_two]
    rfl
  have cmp : p*p ≤ (1-p)*(1-p) := by linarith
  rw [e,Fintype.sum_prod_type]
  simp only [Fintype.sum_bool,f,law,if_true,Bool.false_eq_true,if_false,sub_sub_cancel,
      min_eq_left cmp,min_eq_right cmp,mul_comm (1-p) p,min_self]
  ring

--@ 6.643181 | P | Med éi avlesing er merka ved ein tredel og to tredelar dei beste, også når dei to mellommerka står heilt fritt. Feilsjansen er då ein tredel.
theorem first :
    Optimal 1 (1/3) (2/3) ∧ worst 1 (1/3) (2/3) / 2 = 1/3 := by
  have h : Balanced 1 (1/3) := by
    refine ⟨by norm_num,by norm_num,?_⟩
    rw [one (by norm_num)]
    norm_num
  have ok := optimum (by norm_num) h
  have answer := value h
  norm_num at ok answer
  exact ⟨ok,by rw [answer]; norm_num⟩

--@ 6.643181 | P | Med to avlesingar er merka ved 2 − kvadratrota av 3 og kvadratrota av 3 − 1 dei beste. Den største av feilsjansane i dei tre para er då 2 − kvadratrota av 3.
theorem second :
    Optimal 2 (2-√3) (√3-1) ∧ worst 2 (2-√3) (√3-1) / 2 = 2-√3 := by
  have sq := sq_sqrt (by norm_num : (0:ℝ) ≤ 3)
  have nn := sqrt_nonneg (3:ℝ)
  have s : 2-√3 < 1/2 := by nlinarith
  have h : Balanced 2 (2-√3) := by
    refine ⟨by nlinarith,s,?_⟩
    rw [two_middle s.le]
    linarith
  rw [show √3-1 = 1-(2-√3) by ring,value h]
  exact ⟨optimum (by norm_num) h,by linarith⟩

--@ 6.643181 | D | Står merka frå eitt forsøk i ro, er den største av dei tre feilsjansane framleis ein tredel etter to forsøk. Talet for dei beste nye merka, 2 − kvadratrota av 3, er mindre.
theorem staying :
    worst 2 (1/3) (2/3) / 2 = 1/3 ∧ 2-√3 < (1:ℝ)/3 := by
  have a : Prob (1/3) := by norm_num [Prob]
  have b : Prob (2/3) := by norm_num [Prob]
  have c := two_middle (show (1:ℝ)/3 ≤ 1/2 by norm_num)
  norm_num at c
  rw [worst,(anchored a 2).1,(anchored b 2).2,c]
  exact ⟨by norm_num,by nlinarith [sq_sqrt (by norm_num : (0:ℝ) ≤ 3),sqrt_nonneg (3:ℝ)]⟩

end Risk
end Formlaere
