import Std

/-!
Lister har det nyaste steget fyrst. Kvar registrering inneheld forma
og inntil k av dei føregåande formene. Tenk at arkivet tel kor ofte
kvar slik registrering finst, men mistar rekkjefølgja mellom dei.
-/
set_option autoImplicit false
namespace Formlaere
namespace Archive
variable {X Y : Type} {k : Nat} {s t : List X}

/-- Alle registreringar frå ei rekkje u med tidlegare historie s. -/
def entries (k : Nat) : List X → List X → List (X × List X)
  | [],_ => []
  | x :: u,s => (x,(u++s).take k) :: entries k u s

theorem prefix_eq (h : s.take k = t.take k) (p : List X) :
    (p++s).take k = (p++t).take k := by
  induction p generalizing k with
  | nil => exact h
  | cons x p ih =>
    cases k with
    | zero => rfl
    | succ k =>
      have hk := congrArg (List.take k) h
      simp only [List.take_take,Nat.min_eq_left (Nat.le_succ k)] at hk
      simp only [List.cons_append,List.take_succ_cons,ih hk]

theorem fixed (h : s.take k = t.take k) (p : List X) :
    entries k p s = entries k p t := by
  induction p with
  | nil => rfl
  | cons x p ih => simp only [entries,prefix_eq h p,ih]

theorem join (k : Nat) (p q s : List X) :
    entries k (p++q) s = entries k p (q++s) ++ entries k q s := by
  induction p with
  | nil => rfl
  | cons x p ih => simp only [List.cons_append,entries,List.append_assoc,ih]

--@ 1.411 4.0031 4.00311 4.003111 4.003112 | P | To forløp som kvar for seg gjev att dei siste k formene, kan bytast om. Alle teljingar av former med dei k føregåande formene vert dei same.
theorem swap (u v : List X) (hu : (u++s).take k = s.take k)
    (hv : (v++s).take k = s.take k) :
    (entries k (u++v) s).Perm (entries k (v++u) s) := by
  rw [join,join,fixed hv u,fixed hu v]
  exact List.perm_append_comm

def record (k : Nat) (s : List X) := entries k s []
def history (p : List X) (a b : X) := (p ++ [a]) ++ ((p ++ [b]) ++ p)

theorem block (p t : List X) (a : X) : ((p++[a])++t).take p.length = p := by
  rw [List.append_assoc,List.take_left]

--@ 1.411 4.0031 4.00311 4.003111 4.003112 4.5 | D | Same slutt og same tal av kvar registrering, men i ulik rekkjefølgje. Kvar endeleg felles blokk kan brukast. Han kan vere så lang ein vil.
theorem loops (p : List X) (a b : X) :
    (record p.length (history p a b)).Perm (record p.length (history p b a)) := by
  have h := swap (s := p) (k := p.length) (p++[a]) (p++[b])
    (by rw [block,List.take_length]) (by rw [block,List.take_length])
  unfold record history
  rw [← List.append_assoc,← List.append_assoc (p++[b]) (p++[a]) p,
    join p.length _ p [], join p.length _ p [],List.append_nil]
  exact h.append_right _

theorem all_orders {p : List X} {k : Nat} (h : k ≤ p.length) (a b : X) :
    (record k (history p a b)).Perm (record k (history p b a)) := by
  have u (v z : List X) : (entries p.length v z).map (fun q => (q.1,q.2.take k)) =
      entries k v z := by
    induction v with
    | nil => rfl
    | cons x v ih =>
      simp only [entries,List.map_cons,List.take_take,Nat.min_eq_left h,ih]
  have e := (loops p a b).map (fun q => (q.1,q.2.take k))
  simpa only [record,u] using e

--@ 4.0031 4.003111 4.52 4.521 | D | 01020 og 02010. Dei same fire overgangane, med motsett rekkjefølgje på dei to utslaga.
theorem edge :
    (record 1 [0,2,0,1,0]).Perm (record 1 [0,1,0,2,0]) ∧
    ([0,2,0,1,0] : List Nat).take 1 = [0,1,0,2,0].take 1 ∧
    ([0,2,0,1,0] : List Nat)[1]? ≠ [0,1,0,2,0][1]? := by
  exact ⟨loops [0] 2 1,rfl,by decide⟩

--@ 1.411 4.0031 4.00311 4.003111 4.003112 4.5 4.52 4.521 | D | For kvar vald lengd finst det to ulike historier som har lik byrjing og slutt og like mange av kvar blokk opp til og med lengda pluss éin. Ei endå eldre hending skil dei.
theorem any_length (n : Nat) :
    ∃ h g : List Nat, h ≠ g ∧ h.take n = g.take n ∧
      h.reverse.take n = g.reverse.take n ∧
      (∀ m ≤ n, ∀ e, (record m h).count e = (record m g).count e) ∧
      (h.drop n).headD 0 = 1 ∧ (g.drop n).headD 0 = 2 := by
  let p := List.replicate n 0
  have len : p.length = n := List.length_replicate
  have mark (a b : Nat) : ((history p a b).drop n).headD 0 = a := by
    unfold history
    rw [← len,List.append_assoc,List.drop_left]
    rfl
  refine ⟨history p 1 2,history p 2 1,?_,?_,?_,?_,mark _ _,mark _ _⟩
  · intro eq
    have e := mark 1 2
    rw [eq,mark] at e
    contradiction
  · rw [← len,history,history,block,block]
  · have start (a b : Nat) : (history p a b).reverse.take n = p.reverse := by
      unfold history
      have nn : n = p.reverse.length := by simp [len]
      rw [List.reverse_append, List.reverse_append, List.append_assoc,nn,List.take_left]
    exact (start _ _).trans (start _ _).symm
  · intro m hm e
    exact (all_orders (p := p) (k := m) (by rwa [len]) 1 2).countP_eq (· == e)

--@ 4.00311 4.003112 4.52 4.521 | P | Ingen funksjon av den fyrste og den siste blokka og alle teljingane kan alltid finne att den utelatne hendinga.
theorem lost (n : Nat) :
    ¬ ∃ decode : List Nat → List Nat → (Nat → Nat × List Nat → Nat) → Nat,
      ∀ h : List Nat,
        decode (h.reverse.take n) (h.take n) (fun m e => if m ≤ n then (record m h).count e else 0) =
          (h.drop n).headD 0 := by
  rintro ⟨decode,works⟩
  obtain ⟨h,g,_,last,first,counts,a,b⟩ := any_length n
  have e : (fun m e => if m ≤ n then (record m h).count e else 0) =
      (fun m e => if m ≤ n then (record m g).count e else 0) := by
    funext m e
    by_cases w : m ≤ n
    · simp [w,counts m w]
    · simp [w]
  have z := works h
  rw [last,first,e,works,b,a] at z
  contradiction

end Archive
end Formlaere
