"""Slike i animacije za predavanje M1-2 „Šta slika nosi sa sobom: šum, obrada i geometrija“.

Pokretanje iz ovog foldera: bash render_geometrija.sh
Potrebno uz manim: numpy, scipy, scikit-image.
Sintetički rendgenski snimak je projekcija Shepp–Loganovog fantoma (I = N0 · e^{-p}),
a sintetički 3D volumen je elipsoid sa dve sfere; oba služe samo za ilustraciju.
"""
import numpy as np
from scipy import ndimage
from stil import *
from nastanak import u_sliku, kriva, normalizuj, strelica, kutija, fantom, zap, TAMNO, SIVA

RNG = np.random.default_rng(7)


def projekcija(n=220):
    """Linijski integral atenuacije p(x, y) za sintetički snimak."""
    return 2.6 * fantom(n) + 0.25


def sirovo(p, N0, rng=RNG):
    """Broj fotona na detektoru: Poisson oko N0 · e^{-p}."""
    return rng.poisson(N0 * np.exp(-p)).astype(float)


def log_slika(I, N0):
    return -np.log(np.maximum(I, 0.5) / N0)


def za_prikaz(p):
    """Uprošćena obrada za prikaz: izoštravanje (unsharp mask) i LUT (gama), pa normalizacija."""
    blur = ndimage.gaussian_filter(p, 3)
    ostro = p + 1.2 * (p - blur)
    x = normalizuj(np.clip(ostro, np.percentile(ostro, 1), np.percentile(ostro, 99.5)))
    return x ** 0.8


def lokalna_std(img, r=4):
    m = ndimage.uniform_filter(img, 2 * r + 1)
    m2 = ndimage.uniform_filter(img ** 2, 2 * r + 1)
    return np.sqrt(np.maximum(m2 - m ** 2, 0))


def ose_bez_strelica(x_range, y_range, xl, yl):
    ax = Axes(x_range=x_range, y_range=y_range, x_length=xl, y_length=yl,
              axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False})
    return ax


# ---------------------------------------------------------------------------
# Šum i doza
# ---------------------------------------------------------------------------
class SumDoza(Scene):
    def construct(self):
        p = projekcija()
        doze = [30, 300, 3000]
        kol = Group()
        for N0 in doze:
            im = u_sliku(za_prikaz(log_slika(sirovo(p, N0), N0)), 2.85)
            ok = SurroundingRectangle(im, buff=0, color=MREZA, stroke_width=2)
            nas = T(rf"N_0 = {N0}", ZUTA, 32).next_to(im, UP, buff=0.15)
            snr = T(rf"\mathrm{{SNR}} \approx \sqrt{{N}} \approx {int(round(np.sqrt(N0 * np.exp(-0.25))))}", TEAL, 30).next_to(im, DOWN, buff=0.2)
            kol.add(Group(nas, im, ok, snr))
        kol.arrange(RIGHT, buff=0.45).to_edge(LEFT, buff=0.3).shift(UP * 0.3)
        ax = ose_bez_strelica([1, 3.8, 1], [0.4, 2.0, 1], 2.6, 2.4).next_to(kol, RIGHT, buff=0.6).shift(DOWN * 0.1)
        xs = np.linspace(1, 3.8, 80)
        k = kriva(ax, xs, 0.5 * xs, TEAL, 5)
        tacke = VGroup(*[Dot(ax.c2p(np.log10(N0), 0.5 * np.log10(N0)), color=ZUTA, radius=0.07) for N0 in doze])
        xl = Txt(L(r"broj fotona $N$ (log)", r"photon count $N$ (log)"), BELA, 24).next_to(ax, DOWN, buff=0.25)
        yl = Txt(L(r"SNR (log)", r"SNR (log)"), TEAL, 24).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        nagib = Txt(L(r"10× veća doza\\$\Rightarrow$ $\sqrt{10} \approx 3{,}2$× veći SNR", r"10× the dose\\$\Rightarrow$ $\sqrt{10} \approx 3.2$× the SNR"), SIVA, 24).next_to(ax, DOWN, buff=0.85)
        self.add(kol, ax, k, tacke, xl, yl, nagib)


class SumModel(Scene):
    def construct(self):
        ax = ose_bez_strelica([0, 4, 1], [0, 4, 1], 6.5, 4.4).shift(LEFT * 1.6 + UP * 0.2)
        g, s2e = 1.0, 10 ** 1.3
        m = np.logspace(0, 4, 200)
        lm = np.log10(m)
        uk = kriva(ax, lm, np.log10(g * m + s2e), BELA, 5)
        kv = DashedVMobject(kriva(ax, lm, np.log10(g * m), ZUTA, 4), num_dashes=40)
        el = DashedVMobject(kriva(ax, lm, np.full_like(lm, np.log10(s2e)), PLAVA, 4), num_dashes=40)
        xl = Txt(L(r"srednji signal $m$ (log)", r"mean signal $m$ (log)"), BELA, 26).next_to(ax, DOWN, buff=0.25)
        yl = Txt(L(r"varijansa šuma $\sigma^2$ (log)", r"noise variance $\sigma^2$ (log)"), BELA, 26).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        l1 = Txt(L(r"elektronski šum\\(ne zavisi od signala)", r"electronic noise\\(independent of the signal)"), PLAVA, 24).move_to(ax.c2p(2.9, 0.75))
        l2 = Txt(L(r"kvantni (Poissonov) šum\\$\sigma^2 \propto m$", r"quantum (Poisson) noise\\$\sigma^2 \propto m$"), ZUTA, 24).move_to(ax.c2p(3.1, 1.75))
        formula = T(r"\sigma^2(m) \;=\; {\color{zuta}g\, m} \;+\; {\color{plava}\sigma_e^2}", BELA, 46).next_to(ax, RIGHT, buff=0.8).shift(UP * 0.8)
        opis = Txt(L(r"niska doza (fluoroskopija):\\elektronski šum je značajan\\[0.3em]visoka doza:\\dominira kvantni šum",
                     r"low dose (fluoroscopy):\\electronic noise matters\\[0.3em]high dose:\\quantum noise dominates"), SIVA, 26).next_to(formula, DOWN, buff=0.6)
        self.add(ax, el, kv, uk, xl, yl, l1, l2, formula, opis)


# ---------------------------------------------------------------------------
# Od sirovih podataka do slike za prikaz
# ---------------------------------------------------------------------------
class LanacObrade(Scene):
    def construct(self):
        p = projekcija()
        N0 = 400
        I = sirovo(p, N0)
        pl = log_slika(I, N0)
        h = 3.2
        slike = Group(u_sliku(I / I.max(), h), u_sliku(normalizuj(pl), h), u_sliku(za_prikaz(pl), h))
        slike.arrange(RIGHT, buff=1.5).shift(UP * 0.5)
        ok = VGroup(*[SurroundingRectangle(s, buff=0, color=MREZA, stroke_width=2) for s in slike])
        nas = VGroup(
            Txt(L(r"sirovo: broj fotona $I$", r"raw: photon count $I$"), ZUTA, 28),
            Txt(L(r"log: $p = -\ln(I/I_0)$", r"log: $p = -\ln(I/I_0)$"), ROZE, 28),
            Txt(L(r"za prikaz: izoštravanje, LUT", r"for display: sharpening, LUT"), TEAL, 28),
        )
        opis = VGroup(
            Txt(L(r"gusto tkivo je tamno;\\šum $\sim$ Poisson", r"dense tissue is dark;\\noise $\sim$ Poisson"), SIVA, 22),
            Txt(L(r"linearno po tkivu;\\šum veći gde je tkivo gušće", r"linear in tissue;\\noise larger where tissue is denser"), SIVA, 22),
            Txt(L(r"ono što radiolog vidi\\i što je obično u skupu", r"what the radiologist sees\\and what is usually in the dataset"), SIVA, 22),
        )
        for t, d, s in zip(nas, opis, slike):
            t.next_to(s, UP, buff=0.2)
            d.next_to(s, DOWN, buff=0.25)
        strel = VGroup(*[strelica(slike[i].get_right() + RIGHT * 0.1, slike[i + 1].get_left() + LEFT * 0.1, BELA, 4) for i in range(2)])
        proizv = Txt(L(r"obrada je različita kod svakog proizvođača i često nije dokumentovana",
                       r"processing differs between manufacturers and is often undocumented"), NARANDZASTA, 26).to_edge(DOWN, buff=0.3)
        self.add(slike, ok, nas, opis, strel, proizv)


class SumNaPravomMestu(Scene):
    def construct(self):
        p = projekcija(200)
        N0 = 150
        # ispravno: Poisson na sirovim podacima, pa log
        ispravno = log_slika(sirovo(p, N0), N0)
        # pogrešno: Gauss iste prosečne jačine dodat na čistu sliku
        cisto = p.copy()
        sigma = np.std(ispravno - cisto)
        pogresno = cisto + RNG.normal(0, sigma, cisto.shape)
        vmin, vmax = np.percentile(cisto, 1), np.percentile(cisto, 99.5) + 0.3
        prikaz = lambda a: np.clip((a - vmin) / (vmax - vmin), 0, 1)
        si, sp = lokalna_std(ispravno - cisto), lokalna_std(pogresno - cisto)
        smax = np.percentile(si, 99)
        h = 2.9
        A = Group(u_sliku(prikaz(ispravno), h), u_sliku(si / smax, h)).arrange(RIGHT, buff=0.3)
        B = Group(u_sliku(prikaz(pogresno), h), u_sliku(sp / smax, h)).arrange(RIGHT, buff=0.3)
        Group(A, B).arrange(RIGHT, buff=1.0).shift(UP * 0.1)
        ok = VGroup(*[SurroundingRectangle(m, buff=0, color=MREZA, stroke_width=2) for m in [*A, *B]])
        tA = Txt(L(r"ispravno: Poisson na sirovim podacima, pa log", r"correct: Poisson on raw data, then log"), ZELENA, 28).next_to(A, UP, buff=0.55)
        tB = Txt(L(r"pogrešno: Gauss dodat na gotovu sliku", r"wrong: Gaussian added to the final image"), CRVENA, 28).next_to(B, UP, buff=0.55)
        pod = VGroup()
        for grp in (A, B):
            pod.add(Txt(L("slika", "image"), SIVA, 22).next_to(grp[0], UP, buff=0.1))
            pod.add(Txt(L("lokalna jačina šuma", "local noise level"), SIVA, 22).next_to(grp[1], UP, buff=0.1))
        poruka = Txt(L(r"u stvarnom snimku šum zavisi od signala: jači je iza kosti nego iza pluća",
                       r"in a real image noise depends on the signal: it is stronger behind bone than behind lung"), BELA, 26).to_edge(DOWN, buff=0.35)
        self.add(A, B, ok, tA, tB, pod, poruka)


class DozaAnim(Scene):
    """Ista projekcija pri sve većoj dozi: šum opada kao 1/sqrt(N)."""

    def construct(self):
        p = projekcija(200)
        naslov = Txt(L("Doza i šum", "Dose and noise"), BELA, 40).to_edge(UP, buff=0.3)
        u = np.random.default_rng(3).random(p.shape)   # isti „slučaj“ za sve doze (glatka promena)
        from scipy.stats import poisson

        def snimak(N0):
            I = poisson.ppf(u, N0 * np.exp(-p))
            return za_prikaz(log_slika(I, N0))

        lN = ValueTracker(np.log10(10))
        pos = np.array([-3.4, -0.3, 0])
        slika = always_redraw(lambda: u_sliku(snimak(10 ** lN.get_value()), 5.4).move_to(pos))
        ok = SurroundingRectangle(u_sliku(p * 0, 5.4).move_to(pos), buff=0, color=MREZA, stroke_width=2)
        ax = ose_bez_strelica([1, 4.2, 1], [0, 2.2, 1], 5.0, 3.2).move_to([3.5, 0.2, 0])
        xs = np.linspace(1, 4.2, 80)
        k = kriva(ax, xs, 0.5 * xs, TEAL, 5)
        tacka = always_redraw(lambda: Dot(ax.c2p(lN.get_value(), 0.5 * lN.get_value()), color=ZUTA, radius=0.1))
        oz = VGroup(*[T(f"10^{e}", SIVA, 24).next_to(ax.c2p(e, 0), DOWN, buff=0.12) for e in [1, 2, 3, 4]])
        xl = Txt(L(r"fotona po pikselu $N_0$", r"photons per pixel $N_0$"), BELA, 26).next_to(ax, DOWN, buff=0.6)
        yl = Txt("SNR", TEAL, 26).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        broj = always_redraw(lambda: T(rf"N_0 = {int(round(10 ** lN.get_value()))}", ZUTA, 36).next_to(xl, DOWN, buff=0.35))
        self.play(FadeIn(naslov), FadeIn(slika), Create(ok), Create(ax), Create(k), FadeIn(oz, xl, yl, tacka, broj))
        self.wait(1)
        self.play(lN.animate.set_value(4.0), run_time=7, rate_func=linear)
        self.wait(0.8)
        poruka = Txt(L(r"manje šuma traži više zračenja: kompromis za svakog pacijenta", r"less noise requires more radiation: a trade-off for every patient"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(lN.animate.set_value(2.0), FadeIn(poruka), run_time=2.5)
        self.wait(2)


# ---------------------------------------------------------------------------
# Geometrija: anizotropija, interpolacija, koordinate
# ---------------------------------------------------------------------------
def volumen(n=128):
    z, y, x = np.mgrid[0:n, 0:n, 0:n].astype(float)
    c = n / 2
    v = np.where(((x - c) / 52) ** 2 + ((y - c) / 40) ** 2 + ((z - c) / 58) ** 2 < 1, 0.35, 0.0)
    v = np.where((x - c + 12) ** 2 + (y - c) ** 2 + (z - c + 8) ** 2 < 18 ** 2, 0.8, v)   # organ
    v = np.where((x - c - 22) ** 2 + (y - c) ** 2 + (z - c - 22) ** 2 < 3.5 ** 2, 1.0, v)  # mala lezija
    return v


def debeli_preseci(v, dz):
    """Presek debljine dz voksela: usrednjavanje po z (efekat delimične zapremine)."""
    n = v.shape[0] // dz * dz
    return v[:n].reshape(n // dz, dz, *v.shape[1:]).mean(axis=1)


def koronalni(v):
    return v[:, v.shape[1] // 2, :]


class Anizotropija(Scene):
    def construct(self):
        v = volumen()
        dz = 6
        d = debeli_preseci(v, dz)
        najblizi = np.repeat(d, dz, axis=0)
        lin = ndimage.zoom(d, (dz, 1, 1), order=1)
        h = 3.3
        paneli = Group(u_sliku(koronalni(v)[::-1], h), u_sliku(koronalni(najblizi)[::-1], h), u_sliku(koronalni(lin)[::-1], h))
        paneli.arrange(RIGHT, buff=0.7).shift(UP * 0.25)
        ok = VGroup(*[SurroundingRectangle(s, buff=0, color=MREZA, stroke_width=2) for s in paneli])
        nas = VGroup(
            Txt(L(r"izotropno: $1 \times 1 \times 1$ mm", r"isotropic: $1 \times 1 \times 1$ mm"), ZELENA, 26),
            Txt(L(r"preseci od 6 mm", r"6 mm slices"), NARANDZASTA, 26),
            Txt(L(r"6 mm, linearna interpolacija", r"6 mm, linear interpolation"), TEAL, 26),
        )
        opis = VGroup(
            Txt(L(r"koronalni presek", r"coronal reformat"), SIVA, 22),
            Txt(L(r"stepenice; mala lezija\\„razmazana“ po preseku", r"stair steps; the small lesion\\is smeared over the slice"), SIVA, 22),
            Txt(L(r"glatko, ali izgubljen\\detalj se ne vraća", r"smooth, but the lost\\detail does not return"), SIVA, 22),
        )
        for t, o, s in zip(nas, opis, paneli):
            t.next_to(s, UP, buff=0.18)
            o.next_to(s, DOWN, buff=0.2)
        z = VGroup(Arrow(paneli[0].get_corner(DL) + LEFT * 0.35, paneli[0].get_corner(UL) + LEFT * 0.35, buff=0, color=BELA, stroke_width=3, tip_length=0.18),
                   T("z", BELA, 26))
        z[1].next_to(z[0], LEFT, buff=0.08)
        self.add(paneli, ok, nas, opis, z)


class AnizotropijaAnim(Scene):
    """Debljina preseka raste: koronalni presek postaje stepenast, a mala lezija nestaje."""

    def construct(self):
        v = volumen()
        naslov = Txt(L("Debljina preseka i koronalni prikaz", "Slice thickness and the coronal view"), BELA, 40).to_edge(UP, buff=0.3)
        dz_t = ValueTracker(1)
        h = 5.2

        def kor():
            dz = int(round(dz_t.get_value()))
            d = np.repeat(debeli_preseci(v, dz), dz, axis=0)
            d = np.concatenate([d, np.zeros((v.shape[0] - d.shape[0], *d.shape[1:]))], axis=0)
            return u_sliku(koronalni(d)[::-1], h).move_to([-2.6, -0.3, 0])

        slika = always_redraw(kor)
        ok = SurroundingRectangle(u_sliku(v[0] * 0, h).move_to([-2.6, -0.3, 0]), buff=0, color=MREZA, stroke_width=2)
        lab = always_redraw(lambda: T(rf"d_z = {int(round(dz_t.get_value()))}\ \mathrm{{mm}}", NARANDZASTA, 40).move_to([3.6, 1.4, 0]))
        def vrh_lezije(dz):
            d = np.repeat(debeli_preseci(v, dz), dz, axis=0)
            c = v.shape[0] // 2
            return float(d[c + 14:c + 30, c, c + 18:c + 27].max())

        lez = always_redraw(lambda: Txt(L(r"najsvetliji voksel lezije: ", r"brightest lesion voxel: ")
                                        + zap(vrh_lezije(int(round(dz_t.get_value()))), 2) + L(r" (stvarno 1,00)", r" (true 1.00)"), ZUTA, 28).move_to([3.6, 0.4, 0]))
        opis = Txt(L(r"voksel $1 \times 1 \times d_z$ mm:\\u ravni preseka oštro,\\duž $z$ usrednjeno", r"voxel $1 \times 1 \times d_z$ mm:\\sharp within the slice,\\averaged along $z$"), SIVA, 28).move_to([3.6, -1.2, 0])
        self.play(FadeIn(naslov), FadeIn(slika), Create(ok), FadeIn(lab, lez, opis))
        self.wait(1)
        for dz in [2, 3, 4, 6, 8]:
            self.play(dz_t.animate.set_value(dz), run_time=0.9, rate_func=lambda t: 1.0 if t > 0.5 else 0.0)
            self.wait(0.9)
        poruka = Txt(L(r"zapremina i oblik izmereni na debelim presecima nose ovu grešku", r"volume and shape measured on thick slices carry this error"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(poruka))
        self.wait(2.5)


class InterpolacijaMaske(Scene):
    def construct(self):
        n = 12
        y, x = np.mgrid[0:n, 0:n]
        maska = (((x - 5.3) / 3.6) ** 2 + ((y - 6.2) / 2.6) ** 2 < 1).astype(float)
        nn = ndimage.zoom(maska, 4, order=0)
        li = ndimage.zoom(maska, 4, order=1)
        prag = (li > 0.5).astype(float)
        h = 3.0
        paneli = Group(u_sliku(maska, h), u_sliku(nn, h), u_sliku(li, h), u_sliku(prag, h))
        for pnl in paneli:
            pnl.set_resampling_algorithm(RESAMPLING_ALGORITHMS["nearest"])
        paneli.arrange(RIGHT, buff=0.55).shift(UP * 0.2)
        ok = VGroup(*[SurroundingRectangle(s, buff=0, color=MREZA, stroke_width=2) for s in paneli])
        nas = VGroup(
            Txt(L(r"maska ($12 \times 12$)", r"mask ($12 \times 12$)"), PLAVA, 26),
            Txt(L(r"najbliži sused", r"nearest neighbour"), ZELENA, 26),
            Txt(L(r"linearna", r"linear"), NARANDZASTA, 26),
            Txt(L(r"linearna + prag 0,5", r"linear + threshold 0.5"), TEAL, 26),
        )
        opis = VGroup(
            Txt(L(r"oznake 0 i 1", r"labels 0 and 1"), SIVA, 22),
            Txt(L(r"i dalje 0 i 1", r"still 0 and 1"), SIVA, 22),
            Txt(L(r"pojavljuju se vrednosti\\između 0 i 1", r"values between 0 and 1\\appear"), SIVA, 22),
            Txt(L(r"oblik i zapremina\\zavise od praga", r"shape and volume\\depend on the threshold"), SIVA, 22),
        )
        for t, o, s in zip(nas, opis, paneli):
            t.next_to(s, UP, buff=0.18)
            o.next_to(s, DOWN, buff=0.2)
        poruka = Txt(L(r"slika: linearna ili kubna interpolacija; maska sa oznakama klasa: najbliži sused",
                       r"image: linear or cubic interpolation; mask with class labels: nearest neighbour"), BELA, 26).to_edge(DOWN, buff=0.3)
        self.add(paneli, ok, nas, opis, poruka)


class KoordinatniSistemi(Scene):
    def construct(self):
        # levo: indeksi piksela
        n = 6
        s = 0.55
        grid = VGroup(*[Square(s, stroke_color=MREZA, stroke_width=2).move_to([i * s, -j * s, 0]) for i in range(n) for j in range(n)])
        grid.move_to([-4.2, 0.3, 0])
        o = grid[0].get_corner(UL)
        ai = Arrow(o, o + RIGHT * (n * s + 0.4), buff=0, color=ZUTA, stroke_width=4, tip_length=0.2)
        aj = Arrow(o, o + DOWN * (n * s + 0.4), buff=0, color=ROZE, stroke_width=4, tip_length=0.2)
        li = T(r"i\ (\text{kolona})" if JEZIK == "sr" else r"i\ (\text{column})", ZUTA, 28).next_to(ai, UP, buff=0.1)
        lj = T(r"j\ (\text{red})" if JEZIK == "sr" else r"j\ (\text{row})", ROZE, 28).next_to(aj, LEFT, buff=0.1)
        sp = VGroup(DoubleArrow(grid[n].get_corner(DL) + DOWN * 0.15, grid[n].get_corner(DR) + DOWN * 0.15, buff=0, color=TEAL, stroke_width=3, tip_length=0.12))
        nasl1 = Txt(L(r"niz u memoriji: [red, kolona]", r"array in memory: [row, column]"), BELA, 26).next_to(grid, DOWN, buff=0.75)
        # sredina: pacijent, aksijalni presek u radiološkoj konvenciji
        telo = Ellipse(3.0, 2.3, color=ROZE, stroke_width=3, fill_color=ROZE, fill_opacity=0.15).move_to([0.1, 0.3, 0])
        kic = Circle(0.25, color=BELA, fill_color=BELA, fill_opacity=0.8).move_to(telo.get_center() + DOWN * 0.75)
        srce = Circle(0.35, color=CRVENA, fill_color=CRVENA, fill_opacity=0.5).move_to(telo.get_center() + RIGHT * 0.35 + UP * 0.15)
        oz = VGroup(
            Txt("R", NARANDZASTA, 34).next_to(telo, LEFT, buff=0.2),
            Txt("L", NARANDZASTA, 34).next_to(telo, RIGHT, buff=0.2),
            Txt("A", NARANDZASTA, 34).next_to(telo, UP, buff=0.15),
            Txt("P", NARANDZASTA, 34).next_to(telo, DOWN, buff=0.15),
        )
        nasl2 = Txt(L(r"radiološka konvencija: desna strana\\pacijenta je na levoj strani ekrana",
                      r"radiological convention: the patient's right\\is on the left of the screen"), BELA, 24).next_to(telo, DOWN, buff=0.7)
        srce_l = Txt(L("srce", "heart"), CRVENA, 20).next_to(srce, RIGHT, buff=0.08)
        # desno: formula
        f1 = T(r"\mathbf{P}(i,j) = \mathbf{S} + i\,\Delta_c\,\mathbf{r} + j\,\Delta_r\,\mathbf{c}", BELA, 38)
        leg = VGroup(
            Txt(L(r"$\mathbf{S}$: ImagePositionPatient (mm)", r"$\mathbf{S}$: ImagePositionPatient (mm)"), SIVA, 22),
            Txt(L(r"$\mathbf{r}, \mathbf{c}$: ImageOrientationPatient", r"$\mathbf{r}, \mathbf{c}$: ImageOrientationPatient"), SIVA, 22),
            Txt(L(r"$\Delta_r, \Delta_c$: PixelSpacing", r"$\Delta_r, \Delta_c$: PixelSpacing"), TEAL, 22),
            Txt(L(r"DICOM: $x \to$ L, $y \to$ P, $z \to$ S (LPS)", r"DICOM: $x \to$ L, $y \to$ P, $z \to$ S (LPS)"), NARANDZASTA, 22),
            Txt(L(r"NIfTI i mnoge biblioteke: RAS", r"NIfTI and many libraries: RAS"), NARANDZASTA, 22),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        desno = VGroup(f1, leg).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        desno.scale_to_fit_width(min(desno.width, 4.3))
        desno.move_to([4.65, 0.2, 0])
        self.add(grid, ai, aj, li, lj, sp, nasl1, telo, kic, srce, srce_l, oz, nasl2, desno)
