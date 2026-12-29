"""Slike i animacije za predavanje M1-1 „Kako nastaje medicinska slika“ (isti stil kao ostala predavanja).

Pokretanje iz ovog foldera: bash render_nastanak.sh
Potrebno uz manim: numpy, scikit-image (Shepp–Logan fantom, Radonova transformacija).
CT preseka glave je iz test podataka biblioteke pydicom (J2K_pixelrep_mismatch.dcm),
sačuvan u HU kao podaci/ct-glava-hu.npy.

Vrednosti koeficijenata atenuacije su približne (zaokružene vrednosti iz NIST XCOM)
i služe samo za ilustraciju oblika krivih.
"""
import os
import numpy as np
from stil import *
from skimage.data import shepp_logan_phantom
from skimage.transform import radon, iradon, resize

TAMNO = "#333333"
SIVA = "#BDBDBD"
OVDE = os.path.dirname(os.path.abspath(__file__))


def zap(v, d=2):
    s = f"{v:.{d}f}"
    return s.replace(".", ",") if JEZIK == "sr" else s


def hiljade(n):
    """100000 -> 100 000 (SR) / 100,000 (EN)."""
    s = f"{n:,}"
    return s.replace(",", r"\,") if JEZIK == "sr" else s


def kutija(tekst, boja, w=3.0, h=0.75, size=26, tamno=True):
    r = RoundedRectangle(corner_radius=0.08, width=w, height=h, stroke_width=0, fill_color=boja, fill_opacity=1)
    t = Txt(tekst, TAMNO if tamno else BELA, size).move_to(r)
    if t.width > w - 0.2:
        t.scale_to_fit_width(w - 0.2)
    if t.height > h - 0.12:
        t.scale_to_fit_height(h - 0.12)
    return VGroup(r, t)


def strelica(a, b, color=SIVA, sw=5):
    return Arrow(a, b, buff=0, color=color, stroke_width=sw, max_tip_length_to_length_ratio=0.12, tip_length=0.22)


def u_sliku(a, h):
    """2D niz u [0, 1] -> ImageMobject zadate visine (sivi tonovi)."""
    a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    rgb = np.dstack([a8, a8, a8])
    im = ImageMobject(rgb)
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
    return im.set_height(h)


def normalizuj(a):
    a = a - a.min()
    return a / (a.max() + 1e-12)


def prozor(hu, L_, W_):
    return np.clip((hu - (L_ - W_ / 2)) / W_, 0, 1)


def ct_glava():
    return np.load(os.path.join(OVDE, "podaci", "ct-glava-hu.npy")).astype(float)


def fantom(n=200):
    return resize(shepp_logan_phantom(), (n, n), anti_aliasing=True)


def kriva(ax, xs, ys, color, sw=4):
    pts = [ax.c2p(x, y) for x, y in zip(xs, ys)]
    return VMobject(stroke_color=color, stroke_width=sw).set_points_as_corners(pts)


# ---------------------------------------------------------------------------
# Kontekst: dijagnostički radni proces (ponovo nacrtan slajd 20 iz AMS26-1)
# ---------------------------------------------------------------------------
class RadniProces(Scene):
    def construct(self):
        ris = kutija(L("Radiološki informacioni sistem (RIS)", "Radiology Information System (RIS)"), NARANDZASTA, 9.0, 0.7, 28).move_to([-1.2, 0.36, 0])
        pacs = kutija(L("Digitalna arhiva snimaka (PACS)", "Picture Archiving and Communication System (PACS)"), ZUTA, 9.0, 0.7, 28).move_to([-1.2, -0.36, 0])
        his = kutija(L("Bolnički informacioni sistem", "Hospital Information System"), TEAL, 3.0, 0.9, 24).move_to([-5.6, 2.75, 0])
        ris_st = kutija(L("RIS stanice", "RIS workstations"), NARANDZASTA, 2.8, 0.7, 26).move_to([-1.4, 2.75, 0])
        pisac = kutija(L("pisač diskova (CD)", "disc publisher (CD)"), SIVA, 2.8, 0.7, 24).move_to([2.3, 2.75, 0])
        drugi = kutija(L("drugi lekari", "referring physicians"), NARANDZASTA, 2.6, 0.7, 24).move_to([5.7, 0.36, 0])
        uredjaji = kutija(L("uređaji za snimanje", "imaging devices"), ZELENA, 3.4, 0.75, 26).move_to([-3.6, -2.75, 0])
        stanice = kutija(L("dijagnostičke stanice", "diagnostic workstations"), PLAVA, 3.4, 0.75, 26).move_to([1.6, -2.75, 0])

        def oznaka(s, mob, smer):
            return Txt(s, BELA, 22).next_to(mob, smer, buff=0.12)

        y_top, y_ris = 2.75 - 0.35, 0.36 + 0.35
        y_pacs, y_bot = -0.36 - 0.35, -2.75 + 0.38
        a1 = strelica([-2.1, y_top, 0], [-2.1, y_ris, 0]); l1 = oznaka(L("1. zakazani pregledi", "1. scheduled exams"), a1, LEFT)
        a5 = strelica([-0.7, y_ris, 0], [-0.7, y_top, 0]); l5 = oznaka(L("5. potpisani izveštaji", "5. signed reports"), a5, RIGHT)
        az = strelica([-6.0, 2.75 - 0.45, 0], [-6.0, y_ris, 0], TEAL); lz = oznaka(L("zahtevi", "orders"), az, LEFT)
        an = strelica([-5.2, y_ris, 0], [-5.2, 2.75 - 0.45, 0], ROZE); ln = oznaka(L("nalazi", "results"), an, RIGHT)
        ap = strelica([2.3, y_ris, 0], [2.3, y_top, 0]); lp = oznaka(L("slike i izveštaji", "images and reports"), ap, RIGHT)
        ad = strelica([3.3, 0.36, 0], [4.4, 0.36, 0])
        a2 = strelica([-4.3, y_pacs, 0], [-4.3, y_bot, 0]); l2 = oznaka(L("2. DICOM radne liste", "2. DICOM worklists"), a2, LEFT)
        a3 = strelica([-2.9, y_bot, 0], [-2.9, y_pacs, 0]); l3 = oznaka(L("3. DICOM snimci", "3. DICOM images"), a3, RIGHT)
        a6 = strelica([0.9, y_pacs, 0], [0.9, y_bot, 0])
        a4 = strelica([2.3, y_bot, 0], [2.3, y_pacs, 0]); l4 = oznaka(L("4. dijagnostički izveštaji", "4. diagnostic reports"), a4, RIGHT)
        ljudi = VGroup(
            Txt(L("administracija", "administration"), SIVA, 22).next_to(ris_st, UP, buff=0.12),
            Txt(L("tehničari", "technologists"), SIVA, 22).next_to(uredjaji, DOWN, buff=0.12),
            Txt(L("radiolozi", "radiologists"), SIVA, 22).next_to(stanice, DOWN, buff=0.12),
        )
        self.add(ris, pacs, his, ris_st, pisac, drugi, uredjaji, stanice,
                 a1, l1, a5, l5, az, lz, an, ln, ap, lp, ad, a2, l2, a3, l3, a6, a4, l4, ljudi)


# ---------------------------------------------------------------------------
# Zajednički okvir: lanac nastanka slike (dopuna)
# ---------------------------------------------------------------------------
class LanacNastanka(Scene):
    def construct(self):
        koraci = [
            (L("izvor energije", "energy source"), L(r"X-zraci, RF talasi,\\ultrazvuk, $\gamma$, svetlo", r"X-rays, RF waves,\\ultrasound, $\gamma$, light"), ZUTA),
            (L(r"interakcija\\sa tkivom", r"interaction\\with tissue"), L(r"atenuacija, relaksacija,\\odbijanje, emisija", r"attenuation, relaxation,\\reflection, emission"), ROZE),
            (L("detektor", "detector"), L(r"broji fotone, meri\\napon ili eho", r"counts photons, measures\\voltage or echo"), TEAL),
            (L(r"rekonstrukcija\\i obrada", r"reconstruction\\and processing"), L(r"tomografija, filtri,\\log, LUT", r"tomography, filters,\\log, LUT"), PLAVA),
            (L("slika u DICOM-u", "image in DICOM"), L(r"pikseli + zaglavlje\\(geometrija, protokol)", r"pixels + header\\(geometry, protocol)"), NARANDZASTA),
        ]
        boxes, opisi = VGroup(), VGroup()
        for naslov, opis, boja in koraci:
            boxes.add(kutija(naslov, boja, 2.35, 0.95, 22))
        boxes.arrange(RIGHT, buff=0.42).move_to(UP * 1.6)
        for b, (_, opis, _) in zip(boxes, koraci):
            opisi.add(Txt(opis, SIVA, 22).next_to(b, DOWN, buff=0.25))
        strelice = VGroup(*[strelica(boxes[i].get_right(), boxes[i + 1].get_left(), BELA, 4) for i in range(len(boxes) - 1)])
        pitanja = VGroup(
            Txt(L("Šta meri piksel?", "What does a pixel measure?"), ROZE, 30),
            Txt(L("U kojoj jedinici?", "In which unit?"), TEAL, 30),
            Txt(L("Odakle dolazi šum?", "Where does the noise come from?"), ZUTA, 30),
            Txt(L("Kakva je geometrija?", "What is the geometry?"), PLAVA, 30),
        ).arrange_in_grid(2, 2, buff=(1.2, 0.35), col_alignments="ll").move_to(DOWN * 2.1)
        uvod = Txt(L("Za svaki modalitet pitamo:", "For every modality we ask:"), BELA, 30).next_to(pitanja, UP, buff=0.35)
        self.add(boxes, opisi, strelice, uvod, pitanja)


# ---------------------------------------------------------------------------
# Rendgen kao sistem: projekcija i Beer–Lambertov zakon (dopuna)
# ---------------------------------------------------------------------------
TELO = dict(cx=-1.3, a=1.55, b=2.25)
PLUCA = [(-1.4, 1.05, 0.95, 0.72), (-1.4, -1.05, 0.95, 0.72)]
KOST = (-0.25, 0.0, 0.42)          # kičmeni pršljen (cx, cy, r)
MU = dict(meko=0.45, pluca=0.05, kost=1.6)


def mu_tacka(x, y):
    c, a, b = TELO["cx"], TELO["a"], TELO["b"]
    if ((x - c) / a) ** 2 + (y / b) ** 2 > 1:
        return 0.0
    kx, ky, kr = KOST
    if (x - kx) ** 2 + (y - ky) ** 2 < kr ** 2:
        return MU["kost"]
    for px, py, pa, pb in PLUCA:
        if ((x - px) / pa) ** 2 + ((y - py) / pb) ** 2 < 1:
            return MU["pluca"]
    return MU["meko"]


class RendgenProjekcija(Scene):
    def construct(self):
        izvor = np.array([-5.7, 0.0, 0])
        xd, yd = 2.3, 2.7
        # telo (aksijalni presek grudnog koša, gledano odozgo)
        telo = Ellipse(2 * TELO["a"], 2 * TELO["b"], stroke_width=2, color=ROZE, fill_color=ROZE, fill_opacity=0.35).move_to([TELO["cx"], 0, 0])
        pluca = VGroup(*[Ellipse(2 * pa, 2 * pb, stroke_width=0, fill_color=POZADINA, fill_opacity=0.85).move_to([px, py, 0]) for px, py, pa, pb in PLUCA])
        kost = Circle(KOST[2], stroke_width=0, fill_color=BELA, fill_opacity=0.9).move_to([KOST[0], KOST[1], 0])
        # izvor, kolimator, detektor
        cev = VGroup(RoundedRectangle(corner_radius=0.1, width=0.7, height=0.9, color=SIVA, fill_color="#5a5a5a", fill_opacity=1), Dot(izvor, radius=0.07, color=ZUTA))
        cev[0].move_to(izvor + LEFT * 0.15)
        xk = -4.6
        gap = (yd) * (xk - izvor[0]) / (xd - izvor[0])
        kol = VGroup(Rectangle(width=0.18, height=0.9, stroke_width=0, fill_color=SIVA, fill_opacity=1).move_to([xk, gap + 0.45, 0]),
                     Rectangle(width=0.18, height=0.9, stroke_width=0, fill_color=SIVA, fill_opacity=1).move_to([xk, -gap - 0.45, 0]))
        snop = Polygon(izvor, [xd, yd, 0], [xd, -yd, 0], stroke_width=0, fill_color=ZUTA, fill_opacity=0.10)
        ivice = VGroup(DashedLine(izvor, [xd, yd, 0], color=ZUTA, stroke_width=2), DashedLine(izvor, [xd, -yd, 0], color=ZUTA, stroke_width=2))
        det = Rectangle(width=0.22, height=2 * yd, stroke_width=0, fill_color=TEAL, fill_opacity=0.9).move_to([xd + 0.11, 0, 0])
        # profil intenziteta na detektoru
        ys = np.linspace(-yd, yd, 300)
        prof = []
        for y in ys:
            p1 = izvor[:2]
            p2 = np.array([xd, y])
            s = np.linspace(0, 1, 1500)
            pts = p1[None, :] + s[:, None] * (p2 - p1)[None, :]
            ds = np.linalg.norm(p2 - p1) / len(s)
            integral = sum(mu_tacka(px, py) for px, py in pts) * ds
            prof.append(np.exp(-integral))
        ax = Axes(x_range=[0, 1.05, 0.5], y_range=[-yd, yd, 1], x_length=3.0, y_length=2 * yd,
                  axis_config={"color": BELA, "stroke_width": 2, "include_tip": False},
                  y_axis_config={"include_ticks": False}, x_axis_config={"include_ticks": True}).move_to([4.6, 0, 0])
        ax.y_axis.set_opacity(0)
        ax.x_axis.set_opacity(0)
        osnovica = VGroup(Line(ax.c2p(0, -yd), ax.c2p(0, yd), color=BELA, stroke_width=2),
                          Line(ax.c2p(0, -yd), ax.c2p(1.05, -yd), color=BELA, stroke_width=2),
                          Line(ax.c2p(1, -yd) + UP * 0.08, ax.c2p(1, -yd) + DOWN * 0.08, color=BELA, stroke_width=2))
        k = kriva(ax, prof, ys, TEAL, 5)
        xlab = T(r"I / I_0", TEAL, 30).next_to(ax.c2p(0.5, -yd), DOWN, buff=0.15)
        nule = VGroup(T("0", BELA, 24).next_to(ax.c2p(0, -yd), DOWN, buff=0.1), T("1", BELA, 24).next_to(ax.c2p(1, -yd), DOWN, buff=0.1))
        # natpisi
        lab = VGroup(
            Txt(L("izvor (cev)", "source (tube)"), ZUTA, 26).next_to(cev, DOWN, buff=0.2),
            Txt(L("kolimator", "collimator"), SIVA, 26).next_to(kol[0], UP, buff=0.15),
            Txt(L("pacijent", "patient"), ROZE, 26).next_to(telo, UP, buff=0.15),
            Txt(L("pluća", "lungs"), BELA, 22).move_to([PLUCA[0][0] - 0.1, PLUCA[0][1], 0]),
            Txt(L("kost", "bone"), TAMNO, 20).move_to([KOST[0], KOST[1], 0]),
            Txt(L("detektor", "detector"), TEAL, 26).next_to(det, UP, buff=0.15),
            Txt(L("profil na detektoru", "profile at the detector"), TEAL, 26).next_to(ax, UP, buff=0.15),
        )
        formula = T(r"I(y) \;=\; {\color{zuta}I_0}\, e^{-\int {\color{roze}\mu(s)}\, ds}", TEAL, 44).to_edge(DOWN, buff=0.25).shift(LEFT * 1.6)
        self.add(snop, ivice, telo, pluca, kost, cev, kol, det, ax, osnovica, k, xlab, nule, lab, formula)


# ---------------------------------------------------------------------------
# Atenuacija zavisi od energije: mamografija i dvoenergetski CT (dopuna)
# ---------------------------------------------------------------------------
E_TAB = np.array([15, 20, 30, 40, 50, 60, 80, 100, 150], float)
VODA = np.array([1.673, 0.810, 0.376, 0.268, 0.227, 0.206, 0.184, 0.171, 0.151])
MAST_F = np.array([0.62, 0.70, 0.84, 0.91, 0.94, 0.95, 0.96, 0.96, 0.96])
KOST_T = np.array([9.0, 4.0, 1.33, 0.665, 0.424, 0.315, 0.223, 0.186, 0.148])


def loginterp(E, xs, ys):
    return np.exp(np.interp(np.log(E), np.log(xs), np.log(ys)))


def jod(E):
    """μ/ρ joda (cm²/g), približno, sa K-ivicom na 33,2 keV."""
    E = np.asarray(E, float)
    ispod = 8.6 * (30.0 / E) ** 2.8
    iznad = loginterp(E, np.array([33.17, 40, 50, 60, 80, 100, 150]), np.array([35.8, 22.1, 12.3, 7.6, 3.5, 1.94, 0.69]))
    return np.where(E < 33.17, ispod, iznad)


class AtenuacijaEnergija(Scene):
    def construct(self):
        def panel(y_min, y_max, ticks, x0):
            ax = Axes(x_range=[15, 150, 15], y_range=[y_min, y_max, 1], x_length=5.6, y_length=4.2,
                      axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([x0, 0.2, 0])
            ax.x_axis.set_opacity(0)
            g = VGroup(Line(ax.c2p(15, y_min), ax.c2p(150, y_min), color=BELA, stroke_width=2))
            for v in ticks:
                y = np.log10(v)
                g.add(Line(ax.c2p(15, y), ax.c2p(150, y), color=MREZA, stroke_width=1))
                g.add(Txt(zap(v, 0 if v >= 1 else 1), BELA, 22).next_to(ax.c2p(15, y), LEFT, buff=0.1))
            for e in [20, 50, 100, 150]:
                g.add(T(str(e), BELA, 22).next_to(ax.c2p(e, y_min), DOWN, buff=0.1))
            g.add(Txt(L("energija fotona [keV]", "photon energy [keV]"), BELA, 24).next_to(ax.c2p(82, y_min), DOWN, buff=0.5))
            return ax, g

        E = np.linspace(15, 150, 300)
        # A: mamografija — linearni μ masti i žlezdanog tkiva
        axA, gA = panel(-1, np.log10(3.0), [0.1, 0.3, 1, 3], -3.6)
        mast = loginterp(E, E_TAB, VODA * MAST_F) * 0.95
        zlezda = loginterp(E, E_TAB, VODA * 0.98) * 1.02
        band = Polygon(axA.c2p(17, -1), axA.c2p(30, -1), axA.c2p(30, np.log10(3)), axA.c2p(17, np.log10(3)), stroke_width=0, fill_color=NARANDZASTA, fill_opacity=0.18)
        bandlab = Txt(L("mamografija", "mammography"), NARANDZASTA, 22).next_to(axA.c2p(31, np.log10(2.4)), RIGHT, buff=0.05)
        kA = VGroup(kriva(axA, E, np.log10(mast), ZUTA), kriva(axA, E, np.log10(zlezda), ROZE))
        legA = VGroup(Txt(L("žlezdano tkivo", "glandular tissue"), ROZE, 24), Txt(L("masno tkivo", "adipose tissue"), ZUTA, 24)).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(axA.c2p(105, -0.35))
        ylabA = T(r"\mu\ [\mathrm{cm}^{-1}]", BELA, 26).next_to(axA, UP, buff=0.15).align_to(axA, LEFT)
        porA = Txt(L(r"razlika je najveća na niskim energijama", r"the difference is largest at low energies"), SIVA, 24).next_to(gA, DOWN, buff=0.25)
        # B: dvoenergetski CT — μ/ρ mekog tkiva, kosti i joda
        axB, gB = panel(-1, 2, [0.1, 1, 10, 100], 3.6)
        kB = VGroup(kriva(axB, E, np.log10(loginterp(E, E_TAB, VODA)), ROZE),
                    kriva(axB, E, np.log10(loginterp(E, E_TAB, KOST_T)), BELA),
                    kriva(axB, E[E < 33.17], np.log10(jod(E[E < 33.17])), NARANDZASTA),
                    kriva(axB, E[E >= 33.17], np.log10(jod(E[E >= 33.17])), NARANDZASTA))
        ivica = DashedLine(axB.c2p(33.17, np.log10(jod(33.0))), axB.c2p(33.17, np.log10(35.8)), color=NARANDZASTA, stroke_width=2)
        linije = VGroup()
        for e, s in [(50, L("80 kVp", "80 kVp")), (70, L("140 kVp", "140 kVp"))]:
            linije.add(DashedLine(axB.c2p(e, -1), axB.c2p(e, 2), color=TEAL, stroke_width=2))
            linije.add(Txt(s, TEAL, 20).rotate(PI / 2).next_to(axB.c2p(e, 1.62), LEFT, buff=0.05))
        legB = VGroup(Txt(L("jod (kontrast)", "iodine (contrast)"), NARANDZASTA, 24), Txt(L("kost", "bone"), BELA, 24), Txt(L("meko tkivo", "soft tissue"), ROZE, 24)).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(axB.c2p(118, 1.35))
        ylabB = T(r"\mu/\rho\ [\mathrm{cm}^2/\mathrm{g}]", BELA, 26).next_to(axB, UP, buff=0.15).align_to(axB, LEFT)
        porB = Txt(L(r"dve energije: različit odnos za različite materijale", r"two energies: a different ratio for each material"), SIVA, 24).next_to(gB, DOWN, buff=0.25)
        izvor = Txt(L(r"približne vrednosti, NIST XCOM", r"approximate values, NIST XCOM"), SIVA, 20).to_edge(DOWN, buff=0.1)
        self.add(band, gA, axA, kA, legA, ylabA, bandlab, porA, gB, axB, kB, ivica, linije, legB, ylabB, porB, izvor)


# ---------------------------------------------------------------------------
# CT: od projekcija do preseka (dopuna)
# ---------------------------------------------------------------------------
def ct_podaci(n=200, uglova=180):
    f = fantom(n)
    theta = np.linspace(0.0, 180.0, uglova, endpoint=False)
    sino = radon(f, theta=theta)
    bp = iradon(sino, theta=theta, filter_name=None, output_size=n)
    fbp = iradon(sino, theta=theta, filter_name="ramp", output_size=n)
    return f, theta, sino, bp, fbp


class CTRekonstrukcija(Scene):
    def construct(self):
        f, theta, sino, bp, fbp = ct_podaci()
        h = 2.45
        paneli = Group(u_sliku(f, h), u_sliku(normalizuj(sino), h).stretch_to_fit_width(h * 1.0), u_sliku(normalizuj(bp), h), u_sliku(np.clip(fbp, 0, 1), h))
        paneli.arrange(RIGHT, buff=1.35).move_to(UP * 0.35)
        okviri = VGroup(*[SurroundingRectangle(p, buff=0, color=MREZA, stroke_width=2) for p in paneli])
        natpisi = VGroup(
            Txt(L(r"objekat $\mu(x,y)$", r"object $\mu(x,y)$"), ROZE, 26),
            Txt(L(r"sinogram $p(s,\theta)$", r"sinogram $p(s,\theta)$"), TEAL, 26),
            Txt(L(r"povratna projekcija", r"back-projection"), BELA, 26),
            Txt(L(r"filtrirana povratna\\projekcija (FBP)", r"filtered back-\\projection (FBP)"), ZELENA, 26),
        )
        for t, p in zip(natpisi, paneli):
            t.next_to(p, DOWN, buff=0.25)
        osi = VGroup(T(r"\theta", TEAL, 26).next_to(paneli[1], UP, buff=0.08), T(r"s", TEAL, 26).next_to(paneli[1], LEFT, buff=0.08))
        strel = VGroup()
        tekst = [L(r"projekcije pod\\svim uglovima", r"projections at\\all angles"), L(r"razmazivanje\\nazad", r"smear\\back"), L(r"+ filtar\\(ramp)", r"+ filter\\(ramp)")]
        for i in range(3):
            a = strelica(paneli[i].get_right() + RIGHT * 0.08, paneli[i + 1].get_left() + LEFT * 0.08, BELA, 4)
            strel.add(a, Txt(tekst[i], SIVA, 20).next_to(a, DOWN, buff=0.12))
        self.add(paneli, okviri, natpisi, osi, strel)


class CTPovratnaProjekcija(Scene):
    """Projekcije pod sve više uglova, razmazivanje nazad, pa filtar."""

    def construct(self):
        n = 160
        f = fantom(n)
        theta_sve = np.linspace(0.0, 180.0, 180, endpoint=False)
        sino = radon(f, theta=theta_sve)
        h = 3.3
        naslov = Txt(L("CT: od projekcija do preseka", "CT: from projections to a slice"), BELA, 40).to_edge(UP, buff=0.3)
        lev = u_sliku(f, h).move_to([-4.7, 0.2, 0])
        lev_ok = SurroundingRectangle(lev, buff=0, color=MREZA, stroke_width=2)
        lev_lab = Txt(L(r"objekat $\mu(x,y)$", r"object $\mu(x,y)$"), ROZE, 28).next_to(lev, DOWN, buff=0.2)
        ax = Axes(x_range=[0, sino.shape[0], 50], y_range=[-0.35, 1.05, 0.5], x_length=3.6, y_length=2.6,
                  axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([0, 0.2, 0])
        ax_lab = Txt(L(r"projekcija $p(s)$", r"projection $p(s)$"), TEAL, 28).next_to(ax, DOWN, buff=0.35)
        pmax = sino.max()
        s_idx = np.arange(sino.shape[0])

        def profil(i, filt=False):
            p = sino[:, i] / pmax
            if filt:
                P = np.fft.fft(np.pad(p, (0, len(p))))
                w = np.abs(np.fft.fftfreq(len(P)))
                p = np.real(np.fft.ifft(P * w))[: len(s_idx)]
                p = p / (np.abs(p).max() + 1e-9)
            return kriva(ax, s_idx, p, TEAL, 4)

        des_pos = np.array([4.7, 0.2, 0])

        def akum(idx, filt=False):
            th = theta_sve[idx]
            img = iradon(sino[:, idx], theta=th, filter_name="ramp" if filt else None, output_size=n)
            img = np.clip(img, 0, 1) if filt else normalizuj(img)
            return u_sliku(img, h).move_to(des_pos)

        des_ok = SurroundingRectangle(akum([0]), buff=0, color=MREZA, stroke_width=2)
        des_lab = Txt(L("povratna projekcija", "back-projection"), BELA, 28).next_to(des_ok, DOWN, buff=0.2)

        def zraci(ugao):
            g = VGroup()
            c = lev.get_center()
            d = np.array([np.cos(ugao), np.sin(ugao), 0])
            nrm = np.array([-np.sin(ugao), np.cos(ugao), 0])
            R = h / 2 - 0.02
            for k in np.linspace(-1.4, 1.4, 9):
                dl = np.sqrt(max(R ** 2 - k ** 2, 0))
                g.add(Line(c + nrm * k - d * dl, c + nrm * k + d * dl, color=ZUTA, stroke_width=1.5, stroke_opacity=0.75))
            return g

        poruka = Txt(L("projekcija: zbir $\\mu$ duž svakog zraka", "projection: the sum of $\\mu$ along each ray"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(naslov), FadeIn(lev), Create(lev_ok), FadeIn(lev_lab))
        ugao_idx = 0
        z = zraci(np.deg2rad(theta_sve[ugao_idx]) + PI / 2)
        prof = profil(ugao_idx)
        self.play(Create(z), Create(ax), FadeIn(ax_lab), FadeIn(poruka))
        self.play(Create(prof), run_time=1.5)
        self.wait(0.5)
        nova = Txt(L("povratna projekcija: profil se razmaže nazad duž zraka", "back-projection: the profile is smeared back along the rays"), BELA, 30).to_edge(DOWN, buff=0.3)
        img = akum([0])
        self.play(Transform(poruka, nova), FadeIn(img), Create(des_ok), FadeIn(des_lab))
        self.wait(0.8)
        koriscene = [0]
        for i in [45, 90, 135]:
            koriscene.append(i)
            z2 = zraci(np.deg2rad(theta_sve[i]) + PI / 2)
            self.play(Transform(z, z2), Transform(prof, profil(i)), run_time=0.8)
            nimg = akum(koriscene)
            self.play(FadeTransform(img, nimg), run_time=0.6)
            img = nimg
        brojac = Txt(L("4 ugla", "4 angles"), ZUTA, 30).next_to(des_lab, DOWN, buff=0.15)
        self.play(FadeIn(brojac))
        nova = Txt(L(r"više uglova: oblik se pojavljuje, ali je zamućen", r"more angles: the shape appears, but it is blurred"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(Transform(poruka, nova))
        for k in [8, 16, 32, 180]:
            idx = list(np.round(np.linspace(0, 180, k, endpoint=False)).astype(int))
            nimg = akum(idx)
            nb = Txt(L(f"{k} uglova", f"{k} angles"), ZUTA, 30).move_to(brojac)
            self.play(FadeTransform(img, nimg), Transform(brojac, nb), run_time=0.7)
            img = nimg
            self.wait(0.3)
        self.wait(0.6)
        nova = Txt(L(r"filtar (ramp) pojača ivice u svakoj projekciji pre razmazivanja", r"a (ramp) filter sharpens each projection before smearing"), BELA, 30).to_edge(DOWN, buff=0.3)
        self.play(Transform(poruka, nova), Transform(prof, profil(135, filt=True)), run_time=1.2)
        self.wait(0.6)
        fimg = akum(list(range(180)), filt=True)
        fl = Txt(L("filtrirana povratna projekcija", "filtered back-projection"), ZELENA, 28).move_to(des_lab)
        self.play(FadeTransform(img, fimg), Transform(des_lab, fl), FadeOut(brojac), run_time=1.2)
        self.wait(2.5)


# ---------------------------------------------------------------------------
# Hounsfieldove jedinice i prozorovanje (dopuna)
# ---------------------------------------------------------------------------
class HUSkala(Scene):
    def construct(self):
        x0, x1, h0, h1 = -6.3, 6.3, -1100, 1600

        def X(hu):
            return x0 + (hu - h0) / (h1 - h0) * (x1 - x0)

        osa_l = Line([x0, 0, 0], [x1, 0, 0], color=BELA, stroke_width=2)
        grad = VGroup()
        for i in range(120):
            hu_a = h0 + (h1 - h0) * i / 120
            hu_b = h0 + (h1 - h0) * (i + 1) / 120
            g = float(np.clip((hu_a + 1000) / 2000, 0, 1))
            c = rgb_to_color([g, g, g])
            grad.add(Rectangle(width=X(hu_b) - X(hu_a), height=0.28, stroke_width=0, fill_color=c, fill_opacity=1).move_to([(X(hu_a) + X(hu_b)) / 2, -0.32, 0]))
        cr = VGroup()
        for hu in [-1000, -500, 0, 500, 1000, 1500]:
            cr.add(Line([X(hu), 0.08, 0], [X(hu), -0.08, 0], color=BELA, stroke_width=2))
            cr.add(T(("-" if hu < 0 else "") + str(abs(hu)) if hu != 0 else "0", BELA, 24).move_to([X(hu), -0.75, 0]))
        stavke = [
            (-1010, -990, L("vazduh", "air"), BELA, 1),
            (-900, -500, L("pluća", "lung"), PLAVA, -1),
            (-120, -80, L("mast", "fat"), ZUTA, 1),
            (-4, 4, L("voda", "water"), TEAL, -1),
            (20, 60, L("meka tkiva, krv", "soft tissue, blood"), ROZE, 1),
            (150, 400, L("jodni kontrast", "iodine contrast"), NARANDZASTA, -1),
            (500, 1600, L("kost", "bone"), ZELENA, 1),
        ]
        g = VGroup()
        pomeraj = {"mast": -1.3, "fat": -1.3, "meka tkiva, krv": 1.1, "soft tissue, blood": 1.1,
                   "voda": -0.6, "water": -0.6, "jodni kontrast": 1.0, "iodine contrast": 1.0}
        for a, b, ime, boja, strana in stavke:
            w = max(X(b) - X(a), 0.08)
            r = Rectangle(width=w, height=0.22, stroke_width=0, fill_color=boja, fill_opacity=0.95).move_to([(X(a) + X(b)) / 2, 0, 0])
            y = 1.3 if strana > 0 else -1.95
            dx = pomeraj.get(ime, 0)
            t = Txt(ime, boja, 28).move_to([(X(a) + X(b)) / 2 + dx, y, 0])
            vez = Line(r.get_top() if strana > 0 else r.get_bottom() + DOWN * 0.9, t.get_bottom() if strana > 0 else t.get_top(), color=boja, stroke_width=2)
            g.add(r, t, vez)
        formula = T(r"\mathrm{HU} \;=\; 1000 \cdot \frac{{\color{roze}\mu} - \mu_{\mathrm{voda}}}{\mu_{\mathrm{voda}} - \mu_{\mathrm{vazduh}}}" if JEZIK == "sr"
                    else r"\mathrm{HU} \;=\; 1000 \cdot \frac{{\color{roze}\mu} - \mu_{\mathrm{water}}}{\mu_{\mathrm{water}} - \mu_{\mathrm{air}}}", BELA, 44).move_to(UP * 2.8)
        self.add(formula, grad, osa_l, cr, g)


class Prozorovanje(Scene):
    def construct(self):
        hu = ct_glava()
        prozori = [(L("mozak", "brain"), 40, 80), (L("meko tkivo", "soft tissue"), 40, 400), (L("kost", "bone"), 500, 2000)]
        hist, ivice = np.histogram(np.clip(hu, -1100, 2000), bins=124, range=(-1100, 2000))
        hl = np.log1p(hist) / np.log1p(hist).max()
        kolone = Group()
        for ime, L_, W_ in prozori:
            im = u_sliku(prozor(hu, L_, W_), 3.6)
            ok = SurroundingRectangle(im, buff=0, color=MREZA, stroke_width=2)
            nas = Txt(f"{ime}: W\\,{W_} / L\\,{L_}", NARANDZASTA, 28).next_to(im, UP, buff=0.15)
            ax = Axes(x_range=[-1100, 2000, 1000], y_range=[0, 1.1, 1], x_length=3.6, y_length=1.3,
                      axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False}).next_to(im, DOWN, buff=0.35)
            ax.y_axis.set_opacity(0)
            bars = VGroup()
            for i in range(len(hl)):
                if hl[i] > 0:
                    bars.add(Rectangle(width=3.6 / len(hl), height=hl[i] * 1.2, stroke_width=0, fill_color=SIVA, fill_opacity=0.55)
                             .move_to(ax.c2p((ivice[i] + ivice[i + 1]) / 2, 0), aligned_edge=DOWN))
            lo, hi = L_ - W_ / 2, L_ + W_ / 2
            ramp = VMobject(stroke_color=NARANDZASTA, stroke_width=4).set_points_as_corners(
                [ax.c2p(-1100, 0.02), ax.c2p(max(lo, -1100), 0.02), ax.c2p(min(hi, 2000), 1.0), ax.c2p(2000, 1.0)])
            oz = VGroup(T("-1000", SIVA, 20).next_to(ax.c2p(-1000, 0), DOWN, buff=0.08), T("0", SIVA, 20).next_to(ax.c2p(0, 0), DOWN, buff=0.08),
                        T("1000", SIVA, 20).next_to(ax.c2p(1000, 0), DOWN, buff=0.08), Txt("HU", SIVA, 20).next_to(ax.c2p(2000, 0), DOWN, buff=0.08))
            kolone.add(Group(nas, im, ok, ax, bars, ramp, oz))
        kolone.arrange(RIGHT, buff=0.6).move_to(ORIGIN)
        self.add(kolone)


class ProzorovanjeAnim(Scene):
    """Isti CT presek, različiti prozori: menja se samo prikaz, ne podaci."""

    def construct(self):
        hu = ct_glava()[::2, ::2]
        naslov = Txt(L("Prozorovanje: isti podaci, različit prikaz", "Windowing: same data, different display"), BELA, 40).to_edge(UP, buff=0.3)
        Lt, Wt = ValueTracker(40), ValueTracker(80)
        pos = np.array([-3.5, -0.3, 0])
        slika = always_redraw(lambda: u_sliku(prozor(hu, Lt.get_value(), Wt.get_value()), 5.6).move_to(pos))
        ok = SurroundingRectangle(u_sliku(hu * 0, 5.6).move_to(pos), buff=0, color=MREZA, stroke_width=2)
        hist, ivice = np.histogram(np.clip(hu, -1100, 2000), bins=124, range=(-1100, 2000))
        hl = np.log1p(hist) / np.log1p(hist).max()
        ax = Axes(x_range=[-1100, 2000, 500], y_range=[0, 1.1, 1], x_length=6.0, y_length=3.0,
                  axis_config={"color": BELA, "stroke_width": 2, "include_tip": False, "include_ticks": False}).move_to([3.4, 0.3, 0])
        ax.y_axis.set_opacity(0)
        bars = VGroup()
        for i in range(len(hl)):
            if hl[i] > 0:
                bars.add(Rectangle(width=6.0 / len(hl), height=hl[i] * 2.75, stroke_width=0, fill_color=SIVA, fill_opacity=0.55)
                         .move_to(ax.c2p((ivice[i] + ivice[i + 1]) / 2, 0), aligned_edge=DOWN))
        oz = VGroup(*[T(("-" if v < 0 else "") + str(abs(v)), SIVA, 22).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in [-1000, 0, 1000, 2000]])
        hulab = Txt(L("vrednost voksela [HU]", "voxel value [HU]"), BELA, 26).next_to(ax.x_axis, DOWN, buff=0.55)
        sivlab = Txt(L("siva na ekranu", "grey on screen"), NARANDZASTA, 26).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)

        def ramp():
            lo, hi = Lt.get_value() - Wt.get_value() / 2, Lt.get_value() + Wt.get_value() / 2
            return VMobject(stroke_color=NARANDZASTA, stroke_width=5).set_points_as_corners(
                [ax.c2p(-1100, 0.02), ax.c2p(float(np.clip(lo, -1100, 2000)), 0.02), ax.c2p(float(np.clip(hi, -1100, 2000)), 1.0), ax.c2p(2000, 1.0)])

        r = always_redraw(ramp)
        wl = always_redraw(lambda: T(f"W = {int(round(Wt.get_value()))},\\; L = {int(round(Lt.get_value()))}", NARANDZASTA, 34).next_to(ax, DOWN, buff=1.25))
        ime = Txt(L("prozor za mozak", "brain window"), BELA, 32).next_to(wl, DOWN, buff=0.25)
        self.play(FadeIn(naslov), FadeIn(slika), Create(ok), Create(ax), FadeIn(bars, oz, hulab, sivlab), Create(r), FadeIn(wl, ime))
        self.wait(1.5)
        for (L_, W_, s) in [(40, 400, L("prozor za meko tkivo", "soft-tissue window")),
                            (500, 2000, L("prozor za kost", "bone window")),
                            (-600, 1500, L("plućni prozor: vazduh u sinusima", "lung window: air in the sinuses"))]:
            novo = Txt(s, BELA, 32).move_to(ime)
            self.play(Lt.animate.set_value(L_), Wt.animate.set_value(W_), Transform(ime, novo), run_time=2.2)
            self.wait(1.5)
        poruka = Txt(L(r"PNG sa „ugrađenim“ prozorom čuva samo jedan od ovih prikaza", r"a PNG with a ``burned-in'' window keeps only one of these views"), ZUTA, 30).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(poruka))
        self.wait(2.5)


# ---------------------------------------------------------------------------
# Digitalna histopatologija: piramida rezolucija (dopuna)
# ---------------------------------------------------------------------------
class WSIPiramida(Scene):
    def construct(self):
        nivoi = [
            ("40×", 100000, 80000, 7.0),
            ("10×", 25000, 20000, 5.0),
            ("2,5×" if JEZIK == "sr" else "2.5×", 6250, 5000, 3.2),
            (L("sličica", "thumbnail"), 1500, 1200, 1.5),
        ]
        g = VGroup()
        y = -2.3
        for i, (mag, w, h, sir) in enumerate(nivoi):
            r = Rectangle(width=sir, height=0.75, stroke_color=LJUBICASTA, stroke_width=2, fill_color=ROZE, fill_opacity=0.25 + 0.15 * i).move_to([-2.2, y, 0])
            t = Txt(f"{mag}", BELA, 30).next_to(r, LEFT, buff=0.25) if False else None
            opis = Txt(f"{mag}\\quad {hiljade(w)} $\\times$ {hiljade(h)} px", BELA, 28).move_to([3.6, y, 0])
            g.add(r, opis, DashedLine(r.get_right(), opis.get_left() + LEFT * 0.15, color=MREZA, stroke_width=2))
            y += 1.15
        # isečak
        tacka = Square(0.06, stroke_width=0, fill_color=ZUTA, fill_opacity=1).move_to(g[0].get_center() + LEFT * 2.6 + UP * 0.1)
        lupa = Square(0.9, stroke_color=ZUTA, stroke_width=3).move_to([-5.6, 1.1, 0])
        veza = DashedLine(tacka.get_center(), lupa.get_corner(DR), color=ZUTA, stroke_width=2)
        lupa_t = Txt(L(r"isečak\\$224 \times 224$ px", r"patch\\$224 \times 224$ px"), ZUTA, 26).next_to(lupa, UP, buff=0.15)
        broj = Txt(L(r"$\approx 160\,000$ isečaka\\na 40×", r"$\approx 160{,}000$ patches\\at 40×"), ZUTA, 24).next_to(lupa, DOWN, buff=0.15).shift(LEFT * 0.5)
        poruka = Txt(L(r"oznaka (dijagnoza) je obično za ceo preparat, a model vidi isečak",
                       r"the label (diagnosis) is usually for the whole slide, but the model sees a patch"), SIVA, 28).to_edge(DOWN, buff=0.25)
        self.add(g, tacka, lupa, veza, lupa_t, broj, poruka)
