"""Shared style and helpers for the MATH 314 vector-calculus video.

Every scene file does `from common import *`.

Layout of the 16:9 frame (x in [-7.1, 7.1], y in [-4, 4]):
  * chapter header in the top-left corner (y about 3.7),
  * content area roughly y in [-3.0, 3.3],
  * caption ("narration", one sentence at a time) at the bottom.

Colour code (used everywhere, legend in chapter 0 and 9):
  gradient  = green, curl = orange, divergence = blue  (built into the LaTeX macros \\grad \\curl \\dive),
  field arrows = light grey, unit normals = yellow, boundary orientation = red, answers = violet box.
"""
from manim import *
import numpy as np
import textwrap

# --------------------------------------------------------------------------------------------
# Colours
# --------------------------------------------------------------------------------------------
BG = "#0b0f1a"
config.background_color = BG
config.no_latex_cleanup = True   # parallel renders share media/Tex: never delete files another process uses
FONT = "Inter"

GRAD = "#4CD964"      # nabla (gradient)
CURL = "#FF9F1C"      # nabla x (curl)
DIV = "#4EA8FF"       # nabla . (divergence)
FIELD = "#D0D4DC"     # vector-field arrows
NORMC = "#FFD60A"    # unit normals
ORIENT = "#FF4D4D"    # boundary orientation arrows
ANSWER = "#C792EA"    # answer boxes
SOFT = "#97A1B4"      # secondary text
CAPTION = "#E6E9F0"
PANEL = "#141a2b"
SURF = "#3D5A80"      # surfaces / regions
SURF2 = "#5E548E"     # a second surface colour
POTATO = "#B08D57"

# --------------------------------------------------------------------------------------------
# LaTeX: the operator colours live in macros, so every formula uses the colour code for free
# --------------------------------------------------------------------------------------------
TEX = TexTemplate()
TEX.add_to_preamble(r"""
\usepackage{xcolor}
\usepackage{esint}
\definecolor{cgrad}{HTML}{4CD964}
\definecolor{ccurl}{HTML}{FF9F1C}
\definecolor{cdiv}{HTML}{4EA8FF}
\definecolor{cnorm}{HTML}{FFD60A}
\definecolor{corient}{HTML}{FF4D4D}
\definecolor{cans}{HTML}{C792EA}
\definecolor{csoft}{HTML}{97A1B4}
\newcommand{\grad}{{\color{cgrad}\nabla}}
\newcommand{\curl}{{\color{ccurl}\nabla\times}}
\newcommand{\dive}{{\color{cdiv}\nabla\cdot}}
\newcommand{\F}{\mathbf F}
\newcommand{\rr}{\mathbf r}
\newcommand{\dS}{d\mathbf S}
\newcommand{\dr}{d\mathbf r}
\newcommand{\nhat}{{\color{cnorm}\hat{\mathbf n}}}
\newcommand{\khat}{{\color{cnorm}\hat{\mathbf k}}}
\newcommand{\pd}[2]{\frac{\partial #1}{\partial #2}}
\newcommand{\soft}[1]{{\color{csoft}#1}}
\newcommand{\ans}[1]{{\color{cans}#1}}
""")


def T(text, size=28, color=WHITE, weight=NORMAL, **kw):
    """Plain text in the house font."""
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def M(*tex, size=40, color=WHITE, **kw):
    """LaTeX maths (with the colour macros)."""
    return MathTex(*tex, font_size=size, color=color, tex_template=TEX, **kw)


def TX(*tex, size=30, color=WHITE, **kw):
    """LaTeX text mode (for tags with inline maths)."""
    return Tex(*tex, font_size=size, color=color, tex_template=TEX, **kw)


def answer_box(mob, buff=0.18, label=None):
    box = SurroundingRectangle(mob, color=ANSWER, buff=buff, corner_radius=0.12, stroke_width=3)
    if label is None:
        return box
    tag = T(label, size=16, color=ANSWER, weight=BOLD).next_to(box, UP, buff=0.05, aligned_edge=LEFT)
    return VGroup(box, tag)


def panel(mob, buff=0.25, color=PANEL, opacity=0.95, stroke=GREY_D):
    return SurroundingRectangle(mob, buff=buff, corner_radius=0.15, stroke_width=1,
                                stroke_color=stroke, fill_color=color, fill_opacity=opacity)


def tag(kind, text=None, size=22):
    """Small rounded label for the climbing step: tag('curl') -> 'climb with (nabla x)'."""
    col = {"grad": GRAD, "curl": CURL, "div": DIV}[kind]
    op = {"grad": r"\grad", "curl": r"\curl", "div": r"\dive"}[kind]
    word = text if text is not None else "climb with"
    g = VGroup(T(word, size=size, color=col, weight=BOLD), M(op, size=size + 8)).arrange(RIGHT, buff=0.12)
    box = SurroundingRectangle(g, color=col, buff=0.1, corner_radius=0.1, stroke_width=2,
                               fill_color=BG, fill_opacity=1)
    return VGroup(box, g)


def step_label(n, text, size=20):
    """'(2) climb' style label used in worked examples."""
    return T(f"({n}) {text}", size=size, color=SOFT)


def bullets(items, size=26, color=WHITE, buff=0.22, dot_color=SOFT):
    rows = VGroup()
    for it in items:
        txt = T(it, size=size, color=color) if isinstance(it, str) else it
        rows.add(VGroup(Dot(radius=0.045, color=dot_color), txt).arrange(RIGHT, buff=0.18))
    return rows.arrange(DOWN, aligned_edge=LEFT, buff=buff)


def red_arrow(start, end, sw=5, tip=0.22):
    return Arrow(start, end, buff=0, color=ORIENT, stroke_width=sw, max_tip_length_to_length_ratio=0.5,
                 tip_length=tip)


def arrow_on_curve(curve, alpha, color=ORIENT, size=0.22, reverse=False):
    """A small arrow-head sitting on `curve` at proportion alpha, pointing along it."""
    p = curve.point_from_proportion(alpha)
    q = curve.point_from_proportion(min(alpha + 0.01, 1) if not reverse else max(alpha - 0.01, 0))
    d = q - p
    ang = np.arctan2(d[1], d[0])
    tri = Triangle(fill_color=color, fill_opacity=1, stroke_width=0).scale(size / 2)
    tri.rotate(ang - PI / 2).move_to(p)
    return tri


# --------------------------------------------------------------------------------------------
# Icons for the chain  Points -> Paths -> Patches -> Potatoes
# --------------------------------------------------------------------------------------------
def icon_points(s=1.0):
    a, b = Dot([-0.45, -0.25, 0], radius=0.09), Dot([0.45, 0.3, 0], radius=0.09)
    la = M("A", size=24).next_to(a, DOWN, buff=0.08)
    lb = M("B", size=24).next_to(b, UP, buff=0.08)
    return VGroup(a, b, la, lb).scale(s)


def icon_path(s=1.0):
    c = VMobject(stroke_color=WHITE, stroke_width=4).set_points_smoothly(
        [np.array(p) for p in [[-0.6, -0.3, 0], [-0.2, 0.35, 0], [0.2, -0.15, 0], [0.6, 0.35, 0]]])
    return VGroup(c, arrow_on_curve(c, 0.55, color=ORIENT, size=0.2)).scale(s)


def icon_patch(s=1.0):
    pts = [np.array(p) for p in [[-0.65, -0.2, 0], [-0.1, -0.45, 0], [0.6, -0.25, 0], [0.55, 0.3, 0],
                                  [0.0, 0.5, 0], [-0.55, 0.35, 0]]]
    blob = VMobject().set_points_smoothly(pts + [pts[0]])
    blob.set_fill(SURF, 0.9).set_stroke(ORIENT, 3)
    n = Arrow(ORIGIN, 0.55 * UP, buff=0, color=NORMC, stroke_width=4, max_tip_length_to_length_ratio=0.35)
    return VGroup(blob, n, arrow_on_curve(blob, 0.2, size=0.18)).scale(s)


def icon_potato(s=1.0):
    pts = [np.array(p) for p in [[-0.7, 0.0, 0], [-0.45, 0.42, 0], [0.1, 0.5, 0], [0.65, 0.25, 0],
                                  [0.62, -0.3, 0], [0.05, -0.48, 0], [-0.5, -0.38, 0]]]
    blob = VMobject().set_points_smoothly(pts + [pts[0]])
    blob.set_fill(POTATO, 1).set_stroke("#e0c08a", 2)
    eyes = VGroup(*[Dot(p, radius=0.03, color="#6b5230") for p in ([-0.25, 0.12, 0], [0.25, -0.1, 0],
                                                                    [0.05, 0.25, 0])])
    outs = VGroup(*[Arrow(0.6 * np.array([np.cos(a), np.sin(a) * 0.75, 0]),
                          0.95 * np.array([np.cos(a), np.sin(a) * 0.75, 0]), buff=0, color=NORMC,
                          stroke_width=3, max_tip_length_to_length_ratio=0.45) for a in (0.4, 1.9, 3.5, 5.0)])
    return VGroup(blob, eyes, outs).scale(s)


def make_chain(width=12.0, icon_scale=1.0, word_size=30, show_theorems=False, theorem_size=18):
    """Points --Grad--> Paths --Curl--> Patches --Div--> Potatoes.
    Returns a VGroup with attributes .icons .words .arrows .letters .thms for animating."""
    icons = [icon_points(icon_scale), icon_path(icon_scale), icon_patch(icon_scale), icon_potato(icon_scale)]
    words = ["Points", "Paths", "Patches", "Potatoes"]
    xs = np.linspace(-width / 2, width / 2, 4)
    g = VGroup()
    g.icons, g.words, g.arrows, g.letters, g.thms = VGroup(), VGroup(), VGroup(), VGroup(), VGroup()
    for x, ic, w in zip(xs, icons, words):
        ic.move_to([x, 0.35, 0])
        wt = T(w, size=word_size, weight=BOLD).next_to(ic, DOWN, buff=0.25)
        wt.set_x(x)
        g.icons.add(ic)
        g.words.add(wt)
    ymin = min(w.get_y() for w in g.words)
    for w in g.words:
        w.set_y(ymin)
    for i, (name, col, thm) in enumerate([("Grad", GRAD, "Gradient theorem"), ("Curl", CURL, "Stokes / Green"),
                                          ("Div", DIV, "Divergence theorem")]):
        x0, x1 = xs[i] + 0.95 * icon_scale, xs[i + 1] - 0.95 * icon_scale
        ar = Arrow([x0, 0.35, 0], [x1, 0.35, 0], buff=0, color=col, stroke_width=6,
                   max_tip_length_to_length_ratio=0.18)
        lab = VGroup(T(name[0], size=word_size + 4, color=col, weight=BOLD),
                     T(name[1:], size=word_size - 6, color=col)).arrange(RIGHT, buff=0.02, aligned_edge=DOWN)
        lab.next_to(ar, UP, buff=0.12)
        th = T(thm, size=theorem_size, color=col).next_to(ar, DOWN, buff=0.18)
        g.arrows.add(ar)
        g.letters.add(lab)
        g.thms.add(th)
    g.add(g.icons, g.words, g.arrows, g.letters)
    if show_theorems:
        g.add(g.thms)
    return g


def legend(size=22):
    rows = VGroup(
        VGroup(M(r"\grad", size=size + 12), T("gradient", size=size, color=GRAD)),
        VGroup(M(r"\curl", size=size + 12), T("curl", size=size, color=CURL)),
        VGroup(M(r"\dive", size=size + 12), T("divergence", size=size, color=DIV)),
        VGroup(Arrow(LEFT * 0.3, RIGHT * 0.3, buff=0, color=FIELD, stroke_width=4), T("vector field", size=size)),
        VGroup(Arrow(DOWN * 0.25, UP * 0.3, buff=0, color=NORMC, stroke_width=4),
               T("unit normal", size=size, color=NORMC)),
        VGroup(Arrow(LEFT * 0.3, RIGHT * 0.3, buff=0, color=ORIENT, stroke_width=4),
               T("boundary orientation", size=size, color=ORIENT)),
    )
    for r in rows:
        r.arrange(RIGHT, buff=0.25)
    # align the words in one column
    col = max(r[0].width for r in rows)
    for r in rows:
        r[1].next_to(r[0], RIGHT, buff=0.25 + col - r[0].width)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
    return rows


# --------------------------------------------------------------------------------------------
# Tiny 3D: a fixed oblique projection, painter's algorithm.  Keeps every scene a plain 2D Scene.
# --------------------------------------------------------------------------------------------
class View:
    """Projects 3D points onto the screen.  azim/elev in degrees: azim measured from +x toward +y of
    the camera direction, so azim ~ 25, elev ~ 20 gives the textbook picture (x toward the viewer, left)."""

    def __init__(self, azim=25, elev=20, scale=1.6, origin=ORIGIN, light=(0.4, 0.3, 1.0)):
        self.scale = scale
        self.origin = np.array(origin, dtype=float)
        self.set_angles(azim, elev)
        L = np.array(light, dtype=float)
        self.light = L / np.linalg.norm(L)

    def set_angles(self, azim, elev):
        a, e = np.radians(azim), np.radians(elev)
        self.d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        self.rgt = np.array([-np.sin(a), np.cos(a), 0.0])
        self.up = np.cross(self.d, self.rgt)
        self.azim, self.elev = azim, elev

    def p(self, x, y=None, z=None):
        P = np.array(x, dtype=float) if y is None else np.array([x, y, z], dtype=float)
        return self.origin + self.scale * np.array([P @ self.rgt, P @ self.up, 0.0])

    def depth(self, P):
        return np.asarray(P, dtype=float) @ self.d

    # ---- primitives --------------------------------------------------------------------------
    def line(self, a, b, color=WHITE, sw=3, **kw):
        return Line(self.p(a), self.p(b), color=color, stroke_width=sw, **kw)

    def arrow(self, start, vec, color=FIELD, sw=4, tip=0.2, ratio=0.35):
        s = np.array(start, dtype=float)
        return Arrow(self.p(s), self.p(s + np.array(vec, dtype=float)), buff=0, color=color, stroke_width=sw,
                     tip_length=tip, max_tip_length_to_length_ratio=ratio, max_stroke_width_to_length_ratio=20)

    def curve(self, f, t0, t1, n=120, color=WHITE, sw=4, smooth=True):
        pts = [self.p(f(t)) for t in np.linspace(t0, t1, n)]
        m = VMobject(stroke_color=color, stroke_width=sw)
        m.set_points_smoothly(pts) if smooth else m.set_points_as_corners(pts)
        return m

    def axes(self, lx=2.2, ly=2.2, lz=2.0, neg=0.0, color=GREY_B, size=26, labels=True):
        g = VGroup()
        for v, L, name in ((np.array([1, 0, 0]), lx, "x"), (np.array([0, 1, 0]), ly, "y"),
                           (np.array([0, 0, 1]), lz, "z")):
            ar = Arrow(self.p(-neg * v), self.p(L * v), buff=0, color=color, stroke_width=2.5,
                       tip_length=0.16, max_tip_length_to_length_ratio=0.1)
            g.add(ar)
            if labels:
                g.add(M(name, size=size, color=color).move_to(self.p((L + 0.22) * v)))
        return g

    def surface(self, f, u_range, v_range, res=(24, 12), color=SURF, back=None, opacity=0.85,
                stroke=None, sw=0.6, shade=True, extra=None):
        """Parametric surface as sorted polygons.  `extra` = list of (depth, mobject) to interleave."""
        u0, u1 = u_range
        v0, v1 = v_range
        nu, nv = res
        us, vs = np.linspace(u0, u1, nu + 1), np.linspace(v0, v1, nv + 1)
        P = np.array([[f(u, v) for v in vs] for u in us], dtype=float)
        col = ManimColor(color)
        bcol = ManimColor(back) if back is not None else interpolate_color(col, ManimColor(BLACK), 0.35)
        scol = ManimColor(stroke) if stroke is not None else interpolate_color(col, ManimColor(WHITE), 0.25)
        items = []
        for i in range(nu):
            for j in range(nv):
                q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]
                c = sum(q) / 4
                n = np.cross(q[1] - q[0], q[3] - q[0])
                if np.linalg.norm(n) < 1e-12:
                    n = np.cross(q[2] - q[1], q[3] - q[1]) if np.linalg.norm(q[2] - q[1]) > 1e-12 else np.array([0, 0, 1.0])
                nn = n / (np.linalg.norm(n) + 1e-12)
                front = nn @ self.d >= 0
                base = col if front else bcol
                if shade:
                    k = 0.55 + 0.45 * abs(nn @ self.light)
                    fc = interpolate_color(ManimColor(BLACK), base, k)
                else:
                    fc = base
                poly = Polygon(*[self.p(x) for x in q], fill_color=fc, fill_opacity=opacity,
                               stroke_color=scol, stroke_width=sw, stroke_opacity=0.5)
                items.append((self.depth(c), poly))
        if extra:
            items += list(extra)
        items.sort(key=lambda it: it[0])
        return VGroup(*[m for _, m in items])


def box_faces(V, x0, x1, y0, y1, z0, z1, color=SURF, opacity=0.35, highlight=None, hcolor=NORMC):
    """Six faces of a box as sorted polygons; highlight = list of face names to tint."""
    P = lambda x, y, z: np.array([x, y, z], dtype=float)
    faces = {
        "x0": [P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)],
        "x1": [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)],
        "y0": [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)],
        "y1": [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)],
        "z0": [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)],
        "z1": [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)],
    }
    items = []
    for name, q in faces.items():
        c = sum(q) / 4
        col = hcolor if highlight and name in highlight else color
        op = 0.45 if highlight and name in highlight else opacity
        poly = Polygon(*[V.p(p) for p in q], fill_color=col, fill_opacity=op, stroke_color=GREY_A, stroke_width=1.5)
        items.append((V.depth(c), poly))
    items.sort(key=lambda it: it[0])
    return VGroup(*[m for _, m in items])


def wcc_card(what, closed, cheaper, pos):
    wcc = VGroup(
        VGroup(T("What?", size=22, color=ANSWER, weight=BOLD), T(what, size=22)).arrange(RIGHT, buff=0.15),
        VGroup(T("Closed?", size=22, color=ANSWER, weight=BOLD), T(closed, size=22)).arrange(RIGHT, buff=0.15),
        VGroup(T("Cheaper?", size=22, color=ANSWER, weight=BOLD), T(cheaper, size=22)).arrange(RIGHT, buff=0.15),
    ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    wp = panel(wcc, buff=0.15)
    g = VGroup(wp, wcc).move_to(pos)
    if g.get_right()[0] > 6.95:
        g.shift((g.get_right()[0] - 6.9) * LEFT)
    return g


# --------------------------------------------------------------------------------------------
# Paddle wheel (curl meter)
# --------------------------------------------------------------------------------------------
def paddle(r=0.32, color=WHITE):
    ring = Circle(radius=r * 0.35, color=color, stroke_width=2)
    blades = VGroup(*[Line(ORIGIN, r * np.array([np.cos(a), np.sin(a), 0]), color=color, stroke_width=3)
                      for a in np.arange(4) * PI / 2])
    marker = Dot(r * RIGHT, radius=0.05, color=CURL)
    return VGroup(blades, ring, marker)


# --------------------------------------------------------------------------------------------
# A lesson scene with captions, chapter cards and a derivation board
# --------------------------------------------------------------------------------------------
class LessonScene(Scene):
    WRAP = 86
    CHAPTER = None   # (number, title)

    def setup(self):
        self.cap = None
        self.header = None
        self._deadline = 0.0

    # ---- captions ---------------------------------------------------------------------------
    def now(self):
        return self.renderer.time

    def catch_up(self):
        rem = self._deadline - self.now()
        if rem > 0.05:
            self.wait(rem)

    def say(self, text, wait=None, rt=0.45, extra=0.0):
        """Show one caption sentence.  Blocks for the reading time unless wait=0 (then the next say()
        or catch_up() waits for it).  About 3 s minimum, longer for longer sentences."""
        self.catch_up()
        lines = "\n".join(textwrap.fill(p, self.WRAP) for p in text.split("\n"))
        t = T(lines, size=25, color=CAPTION, line_spacing=0.85)
        if t.width > 13.4:
            t.scale_to_fit_width(13.4)
        t.to_edge(DOWN, buff=0.22)
        bg = BackgroundRectangle(t, color=BG, fill_opacity=0.9, buff=0.12)
        g = VGroup(bg, t).set_z_index(50)
        anims = [FadeIn(g, shift=0.1 * UP)]
        if self.cap is not None:
            anims.append(FadeOut(self.cap))
        t0 = self.now()
        self.play(*anims, run_time=rt)
        self.cap = g
        words = len(text.split())
        need = max(3.0, 0.9 + 0.245 * words) + extra
        self._deadline = t0 + need
        if wait is None:
            self.catch_up()
        elif wait > 0:
            self.wait(wait)

    def unsay(self):
        self.catch_up()
        if self.cap is not None:
            self.play(FadeOut(self.cap), run_time=0.35)
            self.cap = None

    # ---- chapter card -----------------------------------------------------------------------
    def chapter(self, num, title, subtitle=None, highlight=None):
        """Big chapter card.  highlight = index of the chain arrow (0 grad, 1 curl, 2 div) to show."""
        n = T(f"Chapter {num}", size=30, color=SOFT)
        t = T(title, size=54, weight=BOLD)
        g = VGroup(n, t).arrange(DOWN, buff=0.25)
        if subtitle:
            g.add(T(subtitle, size=26, color=SOFT))
            g[2].next_to(t, DOWN, buff=0.3)
        g.move_to(UP * 1.2)
        anims = [FadeIn(n, shift=0.2 * DOWN), Write(t, run_time=1.2)]
        chain = None
        if highlight is not None:
            chain = make_chain(width=10.5, icon_scale=0.75, word_size=24).move_to(DOWN * 1.6)
            for i, a in enumerate(chain.arrows):
                if i not in (highlight if isinstance(highlight, (list, tuple)) else [highlight]):
                    a.set_opacity(0.18)
                    chain.letters[i].set_opacity(0.18)
            anims.append(FadeIn(chain))
        self.play(*anims, run_time=1.3)
        if subtitle:
            self.play(FadeIn(g[2]), run_time=0.5)
        if chain is not None:
            idx = highlight if isinstance(highlight, (list, tuple)) else [highlight]
            self.play(*[Indicate(chain.arrows[i], scale_factor=1.15, color=None) for i in idx], run_time=1.0)
        self.wait(1.8)
        small = T(f"{num}   {title}", size=20, color=SOFT).to_corner(UL, buff=0.25)
        out = [FadeOut(g, shift=0.3 * UP), FadeIn(small)]
        if chain is not None:
            out.append(FadeOut(chain))
        self.play(*out, run_time=0.7)
        self.header = small

    def subhead(self, text):
        """Change the small header text (top-left) to 'N  title  ·  text'."""
        if self.header is None:
            return
        base = self.header.text.split("  ·  ")[0] if hasattr(self.header, "text") else ""
        new = T(f"{self.CHAPTER[0]}   {self.CHAPTER[1]}   ·   {text}", size=20, color=SOFT).to_corner(UL, buff=0.25)
        self.play(FadeOut(self.header), FadeIn(new), run_time=0.4)
        self.header = new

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
        self.wait(0.4)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.8)
        self.wait(0.2)


class Board:
    """A column of derivation lines.  board.add(mob) writes the line under the previous one; when the
    column is full, the oldest lines fade out and the rest slide up (each line has been on screen for at
    least one caption, i.e. >= 3 s, before it can leave)."""

    def __init__(self, scene, left=-6.6, top=2.9, bottom=-2.72, buff=0.28):
        self.s, self.left, self.top, self.bottom, self.buff = scene, left, top, bottom, buff
        self.lines = []

    def _place(self, mob, after):
        if after is None:
            mob.move_to([0, self.top, 0], aligned_edge=UP)
        else:
            mob.next_to(after, DOWN, buff=self.buff)
        mob.set_x(self.left, direction=LEFT)

    def add(self, mob, anim=Write, rt=1.2, indent=0.0, **kw):
        self._place(mob, self.lines[-1] if self.lines else None)
        mob.shift(indent * RIGHT)
        overflow = mob.get_bottom()[1] - self.bottom
        if overflow < 0:
            need = -overflow
            drop = []
            for ln in self.lines:
                if ln.get_top()[1] + need > self.top + 0.05:
                    drop.append(ln)
            keep = [ln for ln in self.lines if ln not in drop]
            self.s.play(*[FadeOut(d) for d in drop], *[ln.animate.shift(need * UP) for ln in keep],
                        run_time=0.7)
            self.lines = keep
            mob.shift(need * UP)
        self.s.play(anim(mob, **kw), run_time=rt)
        self.lines.append(mob)
        return mob

    def clear(self, rt=0.6):
        if self.lines:
            self.s.play(*[FadeOut(l) for l in self.lines], run_time=rt)
        self.lines = []
