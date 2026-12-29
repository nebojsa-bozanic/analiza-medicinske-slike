"""Slike i animacije za predavanje M2-2 „Registracija slika i oblik“.

Pokretanje iz ovog foldera: bash render_registracija.sh
CT presek glave je iz test podataka biblioteke pydicom; „MR“ slika je sintetička
(nemonotono preslikavanje intenziteta CT-a), polja deformacije i oblici su sintetički.
"""
import numpy as np
from scipy import ndimage
from stil import *
from nastanak import u_sliku, kriva, normalizuj, strelica, zap, prozor, ct_glava, TAMNO, SIVA

RNG = np.random.default_rng(5)


def ose(x_range, y_range, xl, yl):
    ax = Axes(x_range=x_range, y_range=y_range, x_length=xl, y_length=yl,
              axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False})
    return ax


def lazni_mr(hu):
    """Sintetička „MR“ slika: isto telo, drugačije (nemonotono) preslikavanje tkiva u intenzitet."""
    t = np.clip((hu + 1000) / 2200, 0, 1)
    mr = 0.15 + 0.85 * np.exp(-((hu - 20) / 60) ** 2)          # meko tkivo svetlo
    mr = np.where(hu > 300, 0.12, mr)                            # kost tamna
    mr = np.where(hu < -300, 0.0, mr)                            # vazduh crn
    return ndimage.gaussian_filter(mr, 0.8) * (0.9 + 0.1 * t)


def zajednicki_hist(a, b, bins=48):
    m = (a > 0.02) | (b > 0.02)
    H, _, _ = np.histogram2d(a[m], b[m], bins=bins, range=[[0, 1], [0, 1]])
    return H


def mi(a, b, bins=48):
    H = zajednicki_hist(a, b, bins)
    p = H / H.sum()
    px, py = p.sum(1, keepdims=True), p.sum(0, keepdims=True)
    nz = p > 0
    return float((p[nz] * np.log(p[nz] / (px @ py)[nz])).sum())


def hist_slika(H):
    return np.log1p(H) / np.log1p(H).max()


# ---------------------------------------------------------------------------
# Mere sličnosti: SSD i uzajamna informacija
# ---------------------------------------------------------------------------
class MereSlicnosti(Scene):
    def construct(self):
        hu = ct_glava()[::2, ::2]
        R = prozor(hu, 40, 400)
        M = normalizuj(lazni_mr(hu))
        Ms = ndimage.shift(M, (0, 7), order=1)
        ssd = lambda a, b: float(np.mean((a - b) ** 2))
        h = 2.5
        slike = Group(u_sliku(R, h), u_sliku(M, h)).arrange(DOWN, buff=0.55).to_edge(LEFT, buff=0.6).shift(UP * 0.55)
        ok = VGroup(*[SurroundingRectangle(s, buff=0, color=MREZA, stroke_width=2) for s in slike])
        ls = VGroup(Txt("CT", ROZE, 26).next_to(slike[0], UP, buff=0.1),
                    Txt(L(r"„MR“ (sintetički)", r"``MR'' (synthetic)"), PLAVA, 26).next_to(slike[1], UP, buff=0.1))
        Ha, Hs = hist_slika(zajednicki_hist(R, M)), hist_slika(zajednicki_hist(R, Ms))
        hh = 3.2
        hist = Group(u_sliku(Ha[::-1].T[::-1].T, hh), u_sliku(Hs[::-1].T[::-1].T, hh)).arrange(RIGHT, buff=1.0).shift(RIGHT * 1.3 + UP * 0.75)
        for im in hist:
            im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        okh = VGroup(*[SurroundingRectangle(s, buff=0, color=MREZA, stroke_width=2) for s in hist])
        nh = VGroup(Txt(L("poravnato", "aligned"), ZELENA, 28).next_to(hist[0], UP, buff=0.2),
                    Txt(L("pomereno 7 piksela", "shifted by 7 pixels"), CRVENA, 28).next_to(hist[1], UP, buff=0.2))
        ax = VGroup()
        for im in hist:
            ax.add(Txt(L("CT intenzitet", "CT intensity"), ROZE, 20).next_to(im, DOWN, buff=0.1))
            ax.add(Txt(L("„MR“ intenzitet", "``MR'' intensity"), PLAVA, 20).rotate(PI / 2).next_to(im, LEFT, buff=0.1))
        vr = VGroup(
            Txt(rf"SSD = {zap(ssd(R, M), 3)}\quad MI = {zap(mi(R, M), 2)}", ZELENA, 26).next_to(hist[0], DOWN, buff=0.55),
            Txt(rf"SSD = {zap(ssd(R, Ms), 3)}\quad MI = {zap(mi(R, Ms), 2)}", CRVENA, 26).next_to(hist[1], DOWN, buff=0.55),
        )
        poruka = Txt(L(r"SSD je čak manji za pomerenu sliku, jer se intenziteti CT-a i MR-a ne poklapaju;\\zajednički histogram je oštar samo kad su slike poravnate, i to meri uzajamna informacija (MI)",
                       r"SSD is even lower for the shifted image, because CT and MR intensities do not match;\\the joint histogram is sharp only when the images are aligned, and mutual information (MI) measures that"), BELA, 22).to_edge(DOWN, buff=0.25)
        if poruka.width > 13.6:
            poruka.scale_to_fit_width(13.6)
        self.add(slike, ok, ls, hist, okh, nh, ax, vr, poruka)


# ---------------------------------------------------------------------------
# Pejzaž cene i multiveličinska optimizacija
# ---------------------------------------------------------------------------
POMERAJ = 18
POMERAJI = np.arange(-40, 61, 1)


def krive_cene():
    img = prozor(ct_glava(), 40, 400)
    g = ndimage.gaussian_gradient_magnitude(img, 1.0)
    A0 = ndimage.shift(g, (0, POMERAJ), order=1)
    out = []
    for lvl in [3, 2, 1, 0]:
        s = 0.8 * 2 ** lvl
        R = ndimage.gaussian_filter(g, s) if lvl else g
        A = ndimage.gaussian_filter(A0, s) if lvl else A0
        c = []
        for t in POMERAJI:
            B = ndimage.shift(A, (0, -t), order=1)
            c.append(np.mean((B[40:-40, 40:-40] - R[40:-40, 40:-40]) ** 2))
        c = np.array(c)
        out.append((lvl, (c - c.min()) / (c.max() - c.min())))
    return out


def spust(c, start):
    """Spuštanje po diskretnoj krivoj do najbližeg lokalnog minimuma."""
    i = int(np.argmin(np.abs(POMERAJI - start)))
    put = [i]
    while True:
        lev = c[i - 1] if i > 0 else np.inf
        des = c[i + 1] if i < len(c) - 1 else np.inf
        if min(lev, des) >= c[i]:
            break
        i = i - 1 if lev < des else i + 1
        put.append(i)
    return put


class PejzazCene(Scene):
    """Spuštanje sa istog početka: na finom nivou zaglavi se u lokalnom minimumu, od grubog ka finom stiže do rešenja."""

    def construct(self):
        krive = krive_cene()
        naslov = Txt(L("Pejzaž cene i optimizacija od grubog ka finom", "The cost landscape and coarse-to-fine optimisation"), BELA, 38).to_edge(UP, buff=0.3)
        ax = ose([-40, 60, 10], [0, 1.05, 0.5], 10.5, 4.6).shift(DOWN * 0.3)
        xl = Txt(L(r"pomeraj $t_x$ [piksel]", r"shift $t_x$ [pixels]"), BELA, 26).next_to(ax, DOWN, buff=0.55)
        oz = VGroup(*[T(str(v), SIVA, 24).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in [-40, -20, 0, 20, 40, 60]])
        yl = Txt(L(r"cena (SSD)", r"cost (SSD)"), BELA, 26).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        resenje = DashedLine(ax.c2p(POMERAJ, 0), ax.c2p(POMERAJ, 1.05), color=ZELENA, stroke_width=2)
        rl = Txt(L(r"tačan pomeraj", r"true shift"), ZELENA, 22).next_to(ax.c2p(POMERAJ, 1.05), UP, buff=0.05)
        boje = {3: TEAL, 2: PLAVA, 1: LJUBICASTA, 0: NARANDZASTA}
        start = -12
        self.play(FadeIn(naslov), Create(ax), FadeIn(xl, oz, yl, resenje, rl))
        # 1) samo fini nivo
        fini = dict(krive)[0]
        k0 = kriva(ax, POMERAJI, fini, boje[0], 4)
        l0 = Txt(L("puna rezolucija (nivo 0)", "full resolution (level 0)"), boje[0], 26).to_corner(UR, buff=0.5).shift(DOWN * 0.8)
        self.play(Create(k0), FadeIn(l0), run_time=1.5)
        tacka = Dot(ax.c2p(start, fini[np.argmin(np.abs(POMERAJI - start))]), color=ZUTA, radius=0.1)
        self.play(FadeIn(tacka))
        for i in spust(fini, start)[1:]:
            self.play(tacka.animate.move_to(ax.c2p(POMERAJI[i], fini[i])), run_time=0.12, rate_func=linear)
        zag = Txt(L("zaglavljeno u lokalnom minimumu", "stuck in a local minimum"), CRVENA, 26).next_to(tacka, UP, buff=0.25)
        self.play(FadeIn(zag))
        self.wait(1.2)
        self.play(FadeOut(zag), FadeOut(tacka), k0.animate.set_stroke(opacity=0.25), l0.animate.set_opacity(0.4))
        # 2) od grubog ka finom
        poz = start
        legenda = VGroup()
        for lvl, c in krive:
            k = kriva(ax, POMERAJI, c, boje[lvl], 4)
            lab = Txt(L(f"nivo {lvl}", f"level {lvl}"), boje[lvl], 24)
            legenda.add(lab)
            lab.next_to(l0, DOWN, buff=0.15 + 0.38 * (len(legenda) - 1)).align_to(l0, LEFT)
            self.play(Create(k), FadeIn(lab), run_time=0.9)
            t = Dot(ax.c2p(poz, c[np.argmin(np.abs(POMERAJI - poz))]), color=ZUTA, radius=0.1)
            self.add(t)
            put = spust(c, poz)
            for i in put[1:]:
                self.play(t.animate.move_to(ax.c2p(POMERAJI[i], c[i])), run_time=0.08, rate_func=linear)
            poz = POMERAJI[put[-1]]
            self.wait(0.4)
            self.play(k.animate.set_stroke(opacity=0.35), FadeOut(t), run_time=0.4)
        konac = Dot(ax.c2p(poz, 0), color=ZELENA, radius=0.12)
        poruka = Txt(L(rf"od grubog ka finom: $t_x = {poz}$ piksela", rf"coarse to fine: $t_x = {poz}$ pixels"), ZELENA, 30).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(konac), FadeIn(poruka))
        self.wait(2.5)


# ---------------------------------------------------------------------------
# Polje deformacije, Jakobijan i preklapanje
# ---------------------------------------------------------------------------
def polje(n, amp, sig=7.0):
    y, x = np.mgrid[0:n, 0:n].astype(float)
    c = n / 2
    r2 = ((x - c) ** 2 + (y - c) ** 2) / (2 * sig ** 2)
    g = np.exp(-r2)
    ux = amp * g * (-(y - c)) / sig      # vrtlog oko centra
    uy = amp * g * (x - c) / sig
    ux += 0.6 * amp * g                  # i potisak udesno
    return ux, uy


def jakobijan(ux, uy):
    dux_dy, dux_dx = np.gradient(ux)
    duy_dy, duy_dx = np.gradient(uy)
    return (1 + dux_dx) * (1 + duy_dy) - dux_dy * duy_dx


class Jakobijan(Scene):
    def construct(self):
        n = 41
        kol = Group()
        for amp, naslov, boja in [(4.0, L("glatko polje", "smooth field"), ZELENA), (15.0, L("preveliko polje: preklapanje", "too large a field: folding"), CRVENA)]:
            ux, uy = polje(n, amp)
            J = jakobijan(ux, uy)
            s = 3.4 / (n - 1)
            org = np.array([-(n - 1) * s / 2, -(n - 1) * s / 2, 0])
            mreza_ = VGroup()
            for i in range(0, n, 2):
                pts_h = [org + np.array([(j + ux[i, j]) * s, (i + uy[i, j]) * s, 0]) for j in range(n)]
                pts_v = [org + np.array([(i + ux[j, i]) * s, (j + uy[j, i]) * s, 0]) for j in range(n)]
                mreza_.add(VMobject(stroke_color=BELA, stroke_width=1.5).set_points_as_corners(pts_h))
                mreza_.add(VMobject(stroke_color=BELA, stroke_width=1.5).set_points_as_corners(pts_v))
            # mapa det J: zeleno > 0, crveno < 0
            rgb = np.zeros((n, n, 3))
            pos = np.clip(J, 0, 2) / 2
            rgb[..., 0] = np.where(J < 0, 0.98, 0.25 + 0.0 * pos)
            rgb[..., 1] = np.where(J < 0, 0.50, 0.25 + 0.6 * pos)
            rgb[..., 2] = np.where(J < 0, 0.45, 0.25 + 0.25 * pos)
            im = ImageMobject((rgb[::-1] * 255).astype(np.uint8)).set_height(3.4)
            im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            g = Group(mreza_, im).arrange(RIGHT, buff=0.5)
            ok = SurroundingRectangle(im, buff=0, color=MREZA, stroke_width=2)
            t = Txt(naslov, boja, 28).next_to(g, UP, buff=0.3)
            jm = Txt(L(rf"min $\det J$ = {zap(J.min(), 2)}", rf"min $\det J$ = {zap(J.min(), 2)}"), boja, 24).next_to(im, DOWN, buff=0.2)
            ml = Txt(L("deformisana mreža", "deformed grid"), SIVA, 22).next_to(mreza_, DOWN, buff=0.2)
            kol.add(Group(t, g, ok, jm, ml))
        kol.arrange(RIGHT, buff=0.9).shift(UP * 0.35)
        poruka = Txt(L(r"$\det J > 0$: prostor se samo rasteže ili sabija; $\det J \le 0$: tačke se preklapaju i polje nije invertibilno",
                       r"$\det J > 0$: space is only stretched or compressed; $\det J \le 0$: points fold over and the field is not invertible"), BELA, 24).to_edge(DOWN, buff=0.3)
        if poruka.width > 13.6:
            poruka.scale_to_fit_width(13.6)
        self.add(kol, poruka)


# ---------------------------------------------------------------------------
# Statistički model oblika: srednji oblik i modovi varijacije
# ---------------------------------------------------------------------------
TH = np.linspace(0, 2 * np.pi, 64, endpoint=False)


def oblici(m=60):
    """Sintetički skup oblika nalik organu: dva prava moda varijacije + mali šum."""
    out = []
    for _ in range(m):
        a, b = RNG.normal(0, 1, 2)
        r = 1 + 0.18 * a * np.cos(2 * TH) + 0.10 * b * np.sin(3 * TH + 0.4) + 0.08 * np.cos(TH)
        r = r + RNG.normal(0, 0.012, TH.shape)
        x, y = 1.25 * r * np.cos(TH), r * np.sin(TH)
        out.append(np.concatenate([x, y]))
    return np.array(out)


def pca(X):
    mu = X.mean(0)
    U, S, Vt = np.linalg.svd(X - mu, full_matrices=False)
    lam = S ** 2 / (len(X) - 1)
    return mu, Vt, lam


def kontura(v, sc, centar, color, sw=3, op=1.0):
    k = len(v) // 2
    pts = [centar + np.array([v[i] * sc, v[k + i] * sc, 0]) for i in range(k)]
    return Polygon(*pts, stroke_color=color, stroke_width=sw, stroke_opacity=op, fill_opacity=0)


class ModoviOblika(Scene):
    def construct(self):
        X = oblici()
        mu, Vt, lam = pca(X)
        udeo = lam / lam.sum()
        naslov = Txt(L("Statistički model oblika", "Statistical shape model"), BELA, 40).to_edge(UP, buff=0.3)
        sc = 1.25
        lev_c = np.array([-4.3, 0.15, 0])
        uzorci = VGroup(*[kontura(x, sc, lev_c, SIVA, 1.5, 0.35) for x in X[:30]])
        srednji = kontura(mu, sc, lev_c, ZUTA, 4)
        ll = Txt(L(r"trening oblici (poravnati)\\i srednji oblik $\bar{\mathbf{x}}$", r"training shapes (aligned)\\and the mean shape $\bar{\mathbf{x}}$"), BELA, 26).next_to(uzorci, DOWN, buff=0.35)
        f = T(r"\mathbf{x} \approx \bar{\mathbf{x}} + \boldsymbol{\Phi}\,\mathbf{b},\qquad |b_i| \le 3\sqrt{\lambda_i}", BELA, 38).move_to([2.6, 2.3, 0])
        des_c = np.array([2.6, 0.05, 0])
        b = ValueTracker(0.0)
        mod_idx = ValueTracker(0)

        def trenutni():
            i = int(mod_idx.get_value())
            v = mu + b.get_value() * np.sqrt(lam[i]) * Vt[i]
            return kontura(v, sc, des_c, TEAL, 4)

        des = always_redraw(trenutni)
        ref = kontura(mu, sc, des_c, ZUTA, 2, 0.5)
        lab = always_redraw(lambda: T(rf"b_{int(mod_idx.get_value()) + 1} = {zap(b.get_value(), 1).replace(",", "{,}")}\,\sqrt{{\lambda_{int(mod_idx.get_value()) + 1}}}", TEAL, 34).next_to(ref, DOWN, buff=0.45))
        udeo_t = always_redraw(lambda: Txt(L("mod ", "mode ") + f"{int(mod_idx.get_value()) + 1}: " + zap(100 * udeo[int(mod_idx.get_value())], 0) + L(r"\% varijanse", r"\% of variance"), SIVA, 26).next_to(lab, DOWN, buff=0.25))
        self.play(FadeIn(naslov), LaggedStart(*[Create(u) for u in uzorci], lag_ratio=0.03, run_time=2))
        self.play(Create(srednji), FadeIn(ll))
        self.play(Write(f), FadeIn(ref), FadeIn(des), FadeIn(lab), FadeIn(udeo_t))
        for i in [0, 1]:
            mod_idx.set_value(i)
            self.play(b.animate.set_value(3), run_time=1.4)
            self.play(b.animate.set_value(-3), run_time=2.2)
            self.play(b.animate.set_value(0), run_time=1.2)
            self.wait(0.4)
        poruka = Txt(L(r"64 tačke konture opisane sa dva broja: model zna koji oblici su „dozvoljeni“", r"64 contour points described by two numbers: the model knows which shapes are ``allowed''"), BELA, 28).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(poruka))
        self.wait(2.5)
