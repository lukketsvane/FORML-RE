"""Samlar tala til teksten i atlaset frå modellkøyringane i éi fil."""
import pickle, json
from l_modell import *
from l_inngrep import DOSAR
R = pickle.load(open(CACHE / 'l_inngrep.pkl', 'rb')); D = json.load(open(UT / 'l_data_resultat.json')); T = {}
for l in LAERER:
    K = R['kniven'][l]; t, d = K['tid'], K['djup']
    Pu = R['pulsen'][l]['Fnetto']; di = int(np.argmin(np.abs(DOSAR - 0.4)))
    B = R['blokka'][l]; r = B['ratio']; r = r[np.isfinite(r) & (r > 0)]
    Pi = R['picasso'][l]
    T[l] = dict(kniv_median=float(np.median(t)), kniv_kant=float(np.median(t[d < 10])), kniv_djup=float(np.median(t[d >= 30])),
                puls_dose_svar=np.round(np.median(Pu[:, :, 9], 0), 3).tolist(), puls_04_t10=float(np.median(Pu[:, di, 0])), puls_04_t100=float(np.median(Pu[:, di, 9])), puls_04_t300=float(np.median(Pu[:, di, 29])),
                blokk_auke=float(np.median(B['SD'][:, -1] / B['SD'][:, 0])), iso_modell=float(np.median(r)), iso_modell_kvartil=np.percentile(r, [25, 75]).tolist(),
                picasso_snitt=np.round(Pi['ende'].mean(0), 3).tolist(), picasso_d_median=float(np.median(Pi['d'])), picasso_d_90=np.percentile(Pi['d'], [5, 95]).tolist(),
                picasso_del_under_atlas=float((Pi['d'] <= D['aust_vest']['d']).mean()))
T['dosar'] = DOSAR.tolist(); T['data'] = D; T['parametrar'] = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in P.items()}
T['stoy_kalibrert'] = {k: v.tolist() for k, v in SIG.items()}; T['F_stjerne'] = FSTJ.tolist(); T['G'] = G.tolist()
json.dump(T, open(UT / 'l_resultat.json', 'w'), indent=1, ensure_ascii=False)
for l in LAERER: print(l, json.dumps(T[l]))
