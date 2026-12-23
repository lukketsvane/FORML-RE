import Formlaere.Choice

/-! Eit argument for ein heil grenseovergang. Det er ikkje nok å vite
kva som måtte gjelde om ei grense fanst. -/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Limits
open Filter Topology

--@ 6.741 6.742 | P | For ei jamt avgrensa fylgje av reelle vektorar er det nok å kjenne att kvar delgrense som den same vektoren.
theorem determined {I N : Type} {L : Filter N} {F : N → I → ℝ} {a : I → ℝ}
    {l u : ℝ} (bounded : ∀ n i, l ≤ F n i ∧ F n i ≤ u)
    (test : ∀ (K : Filter N) [K.NeBot], K ≤ L → ∀ z, Tendsto F K (𝓝 z) → z = a) :
    Tendsto F L (𝓝 a) := by
  have box : IsCompact (Set.univ.pi (fun _ : I => Set.Icc l u)) :=
    isCompact_univ_pi (fun _ => isCompact_Icc)
  apply box.tendsto_nhds_of_unique_mapClusterPt
  · exact Filter.Eventually.of_forall (fun n i _ => bounded n i)
  · intro z _ h
    let K := comap F (𝓝 z) ⊓ L
    haveI : K.NeBot := neBot_inf_comap_iff_map'.mpr h
    exact test K inf_le_right z (tendsto_iff_comap.mpr inf_le_left)

end Limits
end Formlaere
