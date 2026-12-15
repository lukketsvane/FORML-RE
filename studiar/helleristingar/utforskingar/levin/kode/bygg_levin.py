"""Set saman «Det Levin ville ha gjort»: tekstside og plansje for kvart inngrep, 165 x 239 mm, Crimson Pro 18,2 pt som i boka."""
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

T = json.load(open(UT / 'l_resultat.json')); D = T['data']; I = D['isolasjon']; AV = D['aust_vest']
S, A, IN, TF = (T[k] for k in ('sverm', 'attraksjon', 'innstiging', 'to former'))
def p(v, d=0): return nk(100 * v, d) + ' %'
def g(v, d=1): return nk(v, d) + '×'
import pickle
R2 = pickle.load(open(CACHE / 'l_del2.pkl', 'rb')); R7 = json.load(open(UT / 'l7_resultat.json'))
from l_del2 import MS
d5 = {l: np.median(R2['l5'][l]['d'], 1) for l in ('sverm', 'innstiging')}; r5 = {l: R2['l5'][l]['snitt'][:, :, 1].mean(1) for l in ('sverm', 'innstiging')}
im = {m: i for i, m in enumerate(MS)}; L6 = R2['l6']
RI = json.load(open(UT / 'i_resultat.json')); I1, I2 = RI['I1'], RI['I2']
p6 = [100 * e['del_under'] for e in L6]; h0 = [e for e in L6 if e['hand'] == 0]; h1 = [e for e in L6 if e['hand'] > 0]
D1 = json.load(open(UT / 'd1_resultat.json')); DK = json.load(open(UT / 'd1_klassar.json')); D2 = json.load(open(UT / 'd2_resultat.json'))
DD = D1['d']; dg, dr, mg, mr = DD['N stein | S gn | 2.2'], DD['N bronse rti | S rti | 2.2'], DD['S gn | S bw | 2.2'], DD['S rti | S bw | 2.2']
SC = D1['sentrum']; ST = D2['strek']; _B = np.array(ST['berg']); _D = np.array(ST['d']); _P = np.array(ST['styrke'])
def berg80(d):
    q = np.array([np.interp(d, _D, _P[:, j]) for j in range(len(_B))]); i = int(np.argmax(q >= 0.8))
    return float(np.exp(np.interp(0.8, [q[i - 1], q[i]], np.log([_B[i - 1], _B[i]]))))
def st20(d): return float(np.interp(d, _D, _P[:, list(_B).index(20)]))
KAPITTEL = [
 ('Kniven', 'l1-kniven', [
  'Ein flatorm skoren i bitar gror til heile ormar, og kvar bit veit kva som manglar. Her er flatormen ein kyst på 300 km med 60 berg. Kvart berg hugsar sine seks siste skip, og kvart nytt skip er ein kopi av eit skip innan 25 km, med støy, medan handa dreg mot rett kjøl og låg stamn. Fire lærer skil seg i kva som dreg i tillegg: ingenting (sverm), båten der berget ligg (attraksjon), éi form F* i hjørnet (innstiging), eller den næraste av F* og ei framand form G med djup kjøl og høge stamnar (to former). Støyen i kvar lære er sett slik at spreiinga innan eit berg er den same som i atlaset.',
  f'Så skjer vi bort hundre kilometer: kvart berg i stykket får ei tilfeldig form. I svermen gror såret frå kantane, og sakte: {nk(S["kniv_kant"], 0)} steg nær kanten, {nk(S["kniv_djup"], 0)} steg meir enn 30 km inne. Det tilfeldige vert ein del av tradisjonen og vandrar langs kysten (figur 1a). I dei tre andre lærene gror heile såret på ein gong, på {nk(IN["kniv_median"], 0)} til {nk(np.ceil(TF["kniv_median"]), 0)} steg, same kor djupt.',
  'Kniven skil eit lagra mål frå eit minne som berre finst i skipa på berga. Atlaset har ikkje daterte rekkjer, så dette inngrepet er berre gjort i maskina.'],
  'Modell. a: stamnreisinga langs kysten, glatta over 6 km; øvste tjukke line er før kuttet, neste rett etter, så éi line per 10 steg. b: steg til eit berg i såret har kome like nær forma det hadde før som berg 90 km unna er etter same tid, etter kor djupt i såret det ligg (median og kvartilar, 24 kystar).'),
 ('Pulsen', 'l2-pulsen', [
  'Levin stengde kanalane mellom cellene i flatormar i to døgn. Dei vaks med to hovud, og dei held fram med to hovud når dei vart skorne på nytt, utan nytt inngrep. Minnet var skrive om. Her får hundre kilometer kyst eit drag mot G i 15 steg, og så ingenting.',
  f'Svaret skil tre slag minne (figur 2b). Svermen flyttar seg i grader, i hop med dosen: {nk(S["puls_dose_svar"][2], 2)} ved dose 0,1 og {nk(S["puls_dose_svar"][10], 2)} ved 0,5, hundre steg etter. Éi form gløymer: attraksjon og innstiging er attende innan 50 steg, kva dosen enn er. To former hoppar: ved dose 0,15 skjer nesten ingenting ({nk(TF["puls_dose_svar"][3], 2)}), frå 0,2 sprett stykket over mot G ({nk(TF["puls_dose_svar"][4], 2)} til {nk(TF["puls_dose_svar"][10], 2)}). Det er flatormen med to hovud.',
  f'Ingen av dei held fast for alltid. I svermen et naboane og handa opp pulsen, frå {nk(S["puls_04_t10"], 2)} til {nk(S["puls_04_t300"], 2)} på 300 steg, og i to former vinn F* attende, for G er dyr for handa. Artikkelen fann ingen typar i skipa, berre eitt felt (R4-2). Det talar mot to former.'],
  'Modell, same kyst. a: dose 0,4; øvste tjukke line er før pulsen, neste midt i han. b: flytt mot G hundre steg etter pulsen, som del av vegen dit, minus flyttet utan puls (median og kvartilar, 24 kystar). c: same flytt over tid ved dose 0,4; attraksjon og innstiging fell saman.'),
 ('Blokka samtale', 'l3-blokka', [
  f'Celler som mistar samtalen med naboane, fer kvar sin veg, slik ein svulst gjer. I modellen set vi lyskjegla til null: kvart berg kopierer berre seg sjølv. Spreiinga mellom berga aukar i alle fire lærene, mest i svermen: {g(S["blokk_auke"])} etter 600 steg, mot {g(A["blokk_auke"])} og {g(IN["blokk_auke"])} med éi form og {g(TF["blokk_auke"])} med to.',
  f'Atlaset har ein naturleg blokk: berg med få andre skipsberg rundt seg. På ein kyst med klyngjer spår alle fire lærene at dei mest isolerte berga skil seg meir frå kvarandre enn dei tettaste, med {nk(IN["iso_modell"], 1)} til {nk(A["iso_modell"], 1)} gonger så stor spreiing. I atlaset er det omvendt. Tredjedelen av berga med færrast skipsberg innan 5 km har {nk(I["silhuett_5km"]["ratio"], 2)} av spreiinga til den tettaste tredjedelen i silhuetten ({nk(I["silhuett_5km"]["ki"][0], 2)} til {nk(I["silhuett_5km"]["ki"][1], 2)}), og {nk(I["silhuett_2km"]["ratio"], 2)} og {nk(I["silhuett_10km"]["ratio"], 2)} innan 2 og 10 km.',
  'Ingen lære i modellen spår det. To ting kan gjere det: kontakt som rekk lenger enn lyskjegla, over vatn, eller fleire registratorar i dei tette felta (T46 i artikkelen). Medianskipa i dei to gruppene er nesten like (figur 3d).'],
  'a: modell, spreiinga mellom berg etter at lyskjegla vart 0, delt på spreiinga før (median av 24). b: spreiing mellom berg i den isolerte tredjedelen delt på den tettaste, med variansen innan berg trekt frå. Modell: S sverm, A attraksjon, I innstiging, T to former (median og kvartilar). Atlaset: silhuett og kjøl og stamn, radius 2, 5 og 10 km (90 %, bootstrap over berg). c: Bohuslän, 5 km. d: median øvre og nedre kant (tjukk) og kvartilane (tynn).'),
 ('Kaotisk start', 'l4-picasso', [
  'Levin stokka auge, kjeve og nase hjå rumpetroll. Under omdanninga fann dei vegen til eit vanleg andlet, kvar sin veg. Det er same ende frå ulik start. I modellen startar 24 kystar i kaos, kvart skip tilfeldig, og køyrer 1 500 steg.',
  f'Innstiginga landar alle 24 i F*, attraksjonen ved båten. Svermen endar kvar som helst, og lågt, der handa vil ha han: stamnreising {nk(S["picasso_snitt"][1], 2)} i snitt, mot 0,24 i atlaset. To kystar utan kontakt ligg {nk(S["picasso_d_median"], 2)} frå kvarandre i svermen ({nk(S["picasso_d_90"][0], 2)} til {nk(S["picasso_d_90"][1], 2)}), mot {nk(IN["picasso_d_median"], 2)} med éi form.',
  f'Atlaset har to slike kystar: Bohuslän og Austersjøkysten i Uppland og Östergötland, {nk(AV["avstand_km"] / 10, 0)} mil frå kvarandre og nesten utan skip mellom. Snitta ligg {nk(AV["d"], 3)} frå kvarandre ({nk(AV["ki"][0], 3)} til {nk(AV["ki"][1], 3)}). Svermen gjev så liten avstand i {p(S["picasso_del_under_atlas"], 1)} av para, éi form i {p(A["picasso_del_under_atlas"])} til {p(IN["picasso_del_under_atlas"])}. Her har Levin poenget: den lokale svermen åleine held ikkje forma saman over {nk(AV["avstand_km"] / 10, 0)} mil. Noko felles må til, båten eller F*, og dei to skil berre ein kyst med ein annan båt (kapittel 3 i Fem utforskingar).'],
  f'a: modell, endepunktet til kvar kyst etter kaotisk start, i rutenettet frå artikkelen; stjerne: G. b: avstand mellom snitta på to kystar, del av formromet; strek: median; tjukk loddrett: aust mot vest i atlaset; prikka: 90 %, bootstrap over berg. c: median øvre og nedre kant (tjukk) og kvartilane (tynn), {tal(AV["n_vest"])} skip i vest og {tal(AV["n_aust"])} i aust.'),
 ('Kontakt og parametrar', 'l5-kontakt', [
  f'Kan kontakt over sjøen redde svermen? To kystar, kvar med 60 berg, og ein del av skipa kopierte frå ein tilfeldig stad på den andre kysten. Utan kontakt ligg kystane {nk(d5["sverm"][0], 2)} frå kvarandre. Med eitt skip av hundre frå den andre kysten er avstanden {nk(d5["sverm"][im[1e-2]], 2)}, med eitt av ti {nk(d5["sverm"][im[1e-1]], 3)}. Først då er svermen der éi form er utan kontakt ({nk(d5["innstiging"][0], 3)}), og atlaset ligg lågare enn båe, på {nk(AV["d"], 3)}.',
  f'Og kontakten flyttar ikkje forma. Stamnreisinga i svermen ligg mellom {nk(min(r5["sverm"]), 2)} og {nk(max(r5["sverm"]), 2)} kva kontakten enn er, mot 0,24 i atlaset (figur 5b). Kontakt gjer kystane like, men berre eit drag gjer dei like der dei er.',
  f'Er domen eit barn av parametrane? Lyskjegla er sett til 10, 25, 50 og 100 km, handa til 0, 0,0015 og 0,003, nyskapinga til 0,05, 0,2 og 1 %, og støyen kalibrert på nytt kvar gong. I alle 36 gjev svermen aust–vest-avstanden i høgst {nk(max(p6), 1)} % av para. Utan hand landar han rett nok nær hjørnet, på {nk(min(e["rho_snitt"] for e in h0), 2)} til {nk(max(e["rho_snitt"] for e in h0), 2)}, men det er midten av rutenettet, og då når høgst {nk(100 * max(e["del_under"] for e in h0), 1)} % av para aust–vest. Ingen kombinasjon når båe.'],
  'Modell. a: avstand mellom snitta på to kystar etter 1 500 steg (median og 90 % av 24); tjukk vassrett: atlaset, prikka: 90 %, bootstrap over berg. b: snittet av stamnreisinga på båe kystar. c: kvar prikk er ein parameterkombinasjon for svermen, 24 kystar; ramma er der atlaset ligg.'),
 ('Registratoren', 'l7-registratoren', [
  'I kapittel 3 spreidde dei isolerte berga mindre enn dei tette, og ingen lære i modellen spådde det. Den mest nærliggjande forklaringa er dokumentasjonen: kvart berg er éi kalkering, og dei tette felta kan vere teikna av fleire hender. Kjelde-id-ane i arkivet kjem i bolkar, og berg i same bolk er truleg dokumenterte i same arbeid.',
  f'Bolken syner ikkje att. Berg med kjelde-id under 50 frå kvarandre er {nk(R7["bolk_alle"][0], 2)} så ulike som alle par ({nk(R7["bolk_alle_ki"][0][0], 2)} til {nk(R7["bolk_alle_ki"][1][0], 2)}), og for berg meir enn 20 km frå kvarandre {nk(R7["bolk_over_20km"][0], 2)} ({nk(R7["bolk_over_20km_ki"][0][0], 2)} til {nk(R7["bolk_over_20km_ki"][1][0], 2)}). Avstanden gjer meir: berg under 1 km frå kvarandre er {nk(R7["avstand"][0], 2)} så ulike, berg over 20 mil frå kvarandre {nk(R7["avstand"][-1], 2)}.',
  'Registratoren forklarar altså ikkje dei isolerte berga, så langt bolkane kan seie det. Då står kontakten att, og ifølgje kapittel 5 må han vere stor, eller eit felles drag. Spørsmålet går attende til det same: båt eller F*.'],
  f'Ulikskap mellom snitta for to berg i silhuetten, med variansen innan berg trekt frå, delt på snittet for alle par; {tal(R7["berg"])} berg med minst to skip (90 %, bootstrap over berg). a: etter avstand. Para 5 til 10 mil frå kvarandre er for det meste Lommeland og Hogdal mot Tossene og Brastad. b: etter avstand i kjelde-id.'),
 ('Klumpete eller jamt', 'i1-klumpar', [
  'Levin spør sjølv om rommet av former er eit samanhengande spekter eller klumpete (Quanta Magazine, 30. november 2026). Er det klumpete, ligg forma i nokre få førehandsgjevne former, og då skal skipa samle seg i fleire toppar, på same stader hjå folk utan kontakt.',
  f'Silverman-prøva finn den minste glattinga der fordelinga har éin topp, og spør om ein topp til er meir enn tilfeldig. For kjølbogen er p {nk(I1["kjolboge"]["k1"]["p"], 2)}, for stamnreisinga {nk(I1["stamnreising"]["k1"]["p"], 2)} og for forholdet mellom lengd og høgd {nk(I1["log_aspekt_skip"]["k1"]["p"], 2)}. Vest og aust kvar for seg gjev {nk(I1["kjolboge_vest"]["p"], 2)} og {nk(I1["kjolboge_aust"]["p"], 2)} i kjølen, {nk(I1["stamnreising_vest"]["p"], 2)} og {nk(I1["stamnreising_aust"]["p"], 2)} i stamnen. Toppen ligg same stad: kjølboge {nk(I1["kjolboge_vest"]["median"], 3)} og {nk(I1["kjolboge_aust"]["median"], 3)}, stamnreising {nk(I1["stamnreising_vest"]["median"], 2)} og {nk(I1["stamnreising_aust"]["median"], 2)}.',
  'Rommet er jamt, med éin haug. Det talar mot klumpar, mot to former og mot typar (R4-2), men ikkje mot éi form: F* er éin haug, og det er båten òg.'],
  'a: tettleik ved den kritiske glattinga for éin topp, vest (heil) og aust (stipla); p frå Silverman-prøva med 300 bootstrap, 0,5 % teke bort i kvar hale. b: tettleiken i formrommet, nivå 0,1 til 0,9 av toppen, i rutenettet frå artikkelen.'),
 ('Gratis lunsj i tal', 'i2-tal', [
  'Det sterkaste dømet Levin har på innstiging, er matematikk: mønster som ingen fysisk prosess har laga, men som likevel styrer det som skjer. På eit svaberg kunne det syne seg som enkle forhold, eit skip fire gonger så langt som høgt eller ein mann dobbelt så høg som brei, oftare enn ei glatt fordeling gjev.',
  f'Proporsjonen er målt for {tal(I2["skip"]["n"])} skip, {tal(I2["steinalderbåt"]["n"])} steinalderbåtar, {tal(I2["menneske"]["n"])} menneske, {tal(I2["firfotingar"]["n"])} firfotingar og {tal(I2["elg"]["n"])} elgar. Innan ±0,1 frå eit heilt forhold mellom 2 og 6 ligg skipa {nk(I2["skip"]["ratio"], 2)} gonger så ofte som den glatta fordelinga spår ({nk(I2["skip"]["ki"][0], 2)} til {nk(I2["skip"]["ki"][1], 2)}), menneska {nk(I2["menneske"]["ratio"], 2)}, firfotingane {nk(I2["firfotingar"]["ratio"], 2)}, elgane {nk(I2["elg"]["ratio"], 2)} og steinalderbåtane {nk(I2["steinalderbåt"]["ratio"], 2)}. Ingen slag har overvekt, og skipa har heller litt færre.',
  'Det held seg med vindauge på 0,05 og 0,15 og med glatting frå 0,08 til 0,2. Talet har inga dragkraft på dette berget.'],
  'Proporsjon: lengd over breidd langs hovudaksane til silhuetten, utan kravet om 2,2 for skipa. a: fordeling i steg på 0,05 (trapp) og glatta i log med bandbreidd 0,12 (strek); prikka band: ±0,1 kring 2, 3, 4, 5 og 6. b: delen innanfor banda mot den glatta fordelinga (90 %, bootstrap).'),
 ('Ein annan båt', 'd1-annan-baat', [
  'Båten og éi form skil seg berre der båten er ein annan. Atlaset har ein slik kyst: Alta, Nämforsen og Bardal. Båtane der var truleg skinnbåtar av umiak-slaget (Fauvelle mfl. 2024), skipa i sør sydde plankebåtar som Hjortspring-båten (Crumlin-Pedersen og Trakadas 2003). Har båten rett, ligg nordbåtane ein annan stad; har F* rett, ligg dei i hjørnet.',
  f'Steinalderbåtane er nesten alle gnidde eller skanna, skipa i sør for det meste kalkerte. Mediet er det største skiljet i atlaset: same tradisjon ligg {nk(mg["d"], 3)} frå seg sjølv gnidd og {nk(mr["d"], 3)} skanna, for gnidinga mistar stamntuppane (AUC {nk(DK["S gn | S bw"]["auc"], 2)}).',
  f'I same medium ligg nord og sør same stad: {nk(dg["d"], 3)} for gnidde båtar ({nk(dg["ki"][0], 3)} til {nk(dg["ki"][1], 3)}; {dg["nA"]} båtar på {dg["bergA"]} berg mot {dg["nB"]} skip på {dg["bergB"]}) og {nk(dr["d"], 3)} for skanna. Klassifikatoren gjettar (AUC {nk(DK["N stein | S gn"]["auc"], 2)}). Testen er ikkje blind: han ser eit skift på {nk(D2["gniding_mde80"], 3)} med 80 % styrke.',
  'Ein annan båt gav ikkje ei anna form. Det talar for F*, mot svermen, og mot båten dersom skinnbåten og plankebåten skilde seg meir enn 0,04 i teikna form. Premissen ber no vekta.'],
  'a: tilfeldige retta døme. b: medianomriss og kvartilar. c: snitt med 90 % KI, bootstrap over berg. d: avstand mellom snitta, med måla delte på spennet. Stipla: minste skift gnidingstesten ser med 80 % styrke (Hotelling, klyngerobust, kritisk verdi frå 500 stokkingar av berg). Nord: breidd over 62°.'),
 ('Kor mange strekar', 'd2-styrke', [
  'Eit lite skift er det båten spår dersom skinnbåten og plankebåten var nokså like, og det kan gnidinga ikkje skilje frå ingenting. Den avgjerande testen treng difor strekkalkerte nordbåtar, slik skipa i sør er. Kor mange?',
  f'Eg trekte tilfeldige berg frå sørskipa, med like mange båtar per berg som i nord, flytte dei eit kjent stykke og prøvde dei mot resten. Den kritiske verdien kjem frå trekka utan flytting, for få berg gjer den vanlege prøva for liberal: med tre berg slår ho ut i {p(ST["type1_nominell"][0])} av tilfella når det ikkje er noko å finne.',
  f'Med 20 berg ser testen eit skift på 0,1 i {p(st20(0.1))} av tilfella, men 0,06 berre i {p(st20(0.06))}. 80 % styrke krev om lag {berg80(0.06):.0f} berg for 0,06 og {berg80(0.046):.0f} for 0,046. Å vise at nord og sør er like innanfor støyen mellom aust og vest krev over 80. I dag finst fire.',
  'Det er ei tydeleg bestilling. Alta og Nämforsen er dokumenterte i tusental figurar. Strekkalkerte båtar derifrå, retta som her, er det næraste programmet kjem eit inngrep i fortida.'],
  'a: styrke for Hotelling-prøva ved 5 % (storleikskorrigert), 400 trekk per tal berg, tolv retningar i formrommet, utjamna. Prikka: øvre KI for aust mot vest. Stipla: gnidingstesten. b: styrken til gnidingstesten i kapittel 9 mot skiftet i nord.'),
 ('Rekneskapen så langt', 'i3-rekneskapen', [
  'Tretten prøver og fem lærer: svermen (lokal kopi og hand), båten (eit lokalt førebilete), éi form F*, klumpar (fleire førehandsgjevne former) og tal (enkle forhold). Båten er FORMLÆRE med førebiletet ført i rekneskapen; éi form er innstiginga til Levin.',
  'Svermen åleine fell på seks prøver: handa betaler ikkje stamnen, aust og vest er for like, nord og sør likeins, kontakten som skulle til er urimeleg stor, og ingen parametrar bergar han. Klumpar fell på fire og tal på éi. Båten og éi form står att med éin feil kvar, dei isolerte berga, og båten med ein til på vilkår.',
  'Den fyrste avgjerande prøva, ein kyst med ein annan båt, gjekk F* i vona, men berre gjennom eit grovt medium og med ein premiss om båtane som ingen har målt. Ornament utan førebilete står att; i dag finst to strekkalkerte hjul i aust.'],
  'Prikk der læra spår funnet, kryss der ho spår det motsette, tomt der ho ikkje seier noko; spørsmålsteikn der prøva ikkje er gjord. U viser til Fem utforskingar, R4-2 til artikkelen, L, I og D til dette heftet. Parentes: mot, dersom båtane skilde seg.'),
]
TITTEL = 'Det Levin ville ha gjort'
tekst = PdfPages(UT / '_ltekst.pdf'); sider = []                    # ('tekst', None) eller ('plansje', navn)
fig = side(); w = Skrivar(fig, MT + 8 * MM)
w.line(TITTEL, 'b', size=30); w.y += 0.05
fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [1 - w.y / PH] * 2, color='k', lw=0.35)); w.y += LEAD
w.line('Inngrep og innstiging'); w.line('til «Ei armlengd og tre hundre år»'); w.y += LEAD * 0.6
w.line('Iver Raknes Finne'); w.line('5. desember 2026'); w.y += LEAD * 0.6
w.avsnitt('Levin ser ikkje berre på. Han skjer i flatormar, skriv om minnet deira, stengjer samtalen mellom cellene og stokkar andletet til rumpetroll, og ser kva som kjem att. Eit svaberg kan ein ikkje skjere i. Difor er dei fire inngrepa gjorde på ein modellkyst med fire lærer, og der atlaset har eit naturleg motstykke, er det lese som eitt. Kapittel 5 og 6 prøver det svermen ikkje klarte, kapittel 7 og 8 det Levin sjølv godtek som teikn på innstiging, kapittel 9 og 10 den fyrste avgjerande prøva, og kapittel 11 fører rekneskapen.', innrykk=False)
w.y += LEAD * 0.6
for k, (t, _, _, _) in enumerate(KAPITTEL):
    yb = 1 - w.y / PH
    fig.text(ML / PW, yb, f'{k + 1}', fontproperties=FP['r'], ha='left', va='baseline'); fig.text((ML + 7 * MM) / PW, yb, t, fontproperties=FP['r'], ha='left', va='baseline')
    fig.text(1 - MR / PW, yb, f'{2 * k + 2}', fontproperties=FP['r'], ha='right', va='baseline')
    fig.add_artist(plt.Line2D([ML / PW, 1 - MR / PW], [yb - 0.32 * LEAD / PH] * 2, color='k', lw=0.35)); w.y += LEAD * 1.25
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
for k, (t, navn, avsn, cap) in enumerate(KAPITTEL):
    fig = side(); hovud(fig, f'{2 * k + 2}', TITTEL); w = Skrivar(fig, MT + 6 * MM); w.tittel(t)
    for i, a in enumerate(avsn): w.avsnitt(a, innrykk=i > 0)
    w.figtekst(k + 1, cap)
    if w.y > PH - 8 * MM: print('FOR LANG', t, round(w.y / MM), 'mm')
    tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
    fig = side(); hovud(fig, t, f'{2 * k + 3}'); tekst.savefig(fig); plt.close(fig); sider.append(('plansje', navn))
fig = side(); hovud(fig, f'{2 * len(KAPITTEL) + 2}', TITTEL); w = Skrivar(fig, MT + 6 * MM); w.tittel('Førehandsregistrering av den avgjerande prøva')
w.avsnitt('Spørsmål. Ligg strekkalkerte båtar frå fangstkysten i nord i same hjørne av formrommet som skipa i sør?', innrykk=False)
w.avsnitt('Før data. Kjølboge og stamnreising blir målte på publiserte profilar av skinnbåtar (umiak) og av Hjortspring-båten, med same mål som på berget. Skilnaden, med retning, er det båten spår. Er han under 0,04, kan prøva ikkje skilje båt frå F*, og ho blir ikkje gjord.', innrykk=False)
w.avsnitt('Data. Strekkalkerte båtar frå minst 60 berg i Alta, Nämforsen, Bardal og andre nordlege felt, digitaliserte av nokon som ikkje kjenner hypotesane, retta med e0_skip.py utan endring, med kravet om lengd minst 2,2 gonger høgd.', innrykk=False)
w.avsnitt('Prøve. Avstanden d mellom snitta og Hotelling med klyngerobust kovarians mot alle kalkerte skip i sør; kritisk verdi frå 1 000 stokkingar av berg. Retninga på skiftet blir samanlikna med retninga frå førre steg.', innrykk=False)
w.avsnitt('Avgjerd. d under 0,033 og øvre KI under 0,046: for F*, mot båten. d over 0,06 med nedre KI over 0,033 og skift innan 45° av båtretninga: for båten. d over 0,06 i ei anna retning: for ein lokal tradisjon. Alt anna: uavgjort, og utvalet aukar.', innrykk=False)
w.avsnitt('Ornament utan førebilete. Same prøve for hjul og spiralar, strekkalkerte, aust mot vest. Utan førebilete spår båten ingen samling og F* same form; svermen spår at dei glid frå kvarandre.', innrykk=False)
if w.y > PH - 8 * MM: print('FOR LANG prereg', round(w.y / MM))
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None))
fig = side(); hovud(fig, f'{2 * len(KAPITTEL) + 3}', TITTEL); w = Skrivar(fig, MT + 6 * MM); w.tittel('Data og framgangsmåte')
w.avsnitt(f'Modellen har 60 berg på 300 km, seks skip i minnet på kvart berg, lyskjegle 25 km, nyskaping 0,2 % per skip, drag 0,20 mot målet og handa 0,0015 per steg. F* er medianen av dei 2 671 skipa, kjølboge {nk(T["F_stjerne"][0], 3)} og stamnreising {nk(T["F_stjerne"][1], 3)}; G er {nk(T["G"][0], 2)} og {nk(T["G"][1], 2)}. Båten i attraksjonen går frå F* til 0,010 og 0,150 langs kysten. Støyen i kvar lære er kalibrert mot median standardavvik innan stad i atlaset, 0,033 i kjølboge og 0,073 i stamnreising.', innrykk=False)
w.avsnitt('Modellen er skjematisk, og storleikane kviler på parametrane. Forma på svara gjer det ikkje: om såret gror frå kanten, om svaret på pulsen er gradert eller hoppar, og om spreiinga veks når samtalen er broten.')
w.avsnitt('Dataprøvene brukar dei same 2 671 retta skipa som Fem utforskingar. Silhuetten er dei ti fyrste hovudkomponentane av dei glatta bileta. Isolasjon er talet på andre berg med skip innanfor radiusen, for berg med minst to skip, delte i tredjedelar. Vest er lengdegrad under 12, aust over 16. I kapittel 5 kopierer eit skip frå den andre kysten med sannsynet som er gjeve, frå ein tilfeldig stad der. I kapittel 6 er bolken medianen av kjelde-id-ane til skipa på berget. I kapittel 7 og 8 er proporsjonen målt på silhuetten i 256 pikslar. Kvar figur har sitt skript, og tala står i l_resultat.json, l7_resultat.json og l_del2.pkl.')
w.avsnitt('I kapittel 9 og 10 er alle båtar retta som skipa; 400 kalkerte skip gjev same mål som før. Klassifikatoren er logistisk regresjon på 20 hovudkomponentar, kryssvalidert over berg. Tala står i d1_ og d2_resultat.json.')
if w.y > PH - 8 * MM: print('FOR LANG metode', round(w.y / MM))
tekst.savefig(fig); plt.close(fig); sider.append(('tekst', None)); tekst.close()

rd = PdfReader(UT / '_ltekst.pdf'); ut = PdfWriter(); boks_h = (PH - MT - 6 * MM - 10 * MM) * 72; boks_w = TWI * 72
for k, (kind, navn) in enumerate(sider):
    pg = rd.pages[k]
    if kind == 'plansje':
        fp = PdfReader(UT / f'{navn}.pdf').pages[0]; fw, fh = float(fp.mediabox.width), float(fp.mediabox.height)
        s = min(boks_w / fw, boks_h / fh); tx = ML * 72 + (boks_w - fw * s) / 2; ty = PH * 72 - (MT + 6 * MM) * 72 - fh * s
        pg.merge_transformed_page(fp, Transformation().scale(s).translate(tx, ty))
    ut.add_page(pg)
ut.write(UT / 'det-levin-ville-ha-gjort.pdf'); print('sider', len(sider))
