"""Animacije i slike za predavanje „Transformeri i foundation modeli u medicinskoj slici“.

Srpska i engleska verzija:
    manim -qh transformeri.py PatchTokeni
    AMS_LANG=en manim -qh transformeri.py PatchTokeni
Spisak i kopiranje u predavanje: render_transformeri.sh
Sve slike su sintetičke (šematski presek), nisu klinički snimci.
"""
import numpy as np
from stil import *

SIVA = "#9a9a9a"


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


def presek(n=8):
    """Sintetički „presek“: telo (elipsa), organ i svetla lezija. Vraća n×n vrednosti u [0, 1]."""
    y, x = np.mgrid[0:n, 0:n] + 0.5
    x = (x / n - 0.5) * 2
    y = (y / n - 0.5) * 2
    telo = ((x / 0.92) ** 2 + (y / 0.78) ** 2) < 1
    organ = (((x + 0.25) / 0.42) ** 2 + ((y - 0.05) / 0.36) ** 2) < 1
    lezija = ((x - 0.35) ** 2 + (y + 0.2) ** 2) < 0.07
    v = np.where(telo, 0.42, 0.06) + 0.18 * organ + 0.38 * lezija
    return np.clip(v, 0, 1)


def siva(v):
    c = int(30 + 210 * v)
    return f"#{c:02x}{c:02x}{c:02x}"


def mreza_slike(vals, d=0.5, okvir=True):
    n = vals.shape[0]
    g = VGroup()
    for i in range(n):
        for j in range(n):
            s = Square(d, stroke_color=POZADINA if okvir else siva(vals[i, j]), stroke_width=1.5 if okvir else 0,
                       fill_color=siva(vals[i, j]), fill_opacity=1)
            s.move_to([(j - (n - 1) / 2) * d, ((n - 1) / 2 - i) * d, 0])
            g.add(s)
    return g


class PatchTokeni(Scene):
    """Slika se deli na isečke; svaki isečak postaje token sa položajem; CLS token nosi celu sliku."""

    def construct(self):
        n = 4
        vals = presek(16)
        # 16×16 piksela, isečci 4×4 → 16 tokena
        piks = mreza_slike(vals, d=0.24, okvir=False).shift(LEFT * 4.6 + UP * 0.6)
        nas = Txt(L("slika", "image"), SLIKA, 30).next_to(piks, UP, buff=0.25)
        self.play(FadeIn(piks), Write(nas))
        linije = VGroup()
        for k in range(1, n):
            o = k * 4 * 0.24 - 16 * 0.24 / 2
            linije.add(Line(piks.get_center() + [o, -1.92, 0], piks.get_center() + [o, 1.92, 0], color=PRAG, stroke_width=3))
            linije.add(Line(piks.get_center() + [-1.92, o, 0], piks.get_center() + [1.92, o, 0], color=PRAG, stroke_width=3))
        ob = Txt(L("isečci $16\\times16$ piksela", "$16\\times16$-pixel patches"), PRAG, 26).next_to(piks, DOWN, buff=0.25)
        self.play(Create(linije), Write(ob))
        self.wait(0.5)

        # isečci u niz
        isecci = []
        for i in range(n):
            for j in range(n):
                g = VGroup(*[piks[(4 * i + a) * 16 + 4 * j + b] for a in range(4) for b in range(4)])
                isecci.append(g)
        cilj_y = -2.75
        sirina = 0.42
        x0 = -2.6
        kopije = VGroup(*[g.copy() for g in isecci])
        ciljevi = []
        for k, g in enumerate(kopije):
            c = g.copy().scale(sirina / g.width).move_to([x0 + k * (sirina + 0.12), cilj_y, 0])
            ciljevi.append(c)
        self.play(*[Transform(kopije[k], ciljevi[k]) for k in range(len(kopije))], run_time=2.2, lag_ratio=0.05)
        pos = VGroup(*[T(str(k + 1), PRAG, 20).next_to(ciljevi[k], DOWN, buff=0.12) for k in range(len(kopije))])
        pos_lab = Txt(L("položaj", "position"), PRAG, 24).next_to(pos, LEFT, buff=0.3)
        self.play(FadeIn(pos, lag_ratio=0.03), Write(pos_lab))
        cls = Square(sirina, stroke_color=TEAL, stroke_width=3, fill_color=TEAL, fill_opacity=0.35).next_to(ciljevi[0], LEFT, buff=0.35)
        cls_t = Tex(r"\textsc{cls}", color=TEAL, font_size=20).next_to(cls, UP, buff=0.1)
        self.play(FadeIn(cls), Write(cls_t))
        tok_lab = Txt(L("niz tokena: svaki isečak je jedna „reč“", "a sequence of tokens: each patch is one \\emph{word}"), BELA, 28).next_to(VGroup(cls, *ciljevi), UP, buff=0.45)
        self.play(Write(tok_lab))
        self.wait(0.6)

        # enkoder
        enc = RoundedRectangle(corner_radius=0.15, width=3.0, height=1.9, stroke_color=MODEL, stroke_width=3, fill_color=MODEL, fill_opacity=0.12).move_to([4.6, 0.3, 0])
        enc_t = VGroup(Txt(L("transformer", "transformer"), MODEL, 30), Txt(L("enkoder", "encoder"), MODEL, 30)).arrange(DOWN, buff=0.1).move_to(enc)
        str1 = Arrow([3.9, -2.3, 0], enc.get_bottom() + LEFT * 0.7, color=BELA, stroke_width=3, buff=0.1)
        self.play(FadeOut(tok_lab), FadeIn(enc), Write(enc_t), GrowArrow(str1))
        izl1 = VGroup(Square(0.38, stroke_color=TEAL, fill_color=TEAL, fill_opacity=0.6), Txt(L("$\\rightarrow$ klasa", "$\\rightarrow$ class"), TEAL, 26)).arrange(RIGHT, buff=0.15)
        izl2 = VGroup(VGroup(*[Square(0.18, stroke_width=1, stroke_color=POZADINA, fill_color=PREDIKCIJA, fill_opacity=0.3 + 0.6 * (k in (6, 7, 10))) for k in range(16)]).arrange_in_grid(4, 4, buff=0),
                      Txt(L("$\\rightarrow$ mapa (segmentacija)", "$\\rightarrow$ map (segmentation)"), PREDIKCIJA, 26)).arrange(RIGHT, buff=0.15)
        VGroup(izl1, izl2).arrange(DOWN, aligned_edge=LEFT, buff=0.35).next_to(enc, UP, buff=0.3).align_to(enc, LEFT)
        self.play(FadeIn(izl1, shift=UP * 0.2))
        self.play(FadeIn(izl2, shift=UP * 0.2))
        self.wait(2.5)


class Paznja(Scene):
    """Konvolucija gleda lokalno susedstvo; pažnja povezuje svaki isečak sa svim ostalim, u jednom sloju."""

    def construct(self):
        n = 8
        vals = presek(n)
        g = mreza_slike(vals, d=0.62).shift(LEFT * 3.2)
        self.add(g)
        nas = Txt(L("konvolucija: lokalno", "convolution: local"), NARANDZASTA, 32).next_to(g, UP, buff=0.3)
        q = 2 * n + 5  # isečak na leziji
        okvir = Square(0.62 * 3, stroke_color=NARANDZASTA, stroke_width=5).move_to(g[q])
        self.play(Write(nas), Create(okvir))
        self.play(okvir.animate.move_to(g[q + 1]), run_time=0.6)
        self.play(okvir.animate.move_to(g[q + n]), run_time=0.6)
        self.play(okvir.animate.move_to(g[q]), run_time=0.6)
        tx = Txt(L("$3\\times3$ susedstvo; daleki delovi slike\\\\stižu tek kroz mnogo slojeva",
                   "$3\\times3$ neighbourhood; distant parts of the image\\\\arrive only through many layers"), BELA, 28).move_to([3.4, 0.4, 0])
        self.play(Write(tx))
        self.wait(1.2)

        nas2 = Txt(L("pažnja: globalno", "attention: global"), TEAL, 32).next_to(g, UP, buff=0.3)
        self.play(FadeOut(okvir), FadeOut(tx), Transform(nas, nas2))
        # težine pažnje: slični isečci (lezija, organ) dobijaju veće težine
        rng = np.random.default_rng(3)
        sim = -np.abs(vals.flatten() - vals.flatten()[q]) * 9 + rng.normal(0, 0.4, n * n)
        w = np.exp(sim)
        w = w / w.sum()
        qq = Square(0.62, stroke_color=PRAG, stroke_width=6).move_to(g[q])
        self.play(Create(qq))
        lin = VGroup()
        for k in range(n * n):
            if k == q:
                continue
            a = min(1.0, w[k] / w.max())
            lin.add(Line(g[q].get_center(), g[k].get_center(), color=TEAL, stroke_width=0.6 + 7 * a, stroke_opacity=0.15 + 0.85 * a))
        self.play(LaggedStart(*[Create(l) for l in lin], lag_ratio=0.01), run_time=2.0)
        tx2 = Txt(L("svaki isečak pita sve ostale:\\\\„koliko si mi važan?“", "every patch asks all the others:\\\\\\emph{how relevant are you to me?}"), BELA, 28).move_to([3.4, 1.6, 0])
        self.play(Write(tx2))
        f = T(r"\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\left(\frac{QK^{\top}}{\sqrt{d}}\right)V", BELA, 34).move_to([3.4, 0.0, 0])
        self.play(Write(f))
        self.wait(0.8)
        # mapa pažnje
        mapa = VGroup()
        for k in range(n * n):
            a = min(1.0, w[k] / w.max())
            mapa.add(Square(0.62, stroke_width=0, fill_color=TEAL, fill_opacity=0.75 * a).move_to(g[k]))
        self.play(FadeOut(lin), FadeIn(mapa))
        tx3 = Txt(L("cena: $N$ tokena $\\Rightarrow$ $N^2$ parova", "cost: $N$ tokens $\\Rightarrow$ $N^2$ pairs"), CRVENA, 30).move_to([3.4, -1.4, 0])
        tx4 = Txt(L("$224^2$ piksela: $196$ tokena;\\quad $1024^2$: $4096$ tokena", "$224^2$ pixels: $196$ tokens;\\quad $1024^2$: $4096$ tokens"), SIVA, 26).next_to(tx3, DOWN, buff=0.25)
        self.play(Write(tx3))
        self.play(FadeIn(tx4))
        self.wait(2.5)


class MaskiranoModelovanje(Scene):
    """MAE: sakrije se 75% isečaka; model uči da ih rekonstruiše bez ijedne oznake."""

    def construct(self):
        n = 8
        vals = presek(n)
        rng = np.random.default_rng(5)
        mask = np.zeros(n * n, bool)
        mask[rng.choice(n * n, int(0.75 * n * n), replace=False)] = True
        d = 0.45
        g = mreza_slike(vals, d=d).shift(LEFT * 4.8)
        nas = Txt(L("slika bez oznake", "unlabelled image"), SLIKA, 28).next_to(g, UP, buff=0.25)
        self.play(FadeIn(g), Write(nas))
        mk = VGroup(*[Square(d, stroke_width=1.5, stroke_color=POZADINA, fill_color="#2b2b2b", fill_opacity=1).move_to(g[k]) for k in range(n * n) if mask[k]])
        mk_t = Txt(L("maskirano 75\\%\\\\enkoder vidi samo ostatak", "75\\% masked\\\\the encoder sees only the rest"), NARANDZASTA, 26).next_to(g, DOWN, buff=0.25)
        self.play(FadeIn(mk, lag_ratio=0.01), Write(mk_t), run_time=1.5)

        enc = RoundedRectangle(corner_radius=0.15, width=2.0, height=1.5, stroke_color=MODEL, stroke_width=3, fill_color=MODEL, fill_opacity=0.12)
        enc_t = Txt(L("enkoder", "encoder"), MODEL, 28).move_to(enc)
        dec = RoundedRectangle(corner_radius=0.15, width=2.0, height=1.5, stroke_color=SIVA, stroke_width=3, fill_color=SIVA, fill_opacity=0.08)
        dec_t = Txt(L("dekoder", "decoder"), SIVA, 28).move_to(dec)
        E = VGroup(enc, enc_t).move_to([-1.6, 0, 0])
        D = VGroup(dec, dec_t).move_to([1.1, 0, 0])
        a1 = Arrow(g.get_right(), E.get_left(), buff=0.2, color=BELA, stroke_width=3)
        a2 = Arrow(E.get_right(), D.get_left(), buff=0.2, color=BELA, stroke_width=3)
        vid = VGroup()
        self.play(GrowArrow(a1), FadeIn(E), FadeIn(vid))
        self.play(GrowArrow(a2), FadeIn(D))
        r = mreza_slike(vals, d=d).shift(RIGHT * 4.6)
        # rekonstrukcija: maskirani isečci malo zamućeni
        for k in range(n * n):
            if mask[k]:
                i, j = divmod(k, n)
                sus = vals[max(0, i - 1):i + 2, max(0, j - 1):j + 2].mean()
                r[k].set_fill(siva(0.55 * vals[i, j] + 0.45 * sus))
        a3 = Arrow(D.get_right(), r.get_left(), buff=0.2, color=BELA, stroke_width=3)
        r_t = Txt(L("rekonstrukcija", "reconstruction"), TEAL, 28).next_to(r, UP, buff=0.25)
        self.play(GrowArrow(a3), FadeIn(r, lag_ratio=0.01), Write(r_t), run_time=1.6)
        gub = T(r"\mathcal{L} = \sum_{k \in \text{" + L("maskirani", "masked") + r"}} \lVert \hat{x}_k - x_k \rVert^2", CRVENA, 32).next_to(r, DOWN, buff=0.35)
        self.play(Write(gub))
        self.wait(0.8)
        posle = Txt(L("posle pretreniranja dekoder se baca; enkoder ostaje kao izvor obeležja",
                      "after pretraining the decoder is discarded; the encoder stays as a feature extractor"), BELA, 28).to_edge(DOWN, buff=0.45)
        self.play(FadeOut(D), FadeOut(a2), FadeOut(a3), FadeOut(r), FadeOut(r_t), FadeOut(gub), Write(posle))
        self.play(E.animate.scale(1.15), Indicate(enc_t, color=TEAL))
        self.wait(2.5)


class LinearProbe(Scene):
    """Zamrznut enkoder daje ugrađivanja; linear probe uči samo pravu. Na novom skeneru oblak se pomeri."""

    def construct(self):
        rng = np.random.default_rng(11)
        ax = osa([-3, 3, 1], [-2.2, 2.2, 1], 7.0, 5.0, tips=False).shift(LEFT * 2.4 + DOWN * 0.2)
        ax.x_axis.set_opacity(0.25)
        ax.y_axis.set_opacity(0.25)
        nas = Txt(L("prostor ugrađivanja zamrznutog enkodera (projekcija u 2D)", "embedding space of a frozen encoder (2D projection)"), BELA, 28).to_edge(UP, buff=0.35)
        self.play(FadeIn(ax), Write(nas))
        m = 60
        a = rng.normal([-1.0, 0.5], 0.55, (m, 2))
        b = rng.normal([1.0, -0.4], 0.55, (m, 2))
        A = VGroup(*[Dot(ax.c2p(*p), radius=0.06, color=NEGATIVNI) for p in a])
        B = VGroup(*[Dot(ax.c2p(*p), radius=0.06, color=POZITIVNI) for p in b])
        leg = VGroup(VGroup(Dot(radius=0.08, color=NEGATIVNI), Txt(L("bez nalaza", "no finding"), NEGATIVNI, 26)).arrange(RIGHT, buff=0.12),
                     VGroup(Dot(radius=0.08, color=POZITIVNI), Txt(L("nalaz", "finding"), POZITIVNI, 26)).arrange(RIGHT, buff=0.12)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([4.4, 2.0, 0])
        self.play(FadeIn(A, lag_ratio=0.01), FadeIn(B, lag_ratio=0.01), FadeIn(leg), run_time=1.6)
        # prava w·z + b = 0, z = (x, y): y = 0.9x + 0.1
        pr = Line(ax.c2p(-1.9, -2.2), ax.c2p(2.6, 2.2), color=PRAG, stroke_width=5)
        t1 = VGroup(Txt(L("linear probe", "linear probe"), PRAG, 30),
                    T(r"\hat{p} = \sigma(\mathbf{w}^{\top}\mathbf{z} + b)", TEAL, 32),
                    Txt(L("uči se samo $\\mathbf{w}$ i $b$", "only $\\mathbf{w}$ and $b$ are learned"), BELA, 26),
                    Txt(L("enkoder se ne menja", "the encoder is not changed"), SIVA, 26)).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([4.4, -0.3, 0])
        self.play(Create(pr), Write(t1), run_time=1.8)
        self.wait(1.2)
        # pomak domena
        t2 = Txt(L("novi skener: svi slučajevi se pomere", "new scanner: all cases shift"), CRVENA, 28).to_edge(DOWN, buff=0.35)
        pom = ax.c2p(0.65, -0.6) - ax.c2p(0, 0)
        self.play(A.animate.shift(pom), B.animate.shift(pom), Write(t2), run_time=2.2)
        # obeleži pogrešno svrstane
        pogr = VGroup()
        # strana prave kroz p1, p2: znak 2D vektorskog proizvoda
        p1, p2 = np.array(ax.c2p(-1.9, -2.2)), np.array(ax.c2p(2.6, 2.2))
        def strana(c):
            u, v = p2 - p1, c - p1
            return np.sign(u[0] * v[1] - u[1] * v[0])
        for d in A:
            if strana(d.get_center()) < 0:
                pogr.add(Circle(0.13, color=CRVENA, stroke_width=3).move_to(d))
        for d in B:
            if strana(d.get_center()) > 0:
                pogr.add(Circle(0.13, color=CRVENA, stroke_width=3).move_to(d))
        self.play(Create(pogr, lag_ratio=0.05))
        t3 = Txt(L("ista prava, više grešaka: proveriti na novom centru", "same line, more errors: check at the new site"), CRVENA, 28).to_edge(DOWN, buff=0.35)
        self.play(Transform(t2, t3))
        self.wait(2.5)


# ---------------------------------------------------------------- slike


class Kontrastivno(Scene):
    """CLIP: parovi slika–tekst; dijagonala matrice sličnosti se privlači, ostalo odbija. Zero-shot preko upita."""

    def construct(self):
        n = 4
        d = 0.85
        slike = VGroup()
        for i in range(n):
            v = presek(8)
            v = np.roll(v, i - 1, axis=1) * (0.85 + 0.08 * i)
            slike.add(mreza_slike(v, d=0.09, okvir=False))
        slike.arrange(DOWN, buff=0.18)
        tekst = VGroup(*[Txt(s, ZUTA, 24) for s in L(["„lezija u desnom režnju“", "„bez nalaza“", "„uvećana jetra“", "„cista bubrega“"],
                                                     ["\\emph{lesion in right lobe}", "\\emph{no finding}", "\\emph{enlarged liver}", "\\emph{renal cyst}"])])
        mat = VGroup()
        for i in range(n):
            for j in range(n):
                s = Square(d, stroke_color=POZADINA, stroke_width=2, fill_color=ZELENA if i == j else "#555555", fill_opacity=0.85 if i == j else 1)
                s.move_to([j * d, -i * d, 0])
                mat.add(s)
        mat.move_to(ORIGIN + RIGHT * 0.3)
        for i in range(n):
            slike[i].next_to(mat[i * n], LEFT, buff=0.35)
        for j in range(n):
            tekst[j].rotate(PI / 4).next_to(mat[j], UP, buff=0.15).shift(RIGHT * 0.3)
        si = Txt(L("enkoder slike", "image encoder"), SLIKA, 26).next_to(slike, LEFT, buff=0.3).rotate(PI / 2)
        st = Txt(L("enkoder teksta", "text encoder"), ZUTA, 26).next_to(tekst, UP, buff=0.25)
        legt = VGroup(VGroup(Square(0.25, fill_color=ZELENA, fill_opacity=0.85, stroke_width=0), Txt(L("pravi par: privući", "true pair: pull together"), ZELENA, 24)).arrange(RIGHT, buff=0.12),
                      VGroup(Square(0.25, fill_color="#555555", fill_opacity=1, stroke_width=0), Txt(L("ostali parovi: odgurnuti", "other pairs: push apart"), BELA, 24)).arrange(RIGHT, buff=0.12)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(mat, DOWN, buff=0.35)
        levo = VGroup(slike, tekst, mat, si, st, legt)
        naslov_l = Txt(L("pretreniranje (CLIP, CONCH, BiomedCLIP)", "pretraining (CLIP, CONCH, BiomedCLIP)"), BELA, 30)

        # zero-shot
        nova = mreza_slike(presek(8), d=0.13, okvir=False)
        upiti = VGroup(Txt(L("„snimak sa lezijom“", "\\emph{an image with a lesion}"), ZUTA, 26), Txt(L("„snimak bez nalaza“", "\\emph{an image with no finding}"), ZUTA, 26)).arrange(DOWN, aligned_edge=LEFT, buff=0.6)
        sk = VGroup(T(zap(0.81), TEAL, 30), T(zap(0.19), SIVA, 30))
        desno = VGroup(nova, upiti).arrange(RIGHT, buff=0.6)
        for k in range(2):
            sk[k].next_to(upiti[k], RIGHT, buff=0.35)
        strel = VGroup(*[Line(nova.get_right(), upiti[k].get_left(), color=SIVA, stroke_width=2, buff=0.1) for k in range(2)])
        desno = VGroup(nova, upiti, sk, strel)
        naslov_d = Txt(L("zero-shot: bez treniranja na zadatku", "zero-shot: no training on the task"), BELA, 30)
        nap = Txt(L("osetljivo na formulaciju upita", "sensitive to prompt wording"), CRVENA, 24)
        D = VGroup(naslov_d, desno, nap).arrange(DOWN, buff=0.45)
        Lg = VGroup(naslov_l, levo).arrange(DOWN, buff=0.4)
        VGroup(Lg, D).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        sep = DashedLine(UP * 3.3, DOWN * 3.3, color=MREZA).move_to((Lg.get_right() + D.get_left()) / 2)
        self.add(Lg, D, sep)
        uklopi(self)


class SpektarAdaptacije(Scene):
    """Od zero-shot do finog podešavanja: koliko parametara se uči i koliko oznaka treba."""

    def construct(self):
        imena = L(["zero-shot", "linear probe", "lagani dekoder\\\\ili adapter (LoRA)", "fino podešavanje\\\\celog modela"],
                  ["zero-shot", "linear probe", "lightweight decoder\\\\or adapter (LoRA)", "full\\\\fine-tuning"])
        param = L(["0", "$\\sim 10^3$", "$\\sim 10^5$--$10^6$", "$\\sim 10^8$"], ["0", "$\\sim 10^3$", "$\\sim 10^5$--$10^6$", "$\\sim 10^8$"])
        h = [0.0, 0.8, 1.7, 2.9]
        boje = [SIVA, PRAG, TEAL, CRVENA]
        kol = VGroup()
        for k in range(4):
            enc = Rectangle(width=1.6, height=1.0, stroke_color=MODEL, stroke_width=2,
                            fill_color=MODEL if k == 3 else "#555555", fill_opacity=0.45 if k == 3 else 1)
            enc_t = Txt(L("enkoder", "encoder"), BELA, 22).move_to(enc)
            if k < 3:
                kat = Txt("\\textbf{*}", SIVA, 30).next_to(enc, UR, buff=-0.25)
            else:
                kat = VGroup()
            glava = Rectangle(width=1.6, height=0.18 if k == 1 else (0.45 if k == 2 else 0.01), stroke_width=0,
                              fill_color=boje[k], fill_opacity=0.9 if k in (1, 2) else 0).next_to(enc, UP, buff=0.05)
            stub = Rectangle(width=0.9, height=max(h[k], 0.03), stroke_width=0, fill_color=boje[k], fill_opacity=0.85)
            pt = Txt(param[k], boje[k], 26)
            ime = Txt(imena[k], BELA, 26)
            blok = VGroup(glava, enc, enc_t, kat)
            kol.add(VGroup(blok, stub, pt, ime))
        for k, c in enumerate(kol):
            c[0].move_to([-4.8 + 3.2 * k, 2.35, 0])
            c[1].move_to([-4.8 + 3.2 * k, 0, 0]).align_to(np.array([0, -2.2, 0]), DOWN)
            c[2].next_to(c[1], UP, buff=0.1)
            c[3].next_to(np.array([-4.8 + 3.2 * k, -2.2, 0]), DOWN, buff=0.25)
        osa_l = Line([-6.2, -2.2, 0], [6.2, -2.2, 0], color=BELA, stroke_width=2)
        lab = Txt(L("parametri koji se uče", "trainable parameters"), BELA, 26).rotate(PI / 2).move_to([-6.7, -0.8, 0])
        str_ = Arrow([-5.6, 3.55, 0], [5.6, 3.55, 0], buff=0, color=SIVA, stroke_width=3, max_tip_length_to_length_ratio=0.02)
        str_t = Txt(L("više oznaka, više računanja, veći rizik od preprilagođavanja", "more labels, more compute, higher risk of overfitting"), SIVA, 26).next_to(str_, UP, buff=0.1)
        nap = Txt(L("* zamrznut, ne menja se", "* frozen, not updated"), SIVA, 24).to_corner(DR, buff=0.3)
        self.add(osa_l, lab, str_, str_t, kol, nap)
        uklopi(self)


class EfikasnostOznaka(Scene):
    """Ilustrativne krive učenja: učinak naspram broja označenih slučajeva (log skala)."""

    def construct(self):
        ax = osa([1, 4, 1], [0.5, 1.0, 0.1], 8.0, 5.0, tips=False)
        g = mreza(ax, [2, 3, 4], [0.6, 0.7, 0.8, 0.9, 1.0])
        tx = VGroup(*[T(f"10^{{{k}}}", BELA, 26).next_to(ax.c2p(k, 0.5), DOWN, buff=0.15) for k in range(1, 5)])
        ty = VGroup(*[T(zap(v, 1), BELA, 24).next_to(ax.c2p(1, v), LEFT, buff=0.15) for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)])
        lx = Txt(L("broj označenih slučajeva u treningu", "number of labelled training cases"), BELA, 28).next_to(ax.x_axis, DOWN, buff=0.7)
        ly = Txt("AUROC", BELA, 28).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.75)

        def kriva(a, b, c, boja):
            return ax.plot(lambda x: 0.5 + a / (1 + np.exp(-(x - b) * c)), x_range=[1, 4], color=boja, stroke_width=5)

        k1 = kriva(0.42, 3.1, 2.2, CRVENA)
        k2 = kriva(0.42, 2.4, 2.4, NARANDZASTA)
        k3 = kriva(0.40, 1.5, 2.6, TEAL)
        leg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.6, color=TEAL, stroke_width=5), Txt(L("medicinski foundation model + linear probe", "medical foundation model + linear probe"), TEAL, 26)).arrange(RIGHT, buff=0.15),
            VGroup(Line(ORIGIN, RIGHT * 0.6, color=NARANDZASTA, stroke_width=5), Txt(L("ImageNet težine + fino podešavanje", "ImageNet weights + fine-tuning"), NARANDZASTA, 26)).arrange(RIGHT, buff=0.15),
            VGroup(Line(ORIGIN, RIGHT * 0.6, color=CRVENA, stroke_width=5), Txt(L("CNN od nule", "CNN from scratch"), CRVENA, 26)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(ax, RIGHT, buff=0.5).align_to(ax, UP)
        nap = VGroup(Txt(L("razlika je najveća kad oznaka ima malo", "the gap is largest when labels are scarce"), BELA, 26),
                     Txt(L("sa puno oznaka krive se približavaju", "with many labels the curves converge"), BELA, 26),
                     Txt(L("(ilustrativno; oblik zavisi od zadatka)", "(illustrative; the shape depends on the task)"), SIVA, 24)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).next_to(leg, DOWN, buff=0.6, aligned_edge=LEFT)
        self.add(g, ax, tx, ty, lx, ly, k1, k2, k3, leg, nap)
        uklopi(self)


class PromptSegmentacija(Scene):
    """SAM / MedSAM: korisnik da okvir ili tačku, model vrati masku."""

    def construct(self):
        def presek_slika(sirina=3.6):
            telo = Ellipse(width=sirina, height=sirina * 0.75, stroke_width=0, fill_color="#8a8a8a", fill_opacity=1)
            organ = Ellipse(width=sirina * 0.42, height=sirina * 0.3, stroke_width=0, fill_color="#b5b5b5", fill_opacity=1).shift(LEFT * sirina * 0.12 + UP * sirina * 0.03)
            kicma = Circle(sirina * 0.06, stroke_width=0, fill_color="#e8e8e8", fill_opacity=1).shift(DOWN * sirina * 0.24)
            lez = Ellipse(width=sirina * 0.17, height=sirina * 0.13, stroke_width=0, fill_color="#dcdcdc", fill_opacity=1).shift(RIGHT * sirina * 0.18 + UP * sirina * 0.08)
            pozad = Square(sirina * 1.05, stroke_width=0, fill_color="#1e1e1e", fill_opacity=1)
            return VGroup(pozad, telo, organ, kicma, lez)

        a = presek_slika()
        b = presek_slika()
        c = presek_slika()
        VGroup(a, b, c).arrange(RIGHT, buff=0.6)
        lez_b = b[4]
        okvir = Rectangle(width=lez_b.width * 1.5, height=lez_b.height * 1.6, stroke_color=PRAG, stroke_width=4).move_to(lez_b)
        tacka = Dot(c[2].get_center() + LEFT * 0.1, radius=0.09, color=ZELENA)
        mask_b = lez_b.copy().set_fill(PREDIKCIJA, 0.75).set_stroke(PREDIKCIJA, 3)
        mask_c = c[2].copy().set_fill(PREDIKCIJA, 0.6).set_stroke(PREDIKCIJA, 3)
        t_a = Txt(L("ulaz: presek", "input: slice"), SLIKA, 28).next_to(a, UP, buff=0.25)
        t_b = Txt(L("prompt: okvir $\\rightarrow$ maska", "prompt: box $\\rightarrow$ mask"), PRAG, 28).next_to(b, UP, buff=0.25)
        t_c = Txt(L("prompt: tačka $\\rightarrow$ maska", "prompt: point $\\rightarrow$ mask"), ZELENA, 28).next_to(c, UP, buff=0.25)
        nap = VGroup(Txt(L("model ne zna \\emph{šta} je lezija, nego \\emph{gde je granica} onoga što mu pokažete",
                           "the model does not know \\emph{what} a lesion is, only \\emph{where the boundary} of what you point at lies"), BELA, 26),
                     Txt(L("prompt bira čovek ili drugi model: tu ostaje odgovornost", "the prompt is chosen by a person or another model: that is where responsibility stays"), SIVA, 24)
                     ).arrange(DOWN, buff=0.15).next_to(VGroup(a, b, c), DOWN, buff=0.45)
        self.add(a, b, c, mask_b, okvir, mask_c, tacka, t_a, t_b, t_c, nap)
        uklopi(self)
