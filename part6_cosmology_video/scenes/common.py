"""Shared style, helpers and physics for the PHYS 320 Part 6 video (cosmology)
(copied from Part 5, which was copied from Part 3; Part 6 helpers added at the end).

Every scene file imports * from here.  Conventions:
  * captions (the "narration") sit at the bottom of the frame,
  * key results from the notes are boxed in red, as in the PDF,
  * the content area is roughly y in [-2.7, 3.2].
"""
from manim import *
import numpy as np
import textwrap
import os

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
CAP_TOP = -2.45          # captions (max 3 lines) never reach above this line: keep content above it
_OVERLAP_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlaps.log")


class LessonScene(Scene):
    WRAP = 84
    READ_WPS = 0.32      # seconds of reading time per word (+1.2 s), no voice-over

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

    def _check_overlap(self, cap, text):
        """Draft-time safety net: log any visible content that reaches into the caption strip."""
        top = cap.get_top()[1]
        x0, x1 = cap.get_left()[0], cap.get_right()[0]
        skip = {cap, self.header, self.cap}
        bad = []
        for m in self.mobjects:
            if m in skip or getattr(m, "is_bg", False):
                continue
            for f in m.family_members_with_points():
                if getattr(f, "is_bg", False):
                    continue
                try:
                    vis = (f.get_fill_opacity() > 0.08) or (f.get_stroke_opacity() > 0.08 and f.get_stroke_width() > 0)
                except Exception:
                    vis = True
                if not vis:
                    continue
                if f.get_bottom()[1] < top - 0.02 and f.get_right()[0] > x0 and f.get_left()[0] < x1 \
                        and f.get_top()[1] > -4.0:
                    bad.append(f"{type(f).__name__}@({f.get_center()[0]:.1f},{f.get_bottom()[1]:.2f})")
                    break
        if bad:
            with open(_OVERLAP_LOG, "a") as fh:
                fh.write(f"{type(self).__name__} t={self.now():.1f} cap_top={top:.2f} [{text[:50]}] -> {bad[:4]}\n")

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
        if lines.count("\n") > 2:
            with open(_OVERLAP_LOG, "a") as fh:
                fh.write(f"{type(self).__name__} CAPTION >3 LINES: {text[:60]}\n")
        self._check_overlap(g, text)
        anims = [FadeIn(g, shift=0.12 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap))
        t0 = self.now()
        self.play(*anims, run_time=rt)
        self.cap = g
        need = 1.2 + self.READ_WPS * len(text.split()) + extra
        self._deadline = t0 + need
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
        n = T(str(num), size=90, color=ACCENT, weight=BOLD)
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
        self.wait(1.8)
        small = T(f"{num}   {title}", size=22, color=SOFT).to_corner(UL, buff=0.28)
        self.play(FadeOut(VGroup(g, line), shift=0.3 * UP), FadeIn(small), run_time=0.8)
        self.header = small
        self.sec_num, self.sec_title = num, title

    def sub(self, num, title):
        """Sub-section (e.g. 3.1): a short title card that then becomes the top-left header."""
        self.catch_up()
        t = VGroup(T(str(num), size=40, color=ACCENT, weight=BOLD), T(title, size=40, weight=BOLD)).arrange(RIGHT, buff=0.35)
        t.move_to(UP * 0.3)
        self.play(FadeIn(t, shift=0.2 * UP), run_time=0.7)
        self.wait(1.0)
        small = T(f"{num}   {title}", size=22, color=SOFT).to_corner(UL, buff=0.28)
        anims = [ReplacementTransform(t, small)]
        if self.header is not None:
            anims.append(FadeOut(self.header))
        self.play(*anims, run_time=0.8)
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


# ==========================================================================
# Part 5 additions
# ==========================================================================
# cgs constants, with the values used in the notes
G_N = 6.67e-8            # the notes use 6.67e-8
KPC = 3.08e21            # cm (notes)
MPC = 3.08e24
PC = 3.08e18
AU = 1.496e13
YR = 3.156e7
LSUN = 3.83e33
KMS = 1e5
DM_COL = "#b388ff"       # dark matter (violet), used consistently
STAR_COL = "#ffd166"     # stars / light
GAS_COL = "#4ea8ff"      # gas
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(x, digits=1):
    """2.2 × 10⁴⁴ (unicode, for Text)."""
    e = int(np.floor(np.log10(abs(x))))
    m = x / 10 ** e
    if round(m, digits) >= 10:
        m /= 10
        e += 1
    return f"{m:.{digits}f} × 10{str(e).translate(SUP)}"


def scitex(x, digits=1):
    e = int(np.floor(np.log10(abs(x))))
    m = x / 10 ** e
    if round(m, digits) >= 10:
        m /= 10
        e += 1
    return rf"{m:.{digits}f}\times10^{{{e}}}"


def extra_tag(size=16):
    """Small label marking material that goes beyond the notes."""
    return T("EXTRA CONTEXT (not in the notes)", size=size, color="#7fd1b9", weight=BOLD)


def bg(m):
    """Flag a decorative mobject (starfield, faint glow) so the caption-overlap check ignores it."""
    m.is_bg = True
    return m


def num_tracker_text(fn, size=28, color=WHITE, **kw):
    """Text that re-renders from fn() every frame (fn returns a string)."""
    return always_redraw(lambda: T(fn(), size=size, color=color, **kw))


class Plot(VGroup):
    """Axes drawn on the left and bottom edges, for an arbitrary data window.

    Data (x, y) in [x0, x1] × [y0, y1] is mapped onto an Axes running from 0 (Manim Axes cross at the origin,
    so we shift).  For log plots pass log10 values and log tick labels.
    xticks / yticks: list of (value, label) where label is a str ('$...$' → MathTex) or a Mobject."""

    def __init__(self, x_range, y_range, width=6.0, height=4.0, xticks=(), yticks=(), xlabel="", ylabel="",
                 label_size=20, tick_size=None, axis_color=GREY_B, **kw):
        super().__init__(**kw)
        self.x0, self.x1 = x_range
        self.y0, self.y1 = y_range
        tick_size = tick_size or label_size
        ax = Axes(x_range=[0, self.x1 - self.x0, (self.x1 - self.x0)], y_range=[0, self.y1 - self.y0, (self.y1 - self.y0)],
                  x_length=width, y_length=height, tips=False,
                  axis_config={"stroke_color": axis_color, "include_ticks": False, "stroke_width": 2})
        self.ax = ax
        self.add(ax)
        self.ticks = VGroup()

        def mk(lab):
            if isinstance(lab, Mobject):
                return lab
            if lab.startswith("$"):
                return M(lab.strip("$"), size=tick_size + 2, color=SOFT)
            return T(lab, size=tick_size - 2, color=SOFT)

        norm = lambda tk: [t if isinstance(t, (tuple, list)) else (t, f"{t:g}") for t in tk]
        xticks, yticks = norm(xticks), norm(yticks)
        for v, lab in xticks:
            p = self.c2p(v, self.y0)
            self.ticks.add(Line(p, p + 0.08 * UP, color=axis_color), mk(lab).next_to(p, DOWN, buff=0.12))
        for v, lab in yticks:
            p = self.c2p(self.x0, v)
            self.ticks.add(Line(p, p + 0.08 * RIGHT, color=axis_color), mk(lab).next_to(p, LEFT, buff=0.1))
        self.add(self.ticks)
        self.labels = VGroup()
        if xlabel:
            xl = T(xlabel, size=label_size, color=SOFT).next_to(ax, DOWN, buff=0.5)
            self.labels.add(xl)
        if ylabel:
            yl = T(ylabel, size=label_size, color=SOFT).rotate(PI / 2)
            yl.next_to(ax, LEFT, buff=0.35 + max([t.width for t in self.ticks[1::2][len(xticks):]] or [0.3]))
            self.labels.add(yl)
        self.add(self.labels)

    def c2p(self, x, y):
        return self.ax.c2p(x - self.x0, y - self.y0)

    def plot(self, f, x_range=None, clip=True, **kw):
        a, b = x_range or (self.x0, self.x1)
        if clip:
            g = lambda u: float(np.clip(f(u + self.x0), self.y0, self.y1) - self.y0)
        else:
            g = lambda u: f(u + self.x0) - self.y0
        return self.ax.plot(g, x_range=[a - self.x0, b - self.x0, (b - a) / 200], **kw)

    def curve(self, xs, ys, color=WHITE, stroke_width=3, smooth=True, clip=True, **kw):
        xs, ys = np.asarray(xs, float), np.asarray(ys, float)
        if clip:
            ok = (ys >= self.y0) & (ys <= self.y1) & (xs >= self.x0) & (xs <= self.x1)
            xs, ys = xs[ok], ys[ok]
        pts = [self.c2p(x, y) for x, y in zip(xs, ys)]
        m = VMobject(stroke_color=color, stroke_width=stroke_width, **kw)
        if len(pts) < 2:
            pts = [self.c2p(self.x0, self.y0)] * 2
        if smooth and len(pts) > 2:
            m.set_points_smoothly(pts)
        else:
            m.set_points_as_corners(pts)
        return m


# ---- galaxy drawings --------------------------------------------------------
def log_spiral(r0, r1, pitch_deg, phase=0.0, n=160):
    """Points of a logarithmic spiral r = r0 exp(θ tan φ) from r0 to r1 (φ = pitch angle)."""
    k = np.tan(np.radians(pitch_deg))
    thmax = np.log(r1 / r0) / k
    th = np.linspace(0, thmax, n)
    r = r0 * np.exp(k * th)
    return np.c_[r * np.cos(th + phase), r * np.sin(th + phase), np.zeros_like(th)]


def spiral_galaxy(R=1.5, pitch=14, arms=2, bulge=0.19, bar=0.0, gas=1.0, n_knots=90, seed=0,
                  disk_col="#cdd6f0", arm_col="#9fc4ff", bulge_col="#ffe2a8"):
    """A face-on spiral: smooth exponential disk glow, log-spiral arms (pitch angle φ), blue knots of young stars
    along the arms (density ∝ gas), a yellowish bulge and optionally a bar.  Returns a VGroup centred at the origin."""
    rng = np.random.default_rng(seed)
    bulge, bar = bulge * R, bar * R          # given as fractions of R
    g = VGroup()
    # exponential disk: concentric discs, opacity steps follow exp(-r/Rd)
    Rd = R / 3.2
    disk = VGroup()
    rs = np.linspace(R, 0.05, 14)
    for r in rs:
        disk.add(Circle(radius=r, stroke_width=0, fill_color=disk_col, fill_opacity=0.06 * np.exp(-r / Rd) + 0.01))
    g.add(disk)
    r_in = max(bulge * 0.9, bar * 1.0, 0.08 * R)
    armg = VGroup()
    for a in range(arms):
        ph = 2 * np.pi * a / arms
        for w, op in [(9, 0.10), (5, 0.18), (2.2, 0.45)]:
            pts = log_spiral(r_in, R * 0.98, pitch, ph)
            armg.add(VMobject(stroke_color=arm_col, stroke_width=w * R / 1.5, stroke_opacity=op * (0.5 + 0.5 * gas))
                     .set_points_smoothly(pts))
    g.add(armg)
    knots = VGroup()
    k = np.tan(np.radians(pitch))
    for _ in range(int(n_knots * gas)):
        a = rng.integers(arms)
        th = rng.uniform(0, np.log(R * 0.95 / r_in) / k)
        r = r_in * np.exp(k * th)
        ph = 2 * np.pi * a / arms + th + rng.normal(0, 0.08)
        rr = r * (1 + rng.normal(0, 0.05))
        knots.add(Dot([rr * np.cos(ph), rr * np.sin(ph), 0], radius=rng.uniform(0.008, 0.022) * R / 1.5 * 1.6,
                      color="#bcd7ff").set_opacity(rng.uniform(0.5, 1)))
    g.add(knots)
    if bar > 0:
        g.add(RoundedRectangle(width=2 * bar, height=0.35 * bar, corner_radius=0.17 * bar, stroke_width=0,
                               fill_color=bulge_col, fill_opacity=0.55))
    g.add(glow_star(bulge * 0.42, bulge_col, layers=8, glow=2.6, core_opacity=0.9))
    return g


def elliptical_galaxy(a=1.0, q=1.0, col="#ffcf99", layers=16):
    """Smooth elliptical with a de Vaucouleurs (Sérsic n = 4) surface-brightness profile
    I(R) ∝ exp(-7.67[(R/Re)^(1/4) - 1]), drawn as stacked ellipses of axis ratio q = b/a."""
    g = VGroup()
    Re = 0.35 * a
    rs = np.linspace(a, 0.03 * a, layers)
    I = lambda r: np.exp(-7.67 * ((r / Re) ** 0.25 - 1))
    Imax = I(rs[-1])
    prev = 0.0
    for r in rs:
        target = min(1.0, 0.9 * (I(r) / Imax) ** 0.35)    # soft display stretch of the true profile
        op = max(0.0, (target - prev) / max(1e-3, 1 - prev))
        g.add(Ellipse(width=2 * r, height=2 * r * q, stroke_width=0, fill_color=col, fill_opacity=op))
        prev = target
    return g


def kepler_E(Mmean, e, it=30):
    """Solve Kepler's equation M = E − e sin E (Newton iterations)."""
    E = Mmean if e < 0.8 else np.pi * np.ones_like(Mmean)
    for _ in range(it):
        E = E - (E - e * np.sin(E) - Mmean) / (1 - e * np.cos(E))
    return E


def kepler_xy(t, P, a, e):
    """Position on a Keplerian ellipse (focus at origin, periapsis on +x) at time t (t=0 at periapsis)."""
    Mm = 2 * np.pi * ((t / P) % 1.0)
    E = kepler_E(Mm, e)
    return a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E)


# ==========================================================================
# Part 6 additions (cosmology)
# ==========================================================================
from scipy.integrate import quad, solve_ivp

GYR = 1e9 * YR
LY = 9.461e17                 # cm
MPC_CM = 3.086e24             # cm, precise value for cosmology (notes round to 3.08e24 / 3.09e19 km)
C_KMS = 2.998e5
MP_G = 1.6726e-24
KB_CGS = 1.3807e-16
H_CGS = 6.626e-27
SIGMA_SB = 5.670e-5

# Cosmological parameters used everywhere in the video, from the notes:
# H0 = 71 km/s/Mpc (eq. 2-3), table 5.6: Ω_b = 0.046, Ω_DM = 0.24, Ω_Λ = 0.71 (flat within ±0.02),
# matter–radiation equality at z ≈ 3400 (Section 7) fixes Ω_r = Ω_m / 3401.
H0_KMS = 71.0
H0_S = H0_KMS * 1e5 / MPC_CM                 # 2.30e-18 s^-1
T_HUBBLE_GYR = 1 / H0_S / GYR                # 13.8 Gyr
OM_B, OM_DM = 0.046, 0.24
OM_M = OM_B + OM_DM                          # 0.286
OM_R = OM_M / 3401
OM_L = 1 - OM_M - OM_R                       # flat
COL_RAD = "#ffd166"       # radiation (yellow)
COL_MAT = "#4ea8ff"       # matter (blue)
COL_DE = "#ff7eb6"        # dark energy / Λ (pink)
COL_DM = DM_COL           # dark matter (violet)
COL_BAR = "#7fd1b9"       # baryons (teal)
CMB_COL = "#ff9f43"
RED_SH = "#ff6b6b"
BLUE_SH = "#4ea8ff"


def Ez(z, Om=OM_M, OL=OM_L, Or=OM_R):
    """H(z)/H0 = sqrt(Ω_r(1+z)^4 + Ω_m(1+z)^3 + Ω_k(1+z)^2 + Ω_Λ) (notes, end of 5.5)."""
    Ok = 1 - Om - OL - Or
    zp = 1 + np.asarray(z, float)
    return np.sqrt(Or * zp ** 4 + Om * zp ** 3 + Ok * zp ** 2 + OL)


def age_at_z(z, Om=OM_M, OL=OM_L, Or=OM_R):
    """Cosmic time at redshift z in Gyr: t = ∫_0^a da' / (a' H(a'))."""
    a = 1 / (1 + z)
    return quad(lambda x: 1 / (x * Ez(1 / x - 1, Om, OL, Or)), 1e-12, a, limit=200)[0] * T_HUBBLE_GYR


def comoving_dist(z, Om=OM_M, OL=OM_L, Or=OM_R):
    """Line-of-sight comoving distance in units of c/H0."""
    return quad(lambda x: 1 / Ez(x, Om, OL, Or), 0, z, limit=200)[0]


def lum_dist(z, Om=OM_M, OL=OM_L, Or=0.0):
    """Luminosity distance in units of c/H0 (with curvature)."""
    Ok = 1 - Om - OL - Or
    dc = comoving_dist(z, Om, OL, Or)
    if abs(Ok) < 1e-6:
        dm = dc
    elif Ok > 0:
        dm = np.sinh(np.sqrt(Ok) * dc) / np.sqrt(Ok)
    else:
        dm = np.sin(np.sqrt(-Ok) * dc) / np.sqrt(-Ok)
    return (1 + z) * dm


def a_of_t(Om, OL, Or=0.0, t_fwd=3.0, a_min=0.004, n=400):
    """Scale factor a(t) for any (Ω_m, Ω_Λ, Ω_r), normalised to a = 1, da/dt = H0 today (t = 0).
    Integrates the acceleration equation (11) ä = H0²(−Ω_r/a³ − Ω_m/(2a²) + Ω_Λ a) as a second-order ODE
    (so turnaround and recollapse are handled), backwards to the Big Bang and forwards for t_fwd/H0.
    Time in units of 1/H0.  Returns (t, a) sorted in t."""
    def rhs(t, y):
        a, ad = y
        return [ad, -Or / a ** 3 - Om / (2 * a * a) + OL * a]
    hit0 = lambda t, y: y[0] - a_min
    hit0.terminal = True
    big = lambda t, y: y[0] - 12
    big.terminal = True
    b = solve_ivp(rhs, [0, -3], [1, 1], events=hit0, max_step=0.01, rtol=1e-8, atol=1e-10)
    f = solve_ivp(rhs, [0, t_fwd], [1, 1], events=[hit0, big], max_step=0.01, rtol=1e-8, atol=1e-10)
    t = np.r_[b.t[::-1], f.t[1:]]
    a = np.r_[b.y[0][::-1], f.y[0][1:]]
    return t, a


def planck_lam(lam_cm, T):
    """B_λ(T) in cgs."""
    x = H_CGS * C_CGS / (lam_cm * KB_CGS * T)
    return 2 * H_CGS * C_CGS ** 2 / lam_cm ** 5 / np.expm1(np.clip(x, 1e-8, 700))


def proj3d(p, elev=0.45, azim=0.6, scale=1.0):
    """Orthographic projection of a 3D point (x, y, z) onto the screen: rotate by azim about z, tilt by elev."""
    x, y, z = p
    xr = x * np.cos(azim) - y * np.sin(azim)
    yr = x * np.sin(azim) + y * np.cos(azim)
    return np.array([xr, z * np.cos(elev) + yr * np.sin(elev), 0.0]) * scale


def depth3d(p, elev=0.45, azim=0.6):
    """Depth (towards the viewer is larger) for the same projection: used to fade the back of surfaces."""
    x, y, z = p
    yr = x * np.sin(azim) + y * np.cos(azim)
    return -yr * np.cos(elev) + z * np.sin(elev)


def wave_path(x0, x1, y, lam, amp=0.18, phase=0.0, color=PHOTON, width=3, n=None):
    """Sine wave from x0 to x1 at height y with wavelength lam (scene units)."""
    n = n or max(60, int(40 * (x1 - x0) / max(lam, 0.05)))
    xs = np.linspace(x0, x1, n)
    pts = [np.array([x, y + amp * np.sin(TAU * (x - x0) / lam + phase), 0]) for x in xs]
    return VMobject(stroke_color=color, stroke_width=width).set_points_smoothly(pts)


def lam_color(lam_nm):
    """Rough visible colour of a wavelength (nm); IR -> dark red, UV -> violet."""
    stops = [(380, "#8b5cf6"), (440, "#3b82f6"), (490, "#22d3ee"), (530, "#4ade80"), (580, "#facc15"),
             (620, "#fb923c"), (680, "#ef4444"), (780, "#7f1d1d")]
    if lam_nm <= stops[0][0]:
        return ManimColor(stops[0][1])
    for (l0, c0), (l1, c1) in zip(stops[:-1], stops[1:]):
        if lam_nm <= l1:
            return interpolate_color(ManimColor(c0), ManimColor(c1), (lam_nm - l0) / (l1 - l0))
    return ManimColor(stops[-1][1])


def galaxy_dot(r=0.07, col="#ffe2b8", seed=0):
    """A tiny galaxy icon (small elliptical blob) for grids and Hubble-flow pictures."""
    rng = np.random.default_rng(seed)
    q = rng.uniform(0.5, 1)
    g = elliptical_galaxy(r, q, col=col, layers=5).rotate(rng.uniform(0, PI))
    return g


def note_box(text, size=16, color=SOFT, extra=False, width=None):
    """Small explanatory note, optionally with the green EXTRA CONTEXT tag on top."""
    body = T(text, size=size, color=color, line_spacing=0.85)
    if width and body.width > width:
        body.scale_to_fit_width(width)
    if extra:
        return VGroup(extra_tag(max(12, size - 3)), body).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
    return body


def check_box(text, size=16):
    """An on-screen flag for a number in the notes that differs from a direct calculation (or confirms it)."""
    body = T(text, size=size, color="#ffb4a2", line_spacing=0.85)
    tag = T("CHECK", size=13, color="#ffb4a2", weight=BOLD)
    g = VGroup(tag, body).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
    return g
