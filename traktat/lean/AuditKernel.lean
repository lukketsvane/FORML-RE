import Lean
import Lean.Replay

/-!
Les dei kompilerte modulane. Bygg eit nytt miljø med berre dei eksterne
importane. Send alle deklarasjonar i formlære gjennom kjernen på nytt.
Rekn så ut kva aksiom kvar namngjeven sats avheng av, også gjennom
mellomresultat. Dette programmet er åtskilt frå provbiblioteket.
-/
open Lean

def family (n : Name) : Bool := (`Formlaere).isPrefixOf n

def checkAxioms (n : Name) : CoreM (Array String) := do
  let axioms ← collectAxioms n
  return axioms.map (fun x => x.toString)

def inspectGraph (fresh : Std.HashMap Name ConstantInfo) : Json := Id.run do
  let mut graph := []
  for (n, ci) in fresh do
    let mut keys : Array String := #[]
    for k in ci.getUsedConstantsAsSet do
      if fresh.contains k then keys := keys.push k.toString
    graph := (n.toString,toJson keys)::graph
  return Json.mkObj graph

def signature (e : Expr) : CoreM String := do
  let pp ← (Meta.ppExpr e).run'
  return pp.pretty 94

def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let root := `Formlaere
  let (top, _) ← readModuleData (← findOLean root)
  let lib := (top.imports.filter (fun i => family i.module)).map (·.module)
  let mut fresh : Std.HashMap Name ConstantInfo := {}
  let mut omitted := 0
  let mut helpers : Array String := #[]
  let mut base : Array Import := #[]
  let mut owner : Std.HashMap Name Name := {}
  for mod in (lib.push root) do
    let (data, _) ← readModuleData (← findOLean mod)
    for i in data.imports do
      if family i.module then
        unless lib.contains i.module do
          throw (IO.userError s!"Import manglar i rota {i.module}")
      else
        unless base.any (fun j => j.module == i.module) do
          base := base.push i
    for ci in data.constants do
      if let .axiomInfo _ := ci then
        -- Nokre spesialiseringar har ingen provkropp. Heller ikkje desse
        -- får plass i det nye miljøet, same kva namn dei har.
        helpers := helpers.push ci.name.toString
        continue
      if ci.isUnsafe || ci.isPartial then
        -- Lean lagar òg kompilatorhjelparar. Dei vert ikkje lesne inn i
        -- provmiljøet. Ei tilvising til ein av dei vil feile i kjernen.
        if ci.isTheorem then throw (IO.userError s!"Utrygg sats {ci.name}")
        omitted := omitted + 1
        continue
      if fresh.contains ci.name then
        throw (IO.userError s!"To deklarasjonar med same namn {ci.name}")
      else
        fresh := fresh.insert ci.name ci
        owner := owner.insert ci.name mod
  let basis ← importModules base {} (trustLevel := 0)
  for (n, _) in fresh do
    if (basis.find? n).isSome then
      throw (IO.userError s!"Deklarasjonen finst alt i grunnlaget {n}")
  let reviewed ← basis.replay fresh
  for (n, _) in fresh do
    if (reviewed.find? n).isNone then
      throw (IO.userError s!"Ingen ny kontroll av {n}")
  let ctx : Core.Context := { fileName := "AuditKernel.lean", fileMap := default }
  let st : Core.State := { env := reviewed }
  let requested := if args.isEmpty then #["Formlaere.Cycle.iff_cycles"] else args.toArray
  for name in requested do
    let n := name.toName
    let some ci := reviewed.find? n | throw (IO.userError s!"Ukjend sats {n}")
    unless ci.isTheorem && (fresh.contains n) do
      throw (IO.userError s!"Ikkje ein lokal sats {n}")
    let (axioms, _) ← (checkAxioms n).toIO ctx st
    let (typeText, _) ← (signature ci.type).toIO ctx st
    for ax in axioms do
      unless #["Classical.choice", "propext", "Quot.sound"].contains ax do
        throw (IO.userError s!"Uventa aksiom {ax} i {n}")
    IO.println (Json.compress (Json.mkObj [
      ("name",toJson name),("type",toJson typeText),("module",toJson owner[n]!.toString),("axioms",toJson axioms)]))
  IO.println (Json.compress (Json.mkObj [
    ("graph",inspectGraph fresh),("version", toJson versionString),("modules", toJson lib.size),
    ("declarations", toJson fresh.size),("excluded", toJson omitted),("omittedAxioms",toJson helpers),("checked",toJson requested.size)]))
