from common import *
import os

KPC = 1e3 * PC_CGS


def theta_E(M_sun, DL_kpc, DS_kpc):
    """Eq. (11), radians."""
    DLS = (DS_kpc - DL_kpc) * KPC
    return np.sqrt(4 * G_CGS * M_sun * MSUN_CGS / C_CGS ** 2 * DLS / (DL_kpc * KPC * DS_kpc * KPC))


def A_point(u):
    """Eq. (12)."""
    return (u ** 2 + 2) / (u * np.sqrt(u ** 2 + 4))


Q_PL, S_PL = 3e-3, 1.2              # planet/star mass ratio and separation (units of theta_E)
TRACK_P = np.array([S_PL - 1 / S_PL, 0.0])   # planetary caustic position
PHI = np.radians(35)
TRACK_D = np.array([np.cos(PHI), np.sin(PHI)])


def binary_deflect(X, Y):
    m1, m2 = 1 / (1 + Q_PL), Q_PL / (1 + Q_PL)
    z1, z2 = (-m2 * S_PL, 0.0), (m1 * S_PL, 0.0)
    bx, by = X.copy(), Y.copy()
    for m, (zx, zy) in ((m1, z1), (m2, z2)):
        dx, dy = X - zx, Y - zy
        r2 = dx * dx + dy * dy + 1e-12
        bx -= m * dx / r2
        by -= m * dy / r2
    return bx, by


def lensing_products(cache="lens_cache.npz"):
    """Inverse ray shooting through a star + planet lens.
    Returns a log-magnification map of the source plane and a finite-source light curve along TRACK."""
    if os.path.exists(cache):
        d = np.load(cache)
        return d["mapimg"], d["tt"], d["A"]
    L, N = 2.2, 12000
    xs = np.linspace(-L, L, N)
    dens = (N / (2 * L)) ** 2               # rays per unit area in the image plane
    B, nb = 1.2, 480
    H = np.zeros((nb, nb))
    rho = 0.006                              # half-width of the (square) source
    tbins = np.arange(-1.6, 1.6, 0.004)
    counts = np.zeros(len(tbins) - 1)
    for i0 in range(0, N, 1000):
        X, Y = np.meshgrid(xs, xs[i0:i0 + 1000])
        bx, by = binary_deflect(X, Y)
        bx, by = bx.ravel(), by.ravel()
        h, _, _ = np.histogram2d(bx, by, bins=nb, range=[[-B, B], [-B, B]])
        H += h
        rx, ry = bx - TRACK_P[0], by - TRACK_P[1]
        along = rx * TRACK_D[0] + ry * TRACK_D[1]
        perp = -rx * TRACK_D[1] + ry * TRACK_D[0]
        sel = np.abs(perp) < rho
        c, _ = np.histogram(along[sel], tbins)
        counts += c
    mag = H / (dens * (2 * B / nb) ** 2)
    # along-track: average over a square source of side 2*rho
    w = int(round(2 * rho / 0.004))
    kern = np.ones(w) / w
    A = np.convolve(counts, kern, mode="same") / (dens * 2 * rho * 0.004)
    tt = 0.5 * (tbins[1:] + tbins[:-1])
    img = np.log10(np.clip(mag, 0.3, 300))
    np.savez_compressed(cache, mapimg=img.astype(np.float32), tt=tt, A=A)
    return img, tt, A


def inferno(v):
    """Small 'inferno-like' colormap, v in [0,1] -> RGB uint8."""
    stops = np.array([[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21],
                      [250, 193, 39], [252, 255, 164]], float)
    x = np.clip(v, 0, 1) * (len(stops) - 1)
    i = np.minimum(x.astype(int), len(stops) - 2)
    f = (x - i)[..., None]
    return (stops[i] * (1 - f) + stops[i + 1] * f).astype(np.uint8)


class S10_Microlensing(LessonScene):
    def construct(self):
        self.section(9, "Gravitational microlensing")
        self.geometry()
        self.images()
        self.lightcurve()
        self.planet()
        self.end_scene()

    def geometry(self):
        O, Lp, S = np.array([-6.0, -0.6, 0]), np.array([0.0, -0.6, 0]), np.array([5.6, -0.6, 0])
        axis = DashedLine(O, S, color=GREY_D)
        obs = VGroup(Dot(O, color=PLANET, radius=0.1), T("observer", size=17, color=PLANET).next_to(O, DOWN, buff=0.2))
        lens = VGroup(glow_star(0.14, temp_color(3800)).move_to(Lp), T("lens star, mass M", size=17).next_to(Lp, DOWN, buff=0.3))
        src = VGroup(glow_star(0.14, temp_color(6000)).move_to(S), T("source star", size=17).next_to(S, DOWN, buff=0.3))
        b = 1.5
        P = Lp + UP * b
        ray = VGroup(Line(S, P, color=PHOTON, stroke_width=3), Line(P, O, color=PHOTON, stroke_width=3))
        bl = VGroup(DoubleArrow(Lp, P, buff=0, color=ACCENT, stroke_width=2, tip_length=0.15),
                    M("b", size=28, color=ACCENT).next_to(Lp + UP * b / 2, RIGHT, buff=0.08))
        app = DashedLine(O, O + 1.9 * (P - O), color=GREY_B, stroke_width=1.5)
        img = Dot(O + 1.9 * (P - O), radius=0.06, color=PHOTON)
        imgl = T("where we see the image", size=15, color=SOFT).next_to(img, UP, buff=0.08)
        thE = Arc(radius=1.6, start_angle=0, angle=np.arctan2(b, 6.0), arc_center=O, color=ACCENT)
        thl = M(r"\theta_E", size=26, color=ACCENT).move_to(O + 1.9 * RIGHT + UP * 0.22)
        dl = VGroup(Brace(Line(O, Lp), DOWN, buff=0.75), Brace(Line(Lp, S), DOWN, buff=0.75))
        dll = VGroup(M("D_L", size=28).next_to(dl[0], DOWN, buff=0.08), M("D_{LS}", size=28).next_to(dl[1], DOWN, buff=0.08))
        self.play(Create(axis), FadeIn(obs), FadeIn(lens), FadeIn(src))
        self.say("Microlensing uses gravity itself. A foreground star (the lens, at distance D_L) passes almost exactly in "
                 "front of a background star (the source, at D_S).")
        self.play(Create(ray), FadeIn(bl), FadeIn(dl), FadeIn(dll))
        al = M(r"\alpha=\frac{4GM}{c^2b}=\frac{2r_s}{b}", size=34).move_to([2.6, 2.3, 0])
        al2 = T("(light bending, Part 3)", size=16, color=SOFT).next_to(al, DOWN, buff=0.1)
        self.play(FadeIn(al), FadeIn(al2))
        self.say("A light ray passing the lens at impact parameter b is bent by α = 4GM/(c²b), the general-relativistic "
                 "result from Part 3. Rays from the source passing above the lens bend down towards us.")
        self.play(Create(app), FadeIn(img), FadeIn(imgl), Create(thE), FadeIn(thl))
        self.say("We see the source's light arriving from the direction of the bend: displaced by an angle θ_E from the lens.")
        self.clear_stage()

        h = T("The Einstein radius", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        steps = VGroup(
            M(r"\text{at the observer: }\theta_E=\frac{b}{D_L},\qquad\text{at the source: }\frac{b}{D_{LS}}", size=32),
            M(r"\alpha=\frac{b}{D_{LS}}+\frac{b}{D_L}=b\,\frac{D_S}{D_LD_{LS}}\qquad(D_S=D_L+D_{LS})", size=32),
            M(r"\frac{4GM}{c^2b}=b\,\frac{D_S}{D_LD_{LS}},\qquad b=\theta_ED_L", size=32),
            M(r"\theta_E=\left(\frac{4GM}{c^2}\,\frac{D_{LS}}{D_LD_S}\right)^{1/2}", size=44, color=KEY),
        ).arrange(DOWN, buff=0.38).move_to([0, 0.45, 0])
        caps = ["Small angles. Seen from the observer, the ray arrives at angle b/D_L; seen from the source, it left at b/D_LS.",
                "The total deflection α is the sum of the two angles (they are the two base angles of a thin triangle).",
                "Set this equal to Einstein's deflection 4GM/(c²b), and write b = θ_E D_L."]
        for s_, c in zip(steps[:3], caps):
            self.play(Write(s_))
            self.say(c)
        self.play(FadeOut(steps[:2]), steps[2].animate.move_to([0, 1.95, 0]))
        steps[3].next_to(steps[2], DOWN, buff=0.75)
        self.play(Write(steps[3]))
        kb = key_box(steps[3], "KEY RESULT  (11)")
        self.play(Create(kb))
        self.say("Solve for θ_E: the Einstein radius, equation (11). For perfect alignment, the source appears as a ring "
                 "of this angular radius.")
        nt = note_tag("the boxed formula in the lecture notes\nis missing the square root").next_to(kb[0], DOWN, buff=0.2)
        self.play(FadeIn(nt))
        th = theta_E(0.5, 4, 8)
        num = M(r"M=0.5M_\odot,\ D_L=4,\ D_S=8\ {\rm kpc}:\ \theta_E\approx" + f"{th * 206265e3:.1f}" + r"\ {\rm mas}",
                size=30).move_to([0, -2.12, 0])
        self.play(FadeIn(num))
        self.say(f"Careful: the boxed formula in the notes is missing the square root. Numbers: a 0.5 M☉ lens halfway to "
                 f"the Galactic centre gives θ_E ≈ {th * 206265e3:.1f} milli-arcseconds — far too small to resolve. We never see "
                 "the ring; we only see the source BRIGHTEN.", extra=1)
        self.clear_stage()

    def images(self):
        h = T("Images and magnification of a point lens", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        E = 1.45
        C = np.array([-3.3, -0.15, 0])
        ring = DashedVMobject(Circle(radius=E, color=ACCENT, stroke_width=2).move_to(C), num_dashes=40)
        rl = T("Einstein ring  θ_E", size=16, color=ACCENT).next_to(ring, UP, buff=0.05)
        lens = glow_star(0.07, temp_color(3800)).move_to(C)
        u0 = ValueTracker(0.3)
        x = ValueTracker(-2.0)
        rho = 0.12
        ts = np.linspace(0, 2 * np.pi, 90)

        def scene_objs():
            bx, by = x.get_value(), u0.get_value()
            src = Circle(radius=rho * E, stroke_color=temp_color(6000), stroke_width=1.5, stroke_opacity=0.7).move_to(C + E * np.array([bx, by, 0]))
            pts = np.c_[bx + rho * np.cos(ts), by + rho * np.sin(ts)]
            u = np.hypot(pts[:, 0], pts[:, 1])
            uh = pts / u[:, None]
            plus = uh * ((u + np.sqrt(u ** 2 + 4)) / 2)[:, None]
            minus = uh * ((u - np.sqrt(u ** 2 + 4)) / 2)[:, None]
            g = VGroup(src)
            inside = np.hypot(bx, by) < rho
            for arr, op in ((plus, 0.9), (minus, 0.9)):
                g.add(Polygon(*[C + E * np.array([a, b, 0]) for a, b in arr], stroke_width=0,
                              fill_color=PHOTON, fill_opacity=op))
            if inside:
                g[-1].set_fill(BG, 1)
            return g

        objs = always_redraw(scene_objs)
        ax = Axes(x_range=[-2, 2, 1], y_range=[0, 12, 2], x_length=5.2, y_length=3.1, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": True, "tick_size": 0.04}).move_to([3.5, -0.05, 0])
        yl = VGroup(*[T(str(v), size=14, color=SOFT).next_to(ax.c2p(-2, v), LEFT, buff=0.08) for v in (1, 4, 8, 12)])
        axt = T("magnification A", size=16, color=SOFT).next_to(ax, UP, buff=0.08).align_to(ax, LEFT)
        xt = T("time  (t − t₀)/t_E", size=16, color=SOFT).next_to(ax, DOWN, buff=0.12)
        one = DashedLine(ax.c2p(-2, 1), ax.c2p(2, 1), color=GREY_D)

        def curve():
            xx = np.linspace(-2, x.get_value(), 200)
            u = np.sqrt(u0.get_value() ** 2 + xx ** 2)
            A = A_point(u)
            g = VGroup()
            if len(xx) > 1:
                g.add(VMobject(stroke_color=ACCENT, stroke_width=3).set_points_as_corners([ax.c2p(a, min(b, 12)) for a, b in zip(xx, A)]))
            u_now = np.hypot(x.get_value(), u0.get_value())
            a_txt = "A → ∞" if u_now < 0.01 else f"A = {A_point(u_now):.2f}"
            g.add(T(f"u = {u_now:.2f}   {a_txt}", size=20).move_to([3.5, -2.05, 0]))
            return g

        cv = always_redraw(curve)
        self.play(Create(ring), FadeIn(rl), FadeIn(lens), Create(ax), FadeIn(yl), FadeIn(axt), FadeIn(xt), Create(one))
        self.add(objs, lens, cv)
        eq = VGroup(M(r"A(u)=\frac{u^2+2}{u\sqrt{u^2+4}},\quad u(t)=\left[u_0^2+\left(\frac{t-t_0}{t_E}\right)^2\right]^{1/2}",
                      size=28, color=KEY)).move_to([0.6, 2.45, 0])
        self.say("Let the source drift behind the lens (sizes in units of θ_E, source enlarged for visibility). Solving the "
                 "lens equation, every point of the source has two images: one outside the Einstein ring, one inside.",
                 wait=0)
        self.play(x.animate.set_value(0.0), run_time=5, rate_func=linear)
        self.catch_up()
        self.say("The images are stretched into arcs: their total area — and so their total brightness — is larger than the "
                 "source's. Gravity magnifies.", wait=0)
        self.play(x.animate.set_value(2.0), run_time=5, rate_func=linear)
        self.catch_up()
        self.play(FadeOut(h), Write(eq))
        kb = key_box(eq, "KEY RESULT  (12)")
        self.play(Create(kb))
        self.say("The magnification depends only on u, the lens–source separation in units of θ_E, and u changes with time as "
                 "the stars move. Equation (12). u₀ is the closest approach and t_E the Einstein crossing time.", extra=1)
        self.play(x.animate.set_value(-2.0), run_time=0.01)
        self.play(u0.animate.set_value(0.0), run_time=0.8)
        self.play(x.animate.set_value(0.0), run_time=4, rate_func=linear)
        self.say("With perfect alignment (u₀ → 0), the two arcs merge into a complete Einstein ring.")
        self.play(x.animate.set_value(2.0), run_time=3, rate_func=linear)
        self.clear_stage()

    def lightcurve(self):
        h = T("Light curves: symmetric and achromatic", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        ax = Axes(x_range=[-2, 2, 1], y_range=[0, 8, 2], x_length=7.0, y_length=3.6, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": True, "tick_size": 0.04}).move_to([-1.0, 0.2, 0])
        yl = VGroup(*[T(str(v), size=15, color=SOFT).next_to(ax.c2p(-2, v), LEFT, buff=0.08) for v in (1, 2, 4, 6, 8)])
        xt = T("(t − t₀) / t_E", size=16, color=SOFT).next_to(ax, DOWN, buff=0.12)
        u0 = ValueTracker(0.5)
        s, k = slider("u₀", (0.05, 1.2), u0, width=2.6, fmt=lambda v: f"{v:.2f}")
        s.move_to([4.6, 1.6, 0])
        k.update()

        def cur():
            g = VGroup()
            for col, off in ((ACCENT, 0.0),):
                g.add(ax.plot(lambda t: min(A_point(np.sqrt(u0.get_value() ** 2 + t ** 2)), 8), x_range=[-2, 2, 0.01],
                              color=col, stroke_width=4))
            g.add(T(f"peak A = {A_point(u0.get_value()):.2f}", size=20, color=ACCENT).move_to([4.6, 0.8, 0]))
            return g

        c = always_redraw(cur)
        self.play(Create(ax), FadeIn(yl), FadeIn(xt), FadeIn(s), FadeIn(k), FadeIn(c))
        self.say("The closer the alignment, the higher the peak. The curve is symmetric in time, and it is the same at every "
                 "wavelength (gravity bends all colours equally): two fingerprints that tell microlensing apart from a "
                 "variable star.", wait=0)
        self.play(u0.animate.set_value(0.1), run_time=3)
        self.play(u0.animate.set_value(1.0), run_time=3)
        self.play(u0.animate.set_value(0.3), run_time=2)
        self.catch_up()
        th = theta_E(0.5, 4, 8)
        v = 200e5
        tE = th * 4 * KPC / v / 86400
        e = VGroup(M(r"t_E=\frac{\theta_ED_L}{v_\perp}", size=34),
                   M(r"=\frac{(3.5\times10^{-9})(4\,{\rm kpc})}{200\ {\rm km/s}}\approx" + f"{tE:.0f}" + r"\ {\rm days}", size=28)
                   ).arrange(DOWN, buff=0.2).move_to([4.4, -0.8, 0])
        self.play(FadeIn(e))
        tag = extra_tag(text="EXTRA CONTEXT: v⊥ = 200 km/s assumed", size=13).next_to(e, DOWN, buff=0.15)
        self.play(FadeIn(tag))
        self.say(f"The timescale t_E is the time for the lens to move one Einstein radius across the sky. For stars in the "
                 f"Galaxy moving at ~200 km/s, about {tE:.0f} days: events last weeks.")
        self.clear_stage()

    def planet(self):
        h = T("A planet around the lens: a short extra spike", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        img, tt, A = lensing_products()
        v = (img - np.log10(0.3)) / (np.log10(300) - np.log10(0.3))
        rgb = inferno(v ** 0.8)
        rgb = np.flipud(np.transpose(rgb, (1, 0, 2)))       # x -> columns, y -> rows (top = +y)
        im = ImageMobject(rgb).set_resampling_algorithm(RESAMPLING_ALGORITHMS["bilinear"])
        W = 4.4
        im.height = W
        Cm = np.array([-3.9, 0.15, 0])
        im.move_to(Cm)
        frame = Rectangle(width=W, height=W, stroke_color=GREY_B, stroke_width=1).move_to(Cm)
        sc = W / 2.4                                          # manim units per theta_E
        m1 = 1 / (1 + Q_PL)
        host = Dot(Cm + sc * np.array([-Q_PL / (1 + Q_PL) * S_PL, 0, 0]), radius=0.05, color=WHITE)
        pl = Dot(Cm + sc * np.array([m1 * S_PL, 0, 0]), radius=0.04, color=PLANET)
        hl = T("lens star", size=14).next_to(host, DOWN, buff=0.1)
        pll = T("planet (q = 0.003, at 1.2 θ_E)", size=14, color=PLANET).next_to(pl, DOWN, buff=0.1)
        pll.shift(LEFT * 0.4)
        p0 = TRACK_P + (-1.25) * TRACK_D
        p1 = TRACK_P + (1.25) * TRACK_D
        track = DashedLine(Cm + sc * np.array([*p0, 0]), Cm + sc * np.array([*p1, 0]), color="#7fdbca", stroke_width=2)
        mapl = T("magnification map of the source plane\n(10⁸ light rays traced through the lens)", size=15, color=SOFT,
                 line_spacing=0.8).next_to(frame, UP, buff=0.1)
        self.play(FadeIn(im), Create(frame), FadeIn(host), FadeIn(pl), FadeIn(hl), FadeIn(pll), FadeIn(mapl))
        self.say("Now give the lens star a planet. This map shows how much a source at each position would be magnified. "
                 "It was computed by tracing 10⁸ light rays through a star plus a planet 300 times lighter.", extra=1)
        cau = Circle(radius=0.22, stroke_color=WHITE, stroke_width=2).move_to(Cm + sc * np.array([*TRACK_P, 0]))
        caul = T("planet's caustic", size=14).next_to(cau, UP, buff=0.05)
        self.play(Create(cau), FadeIn(caul))
        self.say("Besides the smooth bright glow around the star, the planet creates a tiny region of very high "
                 "magnification: a caustic.")
        ax = Axes(x_range=[-1.2, 1.2, 0.5], y_range=[0, 6, 1], x_length=5.6, y_length=3.0, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([3.4, 0.6, 0])
        yl = VGroup(*[T(str(v_), size=14, color=SOFT).next_to(ax.c2p(-1.2, v_), LEFT, buff=0.08) for v_ in (1, 3, 5)])
        xt = T("time along the track →", size=15, color=SOFT).next_to(ax, DOWN, buff=0.1)
        at = T("magnification", size=15, color=SOFT).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
        tt0 = tt + TRACK_P @ TRACK_D             # time measured from the closest approach to the star
        mask = (tt0 > -1.2) & (tt0 < 1.2)
        tt0, A = tt0[mask], A[mask]
        u0 = abs(TRACK_P[0] * TRACK_D[1] - TRACK_P[1] * TRACK_D[0])
        single = ax.plot(lambda t: A_point(np.sqrt(u0 ** 2 + t ** 2)), x_range=[-1.2, 1.2, 0.01], color=GREY_B, stroke_width=2)
        single.set_stroke(opacity=0.7)
        prog = ValueTracker(-1.2)

        def run():
            t = prog.get_value()
            m = tt0 <= t
            g = VGroup()
            if m.sum() > 2:
                g.add(VMobject(stroke_color=ACCENT, stroke_width=3).set_points_as_corners(
                    [ax.c2p(a, min(b, 6)) for a, b in zip(tt0[m][::2], A[m][::2])]))
            pos = TRACK_D * (t) + (TRACK_P - (TRACK_P @ TRACK_D) * TRACK_D)
            g.add(Dot(Cm + sc * np.array([*pos, 0]), radius=0.06, color="#7fdbca"))
            return g

        r = always_redraw(run)
        self.play(Create(track), Create(ax), FadeIn(yl), FadeIn(xt), FadeIn(at))
        self.add(r)
        self.play(FadeIn(single))
        self.say("Send the source along the green track. The grey curve is what a lone star would give. Watch the planet.",
                 wait=0)
        self.play(prog.animate.set_value(1.2), run_time=9, rate_func=linear)
        self.catch_up()
        spike = Arrow(ax.c2p(0.62, 5.6), ax.c2p(0.33, 4.4), buff=0.05, color=PLANET, stroke_width=3)
        spl = T("planet: hours to days", size=16, color=PLANET).next_to(spike.get_start(), UP, buff=0.05)
        self.play(GrowArrow(spike), FadeIn(spl))
        self.say("When the source crosses the planet's caustic, the light curve shows a short extra spike — hours to days, "
                 "on top of a weeks-long event.")
        pros = VGroup(T("+ sensitive to planets at a few AU (near θ_E)", size=18, color="#7fdbca"),
                      T("+ works for very distant, faint host stars", size=18, color="#7fdbca"),
                      T("− one-off events: they never repeat", size=18, color=KEY)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        pros.move_to([3.4, -1.75, 0])
        self.play(FadeIn(pros, lag_ratio=0.3))
        self.say("The method finds planets at a few AU — where θ_E D_L ≈ 3 AU for typical lenses — around stars too "
                 "faint for other methods. But each alignment happens only once, and can never be re-observed.", extra=1)
