"""Animacija i slike za predavanje „Metodološki minimum“.

Srpska i engleska verzija:
    manim -qh minimum.py UparenoPoredjenje
    AMS_LANG=en manim -qh minimum.py UparenoPoredjenje
Spisak i kopiranje u predavanje: render_minimum.sh
Podaci su sintetički; brojevi odgovaraju primeru sa slajda „Upareno poređenje“.
"""
import numpy as np
from stil import *
from transformeri import presek, mreza_slike, uklopi, zap, SIVA

# 12 test pacijenata, Dice za metode A i B (isti pacijenti)
DICE_A = np.array([0.892, 0.898, 0.666, 0.759, 0.553, 0.957, 0.860, 0.847, 0.712, 0.893, 0.775, 0.716])
DICE_B = np.array([0.918, 0.921, 0.740, 0.795, 0.581, 0.946, 0.872, 0.871, 0.763, 0.931, 0.804, 0.746])


def bootstrap(a, b, n=10_000, seed=0):
    idx = np.random.default_rng(seed).integers(0, len(a), (n, len(a)))
    ma, mb = a[idx].mean(1), b[idx].mean(1)
    p = lambda v: np.percentile(v, [2.5, 97.5])
    return p(ma), p(mb), p(mb - ma)


class UparenoPoredjenje(Scene):
    """Odvojeni intervali se preklapaju; upareni interval razlike jasno isključuje nulu."""

    def construct(self):
        a, b = DICE_A, DICE_B
        ca, cb, cd = bootstrap(a, b)
        n = len(a)
        naslov = Txt(L("dve metode, istih 12 test pacijenata", "two methods, the same 12 test patients"), BELA, 30).to_edge(UP, buff=0.3)
        self.play(Write(naslov))

        ax = osa([0.5, 1.0, 0.1], [0, n + 1, 1], 7.0, 4.0, tips=False).move_to([-2.7, 0.65, 0])
        ax.y_axis.set_opacity(0)
        g = mreza(ax, [0.6, 0.7, 0.8, 0.9, 1.0], [])
        tx = VGroup(*[T(zap(v, 1), BELA, 22).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)])
        lx = Txt(L("Dice po pacijentu", "Dice per patient"), BELA, 24).next_to(tx, DOWN, buff=0.12)
        self.play(FadeIn(g), FadeIn(ax), FadeIn(tx), FadeIn(lx))
        ys = [n - k for k in range(n)]
        DA = VGroup(*[Dot(ax.c2p(a[k], ys[k]), radius=0.075, color=PLAVA) for k in range(n)])
        DB = VGroup(*[Dot(ax.c2p(b[k], ys[k]), radius=0.075, color=TEAL) for k in range(n)])
        leg = VGroup(VGroup(Dot(radius=0.08, color=PLAVA), Txt(L("metoda A", "method A"), PLAVA, 24)).arrange(RIGHT, buff=0.1),
                     VGroup(Dot(radius=0.08, color=TEAL), Txt(L("metoda B", "method B"), TEAL, 24)).arrange(RIGHT, buff=0.1)).arrange(RIGHT, buff=0.5)
        leg.next_to(ax, UP, buff=0.05)
        self.play(FadeIn(DA, lag_ratio=0.05), FadeIn(leg[0]))
        self.play(FadeIn(DB, lag_ratio=0.05), FadeIn(leg[1]))

        # odvojeni intervali
        def bar(ci, y, boja, oznaka):
            l = Line(ax.c2p(ci[0], 0) + DOWN * (1.15 + y), ax.c2p(ci[1], 0) + DOWN * (1.15 + y), color=boja, stroke_width=8)
            t = T(oznaka + r":\ [" + zap(ci[0]) + L(r";\ ", r",\ ") + zap(ci[1]) + "]", boja, 24).next_to(l, RIGHT, buff=0.2)
            return VGroup(l, t)
        bA = bar(ca, 0.0, PLAVA, "A")
        bB = bar(cb, 0.38, TEAL, "B")
        self.play(Create(bA[0]), FadeIn(bA[1]))
        self.play(Create(bB[0]), FadeIn(bB[1]))
        pr = Txt(L("odvojeni intervali se jako preklapaju", "the separate intervals overlap heavily"), NARANDZASTA, 26).move_to([3.7, 2.45, 0])
        pr2 = Txt(L("$\\Rightarrow$ „nema razlike“?", "$\\Rightarrow$ \\emph{no difference}?"), NARANDZASTA, 26).next_to(pr, DOWN, buff=0.12)
        self.play(Write(pr), Write(pr2))
        self.wait(0.8)

        # uparivanje
        str_ = VGroup(*[Line(DA[k].get_center(), DB[k].get_center(), color=ZELENA if b[k] > a[k] else CRVENA, stroke_width=4) for k in range(n)])
        up = Txt(L("ali B je bolja kod 11 od 12 pacijenata", "but B is better for 11 of 12 patients"), ZELENA, 26).move_to(pr2.get_center() + DOWN * 0.65)
        self.play(Create(str_, lag_ratio=0.08), Write(up), run_time=1.6)
        self.wait(0.5)

        # razlika po pacijentu
        d = b - a
        ax2 = osa([-0.02, 0.08, 0.02], [0, n + 1, 1], 4.0, 2.6, tips=False).move_to([3.7, -1.05, 0])
        ax2.y_axis.set_opacity(0)
        nula = DashedLine(ax2.c2p(0, 0), ax2.c2p(0, n + 1), color=SIVA, stroke_width=3)
        tx2 = VGroup(*[T(zap(v), BELA, 20).next_to(ax2.c2p(v, 0), DOWN, buff=0.08) for v in (0.0, 0.04, 0.08)])
        DD = VGroup(*[Dot(ax2.c2p(d[k], ys[k]), radius=0.06, color=ZELENA if d[k] > 0 else CRVENA) for k in range(n)])
        lab2 = Txt(L("razlika B $-$ A po pacijentu", "difference B $-$ A per patient"), BELA, 22).next_to(ax2, UP, buff=0.08)
        self.play(FadeIn(ax2), Create(nula), FadeIn(tx2), FadeIn(lab2), TransformFromCopy(str_, DD), run_time=1.4)
        bD = Line(ax2.c2p(cd[0], 0) + DOWN * 0.75, ax2.c2p(cd[1], 0) + DOWN * 0.75, color=ZELENA, stroke_width=9)
        tD = T(r"[" + zap(cd[0]) + L(r";\ ", r",\ ") + zap(cd[1]) + "]", ZELENA, 26).next_to(bD, RIGHT, buff=0.2)
        self.play(Create(bD), FadeIn(tD))
        zak = Txt(L("upareni interval razlike ne sadrži nulu", "the paired interval of the difference excludes zero"), ZELENA, 26).move_to([3.9, -3.6, 0])
        self.play(Write(zak))
        self.wait(2.5)


class TrijazaMatrica(Scene):
    """200 test slučajeva: 20 velikih grešaka, signal označi 30, od toga 14 grešaka."""

    def construct(self):
        kol, red, d = 20, 10, 0.34
        kat = ["uhv"] * 14 + ["prop"] * 6 + ["nep"] * 16 + ["ok"] * 164
        rng = np.random.default_rng(7)
        rng.shuffle(kat)
        boja = {"uhv": CRVENA, "prop": CRVENA, "nep": "#7a7a7a", "ok": "#4f4f4f"}
        mreza_ = VGroup()
        for k, c in enumerate(kat):
            i, j = divmod(k, kol)
            s = Square(d * 0.86, stroke_width=0, fill_color=boja[c], fill_opacity=1 if c != "prop" else 0.35)
            if c in ("uhv", "nep"):
                s.set_stroke(NARANDZASTA, 4)
            s.move_to([(j - (kol - 1) / 2) * d, ((red - 1) / 2 - i) * d, 0])
            mreza_.add(s)
        def stavka(fill, op, stroke, tekst, b):
            sq = Square(0.3, fill_color=fill, fill_opacity=op, stroke_width=4 if stroke else 0, stroke_color=NARANDZASTA)
            return VGroup(sq, Txt(tekst, b, 24)).arrange(RIGHT, buff=0.15)
        leg = VGroup(
            stavka(CRVENA, 1, True, L("velika greška, označena: 14", "major error, flagged: 14"), CRVENA),
            stavka(CRVENA, 0.35, False, L("velika greška, propuštena: 6", "major error, missed: 6"), CRVENA),
            stavka("#7a7a7a", 1, True, L("ispravno, ali označeno: 16", "correct but flagged: 16"), BELA),
            stavka("#4f4f4f", 1, False, L("ispravno, neoznačeno: 164", "correct, not flagged: 164"), SIVA),
            Txt(L("narandžast okvir = signal je označio slučaj (30)", "orange outline = flagged by the signal (30)"), NARANDZASTA, 24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        mere = VGroup(
            T(L(r"\text{uhvaćene greške} = \tfrac{14}{20} = 70\%", r"\text{errors caught} = \tfrac{14}{20} = 70\%"), CRVENA, 30),
            T(L(r"\text{nepotrebna upozorenja} = \tfrac{16}{180} = 8{,}9\%", r"\text{unnecessary alerts} = \tfrac{16}{180} = 8.9\%"), BELA, 30),
            T(L(r"\text{ručna provera} = \tfrac{30}{200} = 15\%", r"\text{manual review} = \tfrac{30}{200} = 15\%"), NARANDZASTA, 30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        desno = VGroup(leg, mere).arrange(DOWN, aligned_edge=LEFT, buff=0.55)
        VGroup(mreza_, desno).arrange(RIGHT, buff=0.7)
        self.add(mreza_, desno)
        uklopi(self)


class OkluzijaKontrola(Scene):
    """Zaklon lezije i zaklon iste veličine van lezije; poredi se pad skora."""

    def construct(self):
        v = presek(16)
        d = 0.19
        panels = VGroup(*[mreza_slike(v, d=d, okvir=False) for _ in range(3)]).arrange(RIGHT, buff=0.9)
        def zaklon(g, i0, j0, boja):
            c = (g[i0 * 16 + j0].get_center() + g[(i0 + 3) * 16 + j0 + 3].get_center()) / 2
            z = Square(d * 4.7, stroke_color=boja, stroke_width=4, fill_color="#6e6e6e", fill_opacity=1).move_to(c)
            return z
        z1 = zaklon(panels[1], 4, 9, CRVENA)
        z2 = zaklon(panels[2], 9, 3, NARANDZASTA)
        nas = [Txt(L("original", "original"), SLIKA, 26), Txt(L("zaklon lezije", "lesion occluded"), CRVENA, 26), Txt(L("kontrolni zaklon, ista veličina", "control occlusion, same size"), NARANDZASTA, 26)]
        for k in range(3):
            nas[k].next_to(panels[k], UP, buff=0.2)
        skor = [0.91, 0.42, 0.88]
        boje = [TEAL, CRVENA, NARANDZASTA]
        bars = VGroup()
        for k in range(3):
            pozadina = Rectangle(width=panels[k].width, height=0.32, stroke_color=MREZA, stroke_width=2).next_to(panels[k], DOWN, buff=0.35)
            puna = Rectangle(width=panels[k].width * skor[k], height=0.32, stroke_width=0, fill_color=boje[k], fill_opacity=0.9).move_to(pozadina, aligned_edge=LEFT)
            t = T(r"\hat{p} = " + zap(skor[k]), boje[k], 28).next_to(pozadina, DOWN, buff=0.15)
            bars.add(VGroup(pozadina, puna, t))
        zak = VGroup(Txt(L("pad samo uz zaklon lezije $\\Rightarrow$ model se oslanja na leziju",
                           "drop only with lesion occlusion $\\Rightarrow$ the model relies on the lesion"), ZELENA, 26),
                     Txt(L("jednak pad u oba slučaja $\\Rightarrow$ efekat dolazi od samog zaklona",
                           "equal drop in both $\\Rightarrow$ the effect comes from the occlusion itself"), SIVA, 24)).arrange(DOWN, buff=0.15)
        zak.next_to(bars, DOWN, buff=0.45)
        self.add(panels, z1, z2, *nas, bars, zak)
        uklopi(self)
