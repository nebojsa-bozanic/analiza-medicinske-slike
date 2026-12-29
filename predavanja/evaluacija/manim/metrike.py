"""Slike za predavanje „Podaci i evaluacija“ (M3): macro-F1, prazne maske, HD95,
uparivanje detekcija, FROC, PSNR/SSIM, Bland–Altman i neslaganje čitača.

Pokretanje iz ovog foldera:  python metrike.py
Potrebno: numpy, scipy, matplotlib, scikit-image. Font: Latin Modern Roman (ako ga nema, koristi se DejaVu Serif).
Svi brojevi na slikama računaju se ovde; ispisuju se i u terminalu.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Circle, Rectangle
from scipy import ndimage as ndi
from skimage.metrics import structural_similarity
from skimage.measure import find_contours

OVDE = os.path.dirname(os.path.abspath(__file__))
IZLAZ = os.path.join(OVDE, "..", "slike")

BG, MREZA, BELA, SIVA = "#404040", "#595959", "#FFFFFF", "#BDBDBD"
TEAL, ZUTA, CRVENA, PLAVA = "#8DD3C7", "#FFFFB3", "#FB8072", "#80B1D3"
NAR, ZEL, ROZE, LJUB = "#FDB462", "#B3DE69", "#FCCDE5", "#BC80BD"

for f in fm.findSystemFonts():
    if "lmroman10" in f or "lmroman12" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": ["Latin Modern Roman", "DejaVu Serif"], "mathtext.fontset": "cm", "font.size": 21,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": BELA, "axes.labelcolor": BELA, "xtick.color": BELA, "ytick.color": BELA,
    "axes.edgecolor": BELA, "axes.linewidth": 1.4, "axes.spines.top": False, "axes.spines.right": False,
    "axes.unicode_minus": True,
})
JEZIK = "sr"


def L(sr, en):
    return en if JEZIK == "en" else sr


def br(x, d=2):
    s = f"{x:.{d}f}".replace("-", "−")
    return s if JEZIK == "en" else s.replace(".", ",")


def sacuvaj(fig, ime):
    fig.savefig(os.path.join(IZLAZ, f"{ime}-{JEZIK}.png"), dpi=100)
    plt.close(fig)


def bez_osa(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def decimale(ax, x=None, y=None):
    if x is not None:
        ax.xaxis.set_major_formatter(lambda v, _: br(v, x))
    if y is not None:
        ax.yaxis.set_major_formatter(lambda v, _: br(v, y))


# ---------------------------------------------------------------- macro-F1
def macro_f1():
    C = np.array([[152, 6, 2], [9, 20, 1], [5, 3, 2]])   # red = referenca, kolona = predikcija
    tac = np.trace(C) / C.sum()
    P, R = np.diag(C) / C.sum(0), np.diag(C) / C.sum(1)
    F = 2 * P * R / (P + R)
    print("macro-F1: tačnost", tac, "P", P.round(3), "R", R.round(3), "F1", F.round(3), "macro", F.mean().round(3))
    ime = [L("polip", "polyp"), L("kolitis", "colitis"), L("ulkus", "ulcer")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(16, 6.2), gridspec_kw={"width_ratios": [1, 1.35], "wspace": 0.3})
    for i in range(3):
        for j in range(3):
            udeo = C[i, j] / C[i].sum()
            a.add_patch(Rectangle((j, 2 - i), 0.96, 0.96, fc=ZEL if i == j else NAR, alpha=0.10 + 0.5 * udeo, lw=0))
            a.text(j + 0.48, 2.48 - i, str(C[i, j]), ha="center", va="center", fontsize=30)
    a.set_xlim(0, 3); a.set_ylim(0, 3); a.set_aspect("equal")
    a.set_xticks([0.48, 1.48, 2.48], ime); a.set_yticks([2.48, 1.48, 0.48], [f"{n}\n(n = {k})" for n, k in zip(ime, C.sum(1))])
    a.tick_params(length=0); a.xaxis.tick_top()
    for s in a.spines.values():
        s.set_visible(False)
    a.set_ylabel(L("referenca", "reference"), color=PLAVA, labelpad=10)
    a.set_xlabel(L("predikcija modela", "model prediction"), color=LJUB, labelpad=12)
    b.bar(range(3), F, width=0.55, color=TEAL)
    for i, v in enumerate(F):
        b.text(i, v + 0.02, br(v), ha="center", fontsize=25)
    for v, c, t in [(tac, ZUTA, L("tačnost", "accuracy")), (F.mean(), CRVENA, "macro-F1")]:
        b.axhline(v, color=c, ls="--", lw=2.5)
        b.text(2.45, v + 0.02, f"{t} = {br(v)}", color=c, ha="left", fontsize=24)
    b.set_xlim(-0.5, 4.4); b.set_ylim(0, 1.08)
    b.set_xticks(range(3), ime); b.set_ylabel(L("F1 po klasi", "F1 per class")); decimale(b, y=1)
    fig.subplots_adjust(left=0.115, right=0.985, top=0.9, bottom=0.11)
    sacuvaj(fig, "macro-f1")


# ---------------------------------------------------------------- prazne maske
def pomak_za_dice(R, r, cilj):
    """Rastojanje centara dva kruga (poluprečnici R i r) za koje je Dice jednak zadatom."""
    from math import acos, pi, sqrt
    def dice_krugova(d):
        if d <= R - r:
            pres = pi * r * r
        elif d >= R + r:
            pres = 0.0
        else:
            pres = (r * r * acos((d * d + r * r - R * R) / (2 * d * r)) + R * R * acos((d * d + R * R - r * r) / (2 * d * R))
                    - 0.5 * sqrt((-d + r + R) * (d + r - R) * (d - r + R) * (d + r + R)))
        return 2 * pres / (pi * (R * R + r * r))
    a, b = 0.0, R + r
    for _ in range(60):
        s = (a + b) / 2
        a, b = (s, b) if dice_krugova(s) > cilj else (a, s)
    return (a + b) / 2


def prazne_maske():
    dice = [None, None, 0.6, None, None, 0.5, None, None, 0.7, None]
    rng = np.random.default_rng(4)
    v = [1.0 if d is None else d for d in dice]
    sa, bez = np.mean(v), np.mean([d for d in dice if d is not None])
    print("prazne maske: sa praznim =", sa, " samo sa tumorom =", bez)
    fig, ax = plt.subplots(figsize=(16, 4.9)); bez_osa(ax)
    for k, d in enumerate(dice):
        x, y = (k % 5) * 1.12, (1 - k // 5) * 1.5
        ax.add_patch(Rectangle((x, y), 1, 1, fc="#4d4d4d", ec=MREZA, lw=1.5))
        if d is not None:
            c = (x + rng.uniform(0.36, 0.44), y + rng.uniform(0.56, 0.62))
            ax.add_patch(Circle(c, 0.26, fc="none", ec=PLAVA, lw=3))
            p = pomak_za_dice(0.26, 0.21, d)                            # nacrtano preklapanje odgovara ispisanom Dice-u
            ax.add_patch(Circle((c[0] + 0.8 * p, c[1] - 0.6 * p), 0.21, fc=LJUB, alpha=0.55, lw=0))
        ax.text(x + 0.5, y - 0.12, "0 / 0 → 1" if d is None else br(d, 1), ha="center", va="top", fontsize=20,
                color=SIVA if d is None else BELA)
    X = 6.35
    ax.text(X, 2.35, L("prosek svih 10 isečaka", "mean over all 10 patches"), fontsize=23, color=SIVA, va="top")
    ax.text(X, 2.10, f"Dice = {br(sa)}", fontsize=40, color=ZUTA, va="top")
    ax.text(X, 1.05, L("samo isečci sa tumorom (3)", "only patches with tumour (3)"), fontsize=23, color=SIVA, va="top")
    ax.text(X, 0.80, f"Dice = {br(bez)}", fontsize=40, color=CRVENA, va="top")
    ax.text(X, -0.12, L("plavo: referenca   ljubičasto: predikcija", "blue: reference   purple: prediction"), fontsize=18, color=SIVA, va="top")
    ax.set_xlim(-0.1, 10.0); ax.set_ylim(-0.45, 2.65); ax.set_aspect("equal")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    sacuvaj(fig, "prazne-maske")


# ---------------------------------------------------------------- HD95
def povrsina(m):
    return m & ~ndi.binary_erosion(m)


def hd(a, b, mm, q=100):
    """Veći od dva usmerena percentila rastojanja između ivica (q=100: obična HD, q=95: HD95)."""
    pa, pb = povrsina(a), povrsina(b)
    da = ndi.distance_transform_edt(~pb)[pa] * mm
    db = ndi.distance_transform_edt(~pa)[pb] * mm
    return max(np.percentile(da, q), np.percentile(db, q))


def dice(a, b):
    return 2 * (a & b).sum() / (a.sum() + b.sum())


def hd95():
    n, mm = 480, 0.25
    y, x = np.mgrid[:n, :n]
    ugao = np.arctan2(y - 250, x - 220); r = np.hypot(y - 250, x - 220)
    ref = r < 108 + 9 * np.cos(3 * ugao) + 5 * np.sin(2 * ugao)
    # A: ravnomerno manja maska; B: skoro tačna maska + malo ostrvo daleko od organa; C: odsečen deo
    A = ndi.distance_transform_edt(ref) > 6.0
    B0 = ndi.distance_transform_edt(ref) > 6.0
    B = B0 | (np.hypot(y - 70, x - 415) < 5)
    C = ref & ~((x - 220) * 0.75 - (y - 250) * 0.66 > 74)
    sl = [(A, L("ravnomerno uža", "uniformly smaller")), (B, L("malo ostrvo daleko", "a small distant island")), (C, L("odsečen deo", "a missing part"))]
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.9))
    for ax, (m, t) in zip(axs, sl):
        d, h, h95 = dice(ref, m), hd(ref, m, mm), hd(ref, m, mm, 95)
        print(f"HD {t}: Dice {d:.3f} HD {h:.1f} HD95 {h95:.1f} mm")
        bez_osa(ax)
        rgb = np.zeros((n, n, 4)); rgb[m] = (*matplotlib.colors.to_rgb(LJUB), 0.55); ax.imshow(rgb)
        for c in find_contours(ref.astype(float), 0.5):
            ax.plot(c[:, 1], c[:, 0], color=PLAVA, lw=3)
        ax.set_title(t, fontsize=25, pad=10)
        ax.text(n / 2, n - 88, f"Dice = {br(d)}", ha="center", va="top", fontsize=25, color=ZUTA)
        ax.text(n / 2, n - 42, f"HD = {br(h,1)} mm    HD95 = {br(h95,1)} mm", ha="center", va="top", fontsize=21, color=CRVENA)
        ax.set_xlim(20, n - 20); ax.set_ylim(n + 10, 55)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.91, bottom=0.01, wspace=0.05)
    sacuvaj(fig, "hd95")


# ---------------------------------------------------------------- uparivanje
def uparivanje():
    ref = np.array([[2.1, 4.6], [5.4, 2.2], [8.0, 5.2]])
    det = np.array([[2.45, 4.85, .95], [1.75, 4.15, .81], [5.75, 2.0, .88], [3.9, 6.4, .74], [7.2, 1.2, .62]])
    tol = 0.85
    uzeto, ishod = set(), []
    for x, y, s in sorted(det.tolist(), key=lambda d: -d[2]):           # od najsigurnije
        d = np.hypot(ref[:, 0] - x, ref[:, 1] - y); d[list(uzeto)] = np.inf
        j = int(d.argmin())
        if d[j] <= tol:
            uzeto.add(j); ishod.append((x, y, s, "TP"))
        else:
            ishod.append((x, y, s, "FP"))
    tp = sum(o[3] == "TP" for o in ishod); fp = len(ishod) - tp; fn = len(ref) - tp
    print("uparivanje: TP", tp, "FP", fp, "FN", fn)
    fig, ax = plt.subplots(figsize=(10.4, 7.4)); bez_osa(ax)
    ax.add_patch(Rectangle((0, 0), 10, 7.3, fc="#4a4a4a", ec=MREZA, lw=1.5))
    for j, (x, y) in enumerate(ref):
        ax.add_patch(Circle((x, y), tol, fc="none", ec=PLAVA, ls="--", lw=2.5))
        ax.plot(x, y, "+", color=PLAVA, ms=20, mew=4)
        if j not in uzeto:
            ax.text(x, y - tol - 0.15, "FN", color=ROZE, ha="center", va="top", fontsize=28)
    for x, y, s, o in ishod:
        c = ZEL if o == "TP" else NAR
        ax.plot(x, y, "o", color=c, ms=15)
        dupl = o == "FP" and np.hypot(ref[:, 0] - x, ref[:, 1] - y).min() <= tol
        lev = x < 2
        ax.text(x + (-0.25 if lev else 0.55 if o == "TP" else 0.25), y + (0.3 if o == "TP" else 0.12), f"{o}  {br(s)}" + (L("\nduplikat", "\nduplicate") if dupl else ""),
                color=c, fontsize=23, ha="right" if lev else "left", va="top" if lev else "bottom", linespacing=1.1)
    ax.set_xlim(-0.1, 10.1); ax.set_ylim(-0.1, 7.4); ax.set_aspect("equal")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    sacuvaj(fig, "uparivanje")


# ---------------------------------------------------------------- FROC
def froc():
    rng = np.random.default_rng(3)
    n_poz, n_neg, n_lez = 60, 140, 90                                  # slike sa nalazom, bez nalaza, lezije
    s_lez = np.where(rng.random(n_lez) < 0.93, rng.beta(5, 2.2, n_lez), -1.0)   # 7% lezija nema nijednu detekciju
    s_fp = rng.beta(1.6, 4.5, rng.poisson(4.2 * (n_poz + n_neg)))
    t = np.r_[np.linspace(1, 0, 600)]
    sens = np.array([(s_lez >= v).mean() for v in t])
    fps = np.array([(s_fp >= v).sum() for v in t]) / (n_poz + n_neg)
    fig, ax = plt.subplots(figsize=(10.4, 7.4))
    ax.grid(color=MREZA, lw=1); ax.set_axisbelow(True)
    ax.plot(fps, sens, color=TEAL, lw=4)
    for f in (0.5, 1.0):
        i = np.searchsorted(fps, f, side="right") - 1
        print(f"FROC: FP/sliku {f}: osetljivost {sens[i]:.3f}, prag {t[i]:.2f}")
        ax.plot([f, f], [0, sens[i]], color=NAR, ls="--", lw=2); ax.plot([0, f], [sens[i]] * 2, color=NAR, ls="--", lw=2)
        ax.plot(f, sens[i], "o", color=NAR, ms=14)
        ax.annotate(br(sens[i]), (f, sens[i]), xytext=(12, -32), textcoords="offset points", color=NAR, fontsize=25)
    ax.set_xlim(0, 3); ax.set_ylim(0, 1.02); decimale(ax, 1, 1)
    ax.set_xlabel(L("lažno pozitivnih po slici (sve slike u imeniocu)", "false positives per image (all images in the denominator)"))
    ax.set_ylabel(L("osetljivost po leziji", "lesion-level sensitivity"))
    fig.subplots_adjust(left=0.12, right=0.97, top=0.97, bottom=0.13)
    sacuvaj(fig, "froc")


# ---------------------------------------------------------------- PSNR/SSIM
def psnr(a, b, opseg):
    return 10 * np.log10(opseg ** 2 / np.mean((a - b) ** 2))


def psnr_ssim():
    ct = np.load(os.path.join(OVDE, "podaci", "ct-glava-hu.npy")).astype(float)
    lo, hi = 0.0, 80.0                                                  # moždani prozor, HU
    n = ct.shape[0]; y, x = np.mgrid[:n, :ct.shape[1]]
    s = n / 512
    cy, cx, r = LEZ[0] * s, LEZ[1] * s, 13 * s
    osnova = np.clip(ct, lo, hi)
    maska = ndi.gaussian_filter((np.hypot(y - cy, x - cx) < r).astype(float), 1.2 * s)
    ref = np.clip(osnova + 22 * maska, lo, hi)
    brisano = osnova                                                    # lezija izbrisana, sve ostalo savršeno
    mse = np.mean((ref - brisano) ** 2)
    rng = np.random.default_rng(0)
    sum_ = rng.normal(0, 1, ref.shape); sum_ *= np.sqrt(mse / np.mean(sum_ ** 2)); sum_ = ref + sum_
    op = hi - lo
    paneli = [(ref, L("referenca", "reference")), (sum_, L("blag šum", "mild noise")), (brisano, L("izbrisana lezija", "lesion erased"))]
    fig, axs = plt.subplots(2, 3, figsize=(16, 9.6), gridspec_kw={"hspace": 0.04, "wspace": 0.03, "height_ratios": [1, 1]})
    y0, y1, x0, x1 = [int(v * s) for v in ISECAK]
    for k, (im, t) in enumerate(paneli):
        a, b = axs[0, k], axs[1, k]
        bez_osa(a); bez_osa(b)
        a.imshow(im[y0:y1, x0:x1], cmap="gray", vmin=lo, vmax=hi, aspect="auto")
        if k:
            p, q = psnr(ref, im, op), structural_similarity(ref, im, data_range=op)
            print(f"PSNR/SSIM {t}: {p:.2f} dB, SSIM {q:.4f}")
            t += f"\nPSNR {br(p,1)} dB · SSIM {br(q,3)}"
            m = 12
            b.imshow((ref - im)[y0:y1, x0:x1], cmap="gray", vmin=-m, vmax=m, aspect="auto")
        else:
            t += "\n"
            b.text(0.98, 0.5, L("slika razlike\n(referenca − izlaz) →", "difference image\n(reference − output) →"), transform=b.transAxes, ha="right", va="center", fontsize=25, color=SIVA)
        a.set_title(t, fontsize=25, pad=10, linespacing=1.35)
        if k == 0:
            a.add_patch(Circle((cx - x0, cy - y0), r * 1.7, fc="none", ec=NAR, lw=3))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.01)
    sacuvaj(fig, "psnr-ssim")


LEZ = (200, 190)               # položaj lezije (red, kolona) na mreži 512 x 512
ISECAK = (60, 400, 60, 450)    # prikazani isečak


# ---------------------------------------------------------------- Bland–Altman
def bland_altman():
    rng = np.random.default_rng(12)
    n = 40
    ist = np.sort(rng.uniform(5, 60, n))
    ref = ist + rng.normal(0, 0.8, n)
    mod = ist * 0.90 + 0.6 + rng.normal(0, 2.0, n)
    d = mod - ref; m = (mod + ref) / 2
    bias, s = d.mean(), d.std(ddof=1); lo, hi = bias - 1.96 * s, bias + 1.96 * s
    r = np.corrcoef(ref, mod)[0, 1]
    print(f"Bland–Altman: r={r:.3f} bias={bias:.2f} SD={s:.2f} LoA [{lo:.2f}, {hi:.2f}] MAE={np.abs(d).mean():.2f}")
    fig, (a, b) = plt.subplots(1, 2, figsize=(16, 6.4))
    a.plot([0, 65], [0, 65], color=SIVA, ls="--", lw=2); a.plot(ref, mod, "o", color=TEAL, ms=9)
    a.set_xlim(0, 65); a.set_ylim(0, 65)
    a.text(4, 57, f"r = {br(r)}", fontsize=30, color=ZUTA)
    a.set_xlabel(L("referenca [ml]", "reference [ml]")); a.set_ylabel(L("model [ml]", "model [ml]"))
    a.set_title(L("korelacija: izgleda odlično", "correlation: looks excellent"), fontsize=25, pad=12)
    b.axhline(0, color=SIVA, lw=1.5); b.plot(m, d, "o", color=TEAL, ms=9)
    b.axhline(bias, color=CRVENA, lw=3)
    for v in (lo, hi):
        b.axhline(v, color=NAR, lw=2.5, ls="--")
    b.set_xlim(0, 86); b.set_ylim(-13, 7); b.set_xticks(range(0, 61, 20))
    for v, c, t in [(bias, CRVENA, L("pristrasnost", "bias")), (lo, NAR, "−1,96 SD" if JEZIK == "sr" else "−1.96 SD"), (hi, NAR, "+1,96 SD" if JEZIK == "sr" else "+1.96 SD")]:
        b.text(64, v + 0.35, f"{t}\n", color=c, fontsize=20, va="bottom", linespacing=0.2)
        b.text(64, v - 0.35, br(v, 1), color=c, fontsize=22, va="top")
    b.set_xlabel(L("srednja vrednost dva merenja [ml]", "mean of the two measurements [ml]"))
    b.set_ylabel(L("model − referenca [ml]", "model − reference [ml]"))
    b.set_yticks([-12, -8, -4, 0, 4]); b.yaxis.set_major_formatter(lambda v, _: br(v, 0))
    b.set_title(L("Bland–Altman: vidi se sistematska greška", "Bland–Altman: the systematic error shows"), fontsize=25, pad=12)
    fig.subplots_adjust(left=0.06, right=0.99, top=0.89, bottom=0.14, wspace=0.2)
    sacuvaj(fig, "bland-altman")


# ---------------------------------------------------------------- referenca nije istina
def referenca():
    rng = np.random.default_rng(7)
    n = 40
    tezina = rng.normal(0, 0.06, n)                       # isti slučaj je težak za sve
    def niz(sr, sd):
        return np.clip(sr + tezina + rng.normal(0, sd, n), 0.45, 0.97)
    redovi = [(L("čitač B prema čitaču A", "reader B vs reader A"), niz(0.80, 0.04), SIVA),
              (L("model 1 prema čitaču A", "model 1 vs reader A"), niz(0.81, 0.04), PLAVA),
              (L("model 2 prema čitaču A", "model 2 vs reader A"), niz(0.83, 0.04), TEAL)]
    for t, v, _ in redovi:
        print("referenca:", t, "prosek", v.mean().round(3), "p10-p90", np.percentile(v, [10, 90]).round(2))
    ljudi = redovi[0][1]
    lo, hi = np.percentile(ljudi, [10, 90])
    fig, ax = plt.subplots(figsize=(16, 6.2))
    ax.axvspan(lo, hi, color=SIVA, alpha=0.16, lw=0)
    ax.text((lo + hi) / 2, 3.05, L("rasipanje slaganja dva čitača (10.–90. percentil)", "spread of agreement between two readers (10th–90th percentile)"),
            ha="center", va="bottom", color=SIVA, fontsize=20)
    for i, (t, v, c) in enumerate(redovi):
        y = 2 - i
        ax.scatter(v, y + rng.uniform(-0.16, 0.16, n), s=46, color=c, alpha=0.75, lw=0)
        m = v.mean()
        ax.plot([m, m], [y - 0.3, y + 0.3], color=ZUTA, lw=3.2)
        ax.text(m, y + 0.36, br(m, 2), ha="center", va="bottom", color=ZUTA, fontsize=22)
        ax.text(0.445, y, t, ha="right", va="center", fontsize=22, color=c)
    ax.set_xlim(0.45, 1.0); ax.set_ylim(-0.6, 3.5)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    decimale(ax, x=1)
    ax.set_xlabel(L("Dice po pacijentu (n = 40)", "Dice per patient (n = 40)"))
    ax.set_title(L("Dva modela i dva čitača, isti pacijenti",
                   "Two models and two readers, the same patients"), fontsize=25, pad=14)
    fig.subplots_adjust(left=0.27, right=0.98, top=0.88, bottom=0.15)
    sacuvaj(fig, "referenca")


if __name__ == "__main__":
    for JEZIK in ("sr", "en"):
        for f in (macro_f1, prazne_maske, hd95, uparivanje, froc, psnr_ssim, bland_altman, referenca):
            f()
