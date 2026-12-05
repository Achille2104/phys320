"""Shared style, helpers and physics for the PHYS 320 Part 3 video.

Every scene file imports * from here.  Conventions:
  * captions (the "narration") sit at the bottom of the frame,
  * key results from the notes are boxed in red, as in the PDF,
  * the content area is roughly y in [-2.7, 3.2].
"""
from manim import *
import numpy as np
import textwrap
import hashlib
import json
import os

# ---- narration (voice-over) ----------------------------------------------
# Clips are made by ../narration/tts.py, one per caption, named by the caption id.
# Set NARRATION=0 in the environment to render the silent, caption-only version.
_AUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "narration", "audio")
_DURS = {}
if os.environ.get("NARRATION", "1") != "0" and os.path.exists(os.path.join(_AUDIO, "durations.json")):
    _DURS = json.load(open(os.path.join(_AUDIO, "durations.json")))


def _clip(text):
    """(path, duration) of the narration clip for this caption text, or (None, 0)."""
    cid = hashlib.sha1(text.encode()).hexdigest()[:12]
    if cid in _DURS and os.path.exists(os.path.join(_AUDIO, cid + ".wav")):
        return os.path.join(_AUDIO, cid + ".wav"), _DURS[cid]
    return None, 0.0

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
        clip, dur = _clip(text)
        t0 = self.now()
        if clip:
            self.add_sound(clip)
        self.play(*anims, run_time=rt)
        self.cap = g
        # hold the caption for the reading time, or until the voice has finished (+ a breath)
        need = max(0.9 + 0.30 * len(text.split()), dur + 0.45) + extra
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
        g = VGroup(n, t).arrange(DOWN, buff=0.3)
        if source:
            s = T(source, size=22, color=SOFT, slant=ITALIC)
            g.add(s)
            s.next_to(t, DOWN, buff=0.35)
        g.move_to(ORIGIN)
        line = Line(LEFT * 3, RIGHT * 3, color=ACCENT, stroke_width=2).next_to(t, UP, buff=0.18)
        clip, dur = _clip(f"{num}|{title}")
        t0 = self.now()
        if clip:
            self.add_sound(clip)
        self.play(FadeIn(n, scale=0.6), Write(t), GrowFromCenter(line), run_time=1.4)
        if source:
            self.play(FadeIn(g[2]), run_time=0.5)
        self.wait(max(1.6, dur + 0.4 - (self.now() - t0)))
        small = T(f"{num}   {title}", size=22, color=SOFT).to_corner(UL, buff=0.28)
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
