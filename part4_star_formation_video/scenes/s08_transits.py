from common import *

SS = [  # name, mass (Earth masses), radius (Earth radii), colour
    ("Mercury", 0.055, 0.383, "#b0a090"), ("Venus", 0.815, 0.949, "#e8c890"), ("Earth", 1.0, 1.0, PLANET),
    ("Mars", 0.107, 0.532, "#d06040"), ("Jupiter", 317.8, 11.21, "#e0b070"), ("Saturn", 95.2, 9.45, "#e8d8a0"),
    ("Uranus", 14.5, 4.01, "#9fe0e0"), ("Neptune", 17.1, 3.88, "#6080ff"),
]


def overlap_fraction(d, k):
    """Fraction of a uniform stellar disk (radius 1) hidden by a planet disk of radius k at centre distance d."""
    d = abs(d)
    if d >= 1 + k:
        return 0.0
    if d <= 1 - k:
        return k * k
    k0 = np.arccos(np.clip((k * k + d * d - 1) / (2 * k * d), -1, 1))
    k1 = np.arccos(np.clip((1 - k * k + d * d) / (2 * d), -1, 1))
    area = k * k * k0 + k1 - 0.5 * np.sqrt(max(4 * d * d - (1 + d * d - k * k) ** 2, 0))
    return area / np.pi


def rho_line(rho):
    """radius (Earth radii) vs mass (Earth masses) at constant bulk density rho (g/cc)."""
    return lambda m: (3 * m * MEARTH_CGS / (4 * np.pi * rho)) ** (1 / 3) / REARTH_CGS


class S08_Transits(LessonScene):
    def construct(self):
        self.section(7, "Transits")
        self.lightcurve()
        self.depths()
        self.probability()
        self.transit_duration()
        self.density()
        self.end_scene()

    def lightcurve(self):
        Rs = 1.5
        C = np.array([-3.6, 0.7, 0])
        star = VGroup(*[Circle(radius=Rs * (1 - 0.12 * j), stroke_width=0, fill_color=temp_color(5800 - 250 * j),
                               fill_opacity=1) for j in (0,)])
        k = ValueTracker(0.103)       # Jupiter / Sun
        x = ValueTracker(-2.0)
        pl = always_redraw(lambda: Circle(radius=Rs * k.get_value(), fill_color=BLACK, fill_opacity=1, stroke_width=0)
                           .move_to(C + np.array([Rs * x.get_value(), -0.25 * Rs, 0])))
        ax = Axes(x_range=[-2, 2, 1], y_range=[0.985, 1.003, 0.005], x_length=5.6, y_length=2.8, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([3.3, 0.6, 0])
        yl = VGroup(*[T(t, size=15, color=SOFT).next_to(ax.c2p(-2, v), LEFT, buff=0.1) for v, t in ((1.0, "100%"), (0.99, "99%"))])
        ttl = T("brightness of the star", size=17, color=SOFT).next_to(ax, UP, buff=0.1)
        tl = T("time →", size=15, color=SOFT).next_to(ax, DOWN, buff=0.1).align_to(ax, RIGHT)

        def lc():
            xx = np.linspace(-2, x.get_value(), 220)
            kk = k.get_value()
            b = 0.25
            pts = [ax.c2p(v, 1 - overlap_fraction(np.hypot(v, b), kk)) for v in xx]
            return VMobject(stroke_color=ACCENT, stroke_width=3).set_points_as_corners(pts) if len(pts) > 1 else VMobject()

        curve = always_redraw(lc)
        self.play(FadeIn(star), FadeIn(pl), Create(ax), FadeIn(yl), FadeIn(ttl), FadeIn(tl))
        self.add(curve)
        self.say("If the orbit happens to be nearly edge-on, the planet passes in front of its star once per orbit and "
                 "blocks a little of its light. Here a Jupiter-size planet crosses a Sun-like star; the light curve is "
                 "computed from the exact area of the overlapping disks.", wait=0)
        self.play(x.animate.set_value(2.0), run_time=7, rate_func=linear)
        self.catch_up()
        eq = M(r"\frac{\Delta F}{F}=\left(\frac{R_p}{R_*}\right)^2", size=40, color=KEY).move_to([-3.6, -1.6, 0])
        self.play(Write(eq))
        self.say("The fractional dip is just the ratio of the areas: ΔF/F = (R_p/R*)². Jupiter is about a tenth of the Sun's "
                 "radius, so it blocks about 1%.")
        self.lc_objects = VGroup(star, ax, yl, ttl, tl, eq)
        self.curve, self.pl = curve, pl
        self.clear_stage()

    def depths(self):
        h = T("Depth: Jupiter vs Earth", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        rng = np.random.default_rng(1)
        dJ = (RJUP_CGS / RSUN_CGS) ** 2
        dE = (REARTH_CGS / RSUN_CGS) ** 2
        panels = []
        specs = [("Jupiter transit", dJ, 1.6e-3, (0.984, 1.006), "#e0b070", 0.103),
                 ("Earth transit, ground-based (~1e-3 noise)", dE, 1e-3, (0.996, 1.003), PLANET, 0.0092),
                 ("Earth transit, from space (~2e-5 noise)", dE, 2e-5, (0.99985, 1.00005), PLANET, 0.0092)]
        for j, (title, depth, noise, yr, col, kk) in enumerate(specs):
            ax = Axes(x_range=[-1.6, 1.6, 1], y_range=[yr[0], yr[1], (yr[1] - yr[0]) / 4], x_length=3.8, y_length=2.2,
                      tips=False, axis_config={"stroke_color": GREY_B, "include_ticks": False})
            ax.move_to([-4.4 + 4.4 * j, 0.5, 0])
            ts = np.linspace(-1.6, 1.6, 160)
            model = np.array([1 - overlap_fraction(abs(t), kk) for t in ts])
            data = model + rng.normal(0, noise, len(ts))
            pts = VGroup(*[Dot(ax.c2p(t, np.clip(d, yr[0], yr[1])), radius=0.018, color=GREY_B) for t, d in zip(ts, data)])
            mline = VMobject(stroke_color=col, stroke_width=3).set_points_as_corners([ax.c2p(t, m) for t, m in zip(ts, model)])
            tt = T(title, size=16, color=col).next_to(ax, UP, buff=0.12)
            dl = T(f"depth = {depth:.2g}" if depth > 1e-3 else f"depth = {depth * 1e5:.1f} × 10⁻⁵", size=18).next_to(ax, DOWN, buff=0.15)
            panels.append(VGroup(ax, pts, mline, tt, dl))
        self.play(FadeIn(panels[0]))
        self.say(f"Jupiter: (R_J/R☉)² ≈ {dJ:.3f} ≈ 1%. Easy, even from the ground.")
        self.play(FadeIn(panels[1]))
        self.say(f"Earth: (R⊕/R☉)² ≈ {dE * 1e5:.1f} × 10⁻⁵ — less than a hundredth of a percent. With typical ground-based "
                 "precision the dip is buried in the noise.")
        self.play(FadeIn(panels[2]))
        self.say("From space, above the twinkling atmosphere, photometry can reach the required precision. That is why the "
                 "Kepler space telescope was built.")
        tag = extra_tag(text="EXTRA CONTEXT: the noise levels are illustrative", size=13).move_to([0, -1.55, 0])
        self.play(FadeIn(tag))
        self.wait(1.5)
        self.clear_stage()

    def probability(self):
        h = T("Probability: the orbit must be almost edge-on", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C = np.array([-2.5, 0.0, 0])
        a = 2.4
        Rs = 0.45                      # exaggerated, so the angle is visible
        ang = np.arcsin(Rs / a)
        star = glow_star(Rs, temp_color(5800), glow=1.2).move_to(C)
        orbit = Ellipse(width=2 * a, height=0.35, stroke_color=GREY_B).move_to(C)
        pl = Dot(C + RIGHT * a, radius=0.08, color=PLANET)
        wedge = VGroup(*[Polygon(C + s * RIGHT * a, C + s * RIGHT * a + 3.8 * s * np.array([np.cos(ang), np.sin(ang), 0]),
                                 C + s * RIGHT * a + 3.8 * s * np.array([np.cos(ang), -np.sin(ang), 0]),
                                 stroke_width=0, fill_color=ACCENT, fill_opacity=0.25) for s in (1, -1)])
        # shadow band: planet's shadow sweeps a band of half-angle R*/a
        band = VGroup(Line(C, C + 6.4 * np.array([np.cos(ang), np.sin(ang), 0]), color=ACCENT, stroke_width=1.5),
                      Line(C, C + 6.4 * np.array([np.cos(ang), -np.sin(ang), 0]), color=ACCENT, stroke_width=1.5))
        arc = Arc(radius=1.3, start_angle=-ang, angle=2 * ang, color=ACCENT).move_arc_center_to(C)
        al = M(r"\approx\frac{2R_*}{a}", size=28, color=ACCENT).move_to(C + RIGHT * 1.75 + UP * 0.05)
        self.play(FadeIn(star), Create(orbit), FadeIn(pl))
        self.play(Create(band), Create(arc), FadeIn(al))
        obs1 = T("observers in this thin band see transits", size=18, color=ACCENT).move_to(C + RIGHT * 4.6 + UP * 0.9)
        obs2 = T("everyone else: no transit", size=18, color=SOFT).move_to(C + RIGHT * 4.6 + UP * 2.2)
        self.play(FadeIn(obs1), FadeIn(obs2))
        self.say("The planet's shadow sweeps out a band on the sky of total angular width ~2R*/a. Only observers inside that "
                 "band ever see a transit. For randomly oriented orbits, the probability is about R*/a.")
        eq = M(r"\mathcal P_{\rm tr}\approx\frac{R_*}{a}", size=40, color=KEY).move_to([4.0, -0.75, 0])
        num = T(f"Earth: R☉/AU ≈ {100 * RSUN_CGS / AU_CGS:.2f}%   ·   Jupiter: {100 * RSUN_CGS / (5.2 * AU_CGS):.2f}%",
                size=19).next_to(eq, DOWN, buff=0.25)
        self.play(Write(eq), FadeIn(num))
        tag = extra_tag(text="EXTRA CONTEXT: Kepler monitored ~150 000 stars", size=13).next_to(num, DOWN, buff=0.15)
        self.play(FadeIn(tag))
        self.say("For an Earth-like orbit that is about 0.5%: one in two hundred Sun–Earth pairs is aligned. Transit surveys "
                 "must monitor many thousands of stars at once (Kepler watched ~150 000).", extra=1)
        self.clear_stage()

    def transit_duration(self):
        h = T("Duration of a transit", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C = np.array([-3.2, 0.4, 0])
        star = Circle(radius=1.4, fill_color=temp_color(5800), fill_opacity=1, stroke_width=0).move_to(C)
        chord = DoubleArrow(C + LEFT * 1.4 + DOWN * 1.8, C + RIGHT * 1.4 + DOWN * 1.8, buff=0, color=ACCENT, stroke_width=3,
                            tip_length=0.15)
        cl = M(r"\approx2R_*", size=28, color=ACCENT).next_to(chord, DOWN, buff=0.1)
        pl = Dot(C + LEFT * 1.9, radius=0.12, color=BLACK).set_stroke(GREY_B, 1)
        v = Arrow(C + LEFT * 1.9 + UP * 0.35, C + LEFT * 0.9 + UP * 0.35, buff=0, color=WHITE, stroke_width=3)
        vl = M(r"v=\frac{2\pi a}{P}", size=28).next_to(v, LEFT, buff=0.1)
        self.play(FadeIn(star), FadeIn(pl), GrowArrow(v), FadeIn(vl), GrowArrow(chord), FadeIn(cl))
        self.play(pl.animate.move_to(C + RIGHT * 1.9), run_time=3, rate_func=linear)
        eqs = VGroup(M(r"t_T\approx\frac{2R_*}{2\pi a/P}", size=36),
                     M(r"t_T\approx\frac{P}{\pi}\,\frac{R_*}{a}", size=40, color=KEY)).arrange(DOWN, buff=0.8).move_to([3.2, 1.0, 0])
        self.play(Write(eqs[0]))
        self.say("The planet crosses a chord of about 2R* (for a central transit) at its orbital speed 2πa/P.")
        self.play(Write(eqs[1]))
        kb = key_box(VGroup(eqs[1]), "KEY RESULTS  (8): depth · probability · duration")
        self.play(Create(kb))
        tE = YR_S / np.pi * RSUN_CGS / AU_CGS / 3600
        tJ = 11.86 * YR_S / np.pi * RSUN_CGS / (5.2 * AU_CGS) / 3600
        num = T(f"Earth: {tE:.0f} h once a year   ·   Jupiter: {tJ:.0f} h once every 12 years", size=19).move_to([3.2, -1.1, 0])
        self.play(FadeIn(num))
        self.say(f"Earth: about {tE:.0f} hours, once a year. Together with the depth and the probability, these are the three "
                 "transit results of equation (8).")
        self.clear_stage()

    def density(self):
        h = T("Transit + RV = bulk density", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        steps = VGroup(T("transit →  R_p   and   i ≈ 90° (sin i ≈ 1)", size=20),
                       T("RV →  m_p sin i  =  m_p  (the true mass)", size=20),
                       M(r"\bar\rho_p=\frac{m_p}{\frac43\pi R_p^3}", size=38, color=KEY)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        steps[2].shift(DOWN * 0.35)
        steps.move_to([-4.3, 1.1, 0])
        for s_ in steps[:2]:
            self.play(FadeIn(s_, shift=0.2 * RIGHT))
        self.play(Write(steps[2]))
        kb = key_box(steps[2], "KEY RESULT  (9)")
        self.play(Create(kb))
        self.say("The two methods complement each other. A transit tells us the planet's radius and that the orbit is "
                 "edge-on, so sin i ≈ 1 and the RV minimum mass becomes the TRUE mass. Mass over volume: the bulk "
                 "density, equation (9).", extra=1)
        lp = LogPlot((0.03, 1000), (0.3, 20), width=6.0, height=4.0, x_label="mass (Earth masses)",
                     y_label="radius (Earth radii)", x_ticks=[0.1, 1, 10, 100, 1000], y_ticks=[0.3, 1, 3, 10],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT), tick_fmt_y=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([2.9, 0.1, 0])
        self.play(Create(lp))
        for rho, col, lab in ((5.5, "#c0a080", "5.5 g/cm³ (rock + iron)"), (1.0, "#9fbfff", "1 g/cm³ (gas giant)")):
            c = DashedVMobject(lp.plot(rho_line(rho), (0.03, 1000), color=col, stroke_width=2), num_dashes=50)
            t = T(lab, size=15, color=col).move_to(lp.c2p(0.3 if rho > 2 else 3, rho_line(rho)(0.3 if rho > 2 else 3)) + UP * 0.3)
            t.rotate(0.27)
            self.play(Create(c), FadeIn(t), run_time=0.8)
        dots = VGroup()
        for name, m, r, col in SS:
            rho = m * MEARTH_CGS / (4 / 3 * np.pi * (r * REARTH_CGS) ** 3)
            d = Dot(lp.c2p(m, r), radius=0.08, color=col)
            lab = T(f"{name} {rho:.1f}", size=14, color=col).next_to(d, DR if name in ("Saturn", "Earth") else UL, buff=0.04)
            dots.add(VGroup(d, lab))
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.12), run_time=2)
        self.say("The density distinguishes rocky planets (~5 g/cm³, like Earth) from gas giants (~1 g/cm³, like Jupiter; "
                 "Saturn would float in water at 0.7). Here are the Solar System planets, with their densities in g/cm³.",
                 extra=1)
