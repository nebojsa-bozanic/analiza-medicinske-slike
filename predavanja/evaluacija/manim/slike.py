"""Statične slike za predavanje „Procena učinka ML modela“ (isti stil kao animacije).

Pokretanje (iz ovog foldera), npr.:
    manim -s -qh -r 1920,720 slike.py VrsteUcenja
Spisak scena i rezolucija je u render_slike.sh.
"""
import numpy as np
from math import erf, sqrt
from stil import *

RNG = np.random.default_rng(42)


def uklopi(scene, sirina=13.4):
    """Smanji sve na sceni ako ne staje u kadar (širina kadra je 14,2, visina zavisi od rezolucije)."""
    g = Group(*scene.mobjects)
    if g.width > sirina:
        g.scale_to_fit_width(sirina)
    h = config.frame_height - 0.4
    if g.height > h:
        g.scale_to_fit_height(h)
    g.move_to(ORIGIN)


def oblak(n, centar, s, rng=RNG):
    return rng.normal(centar, s, (n, 2))


def tacke(xy, color, r=0.07, fill=1.0, prazne=False):
    g = VGroup()
    for x, y in xy:
        if prazne:
            g.add(Circle(radius=r, color=BELA, stroke_width=2).move_to([x, y, 0]))
        else:
            g.add(Dot([x, y, 0], radius=r, color=color, fill_opacity=fill))
    return g


def panel_naslov(s, mob, color=BELA, size=34):
    return Txt(s, color, size).next_to(mob, UP, buff=0.3)


# podaci za 2D primere klasifikacije
POS = oblak(22, [-0.9, 0.35], 0.45)
NEG = oblak(22, [0.9, -0.35], 0.45)


def granica(fn=lambda y: 0.35 * y, y0=-1.6, y1=1.6, color=BELA):
    pts = [[fn(y), y, 0] for y in np.linspace(y0, y1, 60)]
    return DashedVMobject(VMobject(stroke_color=color, stroke_width=3).set_points_smoothly(pts), num_dashes=22)


class VrsteUcenja(Scene):
    def construct(self):
        # nadgledano
        a = VGroup(tacke(POS, POZITIVNI), tacke(NEG, NEGATIVNI), granica())
        # nenadgledano
        b_pts = VGroup(tacke(POS, None, prazne=True), tacke(NEG, None, prazne=True))
        b = VGroup(b_pts,
                   DashedVMobject(Ellipse(2.0, 2.4, color=TEAL, stroke_width=3).move_to([-0.9, 0.35, 0]), num_dashes=30),
                   DashedVMobject(Ellipse(2.0, 2.4, color=LJUBICASTA, stroke_width=3).move_to([0.9, -0.35, 0]), num_dashes=30))
        # polunadgledano
        c = VGroup(tacke(POS[4:], None, prazne=True), tacke(NEG[4:], None, prazne=True),
                   tacke(POS[:4], POZITIVNI, r=0.09), tacke(NEG[:4], NEGATIVNI, r=0.09), granica())
        grp = VGroup(a, b, c).arrange(RIGHT, buff=1.4).shift(DOWN * 0.3)
        self.add(grp,
                 panel_naslov("nadgledano", a), panel_naslov("nenadgledano", b), panel_naslov("polunadgledano", c))
        uklopi(self)


class VrsteRegresije(Scene):
    def construct(self):
        def mala_osa():
            return osa([0, 1, 1], [0, 1, 1], 2.6, 2.0, tips=True)

        rng = np.random.default_rng(1)
        xs = np.sort(rng.uniform(0.05, 0.95, 14))
        paneli = []
        # linearna
        ax = mala_osa(); ys = 0.2 + 0.6 * xs + rng.normal(0, 0.06, xs.size)
        paneli.append(VGroup(ax, *[Dot(ax.c2p(x, y), radius=0.05, color=PLAVA) for x, y in zip(xs, ys)],
                             ax.plot(lambda x: 0.2 + 0.6 * x, x_range=[0, 1], color=TEAL, stroke_width=4)))
        # logistička
        ax = mala_osa(); yb = (xs > 0.5).astype(float) * 0.9 + 0.05
        paneli.append(VGroup(ax, *[Dot(ax.c2p(x, y), radius=0.05, color=PLAVA) for x, y in zip(xs, yb)],
                             ax.plot(lambda x: 0.05 + 0.9 / (1 + np.exp(-14 * (x - 0.5))), x_range=[0, 1], color=TEAL, stroke_width=4)))
        # polinomijalna
        ax = mala_osa(); yp = 0.1 + 0.85 * xs ** 2.6 + rng.normal(0, 0.04, xs.size)
        paneli.append(VGroup(ax, *[Dot(ax.c2p(x, np.clip(y, 0, 1)), radius=0.05, color=PLAVA) for x, y in zip(xs, yp)],
                             ax.plot(lambda x: 0.1 + 0.85 * x ** 2.6, x_range=[0, 1], color=TEAL, stroke_width=4)))
        # vremenska serija
        ax = mala_osa(); tt = np.linspace(0.02, 0.98, 30)
        yt = 0.3 + 0.4 * tt + 0.15 * np.sin(20 * tt) + rng.normal(0, 0.03, tt.size)
        serija = VMobject(stroke_color=TEAL, stroke_width=3).set_points_as_corners([ax.c2p(x, y) for x, y in zip(tt, yt)])
        paneli.append(VGroup(ax, serija, Dot(ax.c2p(tt[-1], yt[-1]), radius=0.07, color=NARANDZASTA)))
        g = VGroup(*paneli).arrange(RIGHT, buff=0.8)
        imena = ["linearna", "logistička", "polinomijalna", "vremenska serija"]
        self.add(g, *[Txt(n, BELA, 30).next_to(p, DOWN, buff=0.3) for n, p in zip(imena, paneli)])
        uklopi(self)


class DiskriminativniGenerativni(Scene):
    def construct(self):
        a = VGroup(tacke(POS, POZITIVNI), tacke(NEG, NEGATIVNI), granica())
        b = VGroup(
            Ellipse(2.4, 2.8, stroke_width=0, fill_color=POZITIVNI, fill_opacity=0.25).move_to([-0.9, 0.35, 0]),
            Ellipse(1.4, 1.7, stroke_width=0, fill_color=POZITIVNI, fill_opacity=0.25).move_to([-0.9, 0.35, 0]),
            Ellipse(2.4, 2.8, stroke_width=0, fill_color=NEGATIVNI, fill_opacity=0.2).move_to([0.9, -0.35, 0]),
            Ellipse(1.4, 1.7, stroke_width=0, fill_color=NEGATIVNI, fill_opacity=0.2).move_to([0.9, -0.35, 0]),
            tacke(POS, POZITIVNI), tacke(NEG, NEGATIVNI))
        g = VGroup(a, b).arrange(RIGHT, buff=2.5).shift(DOWN * 0.2)
        self.add(g,
                 panel_naslov("diskriminativni", a), panel_naslov("generativni", b),
                 T(r"p({\color{plava}y} \mid {\color{roze}x})", BELA, 40).next_to(a, DOWN, buff=0.35),
                 T(r"p({\color{roze}x} \mid {\color{plava}y})", BELA, 40).next_to(b, DOWN, buff=0.35))
        uklopi(self)


class Pristrasnost(Scene):
    def construct(self):
        rng = np.random.default_rng(7)
        P = oblak(40, [-0.9, 0.35], 0.5, rng); N = oblak(40, [0.9, -0.35], 0.5, rng)
        a = VGroup(tacke(P, POZITIVNI), tacke(N, NEGATIVNI))
        keep_p = P[P[:, 1] > 0.3]   # imamo samo deo populacije
        keep_n = N[N[:, 0] > 0.6]
        b = VGroup(tacke(keep_p, POZITIVNI), tacke(keep_n, NEGATIVNI),
                   DashedVMobject(SurroundingRectangle(a, color=MREZA, stroke_width=2, buff=0.2), num_dashes=40).set_opacity(0))
        g = VGroup(a, b).arrange(RIGHT, buff=2.5)
        b.move_to(a.get_center() + RIGHT * (a.width + 2.5))
        self.add(a, VGroup(tacke(keep_p, POZITIVNI), tacke(keep_n, NEGATIVNI)).shift(RIGHT * (a.width + 2.5)))
        self.add(panel_naslov("populacija", a), Txt("podaci koje imamo", BELA, 34).next_to(a, UP, buff=0.3).shift(RIGHT * (a.width + 2.5)))
        VGroup(*self.mobjects).move_to(ORIGIN)
        uklopi(self)


class PodelaTreningTest(Scene):
    def construct(self):
        rng = np.random.default_rng(11)
        P = oblak(24, [-0.9, 0.35], 0.5, rng); N = oblak(24, [0.9, -0.35], 0.5, rng)
        X = np.vstack([P, N]); Y = np.array([1] * 24 + [0] * 24)

        def panel(maska_trening):
            g = VGroup()
            for (x, y), lab, tr in zip(X, Y, maska_trening):
                c = POZITIVNI if lab else NEGATIVNI
                if tr:
                    g.add(Dot([x, y, 0], radius=0.075, color=c))
                else:
                    g.add(Circle(radius=0.075, color=c, stroke_width=2.5).move_to([x, y, 0]))
            return g

        A = rng.random(48) < 0.7                                  # reprezentativna
        B = (X[:, 0] < 0.2)                                       # trening samo sa leve strane
        C = np.where(Y == 1, rng.random(48) < 0.95, rng.random(48) < 0.15)  # skoro samo pozitivni
        pa, pb, pc = panel(A), panel(B), panel(C)
        g = VGroup(pa, pb, pc).arrange(RIGHT, buff=1.4).shift(DOWN * 0.2)
        leg = VGroup(VGroup(Dot(radius=0.075, color=BELA), Txt("trening", BELA, 28)).arrange(RIGHT, buff=0.15),
                     VGroup(Circle(radius=0.075, color=BELA, stroke_width=2.5), Txt("test", BELA, 28)).arrange(RIGHT, buff=0.15)
                     ).arrange(RIGHT, buff=0.6).to_edge(DOWN, buff=0.3)
        self.add(g, leg, panel_naslov("A", pa, size=40), panel_naslov("B", pb, size=40), panel_naslov("C", pc, size=40))
        uklopi(self)


class DobarKlasifikator(Scene):
    def construct(self):
        rng = np.random.default_rng(5)
        P = oblak(22, [-0.7, 0.3], 0.55, rng); N = oblak(22, [0.7, -0.3], 0.55, rng)

        def panel(fn, color):
            return VGroup(tacke(P, POZITIVNI), tacke(N, NEGATIVNI), granica(fn, color=color))

        a = panel(lambda y: -0.9 + 0.0 * y, BELA)                                  # prejednostavno
        b = panel(lambda y: 0.3 * y, BELA)                                        # dobro
        c = panel(lambda y: 0.3 * y + 0.55 * np.sin(5 * y) * np.cos(3 * y), BELA)  # preprilagođeno
        g = VGroup(a, b, c).arrange(RIGHT, buff=1.4)
        self.add(g, panel_naslov("A", a, size=40), panel_naslov("B", b, size=40), panel_naslov("C", c, size=40))
        uklopi(self)


class MatricaTacke(Scene):
    def construct(self):
        rng = np.random.default_rng(9)
        P = oblak(18, [-0.65, 0.25], 0.6, rng); N = oblak(18, [0.65, -0.25], 0.6, rng)
        fn = lambda y: 0.3 * y
        g = VGroup()
        cnt = dict(TP=0, FN=0, FP=0, TN=0)
        for x, y in P:
            ok = x < fn(y)
            g.add(Dot([x, y, 0], radius=0.09, color=POZITIVNI))
            if not ok:
                g.add(Circle(radius=0.18, color=NARANDZASTA, stroke_width=3).move_to([x, y, 0]))
            cnt["TP" if ok else "FN"] += 1
        for x, y in N:
            ok = x >= fn(y)
            g.add(Dot([x, y, 0], radius=0.09, color=NEGATIVNI))
            if not ok:
                g.add(Circle(radius=0.18, color=NARANDZASTA, stroke_width=3).move_to([x, y, 0]))
            cnt["TN" if ok else "FP"] += 1
        g.add(granica(fn, -1.9, 1.9))
        lijevo = Txt(r"model kaže: \textbf{bolestan}", BELA, 28).move_to([-2.1, 2.1, 0])
        desno = Txt(r"model kaže: \textbf{zdrav}", BELA, 28).move_to([2.1, 2.1, 0])
        leg = VGroup(
            VGroup(Dot(radius=0.09, color=POZITIVNI), Txt("stvarno bolestan", POZITIVNI, 28)).arrange(RIGHT, buff=0.15),
            VGroup(Dot(radius=0.09, color=NEGATIVNI), Txt("stvarno zdrav", NEGATIVNI, 28)).arrange(RIGHT, buff=0.15),
            VGroup(Circle(radius=0.14, color=NARANDZASTA, stroke_width=3), Txt("greška modela", NARANDZASTA, 28)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_edge(RIGHT, buff=0.6)
        self.add(VGroup(g, lijevo, desno).shift(LEFT * 1.5), leg)
        print("BROJEVI", cnt)
        uklopi(self)


class Nebalansirane(Scene):
    def construct(self):
        rng = np.random.default_rng(2)
        xy = np.vstack([oblak(16, [-0.7, 0.2], 0.55, rng), oblak(15, [0.8, -0.2], 0.55, rng)])
        plavi = np.array([[-1.75, 0.95]])

        def panel(predikcija):
            g = VGroup(tacke(xy, NEGATIVNI, r=0.09))
            c = NEGATIVNI if predikcija else POZITIVNI
            g.add(Dot([*plavi[0], 0], radius=0.13, color=c), Circle(radius=0.24, color=c, stroke_width=3).move_to([*plavi[0], 0]))
            return g

        a, b = panel(False), panel(True)
        grp = VGroup(a, b).arrange(RIGHT, buff=2.8).shift(UP * 0.2)
        self.add(grp, panel_naslov("stvarni podaci", a), panel_naslov("predikcija modela", b),
                 T(r"\text{tačnost} = \tfrac{31}{32} = 96{,}9\%", BELA, 38).next_to(grp, DOWN, buff=0.5).shift(LEFT * 2.6),
                 T(r"\text{pronađeni bolesni} = \tfrac{0}{1} = 0\%", CRVENA, 38).next_to(grp, DOWN, buff=0.5).shift(RIGHT * 2.8))
        uklopi(self)


class Rastojanja(Scene):
    def construct(self):
        def panel():
            return osa([-1.3, 1.3, 1], [-1.3, 1.3, 1], 2.6, 2.6, tips=False)

        A, B = np.array([-0.6, -0.5]), np.array([0.7, 0.6])
        paneli = []
        # euklidsko
        ax = panel()
        paneli.append(VGroup(ax, Line(ax.c2p(*A), ax.c2p(*B), color=TEAL, stroke_width=5),
                             Dot(ax.c2p(*A), color=ROZE), Dot(ax.c2p(*B), color=PLAVA)))
        # menhetn
        ax = panel()
        paneli.append(VGroup(ax, Line(ax.c2p(*A), ax.c2p(B[0], A[1]), color=TEAL, stroke_width=5),
                             Line(ax.c2p(B[0], A[1]), ax.c2p(*B), color=TEAL, stroke_width=5),
                             Dot(ax.c2p(*A), color=ROZE), Dot(ax.c2p(*B), color=PLAVA)))
        # čebišev
        ax = panel()
        paneli.append(VGroup(ax, DashedLine(ax.c2p(*A), ax.c2p(B[0], A[1]), color=MREZA, stroke_width=3),
                             Line(ax.c2p(B[0], A[1]), ax.c2p(*B), color=TEAL, stroke_width=5),
                             Dot(ax.c2p(*A), color=ROZE), Dot(ax.c2p(*B), color=PLAVA)))
        # minkovski: jedinični krugovi
        ax = panel()
        romb = Polygon(ax.c2p(1, 0), ax.c2p(0, 1), ax.c2p(-1, 0), ax.c2p(0, -1), color=ZELENA, stroke_width=4)
        krug = Circle(radius=ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0], color=TEAL, stroke_width=4).move_to(ax.c2p(0, 0))
        kv = Square(2 * (ax.c2p(1, 0)[0] - ax.c2p(0, 0)[0]), color=NARANDZASTA, stroke_width=4).move_to(ax.c2p(0, 0))
        paneli.append(VGroup(ax, kv, krug, romb))
        mink_leg = VGroup(T(r"p{=}1", ZELENA, 26), T(r"p{=}2", TEAL, 26), T(r"p{=}\infty", NARANDZASTA, 26)).arrange(RIGHT, buff=0.25)
        # kosinusno
        ax = panel()
        ua, ub = np.array([1.1, 0.25]), np.array([0.55, 1.0])
        paneli.append(VGroup(ax, Arrow(ax.c2p(0, 0), ax.c2p(*ua), buff=0, color=ROZE, stroke_width=5),
                             Arrow(ax.c2p(0, 0), ax.c2p(*ub), buff=0, color=PLAVA, stroke_width=5),
                             Arc(radius=0.55, start_angle=np.arctan2(ua[1], ua[0]), angle=np.arctan2(ub[1], ub[0]) - np.arctan2(ua[1], ua[0]),
                                 arc_center=ax.c2p(0, 0), color=TEAL, stroke_width=4),
                             T(r"\theta", TEAL, 30).move_to(ax.c2p(0.62, 0.42))))
        g = VGroup(*paneli).arrange(RIGHT, buff=0.55)
        imena = ["euklidsko", "Menhetn", "Čebiševljevo", "Minkovskog", "kosinusno"]
        natpisi = [Txt(n, BELA, 30).next_to(p, DOWN, buff=0.3) for n, p in zip(imena, paneli)]
        self.add(g, *natpisi, mink_leg.next_to(natpisi[3], DOWN, buff=0.15))
        uklopi(self)


class PRKriva(Scene):
    def construct(self):
        mu_n, mu_p, s, prev = 0.38, 0.64, 0.12, 0.2
        Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
        ts = np.linspace(0.995, 0.005, 300)
        R = np.array([1 - Phi((t - mu_p) / s) for t in ts])
        F = np.array([1 - Phi((t - mu_n) / s) for t in ts])
        P = prev * R / (prev * R + (1 - prev) * F + 1e-12)
        ax = osa([0, 1, 0.5], [0, 1, 0.5], 5.2, 4.2, tips=False)
        grid = mreza(ax, [0.25, 0.5, 0.75, 1], [0.25, 0.5, 0.75, 1])
        kriva = VMobject(stroke_color=TEAL, stroke_width=5).set_points_smoothly([ax.c2p(r, p) for r, p in zip(R[5:], P[5:])])
        povrs = Polygon(*[ax.c2p(r, p) for r, p in zip(R[5:], P[5:])], ax.c2p(R[-1], 0), ax.c2p(R[5], 0),
                        stroke_width=0, fill_color=TEAL, fill_opacity=0.18)
        osnovica = DashedLine(ax.c2p(0, prev), ax.c2p(1, prev), color=MREZA, stroke_width=3)
        i1 = np.argmin(abs(ts - 0.75)); i2 = np.argmin(abs(ts - 0.45))
        d1 = Dot(ax.c2p(R[i1], P[i1]), color=NARANDZASTA, radius=0.09)
        d2 = Dot(ax.c2p(R[i2], P[i2]), color=NARANDZASTA, radius=0.09)
        l1 = T(r"{\color{narandzasta}t = 0{,}75}:\ P=" + f"{P[i1]:.2f}".replace(".", "{,}") + r",\ R=" + f"{R[i1]:.2f}".replace(".", "{,}"), BELA, 28).next_to(d1, DOWN, buff=0.3).align_to(ax.c2p(0.05, 0), LEFT)
        l2 = T(r"{\color{narandzasta}t = 0{,}45}:\ P=" + f"{P[i2]:.2f}".replace(".", "{,}") + r",\ R=" + f"{R[i2]:.2f}".replace(".", "{,}"), BELA, 28).next_to(d2, LEFT, buff=0.2)
        lx = T(r"\text{odziv (senzitivnost)}", ZELENA, 30).next_to(ax.x_axis, DOWN, buff=0.4)
        ly = T(r"\text{preciznost}", CRVENA, 30).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.35)
        pl = T(r"\text{prevalenca } 20\%", MREZA, 26).next_to(ax.c2p(1, prev), UL, buff=0.08).set_color("#9a9a9a")
        tk = VGroup(T("0", BELA, 24).next_to(ax.c2p(0, 0), DL, buff=0.08), T("1", BELA, 24).next_to(ax.c2p(1, 0), DOWN, buff=0.12),
                    T("1", BELA, 24).next_to(ax.c2p(0, 1), LEFT, buff=0.12))
        self.add(grid, ax, povrs, osnovica, kriva, d1, d2, l1, l2, lx, ly, pl, tk)
        VGroup(*self.mobjects).move_to(ORIGIN)
        uklopi(self)


class TokEvaluacije(Scene):
    """Dijagram: slika → model → skor → prag → predikcija → metrika ← referenca."""

    def construct(self):
        def cvor(tex, color):
            c = Circle(radius=0.55, color=color, stroke_width=5)
            return VGroup(c, T(tex, color, 46).move_to(c))

        def blok(txt, color, w=1.9):
            r = RoundedRectangle(corner_radius=0.18, width=w, height=1.1, color=color, stroke_width=5)
            return VGroup(r, Txt(txt, BELA, 36).move_to(r))

        x = cvor(r"\boldsymbol{x}", SLIKA)
        f = blok("model", MODEL)
        p = cvor(r"\hat p", TEAL)
        t = blok(r"prag $t$", PRAG, 2.1)
        yh = cvor(r"\tilde y", PREDIKCIJA)
        m = VGroup(Square(1.1, color=METRIKA, stroke_width=5)); m.add(T(r"M", METRIKA, 46).move_to(m[0]))
        y = cvor(r"\boldsymbol{y}", REFERENCA)
        red = VGroup(x, f, p, t, yh, m, y).arrange(RIGHT, buff=0.55).scale(0.95)
        strelice = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.05, color=BELA, stroke_width=3, max_tip_length_to_length_ratio=0.25)
                            for a, b in [(x, f), (f, p), (p, t), (t, yh), (yh, m)]],
                          Arrow(y.get_left(), m.get_right(), buff=0.05, color=BELA, stroke_width=3, max_tip_length_to_length_ratio=0.25))
        okvir = DashedVMobject(SurroundingRectangle(VGroup(f, p, t), color=TAMNOCRVENA, stroke_width=4, buff=0.25), num_dashes=46)
        okvir_lab = T(r"F", TAMNOCRVENA, 40).next_to(okvir, UR, buff=0.05)
        opisi = VGroup(Txt("slika", SLIKA, 26).next_to(x, DOWN, buff=0.25),
                       Txt("skor", TEAL, 26).next_to(p, DOWN, buff=0.25),
                       Txt("predikcija", PREDIKCIJA, 26).next_to(yh, DOWN, buff=0.25),
                       Txt("metrika", METRIKA, 26).next_to(m, DOWN, buff=0.25),
                       Txt("referenca", REFERENCA, 26).next_to(y, DOWN, buff=0.25))
        self.add(okvir, okvir_lab, red, strelice, opisi)
        VGroup(*self.mobjects).move_to(ORIGIN)
        uklopi(self)
