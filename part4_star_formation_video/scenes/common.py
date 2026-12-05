"""Shared style, helpers and physics for the PHYS 320 Part 4 video
(copied from Part 3, with new helpers added at the end).

Every scene file imports * from here.  Conventions:
  * captions (the "narration") sit at the bottom of the frame,
  * key results from the notes are boxed in red, as in the PDF,
  * the content area is roughly y in [-2.7, 3.2].
"""
from manim import *
import numpy as np
import textwrap

# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
BG = "#0a0e1a"
config.background_color = BG
FONT = "Inter"
KEY = "#ff5c5c"        # key results (red, like the notes)
ACCENT = "#ffd166"     # highlights
SOFT = "#9aa5b8"       # secondary text
PANEL = "#141a2b"

# one colour per element / burning stage (used consistently everywhere)
EL = {
    "H": "#4ea8ff",
    "He": "#ffd23f",
    "C": "#a8a8a8",
    "O": "#3ddbd9",
    "Ne": "#c77dff",
    "Si": "#ff9f1c",
    "Fe": "#e63946",
}
PROTON = "#ff6b6b"
NEUTRON = "#c9d1d9"
ELECTRON = "#4ea8ff"
NEUTRINO = "#b388ff"
PHOTON = "#fff176"

MSUN_CGS = 1.989e33
G_CGS = 6.674e-8
C_CGS = 2.998e10
K_B = 1.381e-16        # erg/K
M_P = 1.673e-24        # g
H_PL = 6.626e-27       # erg s
SIGMA_SB = 5.670e-5    # erg cm^-2 s^-1 K^-4
LSUN_CGS = 3.83e33     # erg/s (the notes round to 3.8-4e33)
RSUN_CGS = 6.96e10
AU_CGS = 1.496e13
PC_CGS = 3.086e18
YR_S = 3.156e7
EV_ERG = 1.602e-12
MJUP_CGS = 1.898e30
RJUP_CGS = 7.15e9
MEARTH_CGS = 5.97e27
REARTH_CGS = 6.37e8
IONIZED = "#ff5fa2"    # H II / H-alpha pink
NEUTRAL = "#3a6ea5"    # H I
MOLEC = "#5b4b8a"      # molecular gas
DUST = "#b07d4f"
PLANET = "#4ea8ff"


def T(text, size=30, color=WHITE, weight=NORMAL, **kw):
    """Plain text in the house font."""
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(*tex, size=40, color=WHITE, **kw):
    """LaTeX maths."""
    return MathTex(*tex, font_size=size, color=color, **kw)


def bullet_list(items, size=26, color=WHITE, buff=0.22, bullet_color=ACCENT):
    rows = VGroup()
    for it in items:
        dot = Dot(radius=0.05, color=bullet_color)
        txt = T(it, size=size, color=color) if isinstance(it, str) else it
        row = VGroup(dot, txt).arrange(RIGHT, buff=0.2)
        rows.add(row)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=buff)
    return rows


def key_box(mob, label="KEY RESULT", buff=0.2):
    """Red rounded box (key results are red in the notes)."""
    box = SurroundingRectangle(mob, color=KEY, buff=buff, corner_radius=0.12, stroke_width=3)
    tag = T(label, size=16, color=KEY, weight=BOLD)
    tag.next_to(box, UP, buff=0.06, aligned_edge=LEFT)
    return VGroup(box, tag)


def panel(mob, buff=0.25, color=PANEL, opacity=0.95):
    r = SurroundingRectangle(mob, buff=buff, corner_radius=0.15, stroke_width=1,
                             stroke_color=GREY_D, fill_color=color, fill_opacity=opacity)
    return r


# --------------------------------------------------------------------------
# Colour of a black body of temperature Teff (rough, for drawing stars)
# --------------------------------------------------------------------------
_TSTOPS = [(2500, "#ff4d1a"), (3500, "#ff8a3d"), (4500, "#ffb36b"), (5500, "#ffe2a8"),
           (6500, "#fff6e6"), (8000, "#eef3ff"), (12000, "#c9dbff"), (25000, "#9fbfff"),
           (60000, "#88aaff")]


def temp_color(Teff):
    lt = np.log10(np.clip(Teff, 2500, 60000))
    for (t0, c0), (t1, c1) in zip(_TSTOPS[:-1], _TSTOPS[1:]):
        l0, l1 = np.log10(t0), np.log10(t1)
        if lt <= l1:
            a = (lt - l0) / (l1 - l0)
            return interpolate_color(ManimColor(c0), ManimColor(c1), a)
    return ManimColor(_TSTOPS[-1][1])


# --------------------------------------------------------------------------
# Simple main-sequence relations (used for drawing only)
# --------------------------------------------------------------------------
def ms_logL(Msun):
    return 3.5 * np.log10(Msun)


def ms_logR(Msun):
    return np.where(Msun < 1, 0.8 * np.log10(Msun), 0.57 * np.log10(Msun))


def ms_logT(Msun):
    return np.log10(5772) + 0.25 * (ms_logL(Msun) - 2 * ms_logR(Msun))


def tau_ms(Msun):
    return 1e10 * Msun ** -2.5


# --------------------------------------------------------------------------
# Drawing helpers
# --------------------------------------------------------------------------
def glow_star(radius, color, layers=7, glow=1.9, core_opacity=1.0):
    color = ManimColor(color)
    halo = VGroup()
    for i in range(layers, 0, -1):
        r = radius * (1 + (glow - 1) * i / layers)
        halo.add(Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=0.07))
    core = Circle(radius=radius, stroke_width=0, fill_color=color, fill_opacity=core_opacity)
    return VGroup(halo, core)


def starfield(n=160, seed=3, w=14.5, h=8.2, opacity=0.6):
    rng = np.random.default_rng(seed)
    g = VGroup()
    for _ in range(n):
        x, y = rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2)
        r = rng.uniform(0.006, 0.022)
        g.add(Dot([x, y, 0], radius=r, color=WHITE).set_opacity(rng.uniform(0.15, opacity)))
    return g


def nucleus(Z, N, r=0.075, seed=0):
    """A ball of Z protons (red) and N neutrons (grey) packed on a sunflower spiral."""
    rng = np.random.default_rng(seed)
    kinds = np.array([1] * Z + [0] * N)
    rng.shuffle(kinds)
    g = VGroup()
    A = Z + N
    for i, k in enumerate(kinds):
        rr = 1.05 * r * np.sqrt(i + 0.5) if A > 1 else 0
        th = i * 2.39996
        col = PROTON if k == 1 else NEUTRON
        c = Circle(radius=r, stroke_width=1, stroke_color=BLACK, fill_color=col, fill_opacity=1)
        c.move_to([rr * np.cos(th), rr * np.sin(th), 0])
        g.add(c)
    # draw outer particles first so the core looks 3D-ish
    g.submobjects = sorted(g.submobjects, key=lambda m: -np.linalg.norm(m.get_center()))
    return g


def nuc_label(sym, A, size=30, color=WHITE):
    return M(r"{}^{" + str(A) + r"}\mathrm{" + sym + "}", size=size, color=color)


def photon_wave(start, end, color=PHOTON, waves=6, amp=0.08):
    start, end = np.array(start), np.array(end)
    d = end - start
    L = np.linalg.norm(d)
    u = d / L
    n = np.array([-u[1], u[0], 0])
    pts = [start + u * L * s + n * amp * np.sin(2 * np.pi * waves * s) for s in np.linspace(0, 1, 120)]
    w = VMobject(stroke_color=color, stroke_width=3).set_points_smoothly(pts)
    tip = Triangle(fill_color=color, fill_opacity=1, stroke_width=0).scale(0.08)
    tip.rotate(np.arctan2(u[1], u[0]) - PI / 2).move_to(end)
    return VGroup(w, tip)


def icon_wd(r=0.12):
    return glow_star(r, "#e8f0ff", glow=2.4)


def icon_ns(r=0.07, beam=0.9, angle=PI / 6):
    star = glow_star(r, "#cfe0ff", glow=2.6)
    beams = VGroup()
    for s in (1, -1):
        tri = Polygon(ORIGIN, beam * np.array([np.cos(angle) * s - 0.12, np.sin(angle) * s, 0]),
                      beam * np.array([np.cos(angle) * s + 0.12, np.sin(angle) * s, 0]),
                      stroke_width=0, fill_color="#9fd3ff", fill_opacity=0.45)
        beams.add(tri)
    return VGroup(beams, star)


def icon_bh(r=0.3):
    ring = VGroup(*[Circle(radius=r * (1.05 + 0.12 * i), stroke_color="#ff9f43",
                           stroke_width=6 - i, stroke_opacity=0.7 - 0.12 * i) for i in range(5)])
    hole = Circle(radius=r, fill_color=BLACK, fill_opacity=1, stroke_color="#ffcc80", stroke_width=1.5)
    return VGroup(ring, hole)


def icon_sn(r=0.45):
    burst = Star(n=12, outer_radius=r, inner_radius=r * 0.45, fill_color="#fff3b0",
                 fill_opacity=1, stroke_width=0)
    halo = glow_star(r * 0.6, "#ffcf6b", glow=2.0)
    return VGroup(halo, burst)


def icon_pn(r=0.42):
    rings = VGroup(
        Circle(radius=r, stroke_color="#ff6fb5", stroke_width=5, stroke_opacity=0.7),
        Circle(radius=r * 0.72, stroke_color="#3ddbd9", stroke_width=7, stroke_opacity=0.6),
        Circle(radius=r * 0.72, fill_color="#3ddbd9", fill_opacity=0.12, stroke_width=0),
    )
    return VGroup(rings, icon_wd(0.06))


# --------------------------------------------------------------------------
# HR diagram (temperature increases to the LEFT, as always)
# --------------------------------------------------------------------------
class HRDiagram(VGroup):
    """Axes live in shifted coordinates u = logT_max - logT, v = logL - logL_min so that
    Manim draws the axes on the left and bottom edges."""

    def __init__(self, logT_range=(3.4, 5.0), logL_range=(-3, 6), width=6.0, height=5.0,
                 T_ticks=(30000, 10000, 5000, 3000), L_ticks=None, label_size=20, **kw):
        super().__init__(**kw)
        self.lt0, self.lt1 = logT_range
        self.L0, self.L1 = logL_range
        ax = Axes(x_range=[0, self.lt1 - self.lt0, 0.5], y_range=[0, self.L1 - self.L0, 1],
                  x_length=width, y_length=height, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False, "stroke_width": 2})
        self.ax = ax
        self.add(ax)
        ticks = VGroup()
        for t in T_ticks:
            p = self.p(np.log10(t), self.L0)
            lab = T(f"{t:,} K".replace(",", " "), size=label_size - 4, color=SOFT)
            lab.next_to(p, DOWN, buff=0.12)
            ticks.add(lab, Line(p, p + 0.08 * UP, color=GREY_B))
        if L_ticks is None:
            L_ticks = list(range(int(np.ceil(self.L0)), int(self.L1) + 1, 2))
        for l in L_ticks:
            p = self.p(self.lt1, l)
            lab = M(r"10^{" + str(l) + "}", size=label_size, color=SOFT)
            lab.next_to(p, LEFT, buff=0.1)
            ticks.add(lab, Line(p, p + 0.08 * RIGHT, color=GREY_B))
        self.ticks = ticks
        xl = T("surface temperature  (hot ← → cool)", size=label_size, color=SOFT)
        xl.next_to(ax, DOWN, buff=0.45)
        yl = T("luminosity  (L☉)", size=label_size, color=SOFT).rotate(PI / 2)
        yl.next_to(ax, LEFT, buff=0.65)
        self.labels = VGroup(xl, yl)
        self.add(ticks, self.labels)

    def p(self, logT, logL):
        return self.ax.c2p(self.lt1 - logT, logL - self.L0)


# --------------------------------------------------------------------------
# A lesson scene with captions and section headers
# --------------------------------------------------------------------------
class LessonScene(Scene):
    WRAP = 84

    def setup(self):
        self.cap = None
        self.header = None
        self._deadline = 0.0

    # ---- captions -------------------------------------------------------
    def now(self):
        return self.renderer.time

    def catch_up(self):
        rem = self._deadline - self.now()
        if rem > 0.05:
            self.wait(rem)

    def say(self, text, wait=None, rt=0.5, extra=0.0):
        """Show a caption.  Blocks for reading time unless wait=0 (then call catch_up)."""
        self.catch_up()
        lines = "\n".join(textwrap.fill(p, self.WRAP) for p in text.split("\n"))
        t = T(lines, size=24, color="#e6e9f0", line_spacing=0.9)
        if t.width > 13.2:
            t.scale_to_fit_width(13.2)
        t.to_edge(DOWN, buff=0.28)
        bg = BackgroundRectangle(t, color=BG, fill_opacity=0.88, buff=0.14)
        g = VGroup(bg, t).set_z_index(50)
        anims = [FadeIn(g, shift=0.12 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap))
        self.play(*anims, run_time=rt)
        self.cap = g
        need = 0.9 + 0.30 * len(text.split()) + extra
        self._deadline = self.now() + need
        if wait is None:
            self.catch_up()
        elif wait > 0:
            self.wait(wait)

    def unsay(self):
        self.catch_up()
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.4)
            self.cap = None

    # ---- section titles -------------------------------------------------
    def section(self, num, title, source=None):
        self.catch_up()
        if self.header is not None:
            self.play(FadeOut(self.header), run_time=0.4)
            self.header = None
        n = T(str(num) if num is not None else "★", size=90, color=ACCENT, weight=BOLD)
        t = T(title, size=46, weight=BOLD)
        if t.width > 12.5:
            t.scale_to_fit_width(12.5)
        g = VGroup(n, t).arrange(DOWN, buff=0.3)
        if source:
            s = T(source, size=22, color=SOFT, slant=ITALIC)
            g.add(s)
            s.next_to(t, DOWN, buff=0.35)
        g.move_to(ORIGIN)
        line = Line(LEFT * 3, RIGHT * 3, color=ACCENT, stroke_width=2).next_to(t, UP, buff=0.18)
        self.play(FadeIn(n, scale=0.6), Write(t), GrowFromCenter(line), run_time=1.4)
        if source:
            self.play(FadeIn(g[2]), run_time=0.5)
        self.wait(1.6)
        small = T(f"{num}   {title}" if num is not None else title, size=22, color=SOFT).to_corner(UL, buff=0.28)
        self.play(FadeOut(VGroup(g, line), shift=0.3 * UP), FadeIn(small), run_time=0.8)
        self.header = small

    def clear_stage(self, keep=(), rt=0.6):
        self.catch_up()
        keep = set(keep) | {self.header, self.cap}
        mobs = [m for m in self.mobjects if m not in keep]
        if mobs:
            self.play(*[FadeOut(m) for m in mobs], run_time=rt)
        for m in mobs:
            self.remove(m)

    def end_scene(self):
        self.catch_up()
        self.wait(0.5)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
        self.wait(0.2)


# --------------------------------------------------------------------------
# New in Part 4
# --------------------------------------------------------------------------
SUP = str.maketrans("0123456789-+", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺")


def sci(t, digits=1):
    """2.5e17 -> '2.5 × 10¹⁷' (unicode, for Text)."""
    if t == 0:
        return "0"
    e = int(np.floor(np.log10(abs(t))))
    m = t / 10 ** e
    if round(m, digits) >= 10:
        m /= 10
        e += 1
    return f"{m:.{digits}f} × 10{str(e).translate(SUP)}"


def extra_tag(mob=None, text="EXTRA CONTEXT (not in the notes)", size=15, direction=UP):
    """Small yellow-outlined tag marking material beyond the notes."""
    t = T(text, size=size, color=ACCENT, weight=BOLD)
    box = SurroundingRectangle(t, color=ACCENT, buff=0.07, corner_radius=0.06, stroke_width=1.5)
    g = VGroup(box, t)
    if mob is not None:
        g.next_to(mob, direction, buff=0.12, aligned_edge=LEFT)
    return g


def note_tag(text, size=17):
    """A 'Note on the notes' remark (typo corrections etc.)."""
    head = T("NOTE ON THE NOTES", size=14, color="#7fdbca", weight=BOLD)
    body = T(text, size=size, color="#cfe8e3", line_spacing=0.85)
    g = VGroup(head, body).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
    box = SurroundingRectangle(g, color="#7fdbca", buff=0.12, corner_radius=0.08, stroke_width=1.5)
    return VGroup(box, g)


class LogPlot(VGroup):
    """Log-log (or lin-log) axes drawn on the left/bottom edges.

    Manim's Axes cross at the origin, so the Axes live in shifted coordinates
    u = log10(x) - log10(xmin), v = log10(y) - log10(ymin).  Use .c2p(x, y) with
    REAL values (not logs) and .plot(f, x_range=(x0, x1)) with a real-valued f.
    """

    def __init__(self, x_range, y_range, width=6.0, height=4.0, xlog=True, ylog=True,
                 x_label="", y_label="", x_ticks=None, y_ticks=None, tick_size=18,
                 label_size=19, tick_fmt_x=None, tick_fmt_y=None, **kw):
        super().__init__(**kw)
        self.xlog, self.ylog = xlog, ylog
        fx = np.log10 if xlog else (lambda v: v)
        fy = np.log10 if ylog else (lambda v: v)
        self.fx, self.fy = fx, fy
        self.x0, self.x1 = fx(x_range[0]), fx(x_range[1])
        self.y0, self.y1 = fy(y_range[0]), fy(y_range[1])
        ax = Axes(x_range=[0, self.x1 - self.x0, 1], y_range=[0, self.y1 - self.y0, 1],
                  x_length=width, y_length=height, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False, "stroke_width": 2})
        self.ax = ax
        self.add(ax)
        self.ticks = VGroup()

        def deffmt(v, log):
            if log:
                e = np.log10(v)
                if abs(e - round(e)) < 1e-6:
                    return M(r"10^{" + str(int(round(e))) + "}", size=tick_size + 4, color=SOFT)
            return T(f"{v:g}", size=tick_size, color=SOFT)

        for v in (x_ticks or []):
            p = self.c2p(v, y_range[0])
            lab = (tick_fmt_x(v) if tick_fmt_x else deffmt(v, xlog)).next_to(p, DOWN, buff=0.12)
            self.ticks.add(Line(p, p + 0.08 * UP, color=GREY_B), lab)
        for v in (y_ticks or []):
            p = self.c2p(x_range[0], v)
            lab = (tick_fmt_y(v) if tick_fmt_y else deffmt(v, ylog)).next_to(p, LEFT, buff=0.12)
            self.ticks.add(Line(p, p + 0.08 * RIGHT, color=GREY_B), lab)
        self.add(self.ticks)
        self.labels = VGroup()
        if x_label:
            xl = T(x_label, size=label_size, color=SOFT).next_to(ax, DOWN, buff=0.5)
            self.labels.add(xl)
        if y_label:
            yl = T(y_label, size=label_size, color=SOFT).rotate(PI / 2)
            yl.next_to(ax, LEFT, buff=0.75)
            self.labels.add(yl)
        self.add(self.labels)

    def c2p(self, x, y):
        return self.ax.c2p(self.fx(x) - self.x0, self.fy(y) - self.y0)

    def plot(self, f, x_range, n=300, clip=True, **kw):
        if self.xlog:
            xs = np.logspace(np.log10(x_range[0]), np.log10(x_range[1]), n)
        else:
            xs = np.linspace(x_range[0], x_range[1], n)
        pts = []
        for x in xs:
            y = f(x)
            if not np.isfinite(y) or (self.ylog and y <= 0):
                continue
            yy = self.fy(y)
            if clip:
                yy = min(max(yy, self.y0), self.y1)
            pts.append(self.ax.c2p(self.fx(x) - self.x0, yy - self.y0))
        m = VMobject(**kw)
        if len(pts) > 1:
            m.set_points_as_corners(pts)
        return m


def slider(label, x_range, tracker, width=4.0, fmt=lambda v: f"{v:.2g}", color=ACCENT,
           log=False, label_size=20):
    """A horizontal slider bar whose knob follows `tracker` (tracker holds the real value,
    or log10 of it if log=True).  Returns (VGroup static, knob+readout always_redraw)."""
    bar = Line(LEFT * width / 2, RIGHT * width / 2, color=GREY_B, stroke_width=4)
    lab = T(label, size=label_size, color=SOFT).next_to(bar, LEFT, buff=0.25)
    static = VGroup(bar, lab)

    def frac():
        v = tracker.get_value()
        return (v - x_range[0]) / (x_range[1] - x_range[0])

    def knob():
        f = float(np.clip(frac(), 0, 1))
        p = bar.get_start() + (bar.get_end() - bar.get_start()) * f
        fill = Line(bar.get_start(), p, color=color, stroke_width=5)
        k = Dot(p, radius=0.09, color=color)
        v = tracker.get_value()
        txt = T(fmt(10 ** v if log else v), size=label_size, color=color).next_to(bar, RIGHT, buff=0.25)
        return VGroup(fill, k, txt)

    return static, always_redraw(knob)


# --------------------------------------------------------------------------
# Black-body physics
# --------------------------------------------------------------------------
def planck_nu(nu, Tk):
    """B_nu (cgs) — overflow-safe."""
    x = np.clip(H_PL * nu / (K_B * Tk), 1e-8, 700)
    return 2 * H_PL * nu ** 3 / C_CGS ** 2 / np.expm1(x)


def planck_lam(lam_cm, Tk):
    x = np.clip(H_PL * C_CGS / (lam_cm * K_B * Tk), 1e-8, 700)
    return 2 * H_PL * C_CGS ** 2 / lam_cm ** 5 / np.expm1(x)


def ionizing_fraction(Tk):
    """Fraction of a black body's photons with h nu > 13.6 eV (numerical integral)."""
    x = np.linspace(1e-4, 80, 200000)          # x = h nu / kT
    n = x ** 2 / np.expm1(x)                   # photon number per dx
    x0 = 13.6 * EV_ERG / (K_B * Tk)
    tz = getattr(np, "trapezoid", None) or np.trapz
    return float(tz(n[x > x0], x[x > x0]) / tz(n, x))
