"""Animacije za predavanje „Procena učinka ML modela“.

Pokretanje (iz ovog foldera):
    manim -qh animacije.py PragROC      # 1080p
    manim -qm animacije.py PragROC      # 720p, brže
Izlaz ide u media/videos/animacije/<kvalitet>/.
"""
import numpy as np
from math import erf, sqrt
from stil import *

MU_N, MU_P, SIG = 0.38, 0.64, 0.12


def zap(v, d=2):
    """Broj sa decimalnom zapetom za MathTex."""
    t = f"{v:.{d}f}"
    return t if JEZIK == "en" else t.replace(".", "{,}")


def gauss(x, mu, s):
    return np.exp(-0.5 * ((x - mu) / s) ** 2) / (s * np.sqrt(2 * np.pi))


def Phi(z):
    return 0.5 * (1 + erf(z / sqrt(2)))


def tpr(t):
    return 1 - Phi((t - MU_P) / SIG)


def fpr(t):
    return 1 - Phi((t - MU_N) / SIG)


class PragROC(Scene):
    """Prag se pomera preko raspodela skorova, a tačka se kreće po ROC krivoj."""

    def construct(self):
        # --- levo: raspodele skorova ---
        naslov_mesto = Dot(radius=0).to_edge(UP, buff=0.75)
        ax = osa([0, 1, 0.25], [0, 3.6, 1], 6.2, 3.6, tips=False).to_edge(LEFT, buff=0.7).shift(DOWN * 0.45)
        ax.y_axis.set_opacity(0)
        lab_s = T(r"\text{skor}", BELA, 30).next_to(ax.x_axis, DOWN, buff=0.45)
        ticks = VGroup(*[T(f"{v:g}".replace(".", "{,}"), BELA, 26).next_to(ax.c2p(v, 0), DOWN, buff=0.15)
                         for v in [0, 0.5, 1]])
        neg = ax.plot(lambda x: gauss(x, MU_N, SIG), x_range=[0, 1], color=NEGATIVNI, stroke_width=4)
        pos = ax.plot(lambda x: gauss(x, MU_P, SIG), x_range=[0, 1], color=POZITIVNI, stroke_width=4)
        leg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.5, color=NEGATIVNI, stroke_width=4), Txt("zdravi", NEGATIVNI, 28)).arrange(RIGHT, buff=0.15),
            VGroup(Line(ORIGIN, RIGHT * 0.5, color=POZITIVNI, stroke_width=4), Txt("bolesni", POZITIVNI, 28)).arrange(RIGHT, buff=0.15),
        ).arrange(RIGHT, buff=0.5).next_to(naslov_mesto, DOWN, buff=0.15).align_to(ax, LEFT)

        t = ValueTracker(0.95)

        def area(curve_mu, color):
            return always_redraw(lambda: ax.get_area(
                ax.plot(lambda x: gauss(x, curve_mu, SIG), x_range=[min(t.get_value(), 0.999), 1]),
                x_range=[min(t.get_value(), 0.999), 1], color=color, opacity=0.35))

        a_pos, a_neg = area(MU_P, POZITIVNI), area(MU_N, NEGATIVNI)
        prag = always_redraw(lambda: DashedLine(ax.c2p(t.get_value(), 0), ax.c2p(t.get_value(), 3.5),
                                                color=PRAG, stroke_width=4, dash_length=0.12))
        prag_lab = always_redraw(lambda: T(r"t", PRAG, 36).next_to(ax.c2p(t.get_value(), 3.5), UP, buff=0.08))

        # --- desno: ROC ---
        rx = osa([0, 1, 0.5], [0, 1, 0.5], 3.6, 3.6, tips=False).to_edge(RIGHT, buff=0.9).shift(DOWN * 0.3)
        rgrid = mreza(rx, [0.25, 0.5, 0.75, 1], [0.25, 0.5, 0.75, 1])
        diag = DashedLine(rx.c2p(0, 0), rx.c2p(1, 1), color=MREZA, stroke_width=2)
        rlx = T(r"\mathrm{FPR}", FPR_BOJA, 30).next_to(rx.x_axis, DOWN, buff=0.35)
        rly = T(r"\mathrm{TPR}", TPR_BOJA, 30).rotate(PI / 2).next_to(rx.y_axis, LEFT, buff=0.3)
        rtk = VGroup(T("0", BELA, 24).next_to(rx.c2p(0, 0), DL, buff=0.08),
                     T("1", BELA, 24).next_to(rx.c2p(1, 0), DOWN, buff=0.12),
                     T("1", BELA, 24).next_to(rx.c2p(0, 1), LEFT, buff=0.12))
        tacka = always_redraw(lambda: Dot(rx.c2p(fpr(t.get_value()), tpr(t.get_value())), color=PRAG, radius=0.09))
        trag = TracedPath(tacka.get_center, stroke_color=TEAL, stroke_width=4)

        # --- brojevi ---
        sidro = Dot(radius=0).next_to(rx, UP, buff=0.25).align_to(rx, LEFT)
        brojevi = always_redraw(lambda: VGroup(
            T(r"\mathrm{TPR} = " + zap(tpr(t.get_value())), TPR_BOJA, 34),
            T(r"\mathrm{FPR} = " + zap(fpr(t.get_value())), FPR_BOJA, 34),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to(sidro, aligned_edge=DL))

        naslov = Txt(r"Prag odluke i ROC kriva", BELA, 40).to_edge(UP, buff=0.3)

        self.play(Create(ax), FadeIn(lab_s, ticks), Create(neg), Create(pos), FadeIn(leg), run_time=1.5)
        self.play(Create(rgrid), Create(rx), Create(diag), FadeIn(rlx, rly, rtk), run_time=1)
        self.add(a_pos, a_neg, prag, prag_lab, trag, tacka, brojevi)
        self.wait(0.5)
        self.play(t.animate.set_value(0.05), run_time=7, rate_func=linear)
        self.wait(0.3)

        # AUC
        roc = rx.plot_line_graph([fpr(v) for v in np.linspace(1, 0, 200)], [tpr(v) for v in np.linspace(1, 0, 200)],
                                 add_vertex_dots=False, line_color=TEAL, stroke_width=4)
        auc_val = Phi((MU_P - MU_N) / (SIG * sqrt(2)))
        poly = Polygon(*[rx.c2p(fpr(v), tpr(v)) for v in np.linspace(1, 0, 200)], rx.c2p(1, 0), rx.c2p(0, 0),
                       stroke_width=0, fill_color=TEAL, fill_opacity=0.3)
        auc = T(r"\mathrm{AUC} = " + f"{auc_val:.2f}".replace(".", "{,}"), TEAL, 34).move_to(rx.c2p(0.62, 0.3))
        self.play(FadeIn(poly), Write(auc), run_time=1.2)
        self.play(t.animate.set_value(0.5), run_time=2)
        self.wait(1.5)


class DiceIoU(Scene):
    """Dve maske se preklapaju: IoU i Dice za isto preklapanje."""

    def construct(self):
        naslov = Txt(r"Dice i IoU za isto preklapanje", BELA, 40).to_edge(UP, buff=0.3)
        s = 2.4
        ref = Square(s, color=REFERENCA, stroke_width=5).shift(LEFT * 2.2 + DOWN * 0.2)
        ref.set_fill(REFERENCA, 0.12)
        ref_lab = T(r"y", REFERENCA, 40).next_to(ref, DL, buff=0.1)
        dx = ValueTracker(-s - 0.6)

        def pred():
            p = Square(s, color=PREDIKCIJA, stroke_width=5).move_to(ref.get_center() + RIGHT * dx.get_value() + UP * 0.35 * (dx.get_value() / (-s - 0.6)))
            return p.set_fill(PREDIKCIJA, 0.12)

        p = always_redraw(pred)
        p_lab = always_redraw(lambda: T(r"\tilde y", PREDIKCIJA, 40).next_to(p, UR, buff=0.1))

        def inter():
            try:
                i = Intersection(ref, p, stroke_width=0, fill_color=TEAL, fill_opacity=0.65)
                return i
            except Exception:
                return VGroup()

        presek = always_redraw(inter)

        def vals():
            o = max(0.0, s - abs(dx.get_value()))
            oy = max(0.0, s - abs(0.35 * dx.get_value() / (-s - 0.6)))
            I = o * oy
            U = 2 * s * s - I
            iou = I / U
            dice = 2 * I / (2 * s * s)
            return iou, dice

        f_iou = T(r"\mathrm{IoU} = \frac{|{\color{plava}y} \cap {\color{ljubicasta}\tilde y}|}{|{\color{plava}y} \cup {\color{ljubicasta}\tilde y}|} =", METRIKA, 40)
        f_dice = T(r"\mathrm{Dice} = \frac{2\,|{\color{plava}y} \cap {\color{ljubicasta}\tilde y}|}{|{\color{plava}y}| + |{\color{ljubicasta}\tilde y}|} =", ZELENA, 40)
        desno = VGroup(f_iou, f_dice).arrange(DOWN, aligned_edge=LEFT, buff=0.6).to_edge(RIGHT, buff=1.3).shift(UP * 0.4)
        iou_n = always_redraw(lambda: T(zap(vals()[0]), METRIKA, 44).next_to(f_iou, RIGHT, buff=0.15))
        dice_n = always_redraw(lambda: T(zap(vals()[1]), ZELENA, 44).next_to(f_dice, RIGHT, buff=0.15))
        odnos = T(r"\mathrm{Dice} = \frac{2\,\mathrm{IoU}}{1+\mathrm{IoU}} \;\geq\; \mathrm{IoU}", BELA, 36).next_to(desno, DOWN, buff=0.7).align_to(desno, LEFT)

        self.play(Create(ref), FadeIn(ref_lab))
        self.play(FadeIn(p), FadeIn(p_lab), Write(desno), FadeIn(iou_n, dice_n))
        self.add(presek)
        self.play(dx.animate.set_value(0), run_time=6, rate_func=smooth)
        self.wait(0.5)
        self.play(dx.animate.set_value(-0.8), run_time=2)
        self.play(Write(odnos))
        self.wait(2)


class BootstrapInterval(Scene):
    """Interval poverenja za srednji Dice se sužava kako raste broj pacijenata."""

    def construct(self):
        rng = np.random.default_rng(3)
        populacija = np.clip(rng.beta(8, 2.2, 4000), 0, 1)   # Dice po pacijentu
        naslov = Txt(r"Bootstrap interval poverenja po pacijentima", BELA, 40).to_edge(UP, buff=0.3)
        ax = osa([0.4, 1.0, 0.1], [0, 1, 1], 11, 1.2, tips=False).shift(UP * 1.3)
        ax.y_axis.set_opacity(0)
        tk = VGroup(*[T(f"{v:.1f}".replace(".", "{,}"), BELA, 24).next_to(ax.c2p(v, 0), DOWN, buff=0.15) for v in np.arange(0.4, 1.01, 0.1)])
        lab = Txt(r"Dice po pacijentu", BELA, 28).next_to(ax, UP, buff=0.2).align_to(ax, LEFT)
        bx = osa([0.4, 1.0, 0.1], [0, 1, 1], 11, 2.2, tips=False).shift(DOWN * 1.6)
        bx.y_axis.set_opacity(0)
        btk = VGroup(*[T(f"{v:.1f}".replace(".", "{,}"), BELA, 24).next_to(bx.c2p(v, 0), DOWN, buff=0.15) for v in np.arange(0.4, 1.01, 0.1)])
        blab = Txt(r"bootstrap srednje vrednosti", BELA, 28).next_to(bx, UP, buff=0.15).align_to(bx, LEFT)

        self.play(Create(ax), FadeIn(tk, lab), Create(bx), FadeIn(btk, blab), run_time=1.2)

        tacke = VGroup()
        hist = VGroup()
        ci = VGroup()
        info = VGroup()
        prev = 0
        for n in [5, 10, 20, 50, 120]:
            uzorak = populacija[:n]
            nove = VGroup(*[Dot(ax.c2p(v, 0.35 + 0.5 * rng.random()), radius=0.06, color=PLAVA, fill_opacity=0.85) for v in uzorak[prev:n]])
            prev = n
            B = 3000
            means = rng.choice(uzorak, (B, n), replace=True).mean(axis=1)
            lo, hi = np.percentile(means, [2.5, 97.5])
            counts, edges = np.histogram(means, bins=np.linspace(0.4, 1.0, 61))
            h = counts / counts.max()
            nh = VGroup(*[Rectangle(width=bx.x_length * (edges[1] - edges[0]) / 0.6 * 0.92, height=max(1e-3, 1.9 * c),
                                    stroke_width=0, fill_color=TEAL, fill_opacity=0.8).move_to(bx.c2p((edges[i] + edges[i + 1]) / 2, 0), aligned_edge=DOWN)
                          for i, c in enumerate(h)])
            y0 = bx.c2p(0, 0)[1] - 0.55
            bracket = VGroup(Line([bx.c2p(lo, 0)[0], y0, 0], [bx.c2p(hi, 0)[0], y0, 0], color=NARANDZASTA, stroke_width=6),
                             Line([bx.c2p(lo, 0)[0], y0 - 0.12, 0], [bx.c2p(lo, 0)[0], y0 + 0.12, 0], color=NARANDZASTA, stroke_width=6),
                             Line([bx.c2p(hi, 0)[0], y0 - 0.12, 0], [bx.c2p(hi, 0)[0], y0 + 0.12, 0], color=NARANDZASTA, stroke_width=6))
            tekst = T(r"n = " + str(n) + r"\qquad 95\%\ \mathrm{CI}: [" + f"{lo:.2f}".replace(".", "{,}") + r";\ " + f"{hi:.2f}".replace(".", "{,}") + r"]\qquad \text{širina } " + f"{hi - lo:.2f}".replace(".", "{,}"),
                      BELA, 32).to_edge(DOWN, buff=0.25)
            tekst[0][0:len("n=" + str(n))].set_color(PLAVA)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in nove], lag_ratio=0.05, run_time=1.2 if n <= 20 else 1.6))
            tacke.add(*nove)
            if len(hist) == 0:
                self.play(FadeIn(nh), Create(bracket), Write(tekst), run_time=1)
            else:
                self.play(Transform(hist, nh), Transform(ci, bracket), Transform(info, tekst), run_time=1.2)
            if len(hist) == 0:
                hist, ci, info = nh, bracket, tekst
            self.wait(0.8)
        self.wait(1.5)


class SkriningPPV(Scene):
    """1000 žena, prevalenca 1%, senzitivnost 90%, specifičnost 91%: koliko pozitivnih nalaza je stvarno bolesno."""

    def construct(self):
        naslov = Txt(r"Pozitivan nalaz na skriningu", BELA, 40).to_edge(UP, buff=0.3)
        cols, rows = 50, 20
        r = 0.055
        grid = VGroup(*[Dot(radius=r, color=NEGATIVNI, fill_opacity=0.55) for _ in range(cols * rows)])
        grid.arrange_in_grid(rows=rows, cols=cols, buff=0.085).shift(UP * 0.2)
        rng = np.random.default_rng(5)
        idx = rng.permutation(cols * rows)
        bolesni = idx[:10]
        tp = bolesni[:9]
        fp = idx[10:10 + 89]
        info1 = T(r"1000 \text{ žena:}\quad {\color{plava}10 \text{ bolesnih}},\quad {\color{zuta}990 \text{ zdravih}}", BELA, 34).to_edge(DOWN, buff=0.35)

        self.play(LaggedStart(*[FadeIn(d) for d in grid], lag_ratio=0.0008, run_time=1.5))
        self.play(*[grid[i].animate.set_color(POZITIVNI).set_opacity(1).scale(1.6) for i in bolesni], Write(info1), run_time=1)
        self.wait(0.6)

        prsten = lambda d, c: Circle(radius=r * 2.1, color=c, stroke_width=3).move_to(d)
        rtp = VGroup(*[prsten(grid[i], ZELENA) for i in tp])
        rfp = VGroup(*[prsten(grid[i], NARANDZASTA) for i in fp])
        info2 = T(r"\text{pozitivan test:}\quad {\color{zelena}9 \text{ bolesnih (TP)}} \;+\; {\color{narandzasta}89 \text{ zdravih (FP)}}", BELA, 34).to_edge(DOWN, buff=0.35)
        self.play(Create(rtp), run_time=0.8)
        self.play(LaggedStart(*[Create(c) for c in rfp], lag_ratio=0.02, run_time=1.6), Transform(info1, info2))
        self.wait(0.8)

        # izdvoji pozitivne nalaze
        pos = VGroup(*[VGroup(grid[i], rtp[k]) for k, i in enumerate(tp)], *[VGroup(grid[i], rfp[k]) for k, i in enumerate(fp)])
        ostali = VGroup(*[grid[i] for i in range(cols * rows) if i not in set(tp) | set(fp)])
        self.play(ostali.animate.set_opacity(0.12), run_time=0.8)
        cilj = VGroup(*[Dot(radius=r * 1.3) for _ in range(98)]).arrange_in_grid(rows=7, cols=14, buff=0.22).shift(UP * 0.5)
        self.play(*[m.animate.move_to(cilj[k]) for k, m in enumerate(pos)], run_time=1.6)
        ppv = T(r"\mathrm{PPV} = \frac{{\color{zelena}9}}{{\color{zelena}9} + {\color{narandzasta}89}} \approx 9\%", CRVENA, 44).to_edge(DOWN, buff=0.35)
        self.play(Transform(info1, ppv))
        self.wait(2.5)


class CurenjePodataka(Scene):
    """Podela po presecima stavlja preseke istog pacijenta i u trening i u test; podela po pacijentima ne."""

    def construct(self):
        boje_pac = [TEAL, ZUTA, CRVENA, PLAVA, NARANDZASTA, ZELENA, ROZE, LJUBICASTA]
        n_pac, n_pres = 8, 4
        s = 0.42
        # pacijenti u redu, svaki kao kolona preseka
        kolone = VGroup()
        for i in range(n_pac):
            kol = VGroup(*[Square(s, stroke_width=0, fill_color=boje_pac[i], fill_opacity=0.9) for _ in range(n_pres)]).arrange(DOWN, buff=0.08)
            kolone.add(kol)
        kolone.arrange(RIGHT, buff=0.35).to_edge(UP, buff=0.9)
        oznake = VGroup(*[Txt(f"P{i+1}", BELA, 24).next_to(k, UP, buff=0.12) for i, k in enumerate(kolone)])
        opis = Txt(r"8 pacijenata, po 4 preseka (boja = pacijent)", BELA, 30).to_edge(UP, buff=0.2)
        self.play(FadeIn(kolone, lag_ratio=0.03), FadeIn(oznake), Write(opis), run_time=1.5)

        # kutije za trening i test
        def kutija(naslov, x):
            r = RoundedRectangle(corner_radius=0.15, width=5.6, height=2.6, color=BELA, stroke_width=2).move_to([x, -1.55, 0])
            return VGroup(r, Txt(naslov, BELA, 30).next_to(r, UP, buff=0.1))

        trening, test = kutija("trening", -3.2), kutija("test", 3.2)
        naslov1 = Txt(r"podela po \textbf{presecima}", NARANDZASTA, 34).move_to([0, -3.35, 0])
        self.play(Create(trening), Create(test), Write(naslov1))

        rng = np.random.default_rng(4)
        svi = [(i, j) for i in range(n_pac) for j in range(n_pres)]
        perm = rng.permutation(len(svi))
        u_test = set(perm[:8])                       # 25% preseka u test
        pos_tr, pos_te = [], []
        def mesto(k, kut, cols=8):
            r, c = divmod(k, cols)
            return kut[0].get_corner(UL) + np.array([0.45 + c * 0.6, -0.45 - r * 0.55, 0])
        anim, kopije = [], VGroup()
        tr_k = te_k = 0
        za_test = {}
        for idx, (i, j) in enumerate(svi):
            kv = kolone[i][j].copy()
            kopije.add(kv)
            if idx in u_test:
                cilj = mesto(te_k, test, 4); te_k += 1; za_test.setdefault(i, []).append(kv)
            else:
                cilj = mesto(tr_k, trening); tr_k += 1
            anim.append(kv.animate.move_to(cilj))
        self.play(LaggedStart(*anim, lag_ratio=0.03, run_time=2.5))
        # pacijenti prisutni u oba skupa
        u_oba = [i for i in za_test]
        prsteni = VGroup()
        for i in u_oba:
            for kv in za_test[i]:
                prsteni.add(SurroundingRectangle(kv, color=BELA, buff=0.06, stroke_width=5))
        poruka = T(r"\text{" + str(len(u_oba)) + r" od 8 pacijenata je i u treningu i u testu}", CRVENA, 32).move_to([0, -3.35, 0])
        self.play(Create(prsteni), Transform(naslov1, poruka), run_time=1.2)
        self.wait(1.5)

        # podela po pacijentima
        naslov2 = Txt(r"podela po \textbf{pacijentima}", ZELENA, 34).move_to([0, -3.35, 0])
        test_pac = {2, 6}
        anim = []
        tr_k = te_k = 0
        k = 0
        for i in range(n_pac):
            for j in range(n_pres):
                kv = kopije[k]; k += 1
                if i in test_pac:
                    cilj = mesto(te_k, test, 4); te_k += 1
                else:
                    cilj = mesto(tr_k, trening); tr_k += 1
                anim.append(kv.animate.move_to(cilj))
        self.play(FadeOut(prsteni), Transform(naslov1, naslov2))
        self.play(LaggedStart(*anim, lag_ratio=0.02, run_time=2.2))
        ok = T(r"\text{nijedan pacijent nije u oba skupa}", ZELENA, 32).move_to([0, -3.35, 0])
        self.play(Transform(naslov1, ok))
        self.wait(1.2)

        # poruka o rezultatu
        self.play(FadeOut(VGroup(kopije, trening, test, naslov1, kolone, oznake, opis)))
        ax = osa([0, 3, 1], [0, 1, 0.5], 6, 3.6, tips=False).shift(DOWN * 0.3)
        ax.x_axis.set_opacity(0)
        osnova = Line(ax.c2p(0, 0), ax.c2p(3, 0), color=BELA, stroke_width=2)
        b1 = Rectangle(width=1.4, height=3.6 * 0.94, stroke_width=0, fill_color=NARANDZASTA, fill_opacity=0.85).move_to(ax.c2p(0.9, 0), aligned_edge=DOWN)
        b2 = Rectangle(width=1.4, height=3.6 * 0.78, stroke_width=0, fill_color=ZELENA, fill_opacity=0.85).move_to(ax.c2p(2.1, 0), aligned_edge=DOWN)
        l1 = Txt(r"po presecima", NARANDZASTA, 30).next_to(b1, DOWN, buff=0.2)
        l2 = Txt(r"po pacijentima", ZELENA, 30).next_to(b2, DOWN, buff=0.2)
        y_lab = Txt(r"rezultat na testu", BELA, 30).next_to(VGroup(b1, b2), UP, buff=0.5)
        nap = Txt(r"(ilustrativno)", "#9a9a9a", 24).next_to(y_lab, DOWN, buff=0.1)
        strel = DoubleArrow(b2.get_top() + RIGHT * 0.9, [b2.get_top()[0] + 0.9, b1.get_top()[1], 0], buff=0, color=CRVENA, stroke_width=3, tip_length=0.18)
        prec = Txt(r"precenjeno", CRVENA, 28).next_to(strel, RIGHT, buff=0.15)
        self.play(Create(osnova), GrowFromEdge(b1, DOWN), GrowFromEdge(b2, DOWN), FadeIn(l1, l2, y_lab, nap))
        self.play(GrowArrow(strel), Write(prec))
        self.wait(2.5)


class Kalibracija(Scene):
    """Dijagram pouzdanosti: preterano samouveren model i posle temperaturnog skaliranja."""

    def construct(self):
        ax = osa([0, 1, 0.5], [0, 1, 0.5], 4.6, 4.6, tips=False).shift(LEFT * 2.2 + DOWN * 0.2)
        grid = mreza(ax, [0.25, 0.5, 0.75, 1], [0.25, 0.5, 0.75, 1])
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=BELA, stroke_width=2, dash_length=0.1)
        lx = Txt(L(r"predviđena verovatnoća", r"predicted probability"), BELA, 28).next_to(ax.x_axis, DOWN, buff=0.4)
        ly = Txt(L(r"stvarna učestalost", r"observed frequency"), BELA, 28).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.35)
        tk = VGroup(T("0", BELA, 24).next_to(ax.c2p(0, 0), DL, buff=0.08), T("1", BELA, 24).next_to(ax.c2p(1, 0), DOWN, buff=0.12),
                    T("1", BELA, 24).next_to(ax.c2p(0, 1), LEFT, buff=0.12))
        nb = 10
        centri = (np.arange(nb) + 0.5) / nb
        tezine = np.array([4, 3, 3, 4, 6, 8, 10, 14, 20, 28], dtype=float); tezine /= tezine.sum()   # većina predikcija je samouverena
        k = ValueTracker(0.0)   # 0 = pre, 1 = posle skaliranja

        def ucestalost(p, kk):
            pre = 0.5 + (p - 0.5) * 0.55          # preterano samouveren: stvarno manje ekstremno
            posle = p + 0.03 * np.sin(9 * p)       # skoro kalibrisan
            return (1 - kk) * pre + kk * posle

        def stubici():
            g = VGroup()
            kk = k.get_value()
            for c in centri:
                f = ucestalost(c, kk)
                bar = Rectangle(width=4.6 / nb * 0.86, height=max(1e-3, 4.6 * f), stroke_width=0, fill_color=TEAL, fill_opacity=0.8)
                bar.move_to(ax.c2p(c, 0), aligned_edge=DOWN)
                g.add(bar)
                lo, hi = sorted([f, c])
                if hi - lo > 1e-3:
                    gap = Rectangle(width=4.6 / nb * 0.86, height=4.6 * (hi - lo), stroke_width=0, fill_color=CRVENA, fill_opacity=0.55)
                    gap.move_to(ax.c2p(c, lo), aligned_edge=DOWN)
                    g.add(gap)
            return g

        bars = always_redraw(stubici)

        def ece():
            kk = k.get_value()
            return float(np.sum(tezine * np.abs(ucestalost(centri, kk) - centri)))

        ece_t = always_redraw(lambda: T(r"\mathrm{ECE} = " + zap(ece()), CRVENA, 40).move_to([3.4, 1.4, 0]))
        leg = VGroup(
            VGroup(Square(0.25, stroke_width=0, fill_color=TEAL, fill_opacity=0.8), Txt(L("stvarna učestalost u grupi", "observed frequency in bin"), BELA, 26)).arrange(RIGHT, buff=0.15),
            VGroup(Square(0.25, stroke_width=0, fill_color=CRVENA, fill_opacity=0.55), Txt(L("razlika od dijagonale", "gap to the diagonal"), BELA, 26)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.4, 0.2, 0])
        stanje = Txt(L(r"model je \textbf{preterano samouveren}", r"the model is \textbf{overconfident}"), NARANDZASTA, 30).move_to([3.4, -1.0, 0])
        formula = T(r"\hat p = \sigma\!\left(z / T\right)", BELA, 36).move_to([3.4, -1.9, 0])

        self.play(Create(grid), Create(ax), Create(diag), FadeIn(lx, ly, tk))
        self.play(FadeIn(bars), FadeIn(ece_t, leg), Write(stanje))
        self.wait(1.8)
        stanje2 = Txt(L(r"posle \textbf{temperaturnog skaliranja}", r"after \textbf{temperature scaling}"), ZELENA, 30).move_to(stanje)
        self.play(Transform(stanje, stanje2), Write(formula))
        self.play(k.animate.set_value(1.0), run_time=3.5, rate_func=smooth)
        self.wait(2.5)


class PomakDomena(Scene):
    """Isti model i isti prag na drugom skeneru: radna tačka se pomera, iako je ROC kriva ista."""

    def construct(self):
        ax = osa([0, 1, 0.25], [0, 3.6, 1], 6.2, 3.4, tips=False).to_edge(LEFT, buff=0.7).shift(DOWN * 0.5)
        ax.y_axis.set_opacity(0)
        lab_s = T(L(r"\text{skor}", r"\text{score}"), BELA, 30).next_to(ax.x_axis, DOWN, buff=0.45)
        ticks = VGroup(*[T(zap(v, 1) if v not in (0, 1) else str(v), BELA, 26).next_to(ax.c2p(v, 0), DOWN, buff=0.15) for v in [0, 0.5, 1]])
        pomak = ValueTracker(0.0)
        T_PRAG = 0.5
        neg = always_redraw(lambda: ax.plot(lambda x: gauss(x, MU_N + pomak.get_value(), SIG), x_range=[0, 1], color=NEGATIVNI, stroke_width=4))
        pos = always_redraw(lambda: ax.plot(lambda x: gauss(x, MU_P + pomak.get_value(), SIG), x_range=[0, 1], color=POZITIVNI, stroke_width=4))
        a_neg = always_redraw(lambda: ax.get_area(ax.plot(lambda x: gauss(x, MU_N + pomak.get_value(), SIG), x_range=[T_PRAG, 1]), x_range=[T_PRAG, 1], color=NEGATIVNI, opacity=0.35))
        a_pos = always_redraw(lambda: ax.get_area(ax.plot(lambda x: gauss(x, MU_P + pomak.get_value(), SIG), x_range=[T_PRAG, 1]), x_range=[T_PRAG, 1], color=POZITIVNI, opacity=0.35))
        prag = DashedLine(ax.c2p(T_PRAG, 0), ax.c2p(T_PRAG, 3.5), color=PRAG, stroke_width=4, dash_length=0.12)
        prag_lab = T(r"t", PRAG, 36).next_to(prag, UP, buff=0.08)
        skener = always_redraw(lambda: Txt(L(r"skener A (trening)", r"scanner A (training)") if pomak.get_value() < 0.06 else L(r"skener B (novi centar)", r"scanner B (new site)"),
                                           BELA if pomak.get_value() < 0.06 else NARANDZASTA, 32).next_to(ax, UP, buff=0.45).align_to(ax, LEFT))

        rx = osa([0, 1, 0.5], [0, 1, 0.5], 3.4, 3.4, tips=False).to_edge(RIGHT, buff=0.9).shift(DOWN * 0.5)
        rgrid = mreza(rx, [0.25, 0.5, 0.75, 1], [0.25, 0.5, 0.75, 1])
        tsx = np.linspace(1, 0, 200)
        roc = VMobject(stroke_color=TEAL, stroke_width=4).set_points_smoothly([rx.c2p(fpr(v), tpr(v)) for v in tsx])
        rlx = T(r"\mathrm{FPR}", FPR_BOJA, 30).next_to(rx.x_axis, DOWN, buff=0.35)
        rly = T(r"\mathrm{TPR}", TPR_BOJA, 30).rotate(PI / 2).next_to(rx.y_axis, LEFT, buff=0.3)
        tacka = always_redraw(lambda: Dot(rx.c2p(fpr(T_PRAG - pomak.get_value()), tpr(T_PRAG - pomak.get_value())), color=PRAG, radius=0.1))
        sidro = Dot(radius=0).next_to(rx, UP, buff=0.25).align_to(rx, LEFT)
        brojevi = always_redraw(lambda: VGroup(
            T(r"\mathrm{TPR} = " + zap(tpr(T_PRAG - pomak.get_value())), TPR_BOJA, 34),
            T(r"\mathrm{FPR} = " + zap(fpr(T_PRAG - pomak.get_value())), FPR_BOJA, 34),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to(sidro, aligned_edge=DL))

        self.play(Create(ax), FadeIn(lab_s, ticks), Create(neg), Create(pos), FadeIn(skener))
        self.play(Create(prag), FadeIn(prag_lab, a_neg, a_pos))
        self.play(Create(rgrid), Create(rx), Create(roc), FadeIn(rlx, rly, tacka, brojevi))
        self.wait(1.5)
        self.play(pomak.animate.set_value(0.13), run_time=3.5, rate_func=smooth)
        self.wait(0.8)
        poruka = Txt(L(r"ista ROC kriva i AUC, ali isti prag sada daje mnogo više lažnih uzbuna", r"same ROC curve and AUC, but the same threshold now gives many more false alarms"), BELA, 30).to_edge(DOWN, buff=0.25)
        self.play(Write(poruka))
        self.wait(2.5)
