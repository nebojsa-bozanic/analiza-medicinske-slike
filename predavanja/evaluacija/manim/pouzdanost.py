"""Animacije i slike za predavanje „Pouzdana i objašnjiva analiza medicinske slike“.

Srpska i engleska verzija:
    manim -qh pouzdanost.py SelektivnaPredikcija
    AMS_LANG=en manim -qh pouzdanost.py SelektivnaPredikcija
Spisak i kopiranje u predavanje: render_pouzdanost.sh
"""
import numpy as np
from stil import *


def zap(v, d=2):
    t = f"{v:.{d}f}"
    return t if JEZIK == "en" else t.replace(".", "{,}")


def uklopi(scene, sirina=13.4):
    g = Group(*scene.mobjects)
    if g.width > sirina:
        g.scale_to_fit_width(sirina)
    if g.height > config.frame_height - 0.4:
        g.scale_to_fit_height(config.frame_height - 0.4)
    g.move_to(ORIGIN)


class SelektivnaPredikcija(Scene):
    """Model prepušta najnesigurnije slučajeve: rizik među prihvaćenim pada kako pokrivenost opada."""

    def construct(self):
        rng = np.random.default_rng(8)
        n = 80
        u = np.sort(rng.random(n))                          # nesigurnost, rastuće
        p_err = 0.02 + 0.42 * u ** 1.6                      # verovatnoća greške raste sa nesigurnošću
        err = rng.random(n) < p_err
        # traka slučajeva
        sirina = 12.0
        xs = np.linspace(-sirina / 2, sirina / 2, n)
        y0 = 2.3
        tacke = VGroup(*[Dot([x, y0, 0], radius=0.07, color=NARANDZASTA if e else TEAL) for x, e in zip(xs, err)])
        strel = Arrow([-sirina / 2, y0 + 0.55, 0], [sirina / 2, y0 + 0.55, 0], buff=0, color="#9a9a9a", stroke_width=2, max_tip_length_to_length_ratio=0.02)
        lab = Txt(L("slučajevi poređani po nesigurnosti modela", "cases sorted by model uncertainty"), "#bdbdbd", 26).next_to(strel, UP, buff=0.1)
        leg = VGroup(VGroup(Dot(radius=0.09, color=TEAL), Txt(L("ispravno", "correct"), TEAL, 26)).arrange(RIGHT, buff=0.12),
                     VGroup(Dot(radius=0.09, color=NARANDZASTA), Txt(L("greška", "error"), NARANDZASTA, 26)).arrange(RIGHT, buff=0.12)
                     ).arrange(RIGHT, buff=0.5).next_to(tacke, DOWN, buff=0.25)

        k = ValueTracker(n)   # broj prihvaćenih slučajeva (najsigurnijih)

        def granica():
            kk = int(round(k.get_value()))
            x = xs[min(kk, n - 1)] + 0.1 if kk < n else sirina / 2 + 0.1
            return DashedLine([x, y0 - 0.45, 0], [x, y0 + 0.4, 0], color=PRAG, stroke_width=4)

        g = always_redraw(granica)

        def zasenci():
            kk = int(round(k.get_value()))
            if kk >= n:
                return VGroup()
            x = xs[kk] - 0.1
            return Rectangle(width=sirina / 2 + 0.2 - x, height=0.6, stroke_width=0, fill_color=BELA, fill_opacity=0.12).move_to([(x + sirina / 2 + 0.2) / 2, y0, 0])

        senka = always_redraw(zasenci)
        def prep_lab():
            if k.get_value() >= n - 0.5:
                return VGroup()
            gr = granica()
            t = Txt(L("prepušteno stručnjaku", "deferred to expert"), PRAG, 24)
            return t.next_to(gr, RIGHT if gr.get_center()[0] < 3 else LEFT, buff=0.15).shift(DOWN * 0.75)

        prep = always_redraw(prep_lab)

        # kriva rizik–pokrivenost
        ax = osa([0, 1, 0.5], [0, 0.25, 0.1], 5.5, 3.2, tips=False).shift(DOWN * 1.55 + LEFT * 1.6)
        grid = mreza(ax, [0.25, 0.5, 0.75, 1], [0.1, 0.2])
        lx = Txt(L("pokrivenost (udeo koji model sam odlučuje)", "coverage (fraction decided automatically)"), BELA, 24).next_to(ax.x_axis, DOWN, buff=0.35)
        ly = Txt(L("rizik", "risk"), CRVENA, 26).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.3)
        tk = VGroup(T("0", BELA, 22).next_to(ax.c2p(0, 0), DL, buff=0.06), T("1", BELA, 22).next_to(ax.c2p(1, 0), DOWN, buff=0.1),
                    T(zap(0.2, 1), BELA, 22).next_to(ax.c2p(0, 0.2), LEFT, buff=0.1))

        def tacka_krive():
            kk = max(1, int(round(k.get_value())))
            return Dot(ax.c2p(kk / n, err[:kk].mean()), radius=0.08, color=PRAG)

        pt = always_redraw(tacka_krive)
        trag = TracedPath(pt.get_center, stroke_color=TEAL, stroke_width=4)
        brojevi = always_redraw(lambda: VGroup(
            T(L(r"\text{pokrivenost} = ", r"\text{coverage} = ") + zap(max(1, round(k.get_value())) / n), BELA, 32),
            T(L(r"\text{rizik} = ", r"\text{risk} = ") + zap(err[:max(1, int(round(k.get_value())))].mean()), CRVENA, 32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(ax, RIGHT, buff=0.8).shift(UP * 0.6))

        self.play(FadeIn(tacke, lag_ratio=0.02), GrowArrow(strel), FadeIn(lab, leg), run_time=1.5)
        self.play(Create(grid), Create(ax), FadeIn(lx, ly, tk), run_time=1)
        self.add(senka, g, prep, trag, pt, brojevi)
        self.wait(0.8)
        self.play(k.animate.set_value(int(0.3 * n)), run_time=7, rate_func=linear)
        self.wait(2.5)


class Samouverenost(Scene):
    def construct(self):
        levo = VGroup(Txt(L("model kaže", "the model says"), "#bdbdbd", 30),
                      T(r"90\%", BELA, 110),
                      Txt(L("pouzdanost predikcije", "prediction confidence"), "#bdbdbd", 28)).arrange(DOWN, buff=0.2)
        rng = np.random.default_rng(3)
        tacni = np.zeros(100, bool); tacni[rng.permutation(100)[:70]] = True
        grid = VGroup(*[Dot(radius=0.13, color=ZELENA if t else NARANDZASTA) for t in tacni]).arrange_in_grid(10, 10, buff=0.16)
        desno = VGroup(Txt(L("od 100 takvih slučajeva", "among 100 such cases"), "#bdbdbd", 30), grid,
                       T(L(r"{\color{zelena}70}/100 \text{ tačno}", r"{\color{zelena}70}/100 \text{ correct}"), BELA, 44)).arrange(DOWN, buff=0.3)
        g = VGroup(levo, desno).arrange(RIGHT, buff=2.2)
        dno = Txt(L(r"model je \textbf{preterano samouveren}", r"the model is \textbf{overconfident}"), NARANDZASTA, 32).next_to(g, DOWN, buff=0.4)
        self.add(g, dno)
        uklopi(self)


class AleatornaEpistemicka(Scene):
    def construct(self):
        rng = np.random.default_rng(12)
        ax = osa([0, 10, 2], [-2.5, 2.5, 1], 10, 4.4, tips=False)
        ax.y_axis.set_opacity(0)
        f = lambda x: np.sin(0.7 * x) * 1.2
        # podaci: x u [0, 6.5]; šum veći u [2.5, 4.5]
        x = np.concatenate([rng.uniform(0, 2.5, 22), rng.uniform(2.5, 4.5, 26), rng.uniform(4.5, 6.5, 18)])
        sd = np.where((x > 2.5) & (x < 4.5), 0.55, 0.12)
        y = f(x) + rng.normal(0, sd)
        pts = VGroup(*[Dot(ax.c2p(a, b), radius=0.05, color=PLAVA) for a, b in zip(x, y)])
        # ansambl: slaže se gde ima podataka, razilazi se gde ih nema
        krive = VGroup()
        for i in range(5):
            dev = rng.normal(0, 1)
            fn = lambda t, dev=dev: f(t) + (0 if t < 6.5 else np.clip(dev * 0.28 * (t - 6.5) ** 1.2, -1.6, 1.6))
            krive.add(ax.plot(fn, x_range=[0, 10], color=TEAL, stroke_width=2.5, stroke_opacity=0.9))
        traka = ax.get_area(ax.plot(lambda t: f(t) + 0.9), x_range=[2.5, 4.5], bounded_graph=ax.plot(lambda t: f(t) - 0.9), color=ZUTA, opacity=0.18)
        nema = Rectangle(width=ax.c2p(10, 0)[0] - ax.c2p(6.5, 0)[0], height=4.4, stroke_width=0, fill_color=CRVENA, fill_opacity=0.08).move_to([(ax.c2p(6.5, 0)[0] + ax.c2p(10, 0)[0]) / 2, ax.c2p(0, 0)[1], 0])
        l1 = Txt(L(r"\textbf{aleatorna}: šum u podacima", r"\textbf{aleatoric}: noise in the data"), ZUTA, 28).next_to(ax.c2p(3.5, 2.5), UP, buff=0.05)
        l2 = Txt(L(r"\textbf{epistemička}: nema podataka", r"\textbf{epistemic}: no data"), CRVENA, 28).next_to(ax.c2p(8.25, 2.5), UP, buff=0.05)
        leg = VGroup(VGroup(Dot(radius=0.06, color=PLAVA), Txt(L("podaci", "data"), PLAVA, 26)).arrange(RIGHT, buff=0.12),
                     VGroup(Line(ORIGIN, RIGHT * 0.5, color=TEAL, stroke_width=3), Txt(L("5 modela u ansamblu", "5 ensemble models"), TEAL, 26)).arrange(RIGHT, buff=0.12)
                     ).arrange(RIGHT, buff=0.6).next_to(ax, DOWN, buff=0.3)
        self.add(nema, traka, ax, krive, pts, l1, l2, leg)
        uklopi(self)


class OODKrugovi(Scene):
    def construct(self):
        def oblak(c, color, lab, r=1.3):
            e = Ellipse(width=2 * r * 1.3, height=2 * r, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.15).move_to(c)
            return VGroup(e, Txt(lab, color, 26).next_to(e, DOWN, buff=0.2))

        idd = oblak([-3.9, 0, 0], TEAL, L(r"skener za trening", r"training scanner"))
        near = oblak([-1.3, 0, 0], ZUTA, L(r"novi skener", r"new scanner"))
        far = oblak([3.6, 0, 0], CRVENA, L(r"drugi modalitet", r"different modality"))
        ose = Arrow([-5.8, -2.6, 0], [5.8, -2.6, 0], buff=0, color="#9a9a9a", stroke_width=3)
        l = VGroup(Txt("ID", TEAL, 34).next_to(idd[0], UP, buff=0.2), Txt("near-OOD", ZUTA, 34).next_to(near[0], UP, buff=0.2),
                   Txt("far-OOD", CRVENA, 34).next_to(far[0], UP, buff=0.2))
        dno = Txt(L("udaljenost od distribucije za trening", "distance from the training distribution"), "#bdbdbd", 26).next_to(ose, DOWN, buff=0.15)
        self.add(idd, near, far, l, ose, dno)
        uklopi(self)


class VrstePomaka(Scene):
    def construct(self):
        def panel():
            return osa([0, 1, 1], [0, 1, 1], 3.4, 2.4, tips=False)

        g = lambda x, m, s: np.exp(-0.5 * ((x - m) / s) ** 2)
        # kovarijatni: P(X) se pomera
        a1 = panel()
        p1 = VGroup(a1, a1.plot(lambda x: 0.9 * g(x, 0.38, 0.12), x_range=[0, 1], color=TEAL, stroke_width=4),
                    DashedVMobject(a1.plot(lambda x: 0.9 * g(x, 0.6, 0.15), x_range=[0, 1], color=NARANDZASTA, stroke_width=4), num_dashes=30))
        # pomak prevalence: P(Y)
        a2 = panel()
        bw = 0.5
        def stub(x, h, c, dash=False):
            r = Rectangle(width=bw, height=2.4 * h, stroke_color=c, stroke_width=3, fill_color=c, fill_opacity=0 if dash else 0.6)
            r.move_to(a2.c2p(x, 0), aligned_edge=DOWN)
            return DashedVMobject(r, num_dashes=24) if dash else r
        p2 = VGroup(a2, stub(0.22, 0.85, TEAL), stub(0.38, 0.15, TEAL), stub(0.62, 0.6, NARANDZASTA, True), stub(0.78, 0.4, NARANDZASTA, True),
                    Txt(L("zdravi", "healthy"), BELA, 20).next_to(a2.c2p(0.3, 0), DOWN, buff=0.12),
                    Txt(L("bolesni", "diseased"), BELA, 20).next_to(a2.c2p(0.7, 0), DOWN, buff=0.12))
        # pomak koncepta: P(Y|X)
        a3 = panel()
        sig = lambda x, c: 1 / (1 + np.exp(-18 * (x - c)))
        p3 = VGroup(a3, a3.plot(lambda x: 0.9 * sig(x, 0.45), x_range=[0, 1], color=TEAL, stroke_width=4),
                    DashedVMobject(a3.plot(lambda x: 0.9 * sig(x, 0.68), x_range=[0, 1], color=NARANDZASTA, stroke_width=4), num_dashes=30))
        paneli = VGroup(p1, p2, p3).arrange(RIGHT, buff=1.0)
        naslovi = [(L("kovarijatni pomak", "covariate shift"), r"P(X)"), (L("pomak prevalence", "label / prior shift"), r"P(Y)"),
                   (L("pomak koncepta", "concept shift"), r"P(Y \mid X)")]
        tekst = VGroup()
        for p, (n_, f_) in zip(paneli, naslovi):
            tekst.add(VGroup(Txt(n_, BELA, 30), T(f_ + L(r"\text{ se menja}", r"\text{ changes}"), "#bdbdbd", 28)).arrange(DOWN, buff=0.1).next_to(p, UP, buff=0.3))
        leg = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.5, color=TEAL, stroke_width=4), Txt(L("trening", "training"), TEAL, 26)).arrange(RIGHT, buff=0.12),
                     VGroup(DashedLine(ORIGIN, RIGHT * 0.5, color=NARANDZASTA, stroke_width=4), Txt(L("primena", "deployment"), NARANDZASTA, 26)).arrange(RIGHT, buff=0.12)
                     ).arrange(RIGHT, buff=0.6).next_to(paneli, DOWN, buff=0.55)
        self.add(paneli, tekst, leg)
        uklopi(self)


class StresTest(Scene):
    def construct(self):
        ax = osa([0, 4, 1], [0.5, 1.0, 0.1], 7.5, 4.2, tips=False)
        grid = mreza(ax, [1, 2, 3, 4], [0.6, 0.7, 0.8, 0.9, 1.0])
        A = [0.91, 0.90, 0.87, 0.83, 0.76]
        B = [0.90, 0.88, 0.82, 0.73, 0.62]
        la = ax.plot_line_graph(list(range(5)), A, line_color=TEAL, vertex_dot_radius=0.07, stroke_width=4)
        lb = ax.plot_line_graph(list(range(5)), B, line_color=NARANDZASTA, vertex_dot_radius=0.07, stroke_width=4)
        imena = L(["bez", "blaga", "srednja", "jaka", "ekstremna"], ["none", "mild", "moderate", "strong", "severe"])
        xt = VGroup(*[Txt(t, BELA, 24).next_to(ax.c2p(i, 0.5), DOWN, buff=0.15) for i, t in enumerate(imena)])
        yt = VGroup(*[T(zap(v, 1), BELA, 24).next_to(ax.c2p(0, v), LEFT, buff=0.12) for v in [0.6, 0.8, 1.0]])
        lx = Txt(L("jačina perturbacije", "perturbation severity"), BELA, 28).next_to(xt, DOWN, buff=0.3)
        ly = Txt(L("senzitivnost", "sensitivity"), ZELENA, 28).rotate(PI / 2).next_to(yt, LEFT, buff=0.25)
        leg = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.5, color=TEAL, stroke_width=4), Txt(L("model A", "model A"), TEAL, 26)).arrange(RIGHT, buff=0.12),
                     VGroup(Line(ORIGIN, RIGHT * 0.5, color=NARANDZASTA, stroke_width=4), Txt(L("model B", "model B"), NARANDZASTA, 26)).arrange(RIGHT, buff=0.12)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(ax.c2p(4, 1.0), DL, buff=0.2).shift(LEFT * 0.3)
        la["vertex_dots"].set_color(TEAL); lb["vertex_dots"].set_color(NARANDZASTA)
        nap = Txt(L("(ilustrativno)", "(illustrative)"), "#9a9a9a", 22).next_to(ax, UP, buff=0.15).align_to(ax, RIGHT)
        self.add(grid, ax, la, lb, xt, yt, lx, ly, leg, nap)
        uklopi(self)
