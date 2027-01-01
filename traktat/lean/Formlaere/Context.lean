import Std

/-! Eit steg legg noko kring den eine tomme plassen. 'read' seier kva
me granskar i den ferdige forma. Er eit steg umogleg, kan ein ta
samanbrot med som ein eigen tilstand. Me spør om alle endelege framhald. -/
set_option autoImplicit false
namespace Formlaere
namespace Context

variable {X Y S V : Type}

def test (put : X → S → X) (read : X → Y) (x : X) (w : List S) : Y :=
  read (w.foldl put x)

def Same (put : X → S → X) (read : X → Y) (x y : X) :=
  ∀ w, test put read x w = test put read y w

def Stable (put : X → S → X) (read : X → Y) (r : X → X → Prop) : Prop :=
  (∀ x y, r x y → read x = read y) ∧ (∀ x y k, r x y → r (put x k) (put y k))

variable {put : X → S → X} {read : X → Y} {x y : X}

--@ 1.213 1.2214 | M | Å gje same svar i alle framhald er ei ekvivalensdeling. Eit nytt sams steg bevarer likskapen.
theorem stable_same (put : X → S → X) (read : X → Y) :
    Equivalence (Same put read) ∧ Stable put read (Same put read) := by
  refine ⟨⟨fun _ _ => rfl, fun h w => (h w).symm, fun h g w => (h w).trans (g w)⟩,
    fun _ _ h => h [], fun _ _ k h w => h (k :: w)⟩

--@ 1.2122 1.2214 1.2215 | P | Kvar inndeling som gjev rett svar no og vert halden ved lag av alle einskildstega, skil minst like fint som prøvene med alle framhald.
theorem coarsest {r : X → X → Prop} (h : Stable put read r) (related : r x y) :
    Same put read x y := by
  intro w
  induction w generalizing x y with
  | nil => exact h.1 x y related
  | cons k w ih => exact ih (h.2 x y k related)

--@ 1.2215 1.3221 | P | Når ei skildring gjev same namn til to delar som ei prøve skil, kan ho ikkje åleine gje rette svar og oppdaterast rett etter kvart steg.
theorem lost_distinction (name : X → V) (identify : name x = name y) (w : List S)
    (diff : test put read x w ≠ test put read y w) :
    ¬ ∃ (out : V → Y) (step : V → S → V),
      (∀ a, out (name a) = read a) ∧ (∀ a k, step (name a) k = name (put a k)) := by
  rintro ⟨out, step, ho, hs⟩
  have h : Stable put read (fun a b => name a = name b) := by
    constructor
    · intro a b eq
      rw [← ho, ← ho b, eq]
    · intro a b k eq
      rw [← hs, ← hs b, eq]
  exact diff (coarsest h identify w)

--@ 1.2214 1.2215 | P | Alle svar samla er sjølv ei skildring som kan oppdaterast med eitt steg og gje det rette svaret ved slutten.
theorem sufficient (put : X → S → X) (read : X → Y) :
    ∃ (out : (List S → Y) → Y) (step : (List S → Y) → S → (List S → Y)),
      (∀ a, out (test put read a) = read a) ∧
      (∀ a k, step (test put read a) k = test put read (put a k)) :=
  ⟨fun profile => profile [], fun profile k rest => profile (k::rest),
    fun _ => rfl, fun _ _ => rfl⟩

/-- Kvar av dei to plassane i samanføyinga kan haldast open. -/
def joinStep (join : X → X → X) (x : X) : Sum X X → X
  | .inl a => join x a
  | .inr a => join a x

--@ 1.2214 | P | To likeverdige byte kan gjerast i lag når prøvene tek med alle samanføyingar både til høgre og til venstre.
theorem both {join : X → X → X} {a b c d : X}
    (l : Same (joinStep join) read a b) (r : Same (joinStep join) read c d) :
    Same (joinStep join) read (join a c) (join b d) := by
  have h := stable_same (joinStep join) read
  exact h.1.trans (h.2.2 a b (.inl c) l) (h.2.2 c d (.inr b) r)

inductive Assembly (X : Type) where
  | piece : X → Assembly X
  | join : Assembly X → Assembly X → Assembly X

def build (join : X → X → X) (replace : X → X) : Assembly X → X
  | .piece a => replace a
  | .join l r => join (build join replace l) (build join replace r)

--@ 1.2121 1.2214 | P | Alle delane i ei endeleg oppbygging kan bytast ut samstundes når kvar ny del gjev same svar som den gamle i alle samanføyingar til høgre og til venstre. Sjølv etter vidare arbeid går likskapen att.
theorem all_pieces {join : X → X → X} {replace : X → X}
    (each : ∀ a, Same (joinStep join) read a (replace a)) (shape : Assembly X) :
    Same (joinStep join) read (build join id shape) (build join replace shape) := by
  induction shape with
  | piece a => exact each a
  | join l r hl hr => exact both hl hr

--@ 1.2212 | D | Ein tjukkare tapp går i det gamle holet. Den gamle tappen går i eit trongare hol. Nye delar kan likevel stengje for kvarandre, også med positiv klaring ved kvart av dei to byta.
theorem separate_fits :
    ∃ oldPin oldHole pin hole : Nat,
      0 < oldPin ∧ oldPin < pin ∧ hole < oldHole ∧ oldPin < oldHole ∧
      pin < oldHole ∧ oldPin < hole ∧ hole < pin :=
  ⟨1,4,3,2,by decide⟩

--@ 1.22 1.2213 | M | To oppgåver som har same svar ved kvar utfylling av ein tom plass, har same moglege kombinasjonar når kvar kombinasjon har minst éin plass.
theorem by_slots {I : Type} [Nonempty I] [DecidableEq I] {fits fits' : (I → X) → Prop}
    (h : ∀ (i : I) (rest : I → X) x,
      fits (fun j => if j = i then x else rest j) ↔
      fits' (fun j => if j = i then x else rest j)) : fits = fits' := by
  obtain ⟨i⟩ := ‹Nonempty I›
  funext parts
  have eq : (fun j => if j = i then parts i else parts j) = parts := by
    funext j
    by_cases h : j = i <;> simp [h]
  exact propext (by simpa only [eq] using h i parts (parts i))

/-- I plate i er holet blocked i stengt. Dei same stadene ligg over kvarandre. -/
def pass (blocked : X → X) (group : X → Prop) := ∃ h, ∀ i, group i → h ≠ blocked i

--@ 1.2211 6.1285 | D | To seriar kan gje same svar i kvar prøve der minst éi plate er lagd til side, og ulike svar når alle platene ligg på plass.
theorem missing_one {a b : X} (ne : a ≠ b) :
    (∀ g : X → Prop, (∃ i, ¬ g i) → pass id g ∧ pass (fun _ => a) g) ∧
    ¬ pass (@id X) (fun _ => True) ∧ pass (fun _ : X => a) (fun _ => True) := by
  refine ⟨?_,?_,⟨b,fun _ _ => Ne.symm ne⟩⟩
  · rintro g ⟨i,hi⟩
    exact ⟨⟨i,fun j hj e => hi (e.symm ▸ hj)⟩,⟨b,fun _ _ => Ne.symm ne⟩⟩
  · rintro ⟨h,hh⟩
    exact hh h trivial rfl

def route (passable : X → S → Prop) (x : X) := ∃ k, passable x k

--@ 2.14 2.141 2.142 | P | Har kvar stilling ein tilgjengeleg veg, men ingen veg er tilgjengeleg frå alle, så er sjølve høvet felles. Frå kvar stilling finst det likevel ein veg som ei anna stilling ikkje har.
theorem distinct_means (passable : X → S → Prop) (always : ∀ a, route passable a)
    (none : ¬ ∃ k, ∀ a, passable a k) (x : X) :
    (∀ y, route passable y ↔ route passable x) ∧
    ∃ k y, passable x k ∧ ¬ passable y k := by
  refine ⟨fun y => ⟨fun _ => always x, fun _ => always y⟩, ?_⟩
  obtain ⟨k, hk⟩ := always x
  exact Classical.byContradiction fun allSame =>
    none ⟨k,fun y => Classical.byContradiction fun no => allSame ⟨k,y,hk,no⟩⟩

end Context
end Formlaere
