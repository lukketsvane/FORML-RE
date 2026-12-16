import json
import re
import unittest
from fractions import Fraction
from pathlib import Path


SOURCE = (Path(__file__).resolve().parents[1] / "tekst" / "formlaere.tex").read_text(encoding="utf-8")


def proposition(number):
    pattern = re.compile(
        r"\\begin\{formproposition\}\{" + re.escape(number)
        + r"\}\{[^}]+\}(.*?)\\end\{formproposition\}", re.S
    )
    matches = pattern.findall(SOURCE)
    if len(matches) != 1:
        raise AssertionError(number)
    return matches[0]


class ClaimConsistency(unittest.TestCase):
    def test_cardinality(self):
        self.assertEqual(SOURCE.count(r"\begin{formproposition}"), 490)

    def test_6673_free_not_normalized(self):
        text = proposition("6.673")
        self.assertIn("Meir fri vekt", text)
        self.assertIn("Summerer omhugsvektene seg til 1", text)
        self.assertIn("kovariansen mellom estimatet og skilnaden", text)
        self.assertIn("kan stige", text)
        self.assertNotIn("Meir prioritering kan ikkje", text)

    def test_6711_free_not_care_transfer(self):
        text = proposition("6.711")
        self.assertEqual(text.count("meir fri vekt på biletet"), 2)
        self.assertNotIn("meir omsorg", text)

    def test_6614_fixed_base_distribution(self):
        text = proposition("6.614")
        self.assertIn(r"forholdet mellom grunnvektene \(\mu_{SG}(x)/\mu_{SG}(y)\) står fast", text)
        self.assertIn("annleis enn det flyttar forholdet mellom grunnvektene deira", text)

    def test_672_predicted_not_actual_harm(self):
        text = proposition("6.72")
        self.assertIn("estimert skade", text)
        self.assertIn("langs estimat eller bilete utan vekt", text)
        self.assertIn("Faktisk skade kan stå att", text)
        self.assertIn("når estimatet ordnar formene feil", text)

    def test_normalized_weight_counterexample(self):
        def expected(weight):
            mass = Fraction(1, 2) ** (8 - 4 * weight)
            return 4 * mass / (1 + mass)
        self.assertLess(expected(Fraction(1, 4)), expected(Fraction(1, 2)))
        self.assertEqual(expected(Fraction(1, 4)), Fraction(4, 129))
        self.assertEqual(expected(Fraction(1, 2)), Fraction(4, 65))

    def test_apparatus_matches_6614_and_historical_material_partition(self):
        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }
        glossary = {
            e["id"]: e
            for e in json.loads((root / "ordliste.json").read_text(encoding="utf-8"))["entries"]
        }
        self.assertNotIn("Materiell (ontologisk) deling", short_tex)
        self.assertIn("Historisk og materiell deling", short_tex)
        self.assertIn("forholdet mellom grunnvektene står fast", short_tex)
        self.assertIn(
            "Når forholdet mellom grunnvektene står fast",
            notes["prop-7-174"]["note"],
        )
        self.assertIn("den frie vekta aukar", notes["prop-7-174"]["note"])
        self.assertIn(
            "fast forhold mellom grunnvektene",
            glossary["valaksiomet"]["connection"],
        )

    def test_landscape_epistemic_bridge_and_trace_claims(self):
        p51301 = proposition("5.1301")
        self.assertIn("det faktiske avviket", p51301)
        self.assertNotIn("det verkelege landskapet", p51301)

        p572311 = proposition("5.72311")
        self.assertIn(r"K\cup C", p572311)
        self.assertIn(r"K_{A,k}^{+}", p572311)
        self.assertIn(r"C_{A,k}", p572311)

        self.assertIn("substratet og dei andre filtrerer", proposition("6.13"))
        self.assertIn("Forma ber spor etter kor langt omhugen rakk.", proposition("7"))
        self.assertIn("uverna utelatingar", proposition("7.1"))
        self.assertIn("mot alternativa og forløpet", proposition("7.24"))

    def test_5641_bridges_prediction_and_regulation_to_discrete_steps(self):
        text = proposition("5.641")
        self.assertIn("prediksjon og regulering", text)
        self.assertIn("diskrete steg", text)
        self.assertIn("estimerte avvika", text)
        self.assertIn("reguleringa vektar", text)

    def test_layer_term_tuple_and_agent_role_distinctions(self):
        p5721 = proposition("5.721")
        self.assertIn("det generative laget", p5721)
        self.assertIn("det epistemiske laget", p5721)
        self.assertIn("laget for mål og gjennomføring", p5721)

        p57231 = proposition("5.7231")
        self.assertIn("dei tre ledda generering, vekting og gjennomføring", p57231)
        self.assertNotIn("dei tre laga", p57231)

        p572312 = proposition("5.72312")
        self.assertIn("Eit mønster eller fråvær", p572312)
        self.assertIn("stega, vektinga eller haldet", p572312)
        self.assertNotIn("vurderinga", p572312)

        p5724 = proposition("5.724")
        self.assertIn(
            r"skil grunnen \(\mathbb M\) og landskapet \(\Lambda\) frå dei tre laga",
            p5724,
        )

        p6001 = proposition("6.001")
        self.assertIn("tenkjer forma", p6001)
        self.assertIn("vil ha henne", p6001)
        self.assertIn("maktar henne", p6001)
        self.assertIn("skal leve med henne", p6001)
        self.assertIn("gjennom eit substrat som gjer navigasjonen mogleg", p6001)
        self.assertNotIn("krev hjelp, meir kapasitet eller endra vilkår", p6001)

        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }
        self.assertIn("Når steg, vekting og hald er fastsette kvar for seg", short_tex)
        self.assertNotIn("Når steg, vurdering og hald", short_tex)

        self.assertIn(
            "ikkje-markovsk historisk verknad eller ei autonom norm",
            notes["prop-5-7231"]["note"],
        )
        self.assertIn(
            "(x) Når steg, vekting og hald er fastsette kvar for seg",
            notes["prop-7-174"]["note"],
        )
        self.assertNotIn("Når steg, vurdering og hald", notes["prop-7-174"]["note"])
        self.assertIn(
            "ikkje-markovsk historisk verknad eller ei autonom norm",
            notes["prop-7-174"]["note"],
        )

    def test_6661_and_668_choice_outcome_progression(self):
        p6661 = proposition("6.661")
        self.assertIn("ikkje éi einskild form", p6661)
        self.assertIn("korleis fordelinga flyttar seg", p6661)
        self.assertIn("steg, estimat eller vekter", p6661)

        p668 = proposition("6.68")
        self.assertIn("grunnfordeling og vurdering", p668)
        self.assertIn("kapasitet og faktiske vilkår", p668)
        self.assertIn("mønstera av vern og skade", p668)

    def test_prediction_5_equilibrium_preconditions_and_additive_weight_scope(self):
        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }

        self.assertIn(r"For éin agent og $r_A=1$", short_tex)
        self.assertIn(
            r"føreseiingane som nyttar likevektsfordelinga $P$, føreset at vilkåra står faste og overgangane er reversible og når $P$",
            short_tex,
        )
        self.assertIn(
            r"Innanfor denne additive modellen med endeleg $\beta$",
            short_tex,
        )
        self.assertNotIn(r"må forma vere stengd ute frå $D$", short_tex)

        p7174 = notes["prop-7-174"]["note"]
        self.assertIn("(v) For éin agent og r_A = 1", p7174)
        self.assertIn(
            "Ved samrøystes godkjenning av mange agentar (6.633) er aksepten eit produkt av minimum",
            p7174,
        )
        self.assertIn(
            "føreset faste vilkår, reversible steg og blanding fram til P (6.64, 6.641)",
            p7174,
        )

    def test_formspace_point_formtype_and_observation_unit(self):
        p131 = proposition("1.31")
        self.assertIn("som lèt seg skildre innanfor ein klasse", p131)

        p132 = proposition("1.32")
        self.assertIn("formtype", p132)
        self.assertIn("eigenskapar analysen ser bort frå, fell i same punkt", p132)

        p6601 = proposition("6.601")
        self.assertIn(r"Kva som tel som éi eining i \(P\), må fastsetjast før prøva", p6601)

        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }
        self.assertIn("som lèt seg skildre i klassen", short_tex)
        self.assertIn("formtype", short_tex)
        self.assertIn("observasjonseining i P", notes["prop-6-6"]["note"])

    def test_epistemic_expansion_loss_and_collective_agency_scope(self):
        p154 = proposition("1.54")
        self.assertIn("Utvidinga av det tenkte og det kjende har fire retningar", p154)
        self.assertIn("Tap og gløymsle flyttar grensene motsett veg", p154)

        p61231 = proposition("6.1231")
        self.assertIn("Felles avvik eller delt spenning gjer ikkje åleine", p61231)
        self.assertIn("halde målet som heilskap under forstyrring", p61231)
        self.assertNotIn("Delt spenning er nødvendig for at mange skal telje som éin", p61231)

        p728 = proposition("7.28")
        self.assertIn("Eit fag utan overordna styring er éin agent berre", p728)
        self.assertNotIn("Eit fag er éin agent berre", p728)

        root = Path(__file__).resolve().parents[1]
        short_tex = (root / "nettstad" / "kortversjon.tex").read_text(encoding="utf-8")
        notes = {
            n["id"]: n
            for n in json.loads((root / "kjelder.json").read_text(encoding="utf-8"))["notes"]
        }
        self.assertIn("utenkjeleg", short_tex)
        self.assertNotIn("utenkt", short_tex)
        self.assertIn("Utvidinga av det tenkte og det kjende har fire retningar", short_tex)
        self.assertIn(
            "Dei fire retningane skildrar utviding i C og K; tap av kunnskap eller merksemd går motsett veg",
            notes["prop-1-54"]["note"],
        )


if __name__ == "__main__":
    unittest.main()
