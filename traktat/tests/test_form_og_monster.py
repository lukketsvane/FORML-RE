"""Talprøver på omarbeidinga av formlære, 20. desember 2026.

Dette er kontrollar av følgjene av oppgjevne vilkår. Ingen observasjonar av
agentar vert simulerte eller rekna som stadfesting av føresetnadene.
"""
import json
import re
import unittest
from fractions import Fraction as F
from math import comb
from itertools import combinations, product
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / "tekst/formlaere.tex").read_text(encoding="utf-8")
PROPS = dict(re.findall(
    r"\\begin\{formproposition\}\{([\d.]+)\}\{[datio]\}\s*([\s\S]*?)\\end\{formproposition\}",
    TEXT,
))
CAT = json.loads((ROOT / "kjelder.json").read_text(encoding="utf-8"))
NOTES = {n["id"]: n for n in CAT["notes"]}
FIGURES = {a["after"]: a for a in json.loads(
    (ROOT / "figurar.json").read_text(encoding="utf-8"))["assets"]}
SVG = "{http://www.w3.org/2000/svg}"
GRID = tuple(F(i, 8) for i in range(9))


def normalize(weights):
    """Sannsyn frå endelege, positive vekter."""
    total = sum(weights)
    return tuple(F(w, total) for w in weights)


def decision(mu, scores, strength):
    """Ei eksakt utgåve av 6.6 med exp(−Φ) lik dei rasjonale skårane."""
    return normalize([m * F(s) ** strength for m, s in zip(mu, scores)])


def recover_edge(mu, p, k, allowed):
    """Finn exp(d) i eit endeleg utval utan å bruke flyttal eller logaritmar."""
    corrected = (p[0] * mu[1]) / (p[1] * mu[0])
    candidates = [s for s in allowed if s ** k == corrected]
    if len(candidates) != 1:
        raise ValueError("Ingen eintydig skilnad i utvalet.")
    return candidates[0]


def fit_network(edges):
    """Test 6.615 ved å føre forhold langs ein veg og prøve alle andre."""
    graph = {}
    for x, y, ratio in edges:
        if ratio <= 0:
            raise ValueError("Samanlikninga må vere positiv.")
        graph.setdefault(x, []).append((y, F(ratio)))
        graph.setdefault(y, []).append((x, 1 / F(ratio)))
    values = {}
    for root in graph:
        if root in values:
            continue
        values[root] = F(1)
        todo = [root]
        while todo:
            x = todo.pop()
            for y, ratio in graph[x]:
                target = values[x] / ratio
                if y not in values:
                    values[y] = target
                    todo.append(y)
                elif values[y] != target:
                    return None
    return values


def realized(p, a, b):
    return a * p + b * (1 - p)


def infer(s, a, b):
    if a == b:
        raise ValueError("Lik gjennomføring gjer valet uvisst.")
    return (s - b) / (a - b)


class Model(unittest.TestCase):
    def test_same_silhouette_sharp_bound(self):
        for p, q in product(GRID, repeat=2):
            errors = [max(abs(p - t), abs(q - t)) for t in GRID + ((p + q) / 2,)]
            self.assertEqual(min(errors), abs(p - q) / 2)
        self.assertIn("d/2", PROPS["4.511"])

    def test_two_then_three_then_six(self):
        # Tala i 6.6161, 6.6162 og 6.617 kan førast heilt fram til utfallet.
        scores = (6, 3, 1)
        actual = []
        for i, j in ((0, 1), (1, 2), (0, 2)):
            p, q = decision((1, 1), (scores[i], scores[j]), 1)
            actual.append(p / q)
        self.assertEqual(actual, [2, 3, 6])
        self.assertEqual(actual[0] * actual[1], actual[2])
        self.assertEqual(p, F(6, 7))
        self.assertEqual(realized(p, F(3, 4), F(1, 4)), F(19, 28))
        self.assertIn("6/7", PROPS["6.6162"])
        self.assertIn(r"s=aP(x)+bP(z)", PROPS["6.617"])
        self.assertIn("(6a + b)/7", NOTES["prop-6-617"]["note"])
        self.assertIn("19/28", NOTES["prop-6-617"]["note"])

    def test_new_body_different_bases_and_strengths(self):
        # Den tredje fordelinga vert rekna direkte og halden utanfor til slutt.
        scores = (1, 2, 3)
        allowed = {F(i, j) for i, j in product(scores, repeat=2)}
        bases = ((1, 1), (1, 2), (3, 1))
        failures_if_ignored = n = 0
        for x, y, z in product(scores, repeat=3):
            for m1, m2, m3 in product(bases, repeat=3):
                for k1, k2, k3 in product((1, 2), repeat=3):
                    a = decision(m1, (x, y), k1)
                    b = decision(m2, (y, z), k2)
                    u = recover_edge(m1, a, k1, allowed)
                    v = recover_edge(m2, b, k2, allowed)
                    third = decision(m3, (x, z), k3)
                    self.assertEqual(decision(m3, (u * v, 1), k3), third)
                    failures_if_ignored += (a[0] * b[0] / (a[1] * b[1]) != third[0] / third[1])
                    n += 1
        self.assertEqual(n, 5832)
        self.assertTrue(0 < failures_if_ignored < n)
        self.assertIn(r"d_3(x,z)=d_1(x,y)+d_2(y,z)", PROPS["6.616"])
        self.assertIn(r"\frac{P_b(x)\mu_b(y)}{P_b(y)\mu_b(x)}", PROPS["6.6142"])

    def test_trees_parallel_edges_and_closed_paths(self):
        # Motdøma omfattar to målingar av same par, også utan trekantar.
        for u, v, w in product((F(1, 3), F(1), F(2), F(3)), repeat=3):
            two = [("x", "y", u), ("y", "z", v)]
            self.assertIsNotNone(fit_network(two))
            self.assertEqual(fit_network(two + [("x", "z", w)]) is not None, w == u * v)
            self.assertEqual(fit_network(two + [("z", "x", w)]) is not None, 1 == w * u * v)
            self.assertEqual(fit_network(two + [("x", "y", w)]) is not None, u == w)
            values = fit_network(two + [("s", "t", w)])
            self.assertEqual(values["s"] / values["t"], w)
            self.assertEqual(values["x"] / values["z"], u * v)
        with self.assertRaises(ValueError):
            fit_network([("x", "y", 0)])

    def test_disconnected_data_leave_a_free_choice(self):
        # Same sannsyn i begge observerte par, ulikt i det nye paret.
        a, b = ((6, 3, 2, 1), (6, 3, 10, 5))
        for lo in (0, 2):
            self.assertEqual(decision((2, 1), a[lo:lo+2], 2), decision((2, 1), b[lo:lo+2], 2))
        self.assertNotEqual(decision((2, 1), a[1:3], 2), decision((2, 1), b[1:3], 2))

    def test_mixing_and_identifiability(self):
        for p, a, b in product(GRID, repeat=3):
            s = realized(p, a, b)
            self.assertTrue(min(a, b) <= s <= max(a, b))
            if a != b:
                self.assertEqual(infer(s, a, b), p)
            else:
                self.assertEqual(s, a)
                with self.assertRaises(ValueError):
                    infer(s, a, b)
        self.assertIn("(s − b)/(a − b)", NOTES["prop-6-617"]["note"])

    def test_choosing_is_not_realising(self):
        # To ulike valprosessar kan ha nett same fordeling av utfall.
        for x in range(2):
            for p, a, b in product(GRID, repeat=3):
                t = (p, 1 - p)
                j = ((a, 1 - a), (b, 1 - b)) if x == 0 else ((1 - a, a), (1 - b, b))
                row = [sum(t[y] * j[y][z] for y in range(2)) for z in range(2)]
                self.assertEqual(sum(row), 1)
                self.assertEqual(row[x], realized(p, a, b))
        self.assertEqual(realized(F(0), F(1), F(1, 3)), realized(F(1), F(1, 3), F(0)))
        self.assertIn(r"T_A(x,y)\,J(z\mid x,y)", PROPS["5.7042"])


def components(n, edges):
    groups = [{i} for i in range(n)]
    for i, j in edges:
        a = next(g for g in groups if i in g)
        b = next(g for g in groups if j in g)
        if a != b:
            groups.remove(b)
            a.update(b)
    return groups


def signatures(scores, edges):
    """Sannsynet for det målte utfallet, også for par med a = b."""
    result = []
    for i, j, a, b in edges:
        p = decision((1 + i, 1 + j), (scores[i], scores[j]), 1 + (i + j) % 2)[0]
        result.append(realized(p, a, b))
    return tuple(result)


class ComparisonDesign(unittest.TestCase):
    def test_components_characterise_observational_equivalence(self):
        # To ulike gjennomføringar med synleg skilnad, éi med ingen.
        channels = ((F(2, 3), F(2, 3)), (F(1, 4), F(3, 4)), (F(1), F(0)))
        pairs = list(combinations(range(3), 2))
        alternatives = list(product((1, 2, 4), repeat=3))
        positive = negative = 0
        for tests in product(channels, repeat=len(pairs)):
            edges = [(i, j, *test) for (i, j), test in zip(pairs, tests)]
            parts = components(3, [(i, j) for i, j, a, b in edges if a != b])
            outputs = {s: signatures(s, edges) for s in alternatives}
            for first, second in combinations(alternatives, 2):
                constants = all(len({F(first[i], second[i]) for i in group}) == 1
                                for group in parts)
                identical = outputs[first] == outputs[second]
                self.assertEqual(identical, constants)
                positive += identical
                negative += not identical
        self.assertEqual(positive + negative, 9477)
        self.assertGreater(min(positive, negative), 0)
        self.assertIn("187", NOTES["prop-6-643"]["sources"])

    def test_cost_of_determining_and_of_testing_every_comparison(self):
        # Alle uorienterte, enkle grafar på 3, 4 og 5 former.
        for n in (3, 4, 5):
            possible = list(combinations(range(n), 2))
            connected = []
            checkable = []
            for flags in product((False, True), repeat=len(possible)):
                edges = [e for flag, e in zip(flags, possible) if flag]
                if len(components(n, edges)) != 1:
                    continue
                connected.append(len(edges))
                if all(len(components(n, edges[:i] + edges[i+1:])) == 1
                       for i in range(len(edges))):
                    checkable.append(len(edges))
            self.assertEqual(min(connected), n - 1)
            self.assertEqual(min(checkable), n)
        self.assertIn("ei open kjede", PROPS["6.6431"])

    def test_open_chain_accepts_any_ratios_one_extra_edge_tests_all(self):
        for n in (3, 4, 5):
            for values in product((F(1, 2), F(1), F(3)), repeat=n-1):
                edges = [(i, i + 1, ratio) for i, ratio in enumerate(values)]
                score = fit_network(edges)
                self.assertIsNotNone(score)
                ring = edges + [(0, n-1, score[0] / score[n-1])]
                for k, (x, y, ratio) in enumerate(ring):
                    other = ring[:k] + ring[k+1:]
                    recovered = fit_network(other)
                    self.assertEqual(recovered[x] / recovered[y], ratio)
                    self.assertIsNone(fit_network(other + [(x, y, 2 * ratio)]))
        self.assertIn("(6.615)", PROPS["6.6431"])


def losses(u, v):
    return v ** 2, F((v - u) ** 2 + (v + u) ** 2, 2)


class Geometry(unittest.TestCase):
    def test_fixed_left_edge_every_trial(self):
        shifts = range(-3, 4)
        for u in shifts:
            for v in shifts:
                right, mixed = losses(u, v)
                self.assertEqual(mixed - right, u ** 2)
            for k in (1, 2):
                for mu in ((1,) * 7, (2, 3, 1, 4, 7, 5, 6)):
                    scores = [[F(2) ** -losses(u, v)[i] for v in shifts] for i in range(2)]
                    self.assertEqual(decision(mu, scores[0], k), decision(mu, scores[1], k))

    def test_fixing_the_other_edge_rejects_both_at_the_stated_odds(self):
        coordinates = ((0, 0), (0, 1), (1, 1))
        ratios = []
        for i in range(2):
            weights = [F(2) ** -losses(u, v)[i] for u, v in coordinates]
            ratios.append(tuple(weights[a] / weights[b] for a, b in ((0, 1), (1, 2), (0, 2))))
        self.assertEqual(ratios, [(2, 1, 2), (2, 2, 4)])
        self.assertTrue(all(b != 3 and c != 6 for _, b, c in ratios))
        self.assertIn(r"\tfrac{1}{2}(v-u)^2+\tfrac{1}{2}(v+u)^2", PROPS["6.64401"])
        self.assertIn(r"\beta=\ln 2", PROPS["6.64402"])

    def test_geometry_of_the_two_plates(self):
        first, pairs = new_figure("5.1511"), new_figure("6.6161")
        before = edges(first)
        for i, (left, right) in enumerate(((11, 11), (11, -11), (11, 0))):
            a, b, c, d = before[4*i:4*i+4]
            self.assertEqual((c-a, d-b), (left, right))
            self.assertEqual(dots(first)[2*i:2*i+2], [(a+b)/2, (c+d)/2])
        words = [el.text for el in pairs.iter(SVG + "text")]
        self.assertEqual(words, ["I", "x", "y", "2 : 1", "II", "y", "z", "3 : 1", "III", "x", "z", "?"])
        lines = edges(pairs)
        x, y, y2, z, x2, z2 = [(lines[k], lines[k+1]) for k in range(0, 12, 2)]
        self.assertEqual(x[0], y[0])
        self.assertEqual(y2[1], z[1])
        self.assertEqual(x2[1]-x2[0], z2[1]-z2[0])
        for one, other in ((x, x2), (y, y2), (z, z2)):
            self.assertEqual(one[1]-one[0], other[1]-other[0])
        self.assertEqual(dots(pairs), [sum(pair)/2 for pair in (x, y, y2, z, x2, z2)])


def values_of_care(outside, rates, own, t):
    """To grupper med to medlemer kvar. Løys dei fire likningane direkte."""
    rows = []
    for i, (s, u) in enumerate(zip(rates, outside)):
        assert t > 0 and t * (u + s) < 1
        row = [F(i == j) for j in range(4)]
        row[i ^ 1] -= 1 - t * (s + u)   # innanfor gruppa
        row[i ^ 2] -= t * u             # til den andre gruppa
        row.append(t * s * own[i])
        rows.append(row)
    for k in range(4):
        rows[k] = [x / rows[k][k] for x in rows[k]]
        for j in range(4):
            if k != j:
                rows[j] = [x - rows[j][k] * y for x, y in zip(rows[j], rows[k])]
    return [row[-1] for row in rows]


class Influence(unittest.TestCase):
    def test_limit_within_and_disagreement_between_groups(self):
        # Gruppe 1 har eige middel 1 og sender 1/3 ut, gruppe 2 har 7 og sender 1/2.
        q, r = F(11, 5), F(23, 5)
        self.assertEqual(3 * q, 2 + r)
        self.assertEqual(2 * r, 7 + q)
        self.assertNotEqual(q, r)
        errors = []
        for n in (3, 5, 7, 9, 12, 16, 20):
            phi = values_of_care((0, 2, 0, 2), (2, 2, 1, 1), (0, 2, 6, 8), F(1, 2 ** n))
            errors.append(max(abs(a - b) for a, b in zip(phi, (q, q, r, r))))
        self.assertTrue(all(b < a for a, b in zip(errors, errors[1:])))
        self.assertLess(errors[-1], F(1, 100000))
        self.assertIn("191", NOTES["prop-6-742"]["sources"])

    def test_equality_can_be_attained(self):
        # A og B gir kvarandre 1/3 av vekta. All direkte innverknad skiftar.
        chi = ((F(3, 4), F(1, 4)), (F(1, 4), F(3, 4)))
        g = (2, -2)
        d = [sum(a*b for a, b in zip(row, g)) for row in chi]
        self.assertEqual(d, [1, -1])
        self.assertEqual(d[0], F(2, 3)*g[0] + F(1, 3)*d[1])
        self.assertEqual(d[1], F(2, 3)*g[1] + F(1, 3)*d[0])
        delta = sum(abs(a - b) for a, b in zip(*chi)) / 2
        self.assertEqual(delta, F(1, 2))
        odds = [F(2)**v.numerator for v in d]
        s = [realized(o / (1 + o), F(3, 4), F(1, 4)) for o in odds]
        self.assertEqual(s, [F(7, 12), F(5, 12)])
        self.assertEqual(abs(s[1] - s[0]), F(1, 6))
        self.assertIn(r"\frac{\beta w r\delta_{AB}}{4}", PROPS["6.7403"])
        self.assertIn("7/12", PROPS["6.7404"])
        self.assertIn("5/12", PROPS["6.7404"])
        self.assertEqual(set(NOTES["prop-6-7403"]["sources"]), {"189", "190"})

    def test_contraction_and_sharp_observation_bound(self):
        # Ulikskap i sannsyn ≤ tanh(log(K)/4) er ekvivalent med
        # (1 + ulikskap)^2 ≤ K (1 - ulikskap)^2. Heilt eksakt for K rasjonal.
        rows = [tuple(F(i, 4) for i in v)
                for v in product(range(5), repeat=3) if sum(v) == 4]
        sharp = strict = fails_half = 0
        for a, b in combinations(rows, 2):
            distance = sum(abs(i - j) for i, j in zip(a, b)) / 2
            for g in product((-4, 0, 4), repeat=3):
                if min(g) == max(g):
                    continue
                span = max(g) - min(g)
                scores = [sum(i * j for i, j in zip(row, g)) for row in (a, b)]
                self.assertLessEqual(abs(scores[1]-scores[0]), distance * span)
                exponent = distance * span
                self.assertEqual(exponent.denominator, 1)
                k = F(2) ** exponent.numerator
                for baseline in (F(1, 2), F(1), F(4)):
                    odds = [baseline * F(2)**int(s) for s in scores]
                    probabilities = [o / (1 + o) for o in odds]
                    for hit, miss in ((F(1), F(0)), (F(1, 4), F(3, 4)), (F(1, 2), F(1, 2))):
                        x, y = [realized(p, hit, miss) for p in probabilities]
                        change, scale = abs(x - y), abs(hit - miss)
                        lhs = (scale + change)**2
                        rhs = k * (scale - change)**2
                        self.assertLessEqual(lhs, rhs)
                        if scale:
                            sharp += lhs == rhs
                            strict += lhs < rhs
                            fails_half += (scale+2*change)**2 > k*(scale-2*change)**2
                        else:
                            self.assertEqual(change, 0)
        self.assertGreater(min(sharp, strict, fails_half), 0)


def edges(root):
    """Kvar kantane på opningane står, i den rekkja dei er teikna."""
    return [F(re.match(r"M([\d.]+) ", p.get("d"))[1]) for p in root.iter(SVG + "path") if p.get("stroke-width") == "1.5"]


def dots(root):
    return [F(c.get("cx")) for c in root.iter(SVG + "circle")]


def new_figure(address):
    file = ROOT / "nettstad" / "illustrations" / FIGURES[address]["file"]
    root = ET.parse(file).getroot()
    if root.find(SVG + "desc").text != FIGURES[address]["alt"]:
        raise ValueError(f"Omtalane av teikninga ved {address} er ulike")
    return root


class PlatesAndMessages(unittest.TestCase):
    def test_pairs_do_not_determine_the_whole(self):
        lines = [tuple(map(float, re.fullmatch(r"M([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+)", p.get("d")).groups()))
                 for p in new_figure("1.2211").iter(SVG + "path")]
        rays = sorted((x, end) for x, _, x2, end in lines if x == x2)
        pieces = [(a, b, y) for a, y, b, y2 in lines if y == y2]
        self.assertEqual((len(rays), len(rays) + len(pieces)), (12, len(lines)))
        groups = []
        for own in (rays[i:i + 3] for i in range(0, 12, 3)):
            # Ei plate er stykka i same høgda. Ho er tett der strålen treffer eit stykke.
            near = [(a, b, y) for a, b, y in pieces if own[0][0] - 15 < a and b < own[2][0] + 15]
            levels = sorted({y for _, _, y in near})
            plates = [{k for k, (x, _) in enumerate(own) if any(a < x < b for a, b, y in near if y == level)} for level in levels]
            self.assertTrue(all(len(shut) == 1 for shut in plates))
            for k, (_, end) in enumerate(own):
                stopped = [level for level, shut in zip(levels, plates) if k in shut]
                self.assertTrue(end == stopped[0] if stopped else end > levels[-1] + 5)
            groups.append(plates)
        *pairs, every = groups
        self.assertEqual(pairs, [list(pair) for pair in combinations(every, 2)])
        self.assertEqual([3 - len(set.union(*plates)) for plates in groups], [1, 1, 1, 0])

    def test_minimum_messages_and_every_pair(self):
        # Kontroller alle plater og alle utval av representantar opp til ni hol.
        for n in range(1, 5):
            universe = set(range(2*n+1))
            plates = [universe-set(closed) for closed in combinations(universe, n)]
            for proposal in combinations(universe, n):
                self.assertTrue(any(not p.intersection(proposal) for p in plates))
            for proposal in combinations(universe, n+1):
                self.assertTrue(all(p.intersection(proposal) for p in plates))
            for p, q in combinations(plates, 2):
                hole = min(p & q)
                for_this_pair = {hole} | set(sorted(universe - {hole})[:n])
                self.assertEqual(len(for_this_pair), n+1)
                self.assertTrue(all(plate & for_this_pair for plate in plates))


class TwoScales(unittest.TestCase):
    def test_smaller_retentions_without_a_limit(self):
        previous = F(1)
        for k in range(1, 33):
            t = F(1, 3**k)
            self.assertLess(2*t, previous)
            previous = t
            s, u = (2*t, t) if k % 2 else (t, 2*t)
            b = u / (u+s-u*s)
            a = (1-s) * b
            self.assertEqual(b, u+(1-u)*a)
            self.assertLess(b-a, t)
            target = F(1 if k % 2 else 2, 3)
            self.assertLess(max(abs(a-target), abs(b-target)), t)
        self.assertIn("6.7412", PROPS)


def doubled_error(n, s, t):
    """Alle ordna rekkjer, også dei med sannsyn null."""
    def law(p, word):
        result = F(1)
        for bit in word:
            result *= p if bit else 1-p
        return result
    return sum(min(law(s, bits), law(t, bits)) for bits in product((0, 1), repeat=n))


def calibration_sign(n, p):
    """Kryssmultipliser eksakt i p. Positivt tyder størst feil i midten."""
    x = p.numerator
    z = p.denominator - x
    return sum(comb(n,k)*x**max(k,n-k)*z**min(k,n-k)
               for k in range(n+1)) - z**n


class ReadingTheExperiment(unittest.TestCase):
    def test_positions_and_resolution(self):
        diagram = new_figure("6.64316")
        place = [(F(c)-42)/180 for c in dots(diagram)]
        upper, lower = place[:4], place[4:]
        self.assertEqual(upper, [F(i,3) for i in range(4)])
        self.assertEqual(lower, [F(3+2*i,12) for i in range(4)])
        self.assertEqual(lower, [realized(p, F(3,4), F(1,4)) for p in upper])
        for a,b in zip(lower, lower[1:]):
            self.assertEqual(a+F(1,12), b-F(1,12))
            self.assertLess(a+F(1,13), b-F(1,13))
        self.assertEqual((lower[1]+lower[2])/2, F(1,2))
        self.assertIn(r"6\varepsilon<a-b", PROPS["6.64316"])

    def test_each_sequence_is_counted(self):
        for n in range(1, 7):
            for p in (F(1,5), F(1,4), F(1,3), F(1,2)):
                outside = doubled_error(n, 0, p)
                middle = doubled_error(n, p, 1-p)
                self.assertEqual(outside, (1-p)**n)
                self.assertEqual(outside, doubled_error(n, 1-p, 1))
                self.assertEqual((middle-outside) * p.denominator**n,
                                 calibration_sign(n, p))
                if n % 2:
                    self.assertEqual(middle, doubled_error(n+1, p, 1-p))
                elif p < F(1,2):
                    self.assertLess(doubled_error(n+1, p, 1-p), middle)

    def test_known_comparisons_and_no_symmetry_constraint(self):
        for n in (1, 2, 3, 4):
            points = [F(i,15) for i in range(16)]
            errors = {(p,q): doubled_error(n,p,q)
                      for p in points for q in points if p <= q}
            levels = {(p,q): max(errors[0,p], err, errors[q,1])
                      for (p,q),err in errors.items()}
            self.assertEqual(min(levels.values()),
                             min(levels[p,q] for (p,q) in levels if p+q == 1))
            if n == 1:
                self.assertEqual([pair for pair in levels if levels[pair] == min(levels.values())],
                                 [(F(1,3),F(2,3))])
        for n in (1,2):
            self.assertEqual(doubled_error(n, F(1,3), F(2,3))/2, F(1,3))
        self.assertLess(calibration_sign(2, F(267949,10**6)), 0)
        self.assertGreater(calibration_sign(2, F(267950,10**6)), 0)
        self.assertIn(r"2-\sqrt{3}", PROPS["6.643181"])

    def test_each_point_of_the_drawing_is_certified(self):
        plot = new_figure("6.643183")
        points = list(plot.iter(SVG+"circle"))
        self.assertEqual(len(points), 12)
        lines = [list(map(float, re.findall(r"[\d.]+", p.get("d")))) for p in plot.iter(SVG+"path")
                 if p.get("stroke-width") == "0.75"]
        self.assertEqual(len(lines), 11)
        for (x0, y0, x1, y1), one, other in zip(lines, points, points[1:]):
            for x, y, c in ((x0, y0, one), (x1, y1, other)):
                self.assertLess((x-float(c.get("cx")))**2 + (y-float(c.get("cy")))**2, 1.92**2)
        previous = None
        for n,node in enumerate(points,1):
            self.assertEqual(F(node.get("cx")), 32+(n-1)*F("16.4"))
            self.assertEqual(node.get("fill") is None, n % 2 == 0)
            p = F(1,5) + (78-F(node.get("cy"))) / 525
            error = F(1, 190*525)   # to desimalar i teikninga
            self.assertLess(calibration_sign(n, p-error), 0)
            self.assertGreater(calibration_sign(n, p+error), 0)
            if previous is not None:
                self.assertEqual(p > previous, n % 2 == 1)
            previous = p
        self.assertIn("ein femdel", PROPS["6.643183"])

    def test_turning_points_and_witnesses(self):
        for m,num,den in ((1,3,8), (2,17,50), (3,13,40), (4,5,16)):
            x = F(num,num+den)
            self.assertGreater(calibration_sign(2*m, x), 0)
            self.assertLess(calibration_sign(2*m+1, x), 0)
        for n in range(1,65):
            self.assertLess(calibration_sign(n, F(1,5)), 0)
            if n >= 10:
                self.assertGreater(calibration_sign(n, F(1,4)), 0)


class Upkeep(unittest.TestCase):
    # Tabellane vert genererte på nytt frå alle moglege svarkombinasjonar.
    # Ingen av modellane er avlesingar frå levande system.
    @staticmethod
    def laws(n):
        U = range(2**n)
        pairs = [(s,t) for s in U for t in U if s & t == s and s != t]
        return [v for v in product((False,True),repeat=2**n)
                if all(not v[s] or v[t] for s,t in pairs)]

    @staticmethod
    def swing(v,b):
        return any(not x and v[s|b] for s,x in enumerate(v))

    def test_incomplete_knowledge(self):
        n = 3
        U = range(1 << n)
        laws = self.laws(n)
        self.assertEqual(len(laws),20)
        effects = {v: [self.swing(v,b) for b in U] for v in laws}
        ambiguous = decisive = settled = 0
        for tests in product((False,True),repeat=len(U)):
            indices = [i for i in U if tests[i]]
            groups = {}
            for v in laws:
                groups.setdefault(tuple(v[i] for i in indices),[]).append(v)
            for extensions in groups.values():
                yes = [i for i in indices if extensions[0][i]]
                no = [i for i in indices if not extensions[0][i]]
                lower = tuple(any(t & s == t for t in yes) for s in U)
                upper = tuple(all(t & s != s for t in no) for s in U)
                self.assertIn(lower,extensions)
                self.assertIn(upper,extensions)
                self.assertEqual(len(extensions)==1,lower==upper)
                for b in range(1,1<<n):
                    forced = all(effects[v][b] for v in extensions)
                    two = any(t & (s|b) == t for t in yes for s in no)
                    self.assertEqual(forced,two)
                    if forced:
                        decisive += 1
                    if not any(effects[v][b] for v in extensions):
                        settled += 1
                        self.assertEqual(len(extensions),1)
                if lower == upper:
                    continue
                ambiguous += 1
                for bit in (1,2,4):
                    filled = tuple(lower[s] or (bool(s&bit) and upper[s]) for s in U)
                    self.assertIn(filled,extensions)
                    for s in U:
                        if upper[s] and not lower[s]:
                            self.assertFalse(filled[s&~bit])
                            self.assertTrue(filled[s|bit])
        self.assertGreater(min(ambiguous,settled,decisive),0)

    def test_fixed_plan_and_two_tests(self):
        n = 4
        U = range(1<<n)
        laws = [v for v in self.laws(n) if v[-1] and not v[0]]
        self.assertEqual(len(laws),166)
        for bit in (1,2,4,8):
            for missing in U[1:-1]:
                same = {}
                for v in laws:
                    observed = v[:missing]+v[missing+1:]
                    same.setdefault(observed,set()).add(self.swing(v,bit))
                self.assertTrue(any(len(vals)==2 for vals in same.values()))
            left = [v for v in laws if v[bit] and not v[15-bit]]
            self.assertEqual(left,[tuple(bool(s&bit) for s in U)])
            self.assertEqual([x for x in (1,2,4,8) if self.swing(left[0],x)],[bit])
        self.assertIn("alle", PROPS["5.11516"])
        self.assertIn("to", PROPS["5.115161"])


class Valley(unittest.TestCase):
    def test_crossed_axes(self):
        # H har kryssledd. Ved omskiftet B vert summen av kvadrata
        # den einaste kvadratiske forma som trengst i integralet.
        h = ((2,1), (1,1))
        b = ((1,0), (-1,1))
        bt = tuple(zip(*b))
        unit = ((1,0), (0,1))

        def mul(left, right):
            return tuple(tuple(sum(u*v for u,v in zip(row,col)) for col in zip(*right))
                         for row in left)

        self.assertEqual(mul(bt, mul(h, b)), unit)
        self.assertEqual(mul(b, bt), ((1,-1), (-1,2)))
        self.assertEqual(mul(h, mul(b, bt)), unit)
        self.assertIn("matrise H", NOTES["prop-6-633"]["note"])


class OneStep(unittest.TestCase):
    @staticmethod
    def extent(h, r):
        """Finn første opne mellomrom, utan å nytte den utleidde formelen."""
        end = r
        for k in range(1, int(r)+1):
            left, right = k*h - (r-k), k*h + (r-k)
            if left > end:
                break
            end = max(end, right)
        return end

    @staticmethod
    def value(h, x):
        """Eit ikkje-negativt x. Det held å sjå på steg med pris høgst x."""
        return min(k+abs(x-k*h) for k in range(int(x)+1))

    def test_sawtooth(self):
        drawing = new_figure("5.1519")
        curves = [p.get("d") for p in drawing.iter(SVG+"path") if p.get("stroke-width") == "0.75"]
        self.assertEqual(len(curves), 3)
        for h in (5,6,7):
            line = curves[h-5]
            floor = F("31.5") + 44*(h-5) + (3 if h > 5 else 0)
            knots = []
            for x, y in re.findall(r"([\d.]+) ([\d.]+)", line):
                at, size = (F(x)-22)*17/190, (floor-F(y))/F("5.5")
                knots.append((F(round(2*at), 2), F(round(2*size), 2)))
                self.assertLess(max(abs(at-knots[-1][0]), abs(size-knots[-1][1])), F(1, 900))
            self.assertEqual(knots[0], (0,0))
            self.assertEqual(knots[-1], (17, 4 if h==6 else 5))
            for (x,y),(u,v) in zip(knots,knots[1:]):
                self.assertGreater(u,x)
                self.assertEqual(u-x,abs(v-y))
                for i in range(13):
                    t = F(i,12)
                    self.assertEqual(y+(v-y)*t, self.value(h,x+(u-x)*t))
            if h == 6:
                self.assertIn((F(31,2),F(11,2)), knots)
        self.assertIn("seksten", PROPS["5.1519"])

    def test_best_steps_and_range(self):
        candidates = [F(i,12) for i in range(1,16*12+1)]
        for r in [F(i,4) for i in range(29)]:
            distances = {a:self.extent(a, r) for a in candidates}
            n = int((r+1)/2)
            predicted = 1+2*(r-n)
            self.assertEqual(distances[predicted], max(distances.values()))
            self.assertEqual(max(distances.values()),r+2*n*(r-n))
            if r==5:
                self.assertEqual([a for a in distances if distances[a]>=17], [5,7])
                self.assertEqual(distances[6],15)
        self.assertIn("Sytten.",PROPS["5.1516"])

    def test_gap_and_end(self):
        for h in (5,6,7):
            for i in range(205):
                x = F(i,12)
                y = self.value(h,x)
                self.assertEqual(y>5, h==6 and 15<x<16)
                self.assertLessEqual(abs(y-self.value(h,x+h)),1)
                self.assertLessEqual(abs(y-self.value(h,x+F(1,12))),F(1,12))


class Wheel(unittest.TestCase):
    @staticmethod
    def replies(row, ordered):
        """Alle fullføringar av ei rad som ingen utførte forsøk utelukkar."""
        options = product((False, True), repeat=len(row))
        return {r for r in options
                if (not ordered or all(x >= y for x,y in zip(r,r[1:])))
                and all(a is None or a == b for a,b in zip(row,r))}

    @staticmethod
    def panel(n):
        root = new_figure("5.15226")
        k = (14, 24, 56).index(n)
        if [el.text for el in root.iter(SVG+"text")][k] != str(n):
            raise ValueError(n)
        x0 = 9 + F("78.5")*k
        cells = {}
        for point in root.iter(SVG+"circle"):
            at, line = (F(point.get("cx"))-x0)/F("9.2"), (F(point.get("cy"))-4)/F("9.2")
            j, i = round(at), round(line)
            if not 0 <= j < 7:
                continue
            if max(abs(at-j), abs(line-i)) > F(1, 900) or (i, j) in cells:
                raise ValueError((n, at, line))
            item = (point.get("r"), point.get("fill"), point.get("stroke"))
            cells[i, j] = {("0.55", "currentColor", "none"): None,
                           ("2.25", "currentColor", None): True,
                           ("2.25", None, None): False}[item]
        if len(cells) != 56 or sum(v is not None for v in cells.values()) != n:
            raise ValueError("Feil tal på ruter eller forsøk")
        return [[cells[i,j] for j in range(7)] for i in range(8)]

    def test_graphic(self):
        left, middle, right = map(self.panel, (14,24,56))
        self.assertEqual(right, [[x < i for x in range(7)] for i in range(8)])
        for i in range(8):
            self.assertEqual(self.replies(left[i], True), {tuple(right[i])})
            self.assertEqual(self.replies(middle[i], True), {tuple(right[i])})
            self.assertEqual(left[i], [v if i in (j,j+1) else None
                                       for j,v in enumerate(right[i])])
            self.assertEqual(middle[i], [v if j in (3,1+4*(i//4),2*(i//2)) else None
                                         for j,v in enumerate(right[i])])
        any_row = [self.replies(row, False) for row in middle]
        self.assertTrue(all(a.isdisjoint(b) for a,b in combinations(any_row, 2)))
        self.assertEqual(len(any_row[0]), 16)
        possibilities = 1
        for row in any_row:
            possibilities *= len(row)
        self.assertEqual(possibilities, 2**32)
        self.assertIn("trettito", PROPS["5.15226"].lower())
        self.assertIn("210", NOTES["prop-5-15227"]["sources"])

    def test_three_marks(self):
        def count(rows, ordered):
            allowed = [self.replies(row,ordered) for row in rows]
            return min(len(set(output)) for output in product(*allowed))
        a = [(False,None),(True,False),(None,True)]
        b = a[:2]+[(True,True)]
        self.assertEqual([count(tab, ordered) for tab in [a,b] for ordered in [False,True]],
                         [2,3,3,3])

    def test_economical_subsets(self):
        # Prøv alle delmengder av tabellen for to til fem merke.
        for n in range(2, 6):
            panels = {}
            for x in range(n):
                base = tuple(i < x for i in range(n-1))
                panels[x] = []
                for mask in product((False,True),repeat=n-1):
                    row = [a if b else None for a,b in zip(base,mask)]
                    panels[x].append((sum(mask),self.replies(row, False),
                                     self.replies(row, True)))
            k = n.bit_length()-1
            targets = (n*k + 2*(n-2**k), 2*(n-1))
            for rule, want in enumerate(targets,1):
                def fewest(i, previous, spent, best):
                    if i == n:
                        return min(spent,best)
                    for option in panels[i]:
                        new = option[rule]
                        if spent+option[0] < best and previous.isdisjoint(new):
                            best = fewest(i+1, previous|new, spent+option[0], best)
                    return best
                self.assertEqual(fewest(0,set(),0,n*n), want)

    def test_feedback_partition(self):
        # Prøv alle måtar sju breidder kan varsle med eitt til fire varsel.
        right = self.panel(56)
        for b in range(1,5):
            best = 8
            for alert in product(range(b),repeat=7):
                groups = [[x for x in range(7) if alert[x]==u] for u in range(b)]
                needed = [len({tuple(row[x] for x in group) for row in right})
                          for group in groups]
                self.assertEqual(needed, [len(group)+1 for group in groups])
                best = min(best,max(needed))
            self.assertEqual(best,1+(7+b-1)//b)


class Givers(unittest.TestCase):
    """Prøv 6.7045–6.7047 utan å bruke grensene til å lage fordelingar."""

    @staticmethod
    def partitions(m, n):
        if n == 1:
            yield (m,)
            return
        for i in range(m + 1):
            for rest in Givers.partitions(m - i, n - 1):
                yield (i,) + rest

    @staticmethod
    def intervals(w, W, own):
        """Les dei to kolonnane. Tala er oppgjevne i einingar på 1 / sum(w)."""
        total = sum(w)
        b = [x + a + c for x, (a, c) in zip(w, W)]
        u = [min([x] + [F(y * 6, k) for y, k in zip(pair, (h, 6 - h)) if k])
             for x, pair, h in zip(w, W, own)]
        fits = all(y - total <= bound for y, bound in zip(b, u))
        lo = max([total - sum(u)] + [y - 2*bound for y, bound in zip(b, u)])
        hi = total - max(0, max(b) - total)
        return fits, lo, hi

    @staticmethod
    def distribute(w, profiles):
        """Tel opp alle matriser, med det kvar held att på diagonalen.

        Ein matrisebrikke er ein firedel av ei eining. Ho kan delast i
        seks for å leggje ei bestemt vekt på kvart av to mål. Berre mål
        med eit heilt tal einingar skal lesast av her.
        """
        n = len(w)
        found = {p: {} for p in profiles}
        for rows in product(*(Givers.partitions(4*x, n) for x in w)):
            columns = tuple(map(sum, zip(*rows)))
            if any(x % 4 for x in columns):
                continue
            d = tuple(r[i] for i, r in enumerate(rows))
            sent = 4 * sum(w) - sum(d)
            if sent % 2:
                continue
            for profile in profiles:
                choices = []
                for i, h in enumerate(profile):
                    first = d[i]*h
                    second = d[i]*(6-h)
                    incoming = [rows[a][i]*6 for a in range(n) if a != i]
                    # Kvar annan gjevar kan dele fritt mellom dei to måla.
                    possible = {0}
                    for size in incoming:
                        possible = {q + r for q in possible for r in range(size+1)}
                    choices.append([((first+t)//24, (second+sum(incoming)-t)//24)
                                    for t in possible if (first+t) % 24 == 0])
                for W in product(*choices):
                    found[profile].setdefault(W, set()).add(sent//2)
        return found

    def test_enumerated_routes(self):
        # Fire einingar i alt. Prøv halve einingar som måletrinn
        # for alle innverknader og målvekter på dette heiltalsnettet.
        total = 4
        coverage = dict(empty=0, unique=0, range=0)
        for n in (2, 3):
            profiles = [(3,)*n, (0, 6, 3)[:n], (2, 3, 4)[:n], (4, 2, 6)[:n]]
            goals = [tuple(zip(z[::2], z[1::2]))
                     for z in self.partitions(total, 2*n)]
            for w in self.partitions(total, n):
                found = self.distribute(w, profiles)
                for own in profiles:
                    self.assertLessEqual(found[own].keys(), set(goals))
                    for W in goals:
                        direct = found[own].get(W, set())
                        fits, lo, hi = self.intervals(w, W, own)
                        self.assertEqual(fits, bool(direct), (w,W,own))
                        self.assertEqual(0, (lo*2) % 1)
                        self.assertEqual({i for i in range(2*total+1) if 2*lo <= i <= 2*hi},
                                         direct, (w,W,own,lo,hi))
                        coverage["empty" if not direct else
                                 "unique" if len(direct) == 1 else "range"] += 1
        self.assertEqual(sum(coverage.values()), 8260)
        self.assertTrue(all(coverage.values()))

    def test_four_goals(self):
        for own in [(3,3), (2,3), (1,3)]:
            # Eitt av måla som den første har, mistar brøken r.
            w = (F(1,2),)*2
            q = F(own[0],6)
            for r in GRID:
                a = q*(1-r)/2
                W = ((a, F(1,2)-a), (F(1,4), F(1,4)))
                self.assertEqual(self.intervals(w, W, own), (True, r, 1))
        self.assertIn("båe", PROPS["6.70442"])
        self.assertIn("Kvar verdi", PROPS["6.7047"])
        self.assertEqual(NOTES["prop-6-7047"]["sources"], ["208","209"])


class Attribution(unittest.TestCase):
    def test_ingression_and_choice_models_have_separate_sources(self):
        sources = {s["id"]: s for s in CAT["sources"]}
        self.assertIn("10.3390/philosophies11050161", sources["180"]["url"])
        self.assertIn("180", NOTES["prop-2-002"]["sources"])
        self.assertIn("180", NOTES["prop-6-6132"]["sources"])
        self.assertEqual(set(NOTES["prop-6-616"]["sources"]), {"170", "186"})
        self.assertIn("Bradley", sources["186"]["citation"])
        self.assertIn("181", NOTES["prop-5-151"]["sources"])
        self.assertIn("183", PROPS["2.0011"])

    def test_predictions_are_numbered_without_gaps(self):
        remarks = (ROOT / "tekst/merknader.tex").read_text(encoding="utf-8")
        section = remarks.split(r"\emph{Føreseiingane}")[1].split(r"\emph{")[0]
        entries = [int(n) for n in re.findall(r"^(\d+)\. (?=[A-ZÆØÅ])", section, re.M)]
        self.assertEqual(entries, list(range(1, 10)))


if __name__ == "__main__":
    unittest.main()
