"""Slike i animacije za predavanje M2-1 „Zadaci analize medicinske slike“.

Pokretanje iz ovog foldera: bash render_zadaci.sh
Fantom je Shepp–Logan (scikit-image); CT presek glave je iz test podataka biblioteke pydicom.
"""
import numpy as np
from scipy import ndimage
from stil import *
from nastanak import u_sliku, kriva, normalizuj, strelica, fantom, zap, prozor, ct_glava, TAMNO, SIVA

RNG = np.random.default_rng(11)


def psnr(x, ref):
    mse = np.mean((x - ref) ** 2)
    return 10 * np.log10(1.0 / mse)


# ---------------------------------------------------------------------------
# Isti snimak, različiti izlazi
# ---------------------------------------------------------------------------
class IzlaziZadataka(Scene):
    def construct(self):
        n = 200
        f = fantom(n)
        h = 2.2
        paneli = Group(*[u_sliku(f, h) for _ in range(5)]).arrange(RIGHT, buff=0.35).shift(UP * 0.45 + RIGHT * 0.75)
        ok = VGroup(*[SurroundingRectangle(p, buff=0, color=MREZA, stroke_width=2) for p in paneli])

        def u_scenu(p, x, y):
            """Piksel (x = kolona, y = red) fantoma -> tačka na panelu p."""
            c = p.get_center()
            return c + np.array([(x / n - 0.5) * h, (0.5 - y / n) * h, 0])

        # 1 klasifikacija
        k_lab = Txt(L(r"„lezija: da“\\$p = 0{,}93$", r"``lesion: yes''\\$p = 0.93$"), ZUTA, 24).move_to(paneli[0].get_center() + DOWN * 0.05)
        k_box = BackgroundRectangle(k_lab, fill_color=POZADINA, fill_opacity=0.75, buff=0.08)
        # 2 detekcija: okviri oko malih elipsi pri dnu
        det = VGroup()
        for (x, y, w, hh) in [(78, 158, 16, 12), (98, 158, 12, 12), (118, 158, 16, 12)]:
            a = u_scenu(paneli[1], x - w / 2, y - hh / 2)
            b = u_scenu(paneli[1], x + w / 2, y + hh / 2)
            det.add(Rectangle(width=abs(b[0] - a[0]), height=abs(b[1] - a[1]), color=NARANDZASTA, stroke_width=3).move_to((a + b) / 2))
        # 3 segmentacija: dve velike tamne elipse
        seg = VGroup()
        for (x, y, rx, ry, ang) in [(78, 98, 16, 40, -18), (122, 98, 11, 31, 18)]:
            e = Ellipse(2 * rx / n * h, 2 * ry / n * h, stroke_width=0, fill_color=PLAVA, fill_opacity=0.55).rotate(np.deg2rad(ang)).move_to(u_scenu(paneli[2], x, y))
            seg.add(e)
        # 4 orijentiri (tačke)
        tacke = VGroup(*[Dot(u_scenu(paneli[3], x, y), radius=0.06, color=ROZE) for (x, y) in [(100, 22), (100, 178), (36, 100), (164, 100), (100, 60)]])
        # 5 merenje
        a, b = u_scenu(paneli[4], 36, 100), u_scenu(paneli[4], 164, 100)
        mer = VGroup(DoubleArrow(a, b, buff=0, color=ZELENA, stroke_width=3, tip_length=0.14),
                     Txt(L(r"$148$ mm", r"$148$ mm"), ZELENA, 24).next_to((a + b) / 2, UP, buff=0.08))
        naslovi = VGroup(
            Txt(L("klasifikacija", "classification"), ZUTA, 28),
            Txt(L("detekcija", "detection"), NARANDZASTA, 28),
            Txt(L("segmentacija", "segmentation"), PLAVA, 28),
            Txt(L("orijentiri", "landmarks"), ROZE, 28),
            Txt(L("merenje", "measurement"), ZELENA, 28),
        )
        izlaz = VGroup(
            Txt(L(r"oznaka ili\\verovatnoća", r"label or\\probability"), SIVA, 22),
            Txt(L(r"okviri ili tačke\\sa skorom", r"boxes or points\\with a score"), SIVA, 22),
            Txt(L(r"klasa za svaki\\piksel (maska)", r"a class for every\\pixel (mask)"), SIVA, 22),
            Txt(L(r"koordinate\\u mm", r"coordinates\\in mm"), SIVA, 22),
            Txt(L(r"broj sa\\jedinicom", r"a number\\with a unit"), SIVA, 22),
        )
        metrika = VGroup(
            Txt(L(r"AUC, osetljivost,\\specifičnost", r"AUC, sensitivity,\\specificity"), TEAL, 22),
            Txt(L(r"FROC, FP po slici", r"FROC, FP per image"), TEAL, 22),
            Txt(L(r"Dice, HD95", r"Dice, HD95"), TEAL, 22),
            Txt(L(r"greška u mm", r"error in mm"), TEAL, 22),
            Txt(L(r"MAE, Bland–Altman", r"MAE, Bland–Altman"), TEAL, 22),
        )
        for t, i, m, p in zip(naslovi, izlaz, metrika, paneli):
            t.next_to(p, UP, buff=0.2)
            i.next_to(p, DOWN, buff=0.25)
            m.next_to(i, DOWN, buff=0.25)
        lev = VGroup(Txt(L("izlaz:", "output:"), SIVA, 22).next_to(izlaz[0], LEFT, buff=0.3),
                     Txt(L("metrika (M3):", "metric (M3):"), TEAL, 22).next_to(metrika[0], LEFT, buff=0.3))
        self.add(paneli, ok, k_box, k_lab, det, seg, tacke, mer, naslovi, izlaz, metrika, lev)


# ---------------------------------------------------------------------------
# Restauracija: veći PSNR ne znači sačuvan nalaz
# ---------------------------------------------------------------------------
class RestauracijaPSNR(Scene):
    def construct(self):
        n = 200
        cisto = 0.85 * fantom(n)
        y, x = np.mgrid[0:n, 0:n]
        lez = ((x - 128) ** 2 + (y - 70) ** 2) < 2.2 ** 2
        cisto = cisto + 0.35 * lez
        sum_ = cisto + RNG.normal(0, 0.09, cisto.shape)
        glatko = ndimage.median_filter(sum_, 5)   # medijanski filtar: čuva ivice, briše sitne strukture
        p_sum, p_gl = psnr(np.clip(sum_, 0, 1), cisto), psnr(np.clip(glatko, 0, 1), cisto)

        def kontrast(img):
            okolina = (((x - 128) ** 2 + (y - 70) ** 2) < 8 ** 2) & ~(((x - 128) ** 2 + (y - 70) ** 2) < 4 ** 2)
            return float(img[lez].mean() - img[okolina].mean())

        h = 2.9
        razlika = glatko - cisto
        r = 0.25
        paneli = Group(u_sliku(np.clip(cisto, 0, 1), h), u_sliku(np.clip(sum_, 0, 1), h), u_sliku(np.clip(glatko, 0, 1), h), u_sliku(np.clip(razlika / (2 * r) + 0.5, 0, 1), h))
        paneli.arrange(RIGHT, buff=0.45).shift(UP * 0.3)
        ok = VGroup(*[SurroundingRectangle(p, buff=0, color=MREZA, stroke_width=2) for p in paneli])
        c = paneli[0].get_center()
        poz = c + np.array([(128 / n - 0.5) * h, (0.5 - 70 / n) * h, 0])
        krugovi = VGroup(*[Circle(0.2, color=ZUTA, stroke_width=2).move_to(poz + (p.get_center() - c)) for p in paneli])
        naslovi = VGroup(
            Txt(L("čista slika", "clean image"), ZELENA, 28),
            Txt(L("sa šumom", "noisy"), BELA, 28),
            Txt(L(r"medijanski filtar", r"median filter"), TEAL, 28),
            Txt(L(r"razlika: izlaz $-$ čista", r"difference: output $-$ clean"), CRVENA, 28),
        )
        brojevi = VGroup(
            Txt(L(r"kontrast lezije " + zap(kontrast(cisto), 2), r"lesion contrast " + zap(kontrast(cisto), 2)), ZUTA, 24),
            Txt(rf"PSNR {zap(p_sum, 1)} dB\\" + L(r"kontrast lezije ", r"lesion contrast ") + zap(kontrast(sum_), 2), BELA, 24),
            Txt(rf"PSNR {zap(p_gl, 1)} dB\\" + L(r"kontrast lezije ", r"lesion contrast ") + zap(kontrast(glatko), 2), TEAL, 24),
            Txt(L(r"lezija je uklonjena\\zajedno sa šumom", r"the lesion was removed\\together with the noise"), CRVENA, 24),
        )
        for t, b, p in zip(naslovi, brojevi, paneli):
            t.next_to(p, UP, buff=0.2)
            b.next_to(p, DOWN, buff=0.25)
        poruka = Txt(L(r"PSNR je porastao, a nalaz je nestao: restauracija se proverava i na malim strukturama i na slici razlike",
                       r"PSNR went up and the finding disappeared: check restoration on small structures and on the difference image"), BELA, 26).to_edge(DOWN, buff=0.3)
        if poruka.width > 13.5:
            poruka.scale_to_fit_width(13.5)
        self.add(paneli, ok, krugovi, naslovi, brojevi, poruka)


# ---------------------------------------------------------------------------
# Gausova i Laplasova piramida
# ---------------------------------------------------------------------------
def piramida(img, nivoa=4):
    g = [img]
    for _ in range(nivoa - 1):
        g.append(ndimage.zoom(ndimage.gaussian_filter(g[-1], 1.0), 0.5, order=1))
    lap = []
    for i in range(nivoa - 1):
        gore = ndimage.zoom(g[i + 1], np.array(g[i].shape) / np.array(g[i + 1].shape), order=1)
        lap.append(g[i] - gore)
    return g, lap


class Piramida(Scene):
    def construct(self):
        img = prozor(ct_glava(), 40, 120)
        g, lap = piramida(img, 4)
        vel = [2.6, 1.3, 0.65, 0.325]
        gornji = Group(*[u_sliku(g[i], vel[i]) for i in range(4)]).arrange(RIGHT, buff=0.35, aligned_edge=DOWN)
        donji = Group(*[u_sliku(np.clip(lap[i] / 0.35 + 0.5, 0, 1), vel[i]) for i in range(3)]).arrange(RIGHT, buff=0.35, aligned_edge=UP)
        gornji.move_to(UP * 1.75 + LEFT * 1.6)
        donji.next_to(gornji, DOWN, buff=0.55).align_to(gornji, LEFT)
        ok = VGroup(*[SurroundingRectangle(m, buff=0, color=MREZA, stroke_width=2) for m in [*gornji, *donji]])
        oz_g = VGroup(*[Txt(f"{512 // 2 ** i}", SIVA, 20).next_to(gornji[i], DOWN, buff=0.08) for i in range(4)])
        nas_g = Txt(L(r"Gausova piramida: niskopropusni filtar, pa decimacija", r"Gaussian pyramid: low-pass filter, then decimation"), TEAL, 28).next_to(gornji, UP, buff=0.25).align_to(gornji, LEFT)
        nas_d = Txt(L(r"Laplasova piramida: detalji izgubljeni na svakom koraku", r"Laplacian pyramid: the details lost at every step"), NARANDZASTA, 28).next_to(donji, DOWN, buff=0.25).align_to(donji, LEFT)
        desno = VGroup(
            Txt(L(r"grubi nivoi: oblik i položaj,\\malo podataka, brza pretraga", r"coarse levels: shape and position,\\little data, fast search"), BELA, 26),
            Txt(L(r"fini nivoi: ivice, tekstura,\\šum i sitne lezije", r"fine levels: edges, texture,\\noise and small lesions"), BELA, 26),
            Txt(L(r"zbir detalja i najgrubljeg\\nivoa vraća original", r"the sum of the details and the\\coarsest level restores the original"), SIVA, 24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).to_edge(RIGHT, buff=0.5).shift(DOWN * 0.2)
        self.add(gornji, donji, ok, oz_g, nas_g, nas_d, desno)


class PiramidaAnim(Scene):
    """Isti presek na sve grubljim nivoima, i detalji koji se pri tome gube."""

    def construct(self):
        img = prozor(ct_glava(), 40, 120)
        g, lap = piramida(img, 4)
        naslov = Txt(L("Multiveličinska analiza", "Multiscale analysis"), BELA, 40).to_edge(UP, buff=0.3)
        H = 4.6
        lev_pos, des_pos = np.array([-3.3, -0.3, 0]), np.array([3.3, -0.3, 0])
        cur = u_sliku(g[0], H).move_to(lev_pos)
        ok1 = SurroundingRectangle(cur, buff=0, color=MREZA, stroke_width=2)
        det = u_sliku(np.zeros_like(g[0]) + 0.5, H).move_to(des_pos)
        ok2 = SurroundingRectangle(det, buff=0, color=MREZA, stroke_width=2)
        l1 = Txt(L("nivo 0: 512 × 512", "level 0: 512 × 512"), TEAL, 30).next_to(ok1, DOWN, buff=0.2)
        l2 = Txt(L("izgubljeni detalji", "lost details"), NARANDZASTA, 30).next_to(ok2, DOWN, buff=0.2)
        self.play(FadeIn(naslov), FadeIn(cur), Create(ok1), FadeIn(l1), FadeIn(det), Create(ok2), FadeIn(l2))
        self.wait(1)
        for i in range(1, 4):
            novi = u_sliku(g[i], H).move_to(lev_pos)
            novi.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
            nd = u_sliku(np.clip(lap[i - 1] / 0.35 + 0.5, 0, 1), H).move_to(des_pos)
            nl = Txt(L(f"nivo {i}: {512 // 2 ** i} × {512 // 2 ** i}", f"level {i}: {512 // 2 ** i} × {512 // 2 ** i}"), TEAL, 30).move_to(l1)
            self.play(FadeTransform(cur, novi), FadeTransform(det, nd), Transform(l1, nl), run_time=1.2)
            cur, det = novi, nd
            self.wait(1.3)
        poruka = Txt(L(r"analiza se radi na nivou koji ima taman dovoljno informacija za zadatak", r"analysis is done at the level that has just enough information for the task"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(poruka))
        self.wait(2.5)
