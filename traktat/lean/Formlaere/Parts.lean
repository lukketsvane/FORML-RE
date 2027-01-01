import Mathlib.Topology.Order.DenselyOrdered
import Mathlib.Analysis.Normed.Module.Convex
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Topology.Connected.Clopen

/-!
Eitt presist val av algebra. Delane er regulært lukka mengder.
Eit linjestykke lever i si eiga line, ei plan flate i sitt eige plan.
Me krev ikkje atomfridom av eit valt sett objekt eller av eit rutenett.
-/
set_option autoImplicit false
noncomputable section
namespace Formlaere
namespace Parts
open Set

variable {X : Type} [TopologicalSpace X] {s t : Set X}

def Shape (s : Set X) := closure (interior s) = s

theorem closed (hs : Shape s) : IsClosed s := by
  rw [← show closure (interior s) = s from hs]
  exact isClosed_closure

theorem regular (h : IsOpen s) : Shape (closure s) :=
  subset_antisymm isClosed_closure.closure_interior_subset
    (closure_mono h.subset_interior_closure)

def overlap (s t : Set X) := closure (interior (s ∩ t))
def remove (s t : Set X) := closure (interior (s \ t))

--@ 1.61 1.6101 1.64 | M | Union, regulert snitt og regulert differanse held seg i den valde algebraen av regulært lukka mengder.
theorem operations (hs : Shape s) (ht : Shape t) :
    Shape (s ∪ t) ∧ Shape (overlap s t) ∧ Shape (remove s t) := by
  refine ⟨?_,regular isOpen_interior,regular isOpen_interior⟩
  apply subset_antisymm ((closed hs).union (closed ht)).closure_interior_subset
  have h : closure (interior s) ∪ closure (interior t) ⊆ closure (interior (s ∪ t)) :=
    union_subset (closure_mono (interior_mono subset_union_left))
      (closure_mono (interior_mono subset_union_right))
  rwa [show closure (interior s) = s from hs, show closure (interior t) = t from ht] at h

--@ 1.6101 1.64 | M | Etter ei omskriving er resten og den nye delen ei form i den same algebraen.
theorem rewrite (hs : Shape s) (ht : Shape t) {u : Set X} (hu : Shape u) :
    Shape (remove s t ∪ u) :=
  (operations (operations hs ht).2.2 hu).1

--@ 1.6101 | P | Kvar ikkje-tom regulært lukka mengd i eit samanhengande Hausdorff-rom med minst to punkt har ei ekte, ikkje-tom regulært lukka delmengd.
theorem atomless [T2Space X] [PreconnectedSpace X] [Nontrivial X]
    (hs : Shape s) (full : s.Nonempty) :
    ∃ t : Set X, Shape t ∧ t.Nonempty ∧ t ⊂ s := by
  have inside : (interior s).Nonempty := by
    apply nonempty_iff_ne_empty.mpr
    intro e
    have := show closure (interior s) = s from hs
    rw [e,closure_empty] at this
    exact full.ne_empty this.symm
  obtain ⟨x,hx⟩ := inside
  have second : ∃ y ∈ interior s, y ≠ x := by
    by_contra h
    have e : interior s = {x} := by
      apply subset_antisymm
      · intro w hw
        exact mem_singleton_iff.mpr (Classical.byContradiction fun ne => h ⟨w,hw,ne⟩)
      · exact singleton_subset_iff.mpr hx
    have c : IsClopen ({x} : Set X) := ⟨isClosed_singleton,e ▸ isOpen_interior⟩
    obtain ⟨z,hz⟩ := exists_ne x
    have hz' : z ∈ ({x} : Set X) := by rw [c.eq_univ (singleton_nonempty x)]; trivial
    exact hz (mem_singleton_iff.mp hz')
  obtain ⟨y,hy,ne⟩ := second
  obtain ⟨u,v,ou,ov,xu,yv,uv⟩ := t2_separation ne.symm
  refine ⟨closure (u ∩ interior s),regular (ou.inter isOpen_interior),
    ⟨x,subset_closure ⟨xu,hx⟩⟩,?_⟩
  have sub : closure (u ∩ interior s) ⊆ s :=
    closure_minimal (fun _ hw => interior_subset hw.2) (closed hs)
  apply (ssubset_iff_of_subset sub).mpr
  refine ⟨y,interior_subset hy,?_⟩
  have away : closure (u ∩ interior s) ⊆ vᶜ :=
    closure_minimal (fun _ hw => Set.disjoint_left.mp uv hw.1) ov.isClosed_compl
  exact fun h => away h yv

--@ 1.6101 | P | I kvar positiv endeleg dimensjon, så også i éin, to og tre, har kvar ikkje-tom regulært lukka mengd ei ekte, ikkje-tom regulært lukka delmengd.
theorem euclidean (n : ℕ) {s : Set (Fin (n+1) → ℝ)}
    (hs : Shape s) (full : s.Nonempty) :
    ∃ t : Set (Fin (n+1) → ℝ), Shape t ∧ t.Nonempty ∧ t ⊂ s :=
  atomless hs full

--@ 1.6101 1.61011 | D | Eit stykke som kryssar skøyten ligg i summen. Det ligg i ingen av dei to opphavlege stykka. Det finst uavhengig av om skøyten vart lagra.
theorem seam {a b c x y : ℝ} (ax : a < x) (xb : x < b) (by' : b < y) (yc : y < c) :
    Icc a b ∪ Icc b c = Icc a c ∧ Shape (Icc x y) ∧
    Icc x y ⊆ Icc a b ∪ Icc b c ∧ ¬ Icc x y ⊆ Icc a b ∧ ¬ Icc x y ⊆ Icc b c := by
  have xy := xb.trans by'
  have e := Icc_union_Icc_eq_Icc (ax.trans xb).le (by'.trans yc).le
  refine ⟨e,closure_interior_Icc xy.ne,?_,?_,?_⟩
  · rw [e]
    exact Icc_subset_Icc ax.le yc.le
  · exact fun h => not_le_of_gt by' (h (right_mem_Icc.mpr xy.le)).2
  · exact fun h => not_le_of_gt xb (h (left_mem_Icc.mpr xy.le)).1

--@ 1.6101 | P | Når ei delform er fjerna og sett inn att, får me nøyaktig den same forma. Også punkt på grensa er med.
theorem return_part (hs : Shape s) (ht : Shape t) (h : t ⊆ s) :
    remove s t ∪ t = s := by
  apply subset_antisymm (union_subset
    (closure_minimal (interior_subset.trans diff_subset) (closed hs)) h)
  have cut : interior s ⊆ remove s t ∪ t := by
    intro x hx
    by_cases inT : x ∈ t
    · exact .inr inT
    apply Or.inl
    apply subset_closure
    apply interior_maximal (show interior s ∩ tᶜ ⊆ s \ t from
      fun _ hw => ⟨interior_subset hw.1,hw.2⟩) (isOpen_interior.inter (closed ht).isOpen_compl)
    exact ⟨hx,inT⟩
  have finish := closure_minimal cut ((closed (operations hs ht).2.2).union (closed ht))
  rwa [show closure (interior s) = s from hs] at finish

--@ 1.6101 1.61011 | P | Tek me ut eit stykke tvers over skøyten, er det dei to nye endepunkta som avgrensar restane. Den gamle skøyten finst ikkje att.
theorem cut {a b c x y : ℝ} (ax : a < x) (xb : x < b) (by' : b < y) (yc : y < c) :
    remove (Icc a b ∪ Icc b c) (Icc x y) = Icc a x ∪ Icc y c := by
  rw [(seam ax xb by' yc).1]
  have h : Icc a c \ Icc x y = Ico a x ∪ Ioc y c := by
    ext z
    simp only [mem_diff,mem_union,mem_Icc,mem_Ico,mem_Ioc]
    constructor
    · rintro ⟨⟨az,zc⟩,out⟩
      rcases lt_or_ge z x with lt|le
      · exact .inl ⟨az,lt⟩
      · exact .inr ⟨lt_of_not_ge (fun zy => out ⟨le,zy⟩),zc⟩
    · rintro (⟨az,zx⟩ | ⟨yz,zc⟩)
      · exact ⟨⟨az,by linarith⟩,fun h => not_le_of_gt zx h.1⟩
      · exact ⟨⟨by linarith,zc⟩,fun h => not_le_of_gt yz h.2⟩
  unfold remove
  rw [h]
  apply subset_antisymm
  · have e := closure_mono (interior_subset (s := Ico a x ∪ Ioc y c))
    rwa [closure_union,closure_Ico ax.ne,closure_Ioc yc.ne] at e
  · have sub : Ioo a x ∪ Ioo y c ⊆ Ico a x ∪ Ioc y c :=
      union_subset_union (fun _ hz => ⟨hz.1.le,hz.2⟩) (fun _ hz => ⟨hz.1,hz.2.le⟩)
    have e := closure_mono (interior_maximal sub (isOpen_Ioo.union isOpen_Ioo))
    rwa [closure_union,closure_Ioo ax.ne,closure_Ioo yc.ne] at e

end Parts
end Formlaere
