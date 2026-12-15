"""Rewrite «Who pays for form?» (v4, 5 Dec) to the position of 14 Dec 2026: FORMLÆRE rejects nothing in Levin."""
import pathlib, sys

ROOT = pathlib.Path(sys.argv[1])


def apply(path, pairs):
    p = ROOT / path
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"{path}: {n} matches for: {old[:80]!r}")
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")


OLD55 = "5.5 Styles form only where the landscape leaves freedom, and carry no force of their own"
NEW55 = "5.5 Styles form only where the landscape leaves freedom, and follow their agents"

paper = [
    # Abstract
    ("The thesis is that the residual is zero: a style is the swarm the layers produce, never a fourth cause. Levin's proposal that patterns ingress from a non-physical space predicts a positive residual.",
     "FORMLÆRE carries Levin's model of ingression over to made things and rejects nothing in it. Patterns that ingress from a non-physical space would appear as a positive residual, so the residual measures ingression, and FORMLÆRE expects one. If it is zero in test after test, and no new findings follow, FORMLÆRE gives up the claim of ingression for made things."),
    ("A completed pilot on 23,501 rock-art figures closes the ledger without residual, and a similarity map of its outlines shows the recorder as the first payer. We register a calibration on museum chairs and offer the decisive test, on ornament without prototypes, as an adversarial collaboration.",
     "A completed pilot on 23,501 rock-art figures closes the ledger without residual, in a material where a prototype pays wherever a pattern could, and a similarity map of its outlines shows the recorder as the first payer. These tests were registered under an earlier version of the thesis, which predicted a residual of zero, so they count as first measurements. We register a calibration on museum chairs and offer the decisive test, on ornament without prototypes, to Levin's group as a joint test."),
    # Introduction
    ("Our central thesis is that made form factorizes into grammar, landscape and bounded agents with no residual: a style is the swarm the factorization produces, never a fourth cause (Figure 1).",
     "FORMLÆRE takes Levin's model whole and carries it over to made things. The pattern is the form. The body is the made thing. The interface is the maker with tool and material, and the observer is whoever measures, such as an archive. The free lunch is the residual. Our central thesis is that the residual measures ingression, and FORMLÆRE expects it to be positive once grammar, landscape and agents are paid (Figure 1)."),
    ("and offered to Levin's group as an adversarial collaboration.",
     "and offered to Levin's group as a joint test."),
    ("Nor does it claim that simulations refute ingression. In a closed formal system every regularity is entailed, and there the two positions predict the same outputs; they part only in open systems, where the residual can be measured.",
     "Nor does it claim that simulations can show ingression or rule it out. In a closed formal system every regularity is entailed by its rules, so a residual can be measured only in open systems.\n\n"
     "**What changed.** An earlier version of this paper, dated 5 December 2026, stated the thesis the other way round: the residual is zero, a style is never a fourth cause, and FORMLÆRE stands against Levin. The author changed the position on 14 December 2026, after the numbers reported here were known. The treatise changed with it (Finne 2026a, 1.2223, 2.211, 6.3, 6.301). Every test in sections 5 and 6 was designed and registered under the zero prediction. None of them can count as support for the present position. They are first measurements."),
    # Lineage
    ("FORMLÆRE keeps the sequences, as moves into the adjacent possible, and denies the autonomy: a style has no causal force outside its agents (Finne 2026a, 6.3). The paper turns that denial into a measurable residual.",
     "FORMLÆRE keeps the sequences, as moves into the adjacent possible. A style acts through the agents who make after it (Finne 2026a, 6.3). It may also ingress through them as a pattern from the possible, and what it then gives is what remains once agents, material and prototype are paid (6.301). The paper turns the autonomy of style into a residual that can be measured."),
    ("FORMLÆRE gives that position the bookkeeping it lacks.",
     "Both sides need an accounting of what the conventional payers cover, and Levin asks for one (Levin 2026). FORMLÆRE supplies it for made things, and it expects, with Levin, that the accounting will leave a residual."),
    ("| Formal sequences; the question of style | Autonomous style rejected and made a testable residual |",
     "| Formal sequences; the question of style | The force of style made a testable residual |"),
    ("| Light cones, competence, minimal models | Ingression treated as the residual of an accounting |",
     "| Light cones, competence, minimal models, ingression | Ingression measured as the residual of an accounting |"),
    # 3.6
    ("Outside its agents a style has no causal force (6.3).",
     "A style acts through the agents who make after it (6.3)."),
    ("The resemblance was a trace of work, and it acted on the next work only through a joiner who let it steer her cut.",
     "The resemblance was a trace of work, and it acted on the next work through a joiner who let it steer her cut. A style may also ingress through its agents as a pattern from the possible. What it then gives is what remains in the ledger once agents, material and prototype are paid (6.301)."),
    # 4
    ("Anything else, an autonomous style or an ingressing pattern, has nowhere to appear but r.",
     "Anything else, an autonomous style or an ingressing pattern, has nowhere to appear but r. The residual is therefore the measure of ingression."),
    ("**Table 2.** Five accounting tests on which FORMLÆRE disagrees with its rivals.",
     "**Table 2.** Five accounting tests and what each account predicts."),
    ("| P5 Style screening-off (6.3) | Given makers, templates, tools, training and users' expectations, style labels add no predictive information and r carries no signal for privileged patterns | Silent on style | Agrees on screening-off; silent on r | A residual: style acts on its own, as an ingressing pattern would |",
     "| P5 Style screening-off (6.3, 6.301) | Given makers, templates, tools, training and users' expectations, what a style adds appears only in r; FORMLÆRE expects r > 0 for privileged patterns, the same in both tools | Silent on style | Agrees on screening-off; silent on r | Style acts on its own; with no payers named, its share cannot be told from theirs |"),
    ("(e) P5: given makers, templates, tools and users, a style label adds no information about the next form (schematic).",
     "(e) P5: given makers, templates, tools and users, what a style label adds about the next form appears only in the residual r (schematic)."),
    # 5.5
    ("### " + OLD55, "### " + NEW55),
    ("the label removed −0.01 % of the error in the null model (mean of 40 runs), as P5 predicts.",
     "the label removed −0.01 % of the error in the null model (mean of 40 runs), as it should when nothing is planted."),
    # 6.1
    ("Twenty-seven tests set style as swarm against cultural attraction and against ingression.",
     "Twenty-seven tests, registered under the earlier zero prediction, set style as swarm against cultural attraction and against ingression."),
    ("Interlace, meanders and textile bands are such forms, and section 7 builds the test on them.",
     "Interlace, meanders and textile bands are such forms, and section 7 builds the test on them.\n\n"
     "Under the position taken here, a residual of zero counts against FORMLÆRE's claim of ingression. The pilot weighs little against it, because the prototype paid wherever a pattern could have, and the ledger could not tell the two apart."),
    # 6.2
    ("Results will be reported in full whether they hold or fail; none has been opened at the time of writing.",
     "Results will be reported in full whether they hold or fail; none has been opened at the time of writing. The P5 row was written under the earlier zero prediction and is kept as registered. Under the present position, a label effect that survives its payers would be a residual."),
    # 7
    ("In a closed formal system every regularity is entailed by its rules, so FORMLÆRE and ingression predict the same corpus. They part only where makers are open to influences that an experimenter can change. The test proposed here is built so that either side can lose, and it meets Levin's falsifier on its own terms: it asks whether made forms carry a quantifiable input that the conventional accounting, here the ledger, fails to capture (Levin 2026).",
     "In a closed formal system every regularity is entailed by its rules, so no residual can appear there. A residual can be measured only where makers are open to influences that an experimenter can change. The test proposed here is built so that FORMLÆRE can lose on Levin's own terms: it asks whether made forms carry a quantifiable input that the conventional accounting, here the ledger, fails to capture (Levin 2026). FORMLÆRE expects that they do."),
    ("Equivalence is what lets FORMLÆRE win rather than merely fail to lose: the ledger is supported if the 90 % confidence interval for the pooled γ lies within ±0.05, by two one-sided tests (Lakens 2017).",
     "Equivalence is what lets a missing residual count as evidence against ingression: the residual is shown to be negligible if the 90 % confidence interval for the pooled γ lies within ±0.05, by two one-sided tests (Lakens 2017)."),
    ("A residual survives payment and tool swap: the first positive signature of ingression in made things. FORMLÆRE must add a term or yield.",
     "A residual survives payment and tool swap: the first positive signature of ingression in made things, as FORMLÆRE expects (Finne 2026a, 6.301). The next step is what Levin's criterion asks of a model: new findings and new capabilities (Levin 2026)."),
    ("**Equivalence.** The ledger closes in a material built to break it.",
     "**Equivalence.** The ledger closes in a material built to show a residual. This counts against ingression in made things. If it recurs in other materials, FORMLÆRE gives up the claim."),
    ("### 7.9 Adversarial collaboration\n\nThe protocol is offered to Levin's group as an adversarial collaboration (Mellers, Hertwig & Kahneman 2001; Cogitate Consortium et al. 2025). Both sides agree in advance on the privilege index, the measurement of each payer, the equivalence bounds and the outcome each would count as a loss, and the analysis is registered before any data are collected (Nosek et al. 2018). Every outcome then moves at least one side.",
     "### 7.9 A joint test\n\nThe protocol is offered to Levin's group as a joint test. The two sides hold one model, carried over to made things. The test still borrows the procedure of adversarial collaborations (Mellers, Hertwig & Kahneman 2001; Cogitate Consortium et al. 2025): both sides agree in advance on the privilege index, the measurement of each payer, the equivalence bounds and what each outcome would mean, and the analysis is registered before any data are collected (Nosek et al. 2018)."),
    # 8
    ("**Levin.** The paper takes much of Levin's program as given: graded agency, light cones, competence measured against blind search, and minimal models as instruments. Section 5.4 gives one of its observations, the detour that accepts a temporary loss, a quantitative law in a designed space. The divergence concerns bookkeeping. Where Levin sees free lunches supplied by a structured space, FORMLÆRE books mathematical structure as constraint: possibilities are given, not made (Finne 2026a, 1.222), and they enter the ledger through the base distribution and the forbidden regions. Such facts can explain by constraint without being causes (Lange 2013), and a cause would have to make a difference under intervention (Woodward 2003). Ingression becomes empirical once it is stated as a positive residual that survives payment and stays the same when tool, hand and template are swapped. The decisive test asks exactly that, and section 7.3 states what would follow if the residual were found.",
     "**Levin.** The paper takes Levin's program whole: graded agency, light cones, competence measured against blind search, minimal models as instruments, and ingression. Section 5.4 gives one of its observations, the detour that accepts a temporary loss, a quantitative law in a designed space. What the paper adds is bookkeeping for made things. Mathematical structure enters the ledger in two ways. As constraint it works through the base distribution and the forbidden regions (Finne 2026a, 1.222), where it can explain without being a cause (Lange 2013). As cause it is what remains: some patterns in the possible act as causes in what is made, and some are agents (1.2223). A cause has to make a difference under intervention (Woodward 2003), so ingression becomes empirical as a positive residual that survives payment and stays the same when tool, hand and template are swapped. FORMLÆRE expects such a residual. It can lose on Levin's own criterion: if the residual is zero in test after test, and no new findings or capabilities follow, it gives up the claim of ingression for made things (Levin 2026). The decisive test asks the question, and section 7.3 states what would follow from each answer."),
    ("What FORMLÆRE rejects is the autonomy that Riegl's artistic will and Focillon's life of forms gave to style. P5 turns that rejection into a residual that can be measured: if style labels carried information beyond makers, templates and users, the label test of section 5.5 would show it. The chair data so far point the same way, and the 1740 episode (section 6.2) shows how much an unexamined null model can manufacture.",
     "Riegl's artistic will and Focillon's life of forms gave style a force of its own without saying where to measure it. P5 says where: what a style adds beyond makers, templates and users appears in the label test of section 5.5 and in r. In the chair data so far, catalogue styles track form only weakly (section 6.2), and the 1740 episode there shows how much an unexamined null model can manufacture."),
    # 9
    ("In 23,501 rock-art figures the ledger closes without residual. Whether it closes in a material built to break it is now a matter for an experiment, registered in advance and offered to the program it challenges. If the residual is zero, a style is what bounded agents leave in a landscape they partly made. If it is not, the ledger will have measured the first quantifiable input from pattern space in made things.",
     "In 23,501 rock-art figures the ledger closes without residual, in a material where the prototype pays wherever a pattern could. Whether a residual appears in a material built to show one is now a matter for an experiment, registered in advance and offered to Levin's group as a joint test. If it appears, the ledger will have measured the first quantifiable input from pattern space in made things, as FORMLÆRE expects. If it is zero in test after test, FORMLÆRE gives up the claim, and a style is what bounded agents leave in a landscape they partly made."),
    # References
    ("Finne, I. R. (2026a). *FORMLÆRE* \\[Theory of form\\]. Treatise. <https://traktat.iverfinne.no>",
     "Finne, I. R. (2026a). *FORMLÆRE* \\[Theory of form\\]. Treatise, version of 14 December 2026. <https://traktat.iverfinne.no>"),
]

main = [
    ("5~December 2026", "14~December 2026"),
    ("The thesis\nis that the residual is zero: a style is a swarm, never a fourth cause, while Levin’s ingression predicts\na positive one.",
     "FORMLÆRE\ncarries Levin’s model of ingression over to made things: the residual measures ingression, and\nFORMLÆRE expects one."),
    ("The decisive test is offered to its rival as an adversarial collaboration.",
     "The decisive test is offered to Levin’s group as a joint test."),
    ("{Ornament built to break the ledger.}", "{Ornament built to show a residual.}"),
    ("{Where it meets its rivals, and seven limits.}", "{Where it meets other accounts, and eight limits.}"),
    ("{A style is a swarm, never a fourth cause.}", "{What follows from each answer.}"),
]

build = [(r"\Sub{" + OLD55.replace("5.5 ", "5.5\\enspace ", 1) + "}", r"\Sub{" + NEW55.replace("5.5 ", "5.5\\enspace ", 1) + "}")]

apply("paper.md", paper)
apply("main2.tex", main)
apply("build.py", build)
print("all edits applied")
