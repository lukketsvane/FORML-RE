"""Set saman «For like til å vere kopiar av kopiar» (før «Same skip, to hender»): tekstside og plansje for kvart kapittel, 165 x 239 mm, Crimson Pro som i boka.
Rekkjefølgje: s2_par, s3_par, s3b_par, s4_maal, s5_t46, s6_kvar, s7_tal, k1_korrelogram, k2_kontroll, v1_dialekt, v1b_midtskip,
v2_modellkorr, v3_presisjon, v3b_kurve, r_figurar, bygg_hender. v2 og v3 treng l_modell.py (Det Levin ville ha gjort).
Treng felles.py og e0_skip.py (Fem utforskingar) og d1_annan_baat.py (Det Levin ville ha gjort)."""
import sys, json, re; sys.path.insert(0, '/home/claude/utf')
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
    txt = re.sub(r'(\d) (\d)', '\\1\u00a0\\2', txt)          # tal som 1 500 skal ikkje brytast
    ord_, lines, cur = [o for o in txt.split(' ') if o], [], ''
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

S5 = json.load(open(UT / 's5_resultat.json')); S6 = json.load(open(UT / 's6_resultat.json')); S1 = json.load(open(UT / 's1_resultat.json'))['bohus']
K1 = json.load(open(UT / 'k1_resultat.json')); K2 = json.load(open(UT / 'k2_resultat.json')); REG = K1['registrator']
UA, UU, ST = 'uavhengig / skip', 'uavhengig+uklar / skip', 'same teikning / skip'
def pr(v, d=0): return nk(100 * v, d) + ' %'
ORD = {1: 'éin', 2: 'to', 3: 'tre', 4: 'fire', 5: 'fem', 6: 'seks', 7: 'sju', 8: 'åtte', 9: 'ni', 10: 'ti', 11: 'elleve', 12: 'tolv'}
def ordtal(x): return ORD.get(int(round(x)), nk(x, 0))
def ki(v, d=2, pst=False): return (f'{nk(100 * v[0], 0)} til {nk(100 * v[1], 0)}' if pst else f'{nk(v[0], d)} til {nk(v[1], d)}')
def fe(kilde, m): return REG[kilde][m]['feil']
def fk(kilde, m): return ki(REG[kilde][m]['feil_ki'], pst=True)
ob = K1['obs']; re_ = K2['retta'][UU]; fn = 'flåte (retning <15°, storleik <1,3×)'; FL = K2['flaate_retta'][UU][fn]
sfu, sfuu = S5['uavhengig, skip']['SF'], S5['uavhengig+uklar, skip']['SF']
nabo = ob['profil']['r'][0]; eigen = [1 - fe(UA, 'profil') - nabo, 1 - fe(UU, 'profil') - nabo]
sd = [np.sqrt((1 - fe(k, 'profil')) / fe(k, 'profil')) for k in (UA, UU)]
vr, vt = np.array(S6['uavhengig+uklar']['vrec']), np.clip(np.array(S6['uavhengig+uklar']['vtrue']), 0, None); langs = [vr[k].sum() / (vr[k].sum() + vt[k].sum()) for k in range(2)]
fjern = max(abs(x) for m in ('profil', 'stamnreising', 'silhuett') for kk in range(10, 14) for x in ob[m]['ki'][kk])
storl = max(K2['storleik']['form_mot_storleik'].values()) ** 2
lagast = min(re_['profil']['r'][0], re_['stamnreising']['r'][0]); hogast = max(FL['silhuett']['r'], re_['silhuett']['r'][0])
print('eigen', eigen, 'sd', sd, 'langs', langs, 'fjern', fjern, 'storleik R2', storl, 'spenn', lagast, hogast)
V1 = json.load(open(UT / 'v1_resultat.json')); V1b = json.load(open(UT / 'v1b_resultat.json')); V2 = json.load(open(UT / 'v2_resultat.json')); V3 = json.load(open(UT / 'v3b_resultat.json'))
MV = ('profil', 'stamnreising', 'silhuett'); KP = {m: V1['mål'][m][UU]['komp'] for m in MV}
land_hi = max(V1['mål'][m][UU]['ki'][0][1] for m in MV); sokn_ = [KP[m][1] for m in MV]; berg_ = [KP[m][2] for m in MV]
LB = V1b['landskap']; tm = {l: 100 * o['topp midt']['d'] for l, o in LB.items()}; bo = V1b['bohuslan']['topp midt']
sokn_tm = [100 * (o['topp midt'] - bo) for o in V1b['sokn_bohuslan'].values()]
def v2(l, r, g, b): return next(np.array(x['korr']['600'])[:, 1] for x in V2['res'] if x['laere'] == l and x['r'] == r and abs(x['g'] - g) < 1e-9)[b]
def kurve(l, r, g, h, ep): return next(x for x in V3['kurve'] if x['laere'] == l and x['r'] == r and abs(x['g'] - g) < 1e-9 and abs(x['hand'] - h) < 1e-9 and abs(x['eps'] - ep) < 1e-9)
def kryss(e, maal):
    sg, y = np.array(V3['sigma']), np.array(e['spreiing'])
    for i in range(len(y) - 1):
        if y[i] <= maal < y[i + 1]: return float(np.exp(np.interp(maal, [y[i], y[i + 1]], np.log([sg[i], sg[i + 1]]))))
N1 = json.load(open(UT / 'n1_resultat.json')); N2 = json.load(open(UT / 'n2_resultat.json')); N3 = json.load(open(UT / 'n3_resultat.json')); N4 = json.load(open(UT / 'n4_resultat.json')); N5 = json.load(open(UT / 'n5_resultat.json'))
st7 = N1['stempling']; ark7 = sum(st7.values()); ST7 = lambda r, c: sum(v for k_, v in st7.items() if k_.startswith(r) and c in k_)
G2 = N2['grupper']; g2 = lambda g, m: G2[g][m]['feil']; KB = N1['kontrast']; bim, bio = (KB[f'Broström og Ihrestam: {L} − Bohuslän'] for L in ('Mälardalen', 'Östergötland'))
G3 = N3['grupper']; BIg = lambda L, x='': G3[f'Broström og Ihrestam, {L}{x}']; dk = {L: BIg(L)['dobbel'] for L in ('Bohuslän', 'Mälardalen', 'Östergötland')}
pB = dk['Bohuslän']['v']; tmB = BIg('Bohuslän')['topp_midt']['v']
utan = {L: 100 * ((1 - pB) * BIg(L, ', enkel')['topp_midt']['v'] + pB * BIg(L, ', dobbel')['topp_midt']['v'] - tmB) for L in ('Mälardalen', 'Östergötland')}
a92, o92 = N4['B&I Bohuslän, plast, 1991–1992'], N4['B&I Östergötland, plast, 1991–1992']; SB = N4['skrogband']; SV = N4['samsvar']; SW = N4['strek']
cm = lambda v: nk(100 * v, 1)
print('namn: arkpar', ark7, 'utan', utan, 'stamn', bim['stamnreising'], bio['stamnreising'])
ir = V3['sigma'].index(0.0471); RGs = {k: V3['registrator'][k]['sd'] for k in (UU, UA)}
ei = kurve('innstiging', 25, 0.2, 0.0015, 0.002); svh = [kurve('sverm', r, 0.0, 0.0015, 0.002) for r in (25, 300)] + [kurve('sverm', 25, 0.0, 0.0, 0.002)]
gang = [RGs[k] / kryss(kurve('sverm', r, 0.0, 0.0, 0.0), V3['maal'][k]) for k in (UU, UA) for r in (25, 300)]
ved_reg = [e['spreiing'][ir] for e in svh]; snitt_laag = [min(e['snitt']) for e in svh[:2]]; golv = min(kurve('sverm', 25, 0.0, 0.0, 0.002)['spreiing'])
print('landskap hi', land_hi, 'topp midt', tm, 'sokn', min(sokn_tm), max(sokn_tm), 'gang', gang, 'ved reg', ved_reg, 'snitt lågt', snitt_laag, 'golv', golv)

TITTEL = 'For like til å vere kopiar av kopiar'
TITTEL_LINJER = ['For like til å vere', 'kopiar av kopiar']
UNDERTITTEL = 'Handa, berget og forma på 2 671 helleristingsskip'
UTFIL = 'for-like-til-a-vere-kopiar-av-kopiar.pdf'
GRENSE = PH - 8 * MM
def punkt(w, txt):
    for k, l in enumerate(bryt(txt, FP['r'], w=TWI - 0.2)):
        if k == 0: w.fig.text((ML + 0.04) / PW, 1 - w.y / PH, '•', fontproperties=FP['r'], ha='left', va='baseline')
        w.line(l, x=0.2)
def hogd(blokk):
    slag, txt = blokk[0], blokk[1]
    if slag == 'punkt': return len(bryt(txt, FP['r'], w=TWI - 0.2)) * LEAD
    return len(bryt(txt, FP['r'], innrykk=16.7 / 72 if blokk[2] else 0.0)) * LEAD
KAPITTEL = [
 ('Same skip, teikna to gonger', 'r1-to-hender', [
  'Når to registratorar teiknar av same skip, er dei to teikningane to tredelar til tre firedelar så ulike som to skip frå berg langt frå kvarandre.',
  'Skipa i atlaset er teikningar frå arkiva. Folk som dokumenterer helleristingar, har oftast lagt plast over berget og følgt hoggspora med penn. Her heiter dei registratorar. Mange berg er teikna av to gonger, av ulike registratorar på ulike tider, og der står same skip teikna av to hender.',
  f'Kva figurar som er dei same på to ark, må finnast med geometri. To ark frå same berg kan leggjast oppå kvarandre når plassen, storleiken og retninga til figurane stemmer. Av {tal(7708)} arkpar frå same berg stemde 144. Arkpar frå ulike berg skal ikkje stemme, og der kom det 4 treff.',
  f'Dei 144 arkpara gjev {tal(1233)} figurar som er teikna to gonger. I 567 av dei er teikningane så godt som identiske, av di same teikning er lagd inn to gonger. I 256 er dei andre figurane på arket tydeleg ulikt teikna, så her er det to hender. Dei siste 410 er uklare.',
  f'Av dei 256 para er {REG[UA]["n"]} skip som går gjennom same kontroll som resten av skipa. Med dei uklare para er det {REG[UU]["n"]}. Tala i rapporten er gjevne for båe utvala.'],
  f'a: same skip på to ark; talet er korrelasjonen mellom dei to silhuettane. b: ulikskapen mellom glatta omriss, delt på ulikskapen mellom skip frå berg meir enn 10 km frå kvarandre: {nk(sfu["forhold"])} ({ki(sfu["ki"])}) for dei {REG[UA]["n"]} uavhengige para og {nk(sfuu["forhold"])} ({ki(sfuu["ki"])}) med dei uklare. Strek: 95 % intervall, bootstrap over berg.'),
 ('Feilen i teikningane', 'r2-registratoren', [
  'Ein tredel til halvparten av variasjonen i skipsforma kjem frå registratorane.',
  f'Skilnaden mellom to teikningar av same skip er feilen i teikningane. Me samanlikna han med variasjonen mellom alle {tal(K1["n"])} skipa i atlaset. I profilen, som er høgda på skroget langs heile skipet, er feilen {pr(fe(UU, "profil"))} av variasjonen med dei {REG[UU]["n"]} para og {pr(fe(UA, "profil"))} med dei {REG[UA]["n"]}. I stamnreisinga er han {nk(100 * fe(UU, "stamnreising"), 0)} og {pr(fe(UA, "stamnreising"))}, i silhuetten {nk(100 * fe(UU, "silhuett"), 0)} og {pr(fe(UA, "silhuett"))}. Same teikning lagd inn to gonger gjev 0 til {pr(max(fe(ST, m) for m in ("profil", "silhuett", "stamnreising", "kjolboge")))}. Det er golvet i målet.',
  f'Usemja er størst langs kjølen, der berget er vanskelegast å lese. Der er ho {pr(langs[1])} av variasjonen, langs ripa og stamnane {pr(langs[0])}.',
  f'Det har ei følgje for alle som måler form på helleristingar. Den sanne spreiinga mellom skip er berre {nk(sd[0], 1)} til {nk(sd[1], 1)} gonger feilen i éi teikning. Tal som byggjer på spreiinga innan ei gruppe, ber denne feilen. Snitt over mange skip vert ikkje skeive av han.'],
  f'a: feilen i éi teikning som del av variasjonen i korpuset; for profilen {pr(fe(UU, "profil"))} ({fk(UU, "profil")}) og {pr(fe(UA, "profil"))} ({fk(UA, "profil")}). b: snittskipet med usemja mellom to registratorar (svart) og den sanne skilnaden mellom skip (stipla), {S6["uavhengig+uklar"]["n"]} par med lik oppretting. c: registratoren sin del i kvart punkt langs skipet.'),
 ('Forma rekk kort', 'r3-rekkjevidd', [
  'Eit skip deler lite av forma si med naboskipet og ingenting med skip ti kilometer unna.',
  'Kvart skip vik av frå snittskipet på sin eigen måte. Spørsmålet er kven det deler avviket med. Me målte kor like avvika til to skip er, ordna etter kor langt det er mellom dei, og retta for feilen i teikningane.',
  f'Same skip teikna av to hender deler {nk(100 * (1 - fe(UA, "profil")), 0)} til {pr(1 - fe(UU, "profil"))} av avviket. Det er taket. To naboskip, under éi skipslengd frå kvarandre, deler {pr(re_["profil"]["r"][0])}. Over åtte skipslengder unna er delen så liten at han ikkje kan skiljast frå null.',
  f'Skip på same berg, men på eit anna ark, deler {pr(re_["profil"]["r"][5])}. Skip på berg mellom 300 meter og éin kilometer unna deler {pr(re_["profil"]["r"][7])}. Frå ti kilometer og heilt ut over 300 er delen null.',
  f'Stamnreisinga og silhuetten viser det same. Storleiken på skipet forklarar under {pr(np.ceil(storl * 100) / 100)} av forma og endrar ikkje biletet.'],
  f'Korrelasjon mellom formavvika til to skip, mot avstand. Ruter: same skip hjå to registratorar, to utval. Fylte punkt: målt. Opne punkt: retta for feilen og stilen til registratoren. Frå ti kilometer ligg alle innanfor ±{nk(np.ceil(fjern * 100) / 100)}. Strek: 95 % intervall, bootstrap over {K1["sokn"]} sokn.'),
 ('Skipet eig det meste sjølv', 'r4-rekneskap', [
  'Når registratoren er trekt frå, eig kvart skip det meste av forma si sjølv.',
  f'Delane kan førast som ein rekneskap for profilen. Registratoren eig {nk(100 * fe(UU, "profil"), 0)} til {pr(fe(UA, "profil"))}. Naboskipet, berget og grenda eig {pr(nabo)} til saman. Resten, {nk(100 * eigen[0], 0)} til {pr(eigen[1])}, er skipet sitt eige: eit avvik det ikkje deler med noko anna skip i atlaset.',
  f'Naboskip med same retning og same storleik kan vere hogne av same hand på same tid. Her heiter dei flåte. Ein flåte deler meir: {pr(FL["profil"]["r"])} av profilen og {pr(FL["silhuett"]["r"])} av silhuetten. Det er framleis under halvparten.',
  f'I ein enkel modell av kysten, der kvar hoggar kopierer eit skip i nærleiken, tek kopien med seg 80 % av avviket til førebiletet. Dei målte naboskipa deler {nk(100 * lagast, 0)} til {pr(hogast)}. Anten var naboen sjeldan førebiletet, eller noko drog kvar kopi hardt mot ei felles form.'],
  f'a: variasjonen i profilen delt på eigarar, med to mål på registratoren; naboskipet, berget og grenda er lesne av figur 3. b: delen av avviket som to skip deler, retta for registratoren, mot det ein kopi ville gjeve. Flåten: {pr(FL["profil"]["r"])} ({ki(FL["profil"]["ki"], pst=True)}) av profilen og {pr(FL["silhuett"]["r"])} ({ki(FL["silhuett"]["ki"], pst=True)}) av silhuetten.'),
 ('Landskapet eig nesten ingenting', 'r5-dialekt', [
  f'Landskapet eig under {nk(np.ceil(100 * land_hi), 0)} % av skipsforma. Utanfor Bohuslän er skipa likevel litt høgare midt på.',
  'Ein dialekt ville gjere skip i same landskap likare enn skip i ulike landskap. Fem landskap har nok skip: Bohuslän, Mälardalen, Östergötland, Søraust og Østfold. Me sorterte kvart skippar etter den minste eininga dei deler, frå same ark til ingenting. Skilnaden mellom to nivå er det nivået eig.',
  f'Landskapet eig {nk(100 * KP["profil"][0], 1)} % av profilen og under {nk(np.ceil(100 * land_hi), 0)} % i alle tre måla. Soknet eig om {nk(100 * np.mean(sokn_), 0)} %, berget {nk(100 * min(berg_), 0)} til {pr(max(berg_))}.',
  f'Snitta viser eit lite skifte. Toppen midt på skipet ligg {nk(min(tm.values()), 1)} til {nk(max(tm.values()), 1)} cm per meter skipslengd høgare i alle fire landskapa utanfor Bohuslän. I Mälardalen og Østfold er skilnaden større enn mellom like mange tilfeldige berg i Bohuslän. Sokna i Bohuslän spreier seg frå {nk(-min(sokn_tm), 1)} under til {nk(max(sokn_tm), 1)} over. Skiftet kan vere ein dialekt, eller det kan kome frå registratorane. Neste kapittel skil dei to.'],
  f'a: variasjonen i tre mål delt på eigarar, retta for registratoren; landskapet: {nk(100 * KP["profil"][0], 1)} % av profilen ({nk(100 * V1["mål"]["profil"][UU]["ki"][0][0], 1)} til {nk(100 * V1["mål"]["profil"][UU]["ki"][0][1], 1)}). Arket er det naboskip deler ut over berget, medrekna stilen til registratoren. b: snittskipet i kvart landskap. c: toppen midt på skipet minus snittet i Bohuslän; strek: 95 % intervall, bootstrap over berg; skravert: 95 % for like mange tilfeldige berg i Bohuslän; strekar: dei elleve største sokna.'),
 ('Namna på registratorane', 'r7-namn', [
  'Skiftet mellom landskapa sit i berga: dei same to registratorane finn det i tre landskap.',
  f'Katalogen til Svenskt hällristningsforskningsarkiv (SHFA) gjev namn og år for {tal(N1["n_med_namn"])} av dei {tal(2671)} skipa. Namna stadfester stemplinga i kapittel 1: alle {ST7("same_teikning", "")} arkpar som var stempla «same teikning», har same forfattar, og {ST7("uavhengig", "ulik")} av {ST7("uavhengig", "")} «uavhengige» har ulik. To ulike personar er usamde om {pr(g2("ulike registratorar", "profil"))} av profilen, same person same år om {pr(g2("same registrator, same år", "profil"))}.',
  f'Broström og Ihrestam kalkerte skip på plast i Bohuslän, Mälardalen og Östergötland. I Mälardalen ligg toppen midt på skipa deira {cm(bim["topp midt"]["d"])} cm per meter høgare enn i Bohuslän, i Östergötland {cm(bio["topp midt"]["d"])} cm. I Bohuslän har {pr(pB)} av skipa deira skroget teikna som to liner med rom imellom. I dei to andre landskapa har {nk(100 * min(dk["Mälardalen"]["v"], dk["Östergötland"]["v"]), 0)} til {pr(max(dk["Mälardalen"]["v"], dk["Östergötland"]["v"]))} det. Med Bohuslän sin del to-line-skrog ville skiftet vore {nk(utan["Mälardalen"], 1)} og {nk(utan["Östergötland"], 1)} cm.',
  f'Skilnaden held i 1991 og 1992, då paret teikna både i Bohuslän og i Östergötland: {nk(100 * o92["v"], 0)} mot {pr(a92["v"])}. Om skilnaden er ein dialekt eller ein periode, kan ikkje atlaset seie, for berre {N5["med_periode"]} skip har periodemerke.'],
  f'a: arkpar med båe arka i SHFA-katalogen, etter stempel og namn; *anna år eller år ukjent. b: feildelen til éi teikning, som i figur 2; ulike personar {pr(g2("ulike registratorar", "profil"))} ({ki(G2["ulike registratorar"]["profil"]["feil_ki"], pst=True)}) av profilen. c: snittskipet, øvre og nedre omriss; Mälardalen {cm(bim["topp midt"]["d"])} cm ({cm(bim["topp midt"]["ki"][0])} til {cm(bim["topp midt"]["ki"][1])}), Östergötland {cm(bio["topp midt"]["d"])} cm ({cm(bio["topp midt"]["ki"][0])} til {cm(bio["topp midt"]["ki"][1])}). d: del skip med skroget som to liner. e: døme frå Broström og Ihrestam. Strek: 95 % intervall, bootstrap over berg.'),
 ('Kopiering åleine held ikkje forma', 'r6-presisjon', [
  'Skipa er for like til å vere kopiar av kopiar.',
  f'På modellkysten deler skip 10 til 25 km frå kvarandre {pr(v2("sverm", 10, 0.0, 2))} når kopiane rekk kort, og når båten skiftar langs kysten, vert skip over 150 km frå kvarandre ulikare enn snittet. I atlaset er delen null båe stader (figur 7a). Att står to forklaringar: kopiar som rekk langs heile kysten, og éi form som alle siktar mot.',
  f'Spreiinga skil dei to. Innan eitt berg er den sanne spreiinga i stamnreisinga {nk(100 * V3["maal"][UU], 1)} cm per meter skipslengd, eller {nk(100 * V3["maal"][UA], 1)} med dei sikre para. Ein registrator som kalkerer, bommar med {nk(100 * RGs[UU], 1)} cm.',
  f'Lat hoggaren kopiere like nøyaktig. Med éi form som drar kvar kopi 20 % mot seg, vert spreiinga {nk(100 * ei["spreiing"][ir], 1)} cm, nær det målte. Med svermen vert ho {nk(100 * min(ved_reg), 0)} til {nk(100 * max(ved_reg), 0)} cm. I den mest velviljuge versjonen av modellen må svermen kopiere {ordtal(min(gang[:2]))} til {ordtal(max(gang[:2]))} gonger så nøyaktig som registratoren for å kome ned på den målte spreiinga. Med ei hand som dreg mot ei billegare form, mistar skipa stamnane før spreiinga kjem så langt ned.',
  'Ei kjede av kopiar kan ikkje halde forma så samla. Noko drog kvar kopi mot det same.'],
  'a: korrelasjonen mellom avvika i stamnreisinga, mot avstand. Opne punkt: berget, retta for registratoren. Linjer: modellkysten, der kvart skip står i 600 steg. b: spreiinga innan eitt berg i modellen, mot kopifeilen. Vassrett: den sanne spreiinga. Loddrett: registratoren, heil for 67 par og stipla for 27, skravert 95 % intervall. Opne ruter: snittstamnen er under 0,15.'),
]
SLUTT = [
 ('avsnitt', 'Forma på skipa kan no målast og prøvast. Målet er skildra så andre kan gjenta det. Feilen i målet er målt, og namna på registratorane stadfester han. Rekneskapen fordeler variasjonen på registratoren, naboskipet, berget, landskapet og skipet sjølv.', False),
 ('avsnitt', f'Modellane kunne tape mot tala. Kopiar som rekk kort, og ein båt som skiftar langs kysten, tapte. Kopiar som rekk langs heile kysten, krev at hoggarane var minst {ordtal(min(gang[:2]))} gonger så nøyaktige som ein registrator. Éi felles form passar tala.', True),
 ('avsnitt', f'Resultata kan byggjast vidare på. Koden og mellomresultata følgjer med rapporten, og alle tal kan reknast om frå atlaset. Kvart nytt arkpar gjer feilmålet skarpare, og {144 - ark7} av dei 144 arkpara manglar framleis namn.', True),
 ('avsnitt', 'Andre fag kan bruke tala direkte. Arkeologar som samanliknar former på teikningar, har no eit mål på kor mykje av det dei måler som er arkivet: ein tredel til halvparten for skipa. Forsking på kulturell evolusjon får ei grense for kor nøyaktig kopiering må vere for å halde ei form samla. Designfaget får eit døme på korleis ein spør kva som held ei form, med eit svar som kunne ha vore feil.', True),
 ('avsnitt', 'Rapporten går ikkje ut frå at forma på skipa berre er det hoggarane la inn i berget. Ho måler kva forma gjer når ho vert kopiert, slik fysikken måler kva det målte gjer når det svarar på påverknad. Hoggaren, berget, naboskipet, båten og ei mogleg felles form står då i same rekneskap, og alle kan prøvast. Det følgjer biologen Michael Levin: skilje som levande og daudt eller menneske og maskin er praktiske merkelappar og ingen grenser i naturen.', True),
 ('avsnitt', 'Kva som drog kopiane mot det same, seier ikkje målinga. Det kan vere båten folk såg på sjøen. Det kan vere det Levin kallar innstiging: at ei form ligg føre og gjev meir enn årsakene la inn. I rekneskapen er funnet ein rest etter kopieringa, og ein rest er ikkje det same som innstiging. Ei prøve kan skilje båten frå ei slik form. I nord rodde folk skinnbåtar, i sør plankebåtar. Er båten førebiletet, skal skipa på berga i nord og sør skilje seg slik båtane gjer. Er det éi form, skal dei likne kvarandre likevel.', True),
 ('avsnitt', 'Fem atterhald:', True),
 ('punkt', f'Registratoren er målt på {REG[UA]["n"]} til {REG[UU]["n"]} skippar frå {REG[UA]["berg"]} til {REG[UU]["berg"]} berg.'),
 ('punkt', 'Naboskip kan vere hogne med hundreår imellom.'),
 ('punkt', 'Registratoren les eit slite berg, medan hoggaren såg ei fersk hogging og kan ha kopiert betre, med mål eller mal. Ein mal er òg ei felles form.'),
 ('punkt', 'Kravet til nøyaktigheit kjem frå ein enkel modell. Fleire hoggarar eller lengre tid gjer det strengare.'),
 ('punkt', 'Skrogtypen kan vere ein dialekt eller ein periode.'),
 ('avsnitt', 'Neste steg er å tidfeste skipa med to-line-skrog i Mälardalen og Östergötland, og deretter prøva i nord.', True),
]
METODE = [
 ('avsnitt', 'Arkpar. To scener med same RAÄ-nummer eller stadnamn, ulik kjelde og minst tre figurar kvar. Topunkts-RANSAC finn likskapstransformen; ein figur stemmer når plassen ligg innan 0,2 figurlengder, storleiken innan 1,3 gonger og retninga innan 25 gradar.', False),
 ('avsnitt', 'Stempling. «Same teikning»: dei andre para på arkparet har median silhuettkorrelasjon minst 0,985. «Uavhengig»: medianen er under 0,93 og ingen over 0,98. Kvart par er stempla ut frå dei andre para på arket, aldri ut frå seg sjølv. Skip: minst éi av teikningane er merkt som skip, ingen som eit anna motiv, og båe går gjennom e0_skip.py.', False),
 ('avsnitt', 'Mål. Profilen er høgda på øvre og nedre omriss over kjøllina i 32 bolkar; silhuetten er det glatta biletet. Feildelen er halve den kvadrerte skilnaden mellom teikningane, delt på variansen i korpuset. Stilen er kryssproduktet av skilnadene til to ulike figurar på same arkpar.', False),
 ('avsnitt', 'Rekkjevidd. Korrelasjonen er snittet av kryssprodukta av avvika frå snittskipet, delt på variansen. I teksten er han gjeven som den delen av avviket to skip deler. Retta verdi er målt minus stil (berre same ark), delt på éin minus feildelen. Skipslengda er medianen på arket. Kjende dobbeltregistreringar er tekne ut.', False),
 ('avsnitt', 'Eigarar. Delen til eit nivå er skilnaden i snittkorrelasjon mellom det og nivået over. Skipet sjølv er det som står att når registratoren og alle nivå er trekte frå. Intervall: bootstrap over sokn. Mälardalen er Södermanlands, Uppsala, Stockholms og Västmanlands län; Søraust er Kalmar, Blekinge, Skåne og Gotland.', False),
 ('avsnitt', 'Snitt. Toppen midt på skipet er snittet av øvre omriss frå 0,3 til 0,7 av lengda. Nullen trekkjer like mange berg frå Bohuslän som landskapet har, 2 000 gonger, og samanliknar dei med resten av Bohuslän.', False),
 ('avsnitt', 'Modellkysten. Han er den frå «Det Levin ville ha gjort»: 60 berg på 300 km, seks skip på kvart, nyskaping 0,002 per steg og ei hand som dreg stamnen ned med 0,0015 per steg. Korrelogrammet tek med skip frå dei siste 600 stega. Spreiinga er medianen av standardavviket innan berg, snitt over fire køyringar.', False),
 ('avsnitt', f'Andre prøver. Ein klassifikator skil ikkje høgrevende skip frå spegla venstrevende (AUC {nk(S1["auc"])}; nullen når {nk(S1["null95"])}). Formnaboane i Fem utforskingar held med RAÄ-nummer som stad (1,82 gonger).', False),
 ('avsnitt', 'Namn. Forfattar og år er henta frå SHFA-katalogen i repoet (shfa_full/catalog_all.jsonl) etter kjelde-id. Feildelen er rekna som i kapittel 2, med para gruppert etter namn og år. Av skipa står 70 % på plastkalkeringar, 6 % på papirkalkeringar og 18 % på teikningar.', False),
 ('avsnitt', 'To liner. Skroget har to liner når blekket har eit rom på over tre pikslar (av 160) i minst halvparten av kolonnane frå 0,3 til 0,7 av lengda. Skrogbandet går frå kjøllina og 0,14 skipslengder opp. Skiftet med Bohuslän sin del to-line-skrog er rekna med snittet for kvar skrogtype i kvart landskap.', False),
 ('avsnitt', f'Kontrollar. Streken, 2 gonger medianen av avstandstransformen på ryggen av blekket, er {nk(SW["Bohuslän"]["v"], 1)}, {nk(SW["Mälardalen"]["v"], 1)} og {nk(SW["Östergötland"]["v"], 1)} pikslar av 160 i Bohuslän, Mälardalen og Östergötland. To registratorar er samde om skrogtypen i {pr(SV["ulike personar"]["samsvar"])} av {SV["ulike personar"]["n"]} skippar med ulike namn (kappa {nk(SV["ulike personar"]["kappa"], 2)}), {pr(SV["uavhengig+uklar"]["samsvar"])} av dei {SV["uavhengig+uklar"]["n"]} para i kapittel 2 og {pr(SV["uavhengig"]["samsvar"])} av dei {SV["uavhengig"]["n"]} sikkert uavhengige (kappa {nk(SV["uavhengig"]["kappa"], 2)}). Målt berre i skrogbandet har {pr(SB["Broström og Ihrestam, Mälardalen"]["v"])} av skipa til Broström og Ihrestam to liner i Mälardalen, {pr(SB["Broström og Ihrestam, Östergötland"]["v"])} i Östergötland og {pr(SB["Broström og Ihrestam, Bohuslän"]["v"])} i Bohuslän. I ein augekontroll av 30 tilfeldige skip i kvar av fire grupper hadde om lag fire av fem som var stempla med to liner, skroget teikna slik, like ofte i Bohuslän som i dei to andre landskapa.', False),
 ('avsnitt', f'Periode. {N5["med_periode"]} av {tal(2671)} skip står på eit ark med merket «Skepp per.» i katalogen, {N5["med_periode_per_landskap"]["Bohuslän"]} av dei i Bohuslän og ingen i Mälardalen eller Östergötland. {N5["med_ein_periode"]} har éin periode.', False),
 ('avsnitt', 'Bruk av KI. Koden, analysane, plansjane og utkastet til teksten er laga av Claude (Anthropic) etter spørsmål og retning frå forfattaren. Forfattaren har ikkje etterprøvd tala enno.', False),
]
tekst = PdfPages(UT / '_htekst.pdf'); sider = []
N_SLUTT, N_MET = 2, 3                                          # sider til slutt og metode
def ks(k): return 2 * k + 2                                 # tekstsida til kapittel k (0-basert)
n0 = ks(len(KAPITTEL))
INNH = [(f'{k + 1}', t, ks(k)) for k, (t, _, _, _) in enumerate(KAPITTEL)] + [('', 'Kva dette gjer mogleg', n0), ('', 'Data og framgangsmåte', n0 + N_SLUTT)]
fig = side(); w = Skrivar(fig, MT + 8 * MM)
for l in TITTEL_LINJER: w.line(l, 'b', size=30)
w.y += 0.05; fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [1 - w.y / PH] * 2, color='k', lw=0.35)); w.y += LEAD
w.line(UNDERTITTEL); w.y += LEAD * 0.45
w.line('Iver Raknes Finne, 15. desember 2026'); w.y += LEAD * 0.6
w.avsnitt(f'I bronsealderen hogg folk skip i berg frå Østfold til Mälardalen, og skipa liknar kvarandre frå berg til berg. Kva held forma? Anten kopierte kvar hoggar eit skip han hadde sett, eller alle sikta mot det same førebiletet. Ei kjede av kopiar spreier seg litt for kvar kopi. Eit felles førebilete held spreiinga nede. Rapporten måler forma på {tal(2671)} skip. Mange berg er teikna av to gonger, av ulike folk, og det viser at ein tredel til halvparten av variasjonen i forma er handa til den som teikna av. Når handa er trekt frå, er skipa svært like, men eit skip deler lite med naboskipet og ingenting med skip ti kilometer unna. Skipa er for like til å vere kopiar av kopiar: då måtte hoggarane ha kopiert minst {ordtal(min(gang[:2]))} gonger så nøyaktig som ein som kalkerer skipa i dag.', innrykk=False)
w.y += LEAD * 0.4
for nr, t, s_ in INNH:
    yb = 1 - w.y / PH
    fig.text(ML / PW, yb, nr, fontproperties=FP['r'], ha='left', va='baseline'); fig.text((ML + 7 * MM) / PW, yb, t, fontproperties=FP['r'], ha='left', va='baseline')
    fig.text(1 - MR / PW, yb, f'{s_}', fontproperties=FP['r'], ha='right', va='baseline')
    fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [yb - 0.32 * LEAD / PH] * 2, color='k', lw=0.35)); w.y += LEAD * 1.0
if w.y > GRENSE: print('FOR LANG tittel', round(w.y / MM))
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
def hovud_s(fig, s_, tittel): hovud(fig, f'{s_}', TITTEL) if s_ % 2 == 0 else hovud(fig, tittel, f'{s_}')
def flyt(blokker, tittel, side0, n_sider, luft=0.0):
    """skriv blokkene over n_sider sider frå side0; tittel på fyrste side; avsnitt kan delast, men aldri med éi line åleine; fyller opp med tomme sider"""
    st = dict(s=side0, brukt=1, fig=side()); hovud_s(st['fig'], side0, tittel); w = Skrivar(st['fig'], MT + 6 * MM); w.tittel(tittel)
    def ny_side():
        tekst.savefig(st['fig']); plt.close(st['fig']); sider.append(('tekst', None)); st['s'] += 1; st['brukt'] += 1
        st['fig'] = side(); hovud_s(st['fig'], st['s'], tittel); w2 = Skrivar(st['fig'], MT + 6 * MM); w2.y += 0.2 + 1.4 * LEAD; return w2
    for b in blokker:
        if b[0] == 'punkt':
            if w.y + hogd(b) > GRENSE: w = ny_side()
            punkt(w, b[1]); continue
        if luft and b is not blokker[0]: w.y += luft * LEAD
        ind = 16.7 / 72 if b[2] else 0.0; lines = bryt(b[1], FP['r'], innrykk=ind); n = len(lines)
        mk = re.match(r'^([^.«»]{1,25}\.) ', b[1]) if luft else None
        m = int((GRENSE - w.y) / LEAD + 1e-9)                      # liner som får plass på denne sida
        delt = n if n <= m else (0 if m < 2 else min(m, n - 2))
        if delt < 2 and delt < n: delt = 0
        for k, l in enumerate(lines):
            if k == delt and delt < n: w = ny_side()
            if k == 0 and mk and w.y + 0 <= GRENSE:
                w.fig.text((ML + ind) / PW, 1 - w.y / PH, mk.group(1), fontproperties=FP['i'], ha='left', va='baseline')
                w.line(l[len(mk.group(1)) + 1:], x=ind + breidd(mk.group(1) + ' ', FP['i']))
            else: w.line(l, x=ind if k == 0 else 0.0)
    print(tittel, 'sider', st['brukt'], 'siste side brukt', round(w.y / MM), 'mm av', round(GRENSE / MM))
    tekst.savefig(st['fig']); plt.close(st['fig']); sider.append(('tekst', None))
    if st['brukt'] > n_sider: print('FOR LANG', tittel, st['brukt'], 'sider')
    while st['brukt'] < n_sider:
        st['s'] += 1; st['brukt'] += 1; fig = side(); hovud_s(fig, st['s'], tittel); tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
for k, (t, navn, avsn, cap) in enumerate(KAPITTEL):
    fig = side(); hovud(fig, f'{ks(k)}', TITTEL); w = Skrivar(fig, MT + 6 * MM); w.tittel(t)
    for i, a in enumerate(avsn):
        w.avsnitt(a, fp='b' if i == 0 else 'r', innrykk=i > 1)
        if i == 0: w.y += LEAD * 0.35
    w.figtekst(k + 1, cap)
    print(t, round(w.y / MM), 'mm av', round(GRENSE / MM))
    if w.y > GRENSE: print('FOR LANG', t, round(w.y / MM), 'mm')
    tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
    fig = side(); hovud(fig, t, f'{ks(k) + 1}'); tekst.savefig(fig); plt.close(fig); sider.append(('plansje', navn))
flyt(SLUTT, 'Kva dette gjer mogleg', n0, N_SLUTT)
flyt(METODE, 'Data og framgangsmåte', n0 + N_SLUTT, N_MET, luft=0.35)
tekst.close()

rd = PdfReader(UT / '_htekst.pdf'); ut = PdfWriter(); boks_h = (PH - MT - 6 * MM - 10 * MM) * 72; boks_w = TWI * 72
for k, (kind, navn) in enumerate(sider):
    pg = rd.pages[k]
    if kind == 'plansje':
        fp = PdfReader(UT / f'{navn}.pdf').pages[0]; fw, fh = float(fp.mediabox.width), float(fp.mediabox.height)
        s = min(boks_w / fw, boks_h / fh); tx = ML * 72 + (boks_w - fw * s) / 2; ty = PH * 72 - (MT + 6 * MM) * 72 - fh * s
        pg.merge_transformed_page(fp, Transformation().scale(s).translate(tx, ty))
    ut.add_page(pg)
ut.write(UT / UTFIL); print('sider', len(sider))
