"""Animacije i slike za predavanje „Multimodalni i generativni modeli u medicinskoj slici“.

Srpska i engleska verzija:
    manim -qh multimodalni.py Difuzija
    AMS_LANG=en manim -qh multimodalni.py Difuzija
Spisak i kopiranje u predavanje: render_multimodalni.sh
Sve slike i brojevi su sintetički i ilustrativni.
"""
import numpy as np
from stil import *
from transformeri import presek, siva, mreza_slike, uklopi, zap, SIVA


def kutija(tekst, boja, w=2.4, h=1.1, size=26):
    r = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_color=boja, stroke_width=3, fill_color=boja, fill_opacity=0.12)
    t = Txt(tekst, boja, size).move_to(r)
    if t.width > w - 0.2:
        t.scale_to_fit_width(w - 0.2)
    return VGroup(r, t)


class Difuzija(Scene):
    """Napred: šum se dodaje dok slika ne nestane. Nazad: model uklanja šum korak po korak i pravi NOVU sliku."""

    def construct(self):
        n = 16
        x0 = presek(n)
        rng = np.random.default_rng(2)
        eps = rng.normal(0, 0.35, (n, n))
        ab = [1.0, 0.75, 0.45, 0.18, 0.0]
        d = 0.115
        xs = [-5.2, -2.6, 0.0, 2.6, 5.2]

        def slika(v):
            return mreza_slike(np.clip(v, 0, 1), d=d, okvir=False)

        naslov = Txt(L("napred: dodavanje šuma (fiksno, bez učenja)", "forward: adding noise (fixed, no learning)"), BELA, 30).to_edge(UP, buff=0.35)
        self.play(Write(naslov))
        red1 = VGroup()
        for k, a in enumerate(ab):
            v = np.sqrt(a) * x0 + np.sqrt(1 - a) * (0.45 + eps)
            red1.add(slika(v).move_to([xs[k], 1.95, 0]))
        tlab = VGroup(*[T(f"t={k}" if k < 4 else "t=T", SIVA, 24).next_to(red1[k], DOWN, buff=0.12) for k in range(5)])
        self.play(FadeIn(red1[0]), FadeIn(tlab[0]))
        for k in range(1, 5):
            a = Arrow(red1[k - 1].get_right(), red1[k].get_left(), buff=0.12, color=SIVA, stroke_width=3)
            self.play(GrowArrow(a), FadeIn(red1[k]), FadeIn(tlab[k]), run_time=0.7)
        f1 = T(r"x_t = \sqrt{\bar\alpha_t}\,x_0 + \sqrt{1-\bar\alpha_t}\,\varepsilon", BELA, 32).move_to([0, 0.42, 0])
        self.play(Write(f1))
        self.wait(0.8)

        # nazad
        naslov2 = Txt(L("nazad: model uči da ukloni šum, korak po korak", "reverse: the model learns to remove noise, step by step"), TEAL, 30).move_to([0, -0.3, 0])
        self.play(Write(naslov2))
        x_novo = np.roll(presek(n), 2, axis=1) * 0.97
        x_novo[3:6, 9:12] = np.clip(x_novo[3:6, 9:12] + 0.35, 0, 1)
        eps2 = rng.normal(0, 0.35, (n, n))
        red2 = VGroup()
        for k, a in enumerate(ab):
            v = np.sqrt(a) * x_novo + np.sqrt(1 - a) * (0.45 + eps2)
            red2.add(slika(v).move_to([xs[k], -1.75, 0]))
        self.play(FadeIn(red2[4]))
        for k in range(3, -1, -1):
            a = Arrow(red2[k + 1].get_left(), red2[k].get_right(), buff=0.12, color=TEAL, stroke_width=3)
            self.play(GrowArrow(a), FadeIn(red2[k]), run_time=0.7)
        f2 = T(r"\mathcal{L} = \lVert \varepsilon - \varepsilon_\theta(x_t, t, c) \rVert^2", CRVENA, 30).move_to([0.3, -3.3, 0])
        uslov = Txt(L("$c$: uslov (tekst, klasa, maska)", "$c$: condition (text, class, mask)"), NARANDZASTA, 26).next_to(f2, RIGHT, buff=0.5)
        self.play(Write(f2), FadeIn(uslov))
        nap = Txt(L("nova slika, ne kopija originala", "a new image, not a copy of the original"), TEAL, 24).next_to(red2[0], DOWN, buff=0.2)
        self.play(Indicate(red2[0], color=TEAL, scale_factor=1.08), FadeIn(nap))
        self.wait(2.5)


class ZeroShotUpiti(Scene):
    """Ista slika, isti model, različita formulacija upita: tačnost se jako menja."""

    def construct(self):
        naslov = Txt(L("zero-shot: isti model, isti test skup, drugi upit", "zero-shot: same model, same test set, different prompt"), BELA, 30).to_edge(UP, buff=0.35)
        self.play(Write(naslov))
        upiti = L(["„pneumotoraks“", "„RTG sa pneumotoraksom“", "„kolabirano plućno krilo“", "„vazduh u pleuralnom prostoru“", "„RTG grudnog koša: pneumotoraks prisutan“"],
                  ["\\emph{pneumothorax}", "\\emph{x-ray with pneumothorax}", "\\emph{collapsed lung}", "\\emph{air in the pleural space}", "\\emph{chest x-ray: pneumothorax present}"])
        vr = [0.62, 0.71, 0.55, 0.66, 0.78]
        ax = osa([0.5, 1.0, 0.1], [0, 6, 1], 6.0, 4.4, tips=False).shift(RIGHT * 2.2 + DOWN * 0.05)
        ax.y_axis.set_opacity(0)
        g = mreza(ax, [0.6, 0.7, 0.8, 0.9, 1.0], [])
        tx = VGroup(*[T(zap(v, 1), BELA, 24).next_to(ax.c2p(v, 0), DOWN, buff=0.12) for v in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)])
        lx = Txt("AUROC", BELA, 26).next_to(tx, DOWN, buff=0.2)
        self.play(FadeIn(g), FadeIn(ax), FadeIn(tx), FadeIn(lx))
        stubovi = VGroup()
        for k, (u, v) in enumerate(zip(upiti, vr)):
            y = 5.3 - k * 1.0
            lab = Txt(u, ZUTA, 24).next_to(ax.c2p(0.5, y), LEFT, buff=0.2)
            st = Rectangle(width=ax.c2p(v, 0)[0] - ax.c2p(0.5, 0)[0], height=0.5, stroke_width=0, fill_color=TEAL, fill_opacity=0.85)
            st.move_to(ax.c2p(0.5, y), aligned_edge=LEFT)
            vt = T(zap(v), TEAL, 24).next_to(st, RIGHT, buff=0.1)
            self.play(FadeIn(lab), GrowFromEdge(st, LEFT), FadeIn(vt), run_time=0.6)
            stubovi.add(VGroup(lab, st, vt))
        lp = DashedLine(ax.c2p(0.86, -0.1), ax.c2p(0.86, 5.9), color=NARANDZASTA, stroke_width=4)
        lp_t = Txt(L("linear probe, 100 oznaka", "linear probe, 100 labels"), NARANDZASTA, 24).next_to(lp, UP, buff=0.1)
        self.play(Create(lp), Write(lp_t))
        nap = Txt(L("raspon od 0,23 samo zbog reči; upit se bira na validaciji, ne na testu",
                    "a spread of 0.23 from wording alone; choose the prompt on validation, not on test"), CRVENA, 26).to_edge(DOWN, buff=0.3)
        self.play(Write(nap))
        ilu = Txt(L("(ilustrativni brojevi)", "(illustrative numbers)"), SIVA, 22).next_to(naslov, DOWN, buff=0.1)
        self.play(FadeIn(ilu))
        self.wait(2.5)


class Memorizacija(Scene):
    """Za svaki sintetički snimak traži se najbliži trening snimak; previše blizu znači kopiju."""

    def construct(self):
        rng = np.random.default_rng(4)
        naslov = Txt(L("da li generator pravi nove snimke ili kopira trening skup?", "does the generator make new scans or copy the training set?"), BELA, 30).to_edge(UP, buff=0.35)
        self.play(Write(naslov))
        ax = osa([-3, 3, 1], [-2.2, 2.2, 1], 6.4, 4.6, tips=False).shift(LEFT * 3.0 + DOWN * 0.3)
        ax.set_opacity(0.2)
        trening = rng.normal(0, 1.0, (40, 2)) * [1.0, 0.75]
        T_ = VGroup(*[Dot(ax.c2p(*p), radius=0.07, color=PLAVA) for p in trening])
        lt = VGroup(Dot(radius=0.08, color=PLAVA), Txt(L("trening snimci (ugrađivanja)", "training scans (embeddings)"), PLAVA, 24)).arrange(RIGHT, buff=0.12)
        ls = VGroup(Dot(radius=0.08, color=LJUBICASTA), Txt(L("sintetički snimci", "synthetic scans"), LJUBICASTA, 24)).arrange(RIGHT, buff=0.12)
        lk = VGroup(Circle(0.1, color=CRVENA, stroke_width=3), Txt(L("skoro kopija", "near copy"), CRVENA, 24)).arrange(RIGHT, buff=0.12)
        leg = VGroup(lt, ls, lk).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.6, -2.55, 0])
        self.play(FadeIn(ax), FadeIn(T_, lag_ratio=0.02), FadeIn(lt))
        # sintetički: deo novih, deo vrlo blizu trening tačaka
        novi = rng.normal(0, 1.0, (60, 2)) * [1.0, 0.75]
        novi = np.array([q for q in novi if np.min(np.linalg.norm(trening - q, axis=1)) > 0.12][:14])
        kop = trening[rng.choice(40, 8, replace=False)] + rng.normal(0, 0.02, (8, 2))
        sint = np.vstack([novi, kop])
        S = VGroup(*[Dot(ax.c2p(*p), radius=0.07, color=LJUBICASTA) for p in sint])
        self.play(FadeIn(S, lag_ratio=0.05), FadeIn(ls), run_time=1.5)
        dist = []
        lin = VGroup()
        for p in sint:
            dd = np.linalg.norm(trening - p, axis=1)
            j = int(np.argmin(dd))
            dist.append(dd[j])
            lin.add(Line(ax.c2p(*p), ax.c2p(*trening[j]), color=SIVA, stroke_width=2))
        self.play(Create(lin, lag_ratio=0.05), run_time=1.5)
        prag = 0.07
        kr = VGroup(*[Circle(0.16, color=CRVENA, stroke_width=3).move_to(S[k]) for k in range(len(sint)) if dist[k] < prag])
        self.play(Create(kr), FadeIn(lk))

        # histogram udaljenosti do najbližeg
        bins = np.linspace(0, 1.0, 11)
        hist, _ = np.histogram(np.minimum(dist, 0.999), bins)
        hx = osa([0, 1.0, 0.25], [0, int(hist.max()) + 1, 2], 4.6, 3.0, tips=False).shift(RIGHT * 3.6 + UP * 0.2)
        bw = hx.c2p(bins[1], 0)[0] - hx.c2p(bins[0], 0)[0]
        st = VGroup()
        for k, h in enumerate(hist):
            if h == 0:
                continue
            r = Rectangle(width=bw * 0.92, height=hx.c2p(0, h)[1] - hx.c2p(0, 0)[1], stroke_width=0,
                          fill_color=CRVENA if bins[k] < prag else LJUBICASTA, fill_opacity=0.85)
            r.move_to(hx.c2p((bins[k] + bins[k + 1]) / 2, 0), aligned_edge=DOWN)
            st.add(r)
        hl = Txt(L("udaljenost do najbližeg trening snimka", "distance to the nearest training scan"), BELA, 24).next_to(hx, DOWN, buff=0.2)
        pr = DashedLine(hx.c2p(prag, 0), hx.c2p(prag, int(hist.max()) + 1), color=NARANDZASTA, stroke_width=4)
        prt = Txt(L("prag", "threshold"), NARANDZASTA, 24).next_to(pr, UP, buff=0.1).shift(RIGHT * 0.3)
        self.play(FadeIn(hx), FadeIn(hl), LaggedStart(*[GrowFromEdge(r, DOWN) for r in st], lag_ratio=0.1))
        self.play(Create(pr), FadeIn(prt))
        nap = Txt(L("kopije otkrivaju pacijente: sintetički skup nije automatski anoniman",
                    "copies reveal patients: a synthetic dataset is not automatically anonymous"), CRVENA, 26).to_edge(DOWN, buff=0.3)
        self.play(Write(nap))
        self.wait(2.5)


# ---------------------------------------------------------------- slike


class IzvestajOznake(Scene):
    """Izveštaj kao slab nadzor: iz teksta se izvlače oznake, uz negaciju i nesigurnost."""

    def construct(self):
        if JEZIK == "en":
            redovi = [(r"No \textbf{pneumothorax}.", "pneumothorax", L("negativno", "negative"), ZUTA),
                      (r"Possible subtle \textbf{consolidation} at the right base.", "consolidation", L("nesigurno", "uncertain"), NARANDZASTA),
                      (r"Enlarged \textbf{cardiac silhouette}.", "cardiomegaly", L("pozitivno", "positive"), PLAVA),
                      (r"Compared with the prior study, \textbf{effusion} has resolved.", "effusion", L("negativno", "negative"), ZUTA)]
        else:
            redovi = [(r"Bez znakova \textbf{pneumotoraksa}.", "pneumotoraks", "negativno", ZUTA),
                      (r"Moguća diskretna \textbf{konsolidacija} bazalno desno.", "konsolidacija", "nesigurno", NARANDZASTA),
                      (r"Uvećana \textbf{srčana senka}.", "kardiomegalija", "pozitivno", PLAVA),
                      (r"U odnosu na prethodni snimak \textbf{izliv} se povukao.", "izliv", "negativno", ZUTA)]
        nas_l = Txt(L("izveštaj radiologa", "radiologist's report"), BELA, 30)
        tekst = VGroup(*[Txt(r[0], BELA, 28) for r in redovi]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        papir = SurroundingRectangle(tekst, buff=0.35, color=SIVA, stroke_width=2, corner_radius=0.1)
        Lg = VGroup(nas_l, VGroup(papir, tekst)).arrange(DOWN, buff=0.3)
        nas_d = Txt(L("izvučena oznaka", "extracted label"), BELA, 30)
        oz = VGroup()
        for r in redovi:
            oz.add(VGroup(Txt(r[1], BELA, 26), Txt(r[2], r[3], 26)).arrange(RIGHT, buff=0.3))
        D = VGroup(nas_d, oz).arrange(DOWN, buff=0.3)
        VGroup(Lg, D).arrange(RIGHT, buff=1.4, aligned_edge=UP)
        for k in range(len(redovi)):
            oz[k].match_y(tekst[k]).align_to(nas_d, LEFT)
        str_ = VGroup(*[Arrow(papir.get_right() + [0, tekst[k].get_y() - papir.get_y(), 0], oz[k].get_left(), buff=0.15, color=SIVA, stroke_width=2) for k in range(len(redovi))])
        nap = VGroup(Txt(L("negacija, nesigurnost i poređenje sa prethodnim snimkom su glavni izvori greške",
                           "negation, uncertainty and comparison with a prior study are the main sources of error"), CRVENA, 26),
                     Txt(L("oznake su jeftine i brojne, ali šumne: to je \\emph{slab} nadzor",
                           "labels are cheap and plentiful, but noisy: this is \\emph{weak} supervision"), SIVA, 24)).arrange(DOWN, buff=0.15)
        nap.next_to(VGroup(Lg, D), DOWN, buff=0.5)
        self.add(Lg, D, str_, nap)
        uklopi(self)


class VLMArhitektura(Scene):
    """Vizuelno-jezički model: enkoder slike, projekcija u tokene, jezički model koji piše izveštaj."""

    def construct(self):
        sl = mreza_slike(presek(16), d=0.13, okvir=False)
        sl_t = Txt(L("slika", "image"), SLIKA, 26).next_to(sl, UP, buff=0.15)
        enc = kutija(L("enkoder slike", "image encoder"), MODEL, 2.4, 1.0)
        proj = kutija(L("projekcija", "projection"), SIVA, 1.9, 1.0)
        tok_v = VGroup(*[Square(0.26, stroke_width=1, stroke_color=POZADINA, fill_color=MODEL, fill_opacity=0.7) for _ in range(5)]).arrange(RIGHT, buff=0.04)
        tok_t = VGroup(*[Square(0.26, stroke_width=1, stroke_color=POZADINA, fill_color=ZUTA, fill_opacity=0.7) for _ in range(4)]).arrange(RIGHT, buff=0.04)
        tok = VGroup(tok_v, tok_t).arrange(RIGHT, buff=0.12)
        llm = kutija(L("jezički model (LLM)", "language model (LLM)"), LJUBICASTA, 3.2, 1.1)
        izl = Txt(L("„Mali pneumotoraks apikalno desno.“", "\\emph{Small right apical pneumothorax.}"), LJUBICASTA, 26)
        sl.move_to([-5.0, 1.6, 0]); sl_t.next_to(sl, UP, buff=0.15)
        enc.move_to([-1.9, 1.6, 0]); proj.move_to([1.3, 1.6, 0])
        red = VGroup(VGroup(sl, sl_t), enc, proj)
        tok.move_to([1.3, -0.4, 0])
        upit = Txt(L("upit: „Opiši nalaz.“", "prompt: \\emph{Describe the findings.}"), ZUTA, 24).next_to(tok_t, DOWN, buff=0.25)
        llm.move_to([-3.0, -0.4, 0])
        izl.next_to(llm, DOWN, buff=0.6)
        box = Rectangle(width=0.5, height=0.4, stroke_color=CRVENA, stroke_width=3).move_to(sl.get_center() + [0.3, 0.35, 0])
        a = [Arrow(sl.get_right(), enc.get_left(), buff=0.15, color=BELA, stroke_width=3),
             Arrow(enc.get_right(), proj.get_left(), buff=0.15, color=BELA, stroke_width=3),
             Arrow(proj.get_bottom(), tok_v.get_top(), buff=0.15, color=BELA, stroke_width=3),
             Arrow(tok.get_left(), llm.get_right(), buff=0.15, color=BELA, stroke_width=3),
             Arrow(llm.get_bottom(), izl.get_top(), buff=0.15, color=BELA, stroke_width=3)]
        gr = Txt(L("uzemljen izveštaj: nalaz + mesto na slici (MAIRA-2)", "grounded report: finding + location in the image (MAIRA-2)"), CRVENA, 24).next_to(izl, DOWN, buff=0.25)
        primeri = Txt(L("primeri: MedGemma, MAIRA-2, LLaVA-Med", "examples: MedGemma, MAIRA-2, LLaVA-Med"), SIVA, 24).next_to(upit, DOWN, buff=0.6)
        self.add(red, tok, upit, llm, izl, box, gr, primeri, *a)
        uklopi(self)


class LatentnaDifuzija(Scene):
    """Latentna difuzija: enkoder sabija sliku, difuzija radi u malom prostoru, dekoder vraća sliku."""

    def construct(self):
        x = mreza_slike(presek(16), d=0.13, okvir=False)
        x_t = T("x", SLIKA, 32).next_to(x, UP, buff=0.15)
        E = kutija(L("enkoder $E$", "encoder $E$"), MODEL, 1.9, 1.0)
        z = mreza_slike(presek(4), d=0.3)
        z_t = T("z", TEAL, 32).next_to(z, UP, buff=0.15)
        rng = np.random.default_rng(1)
        zn = mreza_slike(np.clip(0.45 + rng.normal(0, 0.3, (4, 4)), 0, 1), d=0.3)
        zn_t = T("z_T", SIVA, 32).next_to(zn, UP, buff=0.15)
        Dif = kutija(L("difuzija u latentnom prostoru", "diffusion in latent space"), CRVENA, 3.4, 1.0, 24)
        Dd = kutija(L("dekoder $D$", "decoder $D$"), MODEL, 1.9, 1.0)
        xh = mreza_slike(np.roll(presek(16), 2, axis=1), d=0.13, okvir=False)
        xh_t = T(r"\hat{x}", PREDIKCIJA, 32).next_to(xh, UP, buff=0.15)
        gornji = VGroup(VGroup(x, x_t), E, VGroup(z, z_t)).arrange(RIGHT, buff=0.7)
        donji = VGroup(VGroup(zn, zn_t), Dif, Dd, VGroup(xh, xh_t)).arrange(RIGHT, buff=0.6)
        VGroup(gornji, donji).arrange(DOWN, buff=1.2, aligned_edge=LEFT)
        uslov = VGroup(Txt(L("uslov $c$", "condition $c$"), NARANDZASTA, 26),
                       Txt(L("tekst izveštaja, klasa, maska, drugi modalitet", "report text, class, mask, another modality"), NARANDZASTA, 22)).arrange(DOWN, buff=0.08)
        uslov.next_to(Dif, DOWN, buff=0.5)
        str_ = VGroup(Arrow(x.get_right(), E.get_left(), buff=0.12, color=BELA, stroke_width=3),
                      Arrow(E.get_right(), z.get_left(), buff=0.12, color=BELA, stroke_width=3),
                      Arrow(zn.get_right(), Dif.get_left(), buff=0.12, color=BELA, stroke_width=3),
                      Arrow(Dif.get_right(), Dd.get_left(), buff=0.12, color=BELA, stroke_width=3),
                      Arrow(Dd.get_right(), xh.get_left(), buff=0.12, color=BELA, stroke_width=3),
                      Arrow(uslov.get_top(), Dif.get_bottom(), buff=0.1, color=NARANDZASTA, stroke_width=3))
        nap1 = Txt(L("trening: autoenkoder uči $E$ i $D$", "training: the autoencoder learns $E$ and $D$"), SIVA, 24).next_to(gornji, RIGHT, buff=0.5)
        nap2 = Txt(L("generisanje: šum $\\rightarrow$ $z$ $\\rightarrow$ slika", "generation: noise $\\rightarrow$ $z$ $\\rightarrow$ image"), SIVA, 24).next_to(nap1, DOWN, buff=0.2, aligned_edge=LEFT)
        nap3 = Txt(L("primeri: Stable Diffusion, RoentGen, MONAI Generative", "examples: Stable Diffusion, RoentGen, MONAI Generative"), SIVA, 24).next_to(nap2, DOWN, buff=0.2, aligned_edge=LEFT)
        self.add(gornji, donji, uslov, str_, nap1, nap2, nap3)
        uklopi(self)


class Halucinacija(Scene):
    """Generativna restauracija: lepa slika može da izgubi malu leziju ili izmisli strukturu."""

    def construct(self):
        n = 32
        y, xg = np.mgrid[0:n, 0:n] + 0.5
        xx = (xg / n - 0.5) * 2
        yy = (y / n - 0.5) * 2
        telo = ((xx / 0.92) ** 2 + (yy / 0.78) ** 2) < 1
        organ = (((xx + 0.25) / 0.42) ** 2 + ((yy - 0.05) / 0.36) ** 2) < 1
        mala = ((xx - 0.42) ** 2 + (yy + 0.25) ** 2) < 0.012
        orig = np.where(telo, 0.42, 0.06) + 0.18 * organ + 0.4 * mala
        rng = np.random.default_rng(9)
        sum_ = np.clip(orig + rng.normal(0, 0.16, (n, n)), 0, 1)
        rest = np.where(telo, 0.42, 0.06) + 0.18 * organ
        izm = ((xx + 0.05) ** 2 + (yy - 0.5) ** 2) < 0.01
        rest = rest + 0.3 * izm
        d = 0.105
        a = mreza_slike(np.clip(orig, 0, 1), d=d, okvir=False)
        b = mreza_slike(sum_, d=d, okvir=False)
        c = mreza_slike(np.clip(rest, 0, 1), d=d, okvir=False)
        VGroup(a, b, c).arrange(RIGHT, buff=0.8)
        def pos(g, i, j):
            return g[i * n + j].get_center()
        k1 = Circle(0.32, color=ZELENA, stroke_width=3).move_to(pos(a, 12, 22))
        k2 = Circle(0.32, color=CRVENA, stroke_width=3).move_to(pos(c, 12, 22))
        k3 = Circle(0.3, color=NARANDZASTA, stroke_width=3).move_to(pos(c, 24, 15))
        t = [Txt(L("referenca: mala lezija", "reference: small lesion"), ZELENA, 26).next_to(a, UP, buff=0.25),
             Txt(L("ulaz sa šumom", "noisy input"), SIVA, 26).next_to(b, UP, buff=0.25),
             Txt(L("generativna restauracija", "generative restoration"), TEAL, 26).next_to(c, UP, buff=0.25)]
        l2 = Txt(L("lezija nestala", "lesion gone"), CRVENA, 24).next_to(c, DOWN, buff=0.15)
        l3 = Txt(L("izmišljena struktura", "invented structure"), NARANDZASTA, 24).next_to(l2, DOWN, buff=0.08)
        nap = VGroup(Txt(L("slika izgleda čisto i ima dobar PSNR, ali nije verna", "the image looks clean and has a good PSNR, but it is not faithful"), BELA, 26),
                     Txt(L("proverite male strukture posebno i merite korisnost za zadatak", "check small structures separately and measure task usefulness"), SIVA, 24)).arrange(DOWN, buff=0.12)
        nap.next_to(VGroup(a, b, c, l3), DOWN, buff=0.35)
        self.add(a, b, c, k1, k2, k3, *t, l2, l3, nap)
        uklopi(self)


class CurenjeSinteza(Scene):
    """Generator treniran na celom skupu prenosi informaciju o testu u trening."""

    def construct(self):
        def tok(naslov, boja, generator_na, ok):
            sk = kutija(L("ceo skup", "whole dataset"), BELA, 2.2, 0.8, 24)
            tr = kutija(L("trening", "training"), PLAVA, 1.8, 0.8, 24)
            te = kutija("test", ZUTA, 1.5, 0.8, 24)
            gen = kutija(L("generator", "generator"), LJUBICASTA, 2.0, 0.8, 24)
            sy = kutija(L("sintetički", "synthetic"), LJUBICASTA, 2.0, 0.8, 24)
            mdl = kutija(L("klasifikator", "classifier"), MODEL, 2.2, 0.8, 24)
            sk.move_to([0, 1.6, 0])
            tr.move_to([-1.3, 0.3, 0])
            te.move_to([1.6, 0.3, 0])
            gen.move_to([-3.6, -0.9, 0])
            sy.move_to([-3.6, -2.2, 0])
            mdl.move_to([-0.6, -2.2, 0])
            a = [Arrow(sk.get_bottom(), tr.get_top(), buff=0.1, color=SIVA, stroke_width=3),
                 Arrow(sk.get_bottom(), te.get_top(), buff=0.1, color=SIVA, stroke_width=3),
                 Arrow(gen.get_bottom(), sy.get_top(), buff=0.1, color=LJUBICASTA, stroke_width=3),
                 Arrow(sy.get_right(), mdl.get_left(), buff=0.1, color=LJUBICASTA, stroke_width=3),
                 Arrow(tr.get_bottom(), mdl.get_top(), buff=0.1, color=PLAVA, stroke_width=3),
                 Arrow(te.get_bottom() + DOWN * 0.05, mdl.get_right() + RIGHT * 0.05, buff=0.1, color=ZUTA, stroke_width=3)]
            izvor = sk if generator_na == "ceo" else tr
            ag = Arrow(izvor.get_left(), gen.get_top(), buff=0.1, color=CRVENA if not ok else LJUBICASTA, stroke_width=4)
            evl = Txt(L("evaluacija", "evaluation"), ZUTA, 20).next_to(a[5], RIGHT, buff=0.05)
            nas = Txt(naslov, boja, 30).move_to([-0.8, 2.75, 0])
            g = VGroup(nas, sk, tr, te, gen, sy, mdl, *a, ag, evl)
            return g
        lose = tok(L("pogrešno: generator vidi i test", "wrong: the generator also sees the test set"), CRVENA, "ceo", False)
        dobro = tok(L("ispravno: generator samo na treningu", "correct: generator on training only"), ZELENA, "trening", True)
        VGroup(lose, dobro).arrange(RIGHT, buff=1.2)
        sep = DashedLine(UP * 3.2, DOWN * 3.2, color=MREZA).move_to((lose.get_right() + dobro.get_left()) / 2)
        nap = Txt(L("isto važi za normalizaciju, izbor upita i podešavanje generatora", "the same holds for normalisation, prompt choice and generator tuning"), SIVA, 26).next_to(VGroup(lose, dobro), DOWN, buff=0.4)
        self.add(lose, dobro, sep, nap)
        uklopi(self)
