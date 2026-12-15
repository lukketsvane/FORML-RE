"""Set saman atlaset: tekstside og plansje for kvar utforsking, 165 x 239 mm, Crimson Pro 18,2 pt som i boka."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.textpath import TextToPath
from matplotlib.font_manager import FontProperties
from pypdf import PdfReader, PdfWriter, Transformation, PageObject

MM = 1 / 25.4; PW, PH = 165 * MM, 239 * MM; ML, MR, MT = 12 * MM, 12 * MM, 14.15 * MM; TWI = PW - ML - MR
BODY = 18.2; LEAD = 18.45 / 72
FP = {'r': FontProperties(family='Crimson Pro', size=BODY), 'i': FontProperties(family='Crimson Pro', style='italic', size=BODY),
      'b': FontProperties(family='Crimson Pro', weight='semibold', size=BODY)}
t2p = TextToPath()
def breidd(s, fp): return t2p.get_text_width_height_descent(s.replace(' ', ' ') if s.endswith(' ') else s, fp, ismath=False)[0] / 72
def bryt(txt, fp, w=TWI, innrykk=0.0):
    ord_, lines, cur = txt.split(), [], ''
    for o in ord_:
        prov = (cur + ' ' + o).strip(); ww = w - (innrykk if not lines else 0)
        if breidd(prov, fp) <= ww: cur = prov
        else: lines.append(cur); cur = o
    if cur: lines.append(cur)
    return lines
def hovud(fig, venstre, hoegre):
    y = 1 - (MT - 4.2 * MM) / PH
    fig.text(ML / PW, y, venstre, fontsize=7.5, ha='left', va='bottom'); fig.text(1 - MR / PW, y, hoegre, fontsize=7.5, ha='right', va='bottom')
    fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [y - 1.1 * MM / PH, y - 1.1 * MM / PH], color='k', lw=0.35))
def side(): fig = plt.figure(figsize=(PW, PH)); return fig
class Skrivar:
    def __init__(s, fig, y0): s.fig, s.y = fig, y0                  # y i tommar frå toppen
    def line(s, txt, fp='r', x=0.0, size=None):
        f = FP[fp] if size is None else FontProperties(family='Crimson Pro', size=size, style='italic' if fp == 'i' else 'normal', weight='semibold' if fp == 'b' else 'normal')
        s.fig.text((ML + x) / PW, 1 - s.y / PH, txt, fontproperties=f, ha='left', va='baseline'); s.y += LEAD if size is None else size * 1.02 / 72
    def avsnitt(s, txt, fp='r', innrykk=True):
        ind = 16.7 / 72 if innrykk else 0.0
        for k, l in enumerate(bryt(txt, FP[fp], innrykk=ind)): s.line(l, fp, x=ind if k == 0 else 0.0)
    def tittel(s, txt):
        s.y += 0.2; s.line(txt, 'b'); s.y -= LEAD * 0.55
        s.fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [1 - (s.y) / PH] * 2, color='k', lw=0.35)); s.y += LEAD * 0.95
    def figtekst(s, nr, txt):
        s.y += LEAD * 0.5; lines = bryt(f'Figur {nr}. ' + txt, FP['r'])
        for k, l in enumerate(lines):
            if k == 0:
                pre = f'Figur {nr}.'; s.fig.text(ML / PW, 1 - s.y / PH, pre, fontproperties=FP['i'], ha='left', va='baseline')
                s.fig.text((ML + breidd(pre + ' ', FP['i'])) / PW, 1 - s.y / PH, l[len(pre) + 1:], fontproperties=FP['r'], ha='left', va='baseline'); s.y += LEAD
            else: s.line(l)

R = {k: json.load(open(UT / f'{k}_resultat.json')) for k in ('u1', 'u2', 'u3', 'u4', 'u5')}
r1, r2, r3, r4, r5 = (R[k] for k in ('u1', 'u2', 'u3', 'u4', 'u5'))
def p(v, d=0): return nk(100 * v, d) + ' %'
KAPITTEL = [
 ('Spøkjelsesskipa', 'u1-spokjelsesskipa', [
  f'Er det noko lokalt i forma til skipet? {tal(r1["n_skip"])} skip i svart-kvitt-kalkering er retta opp: lengdeaksen vassrett, same lengd, kjølen på same line og spegla mot snittet.',
  'Kvar sokn har sin kjøl (figur 1a), men han er den same. Kjølbogen ligg mellom 0,029 og 0,037 i alle tolv sokna, frå Tanum til Uppland og Östergötland, tretti mil unna. Stamnreisinga ligg mellom 0,22 og 0,26 i elleve av dei; berre Bottna har lågare stamnar, 0,18.',
  f'Skip på same ark er likare enn skip i anna sokn, men berre litt: {nk(r1["R_ark_skrog"], 2)} av ulikskapen i skroget ({nk(r1["R_ark_skrog_ki"][0], 2)} til {nk(r1["R_ark_skrog_ki"][1], 2)}) og {nk(r1["R_ark_ende"], 2)} ved stamnane ({nk(r1["R_ark_ende_ki"][0], 2)} til {nk(r1["R_ark_ende_ki"][1], 2)}). Skip i same sokn på eit anna ark er ikkje likare enn skip langt unna ({nk(r1["R_sokn_skrog"], 2)}). Det lokale sit på arket, der det òg kan vere registratoren si hand.'],
  'a: underkanten til kvart skip (tynn strek), medianen (tjukk) og stamntoppane (prikk), retta opp til same lengd. b: ulikskap per stad langs skipet, delt på ulikskapen mot skip i anna sokn (95 % intervall, bootstrap over ark).'),
 ('Grunnlikninga på berget', 'u2-grunnlikninga', [
  'Grunnlikninga i FORMLÆRE gjev sannsynet for ei form som det materialet kan ta imot, vekta med det forma kostar. Her tek granitten imot alt, for han tek like gjerne ein boge som ei rett line. Prisen er hoggelengda for eit minste skip: éi kjølline og to stamnar.',
  f'Den beste vekta på prisen er {nk(r2["beta"], 2)}, og då spår handa nesten jamn fordeling. Skipa samlar seg likevel: {p(r2["del_i_9_celler"])} i 9 av 49 celler. Handa spår {p(r2["hand_del_kjol_nedboga"])} skip med nedboga kjøl; atlaset har {p(r2["del_kjol_nedboga"], 1)}. Handa spår {p(r2["hand_del_lag_stamn"])} skip med stamnar lågare enn 0,07 av lengda; atlaset har {p(r2["del_lag_stamn"], 1)}.',
  'Det handa ikkje betaler, er stamnen og den oppbogne kjølen. Det er det ein båt på vatnet har.'],
  f'a: grunnlikninga med berre handa som betalar; ruta er delen spådd. b: {tal(r2["n_skip"])} skip i atlaset, delen målt per celle, og resten: svart trekant opp der det er fleire skip enn handa spår, kvit ned der det er færre. Midtrada: dei to aksane kvar for seg.'),
 ('Tre lærer i maskina', 'u3-tre-laerer', [
  'To kystar utan kontakt, 40 berg på kvar, 500 steg. Kvar ny figur kopierer ein eldre figur innan 25 km på same kyst, med støy, og handa dreg mot billegare form. Lærene skil seg berre i kva som dreg i tillegg: ingenting (sverm), båten på kysten (attraksjon), eller same form F* på båe kystar (innstiging).',
  f'Når båtane er like, gjev attraksjon og innstiging same verd: avstanden mellom kystane er {nk(r3["attraksjon_like"]["avstand_AB_median"], 2)} i båe. Når båtane er ulike, skil dei lag: {nk(r3["attraksjon_ulike"]["avstand_AB_median"], 2)} ({nk(r3["attraksjon_ulike"]["avstand_AB_ki"][0], 2)} til {nk(r3["attraksjon_ulike"]["avstand_AB_ki"][1], 2)}) mot {nk(r3["innstiging_ulike"]["avstand_AB_median"], 2)} ({nk(r3["innstiging_ulike"]["avstand_AB_ki"][0], 2)} til {nk(r3["innstiging_ulike"]["avstand_AB_ki"][1], 2)}) i 24 køyringar. Svermen fell av med avstanden langs kysten; dei to andre held seg flate.',
  'Det avgjerande er altså ikkje fleire skip, men to kystar med ulike båtar.'],
  'Simulering med tenkte parametrar; F* er lagd i hjørnet frå figur 2, båt B er låg og flat. a: dei siste 300 figurane på kvar kyst. b: avstand mellom snitta på kystane, del av romet (90 % av 24 køyringar). c: ulikskap mot avstand på kyst A. d: tidsløpet; animasjonen ligg ved.'),
 ('Ornament utan førebilete', 'u4-ornament', [
  'Artikkelen endar med at det sterkaste kravet til innstiging krev ornament der den kortaste oppskrifta ikkje er den billegaste for handa. Finst slike former?',
  f'Ein skjelpadde på rutenett teiknar alle band med opptil åtte ledd og fire ruter høgd: {tal(r4["band"])} ulike band. Oppskrifta og hoggeprisen heng ikkje saman: rangkorrelasjonen er {nk(r4["spearman"], 2)}, og i {p(r4["del_usamde_par"])} av para er ordningane usamde. Eit meanderband er blant dei dyraste.',
  'Prøva båten ikkje kan forvirre, finst altså i mengd. Det som manglar, er eit materiale av band: tekstil, keramikk eller ornament frå jernalderen.'],
  'Oppskrift K: lengd og sving for kvart ledd i den kortaste cella. Hoggepris: streklengd pluss eit halvt slag per sving, per rute langs banden. a: billegast og dyrast band ved kvar oppskriftslengd, med talet på band. b: alle band. c: eit par der lærene vel ulikt.'),
 ('Formnaboane på kartet', 'u5-formnaboane', [
  f'For kvart av {tal(r5["skip"])} skip på {tal(r5["stader"])} stader er det likaste skipet på ein annan stad funne, og avstanden målt. Medianen er {nk(r5["median_nabo_km"], 0)} km, nesten den same som for eit tilfeldig skip, {nk(r5["median_tilfeldig_km"], 0)} km.',
  f'Nær står det eit overskot. Innan 1 km ligg den likaste forma {nk(r5["overskot"][0], 1)} gonger oftare enn tilfeldig ({nk(r5["overskot_ki"][0][0], 1)} til {nk(r5["overskot_ki"][1][0], 1)}), innan 5 km {nk(r5["overskot"][2], 1)} gonger og innan 10 km {nk(r5["overskot"][3], 1)}. Ved 50 km er overskotet borte.',
  'Hjørnet er felles over heile Skandinavia. Det som er lokalt, rekk nokre kilometer.'],
  'Par på same stad er utelatne, for same berg kan vere dokumentert to gonger. a: linjer frå kvart skip til det likaste; ramma er utsnittet til høgre. b: delen av para innanfor ein avstand (prikka felt: 95 % av 200 tilfeldige trekk). c: overskotet.'),
]

tekst = PdfPages(UT / '_tekst.pdf'); sider = []                    # ('tekst', None) eller ('plansje', navn)
fig = side(); w = Skrivar(fig, MT + 8 * MM)
w.line('Fem utforskingar', 'b', size=30); w.y += 0.05
fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [1 - w.y / PH] * 2, color='k', lw=0.35)); w.y += LEAD
w.line('Visuelle eksperiment til'); w.line('«Ei armlengd og tre hundre år»'); w.y += LEAD * 0.6
w.line('Iver Raknes Finne'); w.line('5. desember 2026'); w.y += LEAD * 0.6
w.avsnitt('Fem nye prøver på same atlas, 23 501 figurar, og på same spørsmål: kven betaler for forma? Tre er målingar, to er eksperiment i maskina. Ingen av figurane står i artikkelen.', innrykk=False)
w.y += LEAD * 0.6
for k, (t, _, _, _) in enumerate(KAPITTEL):
    yb = 1 - w.y / PH
    fig.text(ML / PW, yb, f'{k + 1}', fontproperties=FP['r'], ha='left', va='baseline'); fig.text((ML + 7 * MM) / PW, yb, t, fontproperties=FP['r'], ha='left', va='baseline')
    fig.text(1 - MR / PW, yb, f'{2 * k + 2}', fontproperties=FP['r'], ha='right', va='baseline')
    fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [yb - 0.32 * LEAD / PH] * 2, color='k', lw=0.35)); w.y += LEAD * 1.25
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
for k, (t, navn, avsn, cap) in enumerate(KAPITTEL):
    fig = side(); hovud(fig, f'{2 * k + 2}', 'Fem utforskingar'); w = Skrivar(fig, MT + 6 * MM); w.tittel(t)
    for i, a in enumerate(avsn): w.avsnitt(a, innrykk=i > 0)
    w.figtekst(k + 1, cap)
    if w.y > PH - 8 * MM: print('FOR LANG', t, round(w.y / MM), 'mm')
    tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
    fig = side(); hovud(fig, t, f'{2 * k + 3}'); tekst.savefig(fig); plt.close(fig); sider.append(('plansje', navn))
fig = side(); hovud(fig, '12', 'Fem utforskingar'); w = Skrivar(fig, MT + 6 * MM); w.tittel('Data og framgangsmåte')
w.avsnitt('Atlaset er det same som i artikkelen: 28 657 einingar, 23 501 att etter reinsing. Skipa er figurar med motivklasse bronsealderskip i svart-kvitt-kalkering, med 3 til 50 % blekk og minst 2,2 gonger så lange som høge.', innrykk=False)
w.avsnitt('Kjølbogen og stamnreisinga er målte på nytt på dei retta skipa og er ikkje dei same tala som i artikkelen, der dei kjem frå Bohuslän-skipa til Moyano Di Carlo. Hjørnet her er difor 80 % i 9 celler, mot 78 til 84 % for atlaset i artikkelen.')
w.avsnitt('Simuleringa i figur 3 og banda i figur 4 er teoretiske og prøver ingen data. Kvar figur har sitt skript, og tala i teksten står i resultatfilene ved sida av.')
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None)); tekst.close()

rd = PdfReader(UT / '_tekst.pdf'); ut = PdfWriter(); boks_h = (PH - MT - 6 * MM - 10 * MM) * 72; boks_w = TWI * 72
for k, (kind, navn) in enumerate(sider):
    pg = rd.pages[k]
    if kind == 'plansje':
        fp = PdfReader(UT / f'{navn}.pdf').pages[0]; fw, fh = float(fp.mediabox.width), float(fp.mediabox.height)
        s = min(boks_w / fw, boks_h / fh); tx = ML * 72 + (boks_w - fw * s) / 2; ty = PH * 72 - (MT + 6 * MM) * 72 - fh * s
        pg.merge_transformed_page(fp, Transformation().scale(s).translate(tx, ty))
    ut.add_page(pg)
ut.write(UT / 'fem-utforskingar.pdf'); print('sider', len(sider))
