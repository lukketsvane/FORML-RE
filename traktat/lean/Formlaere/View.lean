import Formlaere.Form
import Formlaere.Knowledge
import Formlaere.Agent

/-! Eit relasjonsspråk for å samanlikne kva to skildringar kan avgjere.
Modellar av påstandar om erkjenning og indre natur er vitne om kva som
kan skiljast i eit valt språk. Dei avgjer ikkje kva den indre naturen er. -/
set_option autoImplicit false
namespace Formlaere
namespace View
open Form Access

variable {X Y Z K : Type}

--@ 1.121 | M | Gjeve eit fast tidspunkt og eit eintydig kriterium for realisering, finst dei to logiske tilfella også når det som finst, er halvferdig.
theorem determined (actual : X → Prop) (x : X) :
    (actual x ∨ ¬ actual x) ∧ ¬ (actual x ∧ ¬ actual x) :=
  ⟨Classical.em _, fun h => h.2 h.1⟩

--@ 1.01 1.02 | P | Kvar funksjon som skil to ledd, krev ulike ledd i domenet.
theorem different {f : X → Y} {x y : X} (h : f x ≠ f y) : x ≠ y :=
  fun eq => h (congrArg f eq)

--@ 1.2121 | M | Ei endring av delane kan bevare alle relasjonane som vart valde. På det nivået gjev eit totalt byte av namn inga ny form.
theorem rename {r : X → X → Prop} {s : Y → Y → Prop} (f : X → Y)
    (faithful : ∀ a b, s (f a) (f b) ↔ r a b) :
    (fun a b => s (f a) (f b)) = r := by
  funext a b
  exact propext (faithful a b)

--@ 1.201 | M | Har kvart ledd eit ledd på eit lågare nivå, finst det frå kvart ledd ei rekkje utan ende der kvart ledd ligg på eit lågare nivå enn det førre. Det seier ikkje at den fysiske verda har denne eigenskapen.
theorem deeper (below : X → X → Prop) (noLast : ∀ x, ∃ y, below x y) (x : X) :
    ∃ seq : Nat → X, seq 0 = x ∧ ∀ n, below (seq n) (seq (n+1)) := by
  let seq := Nat.rec (motive := fun _ => X) x (fun _ z => (noLast z).choose)
  exact ⟨seq,rfl,fun n => (noLast (seq n)).choose_spec⟩

--@ 1.2141 | D | Same mønster kan vere det som vert bore i éin relasjon, og det som ber i ein annan. Ved eit byte av berar kan eit anna mønster verte mogleg eller umogleg.
theorem carrier :
    ∃ r : Nat → Nat → Prop,
      r 0 1 ∧ r 1 2 ∧ r 3 2 ∧ r 1 4 ∧ ¬ r 3 4 := by
  exact ⟨fun x y => y = x+1 ∧ x < 2 ∨ (x=3 ∧ y=2) ∨ (x=1 ∧ y=4),by decide⟩

--@ 1.223 | D | To lover kan gje dei same moglege kombinasjonane ved kvart oppgjeve sett vilkår no og ulike kombinasjonar ved eit seinare vilkår.
theorem fixed_is_local :
    ∃ r s : Bool → Bool → Prop,
      (∀ x, r false x ↔ s false x) ∧ (∀ t, r t false ∧ s t false) ∧
        r true true ∧ ¬ s true true :=
  ⟨fun _ _ => True,fun t x => t = false ∨ x = false,
    fun _ => iff_of_true trivial (.inl rfl), fun _ => ⟨trivial,.inr rfl⟩,
    trivial,by decide⟩

--@ 1.2321 1.2342 1.323 5.118 5.1181 6.713 6.714 6.83 | M | Dersom to tilfelle gjev same svar på alle tilgjengelege målingar, kan heller ingen etterfølgjande rekning på heile svarrekkja skilje dei.
theorem no_extra {x y : X} (measure : X → K → Y)
    (h : ∀ k, measure x k = measure y k) (rule : (K → Y) → Z) :
    rule (measure x) = rule (measure y) :=
  congrArg rule (funext h)

--@ 1.23 1.2342 1.2354 | D | Ein uavhengig eigenskap kan skifte utan at noko i dei føresette observasjonane skiftar. Om oppleving er ein slik eigenskap, ligg utanfor provet.
theorem expansion (r : X → X → Prop) (x : X) :
    ∃ y z : X × Bool, (∀ a, r y.1 a = r z.1 a) ∧
      (∀ a, r a y.1 = r a z.1) ∧ y.2 ≠ z.2 :=
  ⟨(x,false),(x,true),fun _ => rfl,fun _ => rfl,Bool.false_ne_true⟩

--@ 1.2353 | M | Om premissen om éi sams substans gjeld for alle ledd, gjeld identiteten til substansen òg for ei framstilling og det ho gjeld. Dette gjer ikkje ledda identiske.
theorem common_ground (substance : X → Y) (field : Y)
    (one : ∀ x, substance x = field) (viewed : X → X) (x : X) :
    substance (viewed x) = substance x :=
  (one (viewed x)).trans (one x).symm

--@ 1.24 5.1183 | D | To avgrensingar i same felt kan ha kvar si innside og eit sams ytre. At dei har eit ytre saman, krev at det er noko att utanfor unionen.
theorem regions : ∃ a b : Nat → Prop,
    a 0 ∧ b 1 ∧ (∀ x, ¬ (a x ∧ b x)) ∧ ∃ x, ¬ a x ∧ ¬ b x := by
  exact ⟨(· = 0),(· = 1),rfl,rfl,by simp,2,by decide⟩

--@ 1.242 1.243 | M | Når feltet er heile domenet og eit ytre blikk krev ein stad utanfor det ein ser, finst det ikkje noko slikt blikk i domenet.
theorem outside (field : X → Prop) (all : ∀ x, field x)
    (looks : X → Prop) (external : ∀ x, looks x → ¬ field x) : ¬ ∃ x, looks x := by
  rintro ⟨x,h⟩
  exact external x h (all x)

--@ 1.42 | M | Eit nødvendig materielt vilkår stengjer alle tilfelle der det vantar.
theorem forbids {realised allowed : X → Prop} (needed : ∀ x, realised x → allowed x) {x : X}
    (h : ¬ allowed x) : ¬ realised x :=
  fun r => h (needed x r)

--@ 1.54 1.631 5.73 | D | Eit tillate, utenkt steg, eit tenkt, uvalt steg og eit valt, ugjennomført steg er tre ulike tilfelle.
theorem stages :
    ∃ allowed thought chosen done : Nat → Prop,
      (∀ x, chosen x → thought x) ∧ (∀ x, done x → chosen x) ∧
      (allowed 0 ∧ ¬ thought 0) ∧ (thought 1 ∧ ¬ chosen 1) ∧
      (chosen 2 ∧ ¬ done 2) ∧ done 3 :=
  ⟨fun _ => True, (1 ≤ ·), (2 ≤ ·), (3 ≤ ·),
    fun _ h => by omega,fun _ h => by omega,⟨trivial,by decide⟩,
    ⟨by decide,by decide⟩,⟨by decide,by decide⟩,by decide⟩

--@ 4.3 4.5 4.51 4.52 4.521 5.012 5.1152 | D | Same omriss og same svar i ro er foreinleg med ulike svar ved forstyrring. Slik kan eit minne vere skjult heilt til inngrepet.
theorem hidden_history : ∃ outline : Bool → Bool, ∃ trial : Bool → Bool → Bool,
    outline true = outline false ∧ trial true false = trial false false ∧
    trial true true ≠ trial false true :=
  ⟨fun _ => false, fun old disturb => old && disturb,rfl,rfl,Ne.symm Bool.false_ne_true⟩

--@ 4.4 | D | Ein ny busett posisjon kan stå eitt steg frå ei form det fyrst trongst to steg til.
theorem nearer : ∃ r : Nat → Nat → Prop,
    r 0 1 ∧ r 1 2 ∧ ¬ r 0 2 ∧ Path r 0 2 :=
  ⟨fun i j => j = i+1,rfl,rfl,by decide,.next (x := 1) (.next .here rfl) rfl⟩

--@ 5.131 | D | To reglar kan gje same svar på den observerte inngangen utan å vere same regel. Same regel kan gje ulike svar når inngangen skiftar.
theorem different_paths :
    ∃ p q : Bool → Bool, p false = q false ∧ p ≠ q ∧ p false ≠ p true :=
  ⟨id,fun _ => false,rfl,fun h => Bool.false_ne_true (congrFun h true).symm,Bool.false_ne_true⟩

--@ 5.114 5.1181 5.119 5.1191 | M | Dersom heile svaret går gjennom ei bestemt grense, krev eit ulikt svar ein skilnad ved grensa. Kausal retning er ein eigen føresetnad.
theorem interface {interior : X → Y} {effect : X → Z}
    (factor : Through interior effect) {x y : X} (h : effect x ≠ effect y) :
    interior x ≠ interior y :=
  fun e => no_reader e h factor

end View
end Formlaere
