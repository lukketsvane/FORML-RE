"""U2 Grunnlikninga på berget: P ∝ μ_SG · exp(−βΦ) i formrommet til skipet (kjølboge κ, stamnreising ρ).
Φ = hoggelengd per lengdeeining for eit minste skip: éi kjølline med boge κ og to stamnar som reiser seg ρ."""
import sys, json; sys.path.insert(0, '/home/claude/utf')
from felles import *
from scipy.optimize import minimize_scalar

z = np.load(CACHE / 'skip.npz'); kap = z['kap']; rho = z['rho']; ok = np.isfinite(kap) & np.isfinite(rho)
kap, rho = kap[ok], rho[ok]; n = len(kap)
KE = np.linspace(-0.10, 0.25, 8); RE = np.linspace(0.0, 0.50, 8)           # 7 x 7 som i artikkelen
kc = (KE[:-1] + KE[1:]) / 2; rc = (RE[:-1] + RE[1:]) / 2
inn = (kap >= KE[0]) & (kap < KE[-1]) & (rho >= RE[0]) & (rho < RE[-1])
Hobs, _, _ = np.histogram2d(kap[inn], rho[inn], [KE, RE])                     # (κ, ρ)
def bogelengd(k):                                                              # parabel med pilhøgd k over lengd 1
    a = 4 * np.abs(k); return np.where(a < 1e-9, 1.0, 0.5 * np.sqrt(1 + a * a) + np.arcsinh(a) / (2 * a + 1e-12))
def Phi(k, r): return bogelengd(k) + 2 * r
KK, RR = np.meshgrid(kc, rc, indexing='ij'); F = Phi(KK, RR)
def nll(b):
    p = np.exp(-b * F); p /= p.sum(); return -(Hobs * np.log(p)).sum()
beta = minimize_scalar(nll, bounds=(0, 200), method='bounded').x
Ph = np.exp(-beta * F); Ph /= Ph.sum(); Po = Hobs / Hobs.sum()
Rlog = np.log2((Po + 0.5 / Hobs.sum()) / Ph)
top9 = np.sort(Po.ravel())[::-1][:9].sum()
res = dict(n_skip=int(n), n_i_rutenett=int(inn.sum()), beta=float(beta), del_i_9_celler=float(top9), tomme_celler=int((Hobs == 0).sum()),
    kappa_median=float(np.median(kap)), rho_median=float(np.median(rho)),
    del_kjol_nedboga=float(Po[kc < 0].sum()), hand_del_kjol_nedboga=float(Ph[kc < 0].sum()),
    del_lag_stamn=float(Po[:, 0].sum()), hand_del_lag_stamn=float(Ph[:, 0].sum()), lag_stamn_grense=float(RE[1]),
    rest_maks_bit=float(Rlog.max()), rest_min_bit=float(Rlog.min()),
    G_stat=float(2 * (Hobs * np.log((Hobs + 1e-12) / (Ph * Hobs.sum()))).sum()))
json.dump(res, open(UT / 'u2_resultat.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1))

# ---------- figur ----------
def skipsikon(ax, k, r, cx, cy, dx, dy, lw=0.7):
    """skip med kjølboge k og stamnreising r, lengd 0,8 celle, i rette proporsjonar for aksen"""
    L = 0.78 * dx; fy = (RE[-1] - RE[0]) / (KE[-1] - KE[0]) * L            # 1 lengdeeining loddrett i data
    t = np.linspace(-1, 1, 60); xx = cx + t * L / 2; base = cy - 0.30 * dy; yy = base + k * fy * t ** 2
    ax.plot(xx, yy, color='k', lw=lw, solid_capstyle='round')
    for s_ in (-1, 1):
        xe, ye = cx + s_ * L / 2, base + k * fy
        ax.plot([xe, xe + s_ * 0.05 * L], [ye, ye + r * fy], color='k', lw=lw, solid_capstyle='round')
fig = plt.figure(figsize=(TW, 7.4))
gs = fig.add_gridspec(3, 3, height_ratios=[1.25, 1, 1.25], width_ratios=[1, 1, 1], hspace=0.78, wspace=0.42, left=0.10, right=0.97, top=0.92, bottom=0.06)
ext = [KE[0], KE[-1], RE[0], RE[-1]]
def rutenett(ax):
    komma(ax)
    for v in KE: ax.axvline(v, color='k', lw=0.25, ls=(0, (1, 2)))
    for v in RE: ax.axhline(v, color='k', lw=0.25, ls=(0, (1, 2)))
    ax.set_xlim(KE[0], KE[-1]); ax.set_ylim(RE[0], RE[-1]); ax.set_xticks([-0.1, 0, 0.1, 0.2]); ax.set_xticklabels(['−0,1', '0', '0,1', '0,2'])
    ax.set_yticks([0, 0.25, 0.5]); ax.set_yticklabels(['0', '0,25', '0,5']); ax.set_xlabel(r'kjølboge $\kappa$'); ax.set_ylabel(r'stamnreising $\rho$')
# a μ_SG
ax = fig.add_subplot(gs[0, 0]); rutenett(ax)
for i, k in enumerate(kc):
    for j, r in enumerate(rc): skipsikon(ax, k, r, k, r, KE[1] - KE[0], RE[1] - RE[0], lw=0.5)
ax.set_title(r'$\mu_{SG}$ · granitten tek alt', fontsize=10, loc='left')
ax.text(-0.33, 1.24, 'a', transform=ax.transAxes, fontsize=12, fontweight='bold'); ax.text(-0.13, 1.24, 'Grunnlikninga med berre handa som betalar', transform=ax.transAxes, fontsize=11)
fig.text(0.375, 0.79, '×', fontsize=14, ha='center', va='center'); fig.text(0.665, 0.79, '=', fontsize=14, ha='center', va='center')
# b exp(-βΦ)
ax = fig.add_subplot(gs[0, 1]); rutenett(ax); ax.set_ylabel('')
kk = np.linspace(*KE[[0, -1]], 200); rr = np.linspace(*RE[[0, -1]], 200); K2, R2 = np.meshgrid(kk, rr)
cs = ax.contour(K2, R2, Phi(K2, R2), levels=[1.1, 1.3, 1.5, 1.7, 1.9], colors='k', linewidths=[1.2, 1.0, 0.8, 0.6, 0.4])
ax.clabel(cs, fmt=lambda v: nk(v, 1), fontsize=7.5, inline_spacing=2)
ax.text(0.03, 0.97, r'$\Phi$ = hoggelengd / skipslengd', transform=ax.transAxes, ha='left', va='top', fontsize=8, bbox=dict(fc='w', ec='none', pad=0.5))
ax.set_title(r'exp$(-\beta\Phi)$ · handa, $\beta$ = ' + nk(beta, 2), fontsize=10, loc='left')
# c P_hand
ax = fig.add_subplot(gs[0, 2]); rutenett(ax); ax.set_ylabel('')
smax = max(Ph.max(), Po.max())
for i, k in enumerate(kc):
    for j, r in enumerate(rc):
        s = np.sqrt(Ph[i, j] / smax) * (KE[1] - KE[0]) * 0.92
        ax.add_patch(plt.Rectangle((k - s / 2, r - s / 2 * (RE[1] - RE[0]) / (KE[1] - KE[0])), s, s * (RE[1] - RE[0]) / (KE[1] - KE[0]), fc='none', ec='k', lw=0.7))
ax.set_title('P · spådd av handa', fontsize=10, loc='left')
# d observert
ax = fig.add_subplot(gs[2, 0]); rutenett(ax)
ax.scatter(kap, rho, s=0.25, c='k', lw=0, rasterized=True)
ax.set_title(f'{tal(n)} skip i atlaset', fontsize=10, loc='left'); ax.text(-0.33, 1.24, 'b', transform=ax.transAxes, fontsize=12, fontweight='bold'); ax.text(-0.13, 1.24, 'Det handa ikkje betaler: stamnen og den oppbogne kjølen', transform=ax.transAxes, fontsize=11)
ax = fig.add_subplot(gs[2, 1]); rutenett(ax); ax.set_ylabel('')
for i, k in enumerate(kc):
    for j, r in enumerate(rc):
        s = np.sqrt(Po[i, j] / smax) * (KE[1] - KE[0]) * 0.92
        if s > 0: ax.add_patch(plt.Rectangle((k - s / 2, r - s / 2 * (RE[1] - RE[0]) / (KE[1] - KE[0])), s, s * (RE[1] - RE[0]) / (KE[1] - KE[0]), fc='k', ec='k', lw=0.4))
ax.set_title('P · målt', fontsize=10, loc='left')
ax = fig.add_subplot(gs[2, 2]); rutenett(ax); ax.set_ylabel('')
for i, k in enumerate(kc):
    for j, r in enumerate(rc):
        v = Rlog[i, j]; s = min(abs(v), 6) / 6 * 0.022
        if Hobs[i, j] == 0 and Ph[i, j] * Hobs.sum() < 1: continue
        tri = np.array([[0, 1], [-0.87, -0.5], [0.87, -0.5]]) * s * (1 if v > 0 else -1)
        ax.add_patch(plt.Polygon(np.c_[k + tri[:, 0], r + tri[:, 1] * (RE[1] - RE[0]) / (KE[1] - KE[0])], fc='k' if v > 0 else 'none', ec='k', lw=0.6))
ax.set_title('rest · målt mot spådd', fontsize=10, loc='left')
# marginalar i midtrada
ax = fig.add_subplot(gs[1, 0:2]); hk, _ = np.histogram(kap[inn], KE)
ax.bar(kc, hk / hk.sum(), width=(KE[1] - KE[0]) * 0.8, color='k'); ax.plot(kc, Ph.sum(1), 'o-', color='k', mfc='w', ms=4, lw=0.8)
ax.set_xticks([-0.1, 0, 0.1, 0.2]); ax.set_xticklabels(['−0,1', '0', '0,1', '0,2']); ax.set_xlabel(r'kjølboge $\kappa$'); ax.set_ylabel('del av skipa')
komma(ax); ax.text(0.98, 0.9, 'svart: målt\nring: handa', transform=ax.transAxes, ha='right', va='top', fontsize=9)
ax.set_title('Handa er symmetrisk om den rette kjølen, skipa er det ikkje', fontsize=10, loc='left')
ax2 = fig.add_subplot(gs[1, 2]); hr, _ = np.histogram(rho[inn], RE)
ax2.barh(rc, hr / hr.sum(), height=(RE[1] - RE[0]) * 0.8, color='k'); ax2.plot(Ph.sum(0), rc, 'o-', color='k', mfc='w', ms=4, lw=0.8)
komma(ax2); ax2.set_yticks([0, 0.25, 0.5]); ax2.set_yticklabels(['0', '0,25', '0,5']); ax2.set_ylabel(r'stamnreising $\rho$'); ax2.set_xlabel('del av skipa')
lagre(fig, 'u2-grunnlikninga')
