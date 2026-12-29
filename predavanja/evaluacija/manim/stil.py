"""Zajednički stil za animacije i slike predmeta.

Paleta: ColorBrewer Set3 na sivoj pozadini #404040, tekst i formule u Computer Modern (LaTeX).
Boja = značenje: ista veličina ima istu boju u animacijama, slikama i formulama na sajtu.
"""
import os
from manim import *

# Jezik natpisa: AMS_LANG=en manim ... pravi englesku verziju
JEZIK = os.environ.get("AMS_LANG", "sr")


def L(sr, en):
    """Tekst na jeziku iz AMS_LANG (podrazumevano srpski)."""
    return en if JEZIK == "en" else sr


POZADINA = "#404040"
MREZA = "#595959"
BELA = "#FFFFFF"

# ColorBrewer Set3
TEAL = "#8DD3C7"
ZUTA = "#FFFFB3"
CRVENA = "#FB8072"
PLAVA = "#80B1D3"
NARANDZASTA = "#FDB462"
ZELENA = "#B3DE69"
ROZE = "#FCCDE5"
LJUBICASTA = "#BC80BD"
TAMNOCRVENA = "#9D6059"

# Kod boja predmeta (isti kao MathJax makroi u _layout/boje.qmd)
SLIKA = ROZE            # ulazna slika x
REFERENCA = PLAVA       # referenca y (i pozitivna klasa)
PREDIKCIJA = LJUBICASTA # predikcija ỹ
MODEL = TEAL            # model f
PRAG = NARANDZASTA      # prag t
METRIKA = CRVENA        # metrika, greška
POZITIVNI = PLAVA       # stvarno pozitivni (bolesni)
NEGATIVNI = ZUTA        # stvarno negativni (zdravi)
TPR_BOJA = ZELENA       # senzitivnost / TPR
FPR_BOJA = CRVENA       # FPR

config.background_color = POZADINA


def osa(x_range, y_range, x_len, y_len, **kw):
    """Ose u stilu: tanke bele linije, bez vrhova strelica na kraju y ose ako nije traženo."""
    return Axes(
        x_range=x_range, y_range=y_range, x_length=x_len, y_length=y_len,
        axis_config={"color": BELA, "stroke_width": 2, "include_tip": True,
                     "tip_width": 0.15, "tip_height": 0.15, "font_size": 26},
        **kw,
    )


def mreza(ax, x_vals, y_vals):
    """Siva mreža iza osa."""
    g = VGroup()
    for x in x_vals:
        g.add(Line(ax.c2p(x, ax.y_range[0]), ax.c2p(x, ax.y_range[1]), color=MREZA, stroke_width=1))
    for y in y_vals:
        g.add(Line(ax.c2p(ax.x_range[0], y), ax.c2p(ax.x_range[1], y), color=MREZA, stroke_width=1))
    return g


def T(tex, color=BELA, size=36):
    return MathTex(tex, color=color, font_size=size)


def Txt(s, color=BELA, size=30):
    """Običan tekst, takođe u LaTeX fontu (Computer Modern) radi istog izgleda."""
    return Tex(s, color=color, font_size=size)


# Imenovane boje u LaTeX-u, za bojenje delova formule: \color{plava}{y}
_tpl = TexTemplate()
_tpl.add_to_preamble(r"""
\usepackage{xcolor}
\definecolor{teal}{HTML}{8DD3C7}
\definecolor{zuta}{HTML}{FFFFB3}
\definecolor{crvena}{HTML}{FB8072}
\definecolor{plava}{HTML}{80B1D3}
\definecolor{narandzasta}{HTML}{FDB462}
\definecolor{zelena}{HTML}{B3DE69}
\definecolor{roze}{HTML}{FCCDE5}
\definecolor{ljubicasta}{HTML}{BC80BD}
""")
config.tex_template = _tpl
