from common import *

BOX = (-6.7, 1.0, -2.3, 2.75)        # x0, x1, y0, y1 of the grid window (left part of the screen)


def inside(p, pad=0.0):
    return BOX[0] + pad < p[0] < BOX[1] - pad and BOX[2] + pad < p[1] < BOX[3] - pad


class S03_Hubble(LessonScene):
    def construct(self):
        self.section(3, "Hubble's law and the expanding Universe", "lecture Nov. 24 · Maoz §8.3")
        self.diagram()
        self.grid()
        self.bound()
        self.hubble_time()
        self.cluster()
        self.principle()
        self.end_scene()

    # ------------------------------------------------------------------
    def diagram(self):
        h = T("Galaxies recede, faster the farther they are", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        plot = Plot(x_range=(0, 120), y_range=(-1000, 9000), width=5.6, height=4.0,
                    xticks=((0, "0"), (40, "40"), (80, "80"), (120, "120")), yticks=((0, "0"), (4000, "4000"), (8000, "8000")),
                    xlabel="distance d (Mpc)", ylabel="recession velocity v (km/s)", tick_size=17, label_size=19)
        plot.move_to([-3.2, 0.2, 0])
        self.play(FadeIn(plot))
        rng = np.random.default_rng(9)
        d = np.sort(rng.uniform(2, 118, 40))
        v = H0_KMS * d + rng.normal(0, 300, 40)
        dots = VGroup(*[Dot(plot.c2p(a, b), radius=0.05, color="#9fc4ff") for a, b in zip(d, v)])
        self.play(LaggedStart(*[FadeIn(x, scale=2) for x in dots], lag_ratio=0.06), run_time=3)
        sim = T("simulated galaxies: v = H₀d plus random\n'peculiar' motions of ±300 km/s", size=15, color=SOFT,
                line_spacing=0.85).move_to(plot.c2p(4, 8700), aligned_edge=UL)
        self.play(FadeIn(sim))
        self.say("Measure distances with the ladder and velocities from redshifts, for many galaxies. Plot one against "
                 "the other: the points fall on a straight line through the origin.")
        H = ValueTracker(40)
        line = always_redraw(lambda: plot.plot(lambda x: H.get_value() * x, color=KEY, stroke_width=4))
        Hl = always_redraw(lambda: T(f"slope H₀ = {H.get_value():.0f} km/s/Mpc", size=22, color=KEY)
                           .move_to(plot.c2p(88, 600)))
        self.add(line, Hl)
        self.play(H.animate.set_value(95), run_time=2)
        self.play(H.animate.set_value(H0_KMS), run_time=2)
        eq = M(r"v=H_0\,d,\qquad H_0\approx70\text{--}71\ \mathrm{km\,s^{-1}\,Mpc^{-1}}", size=36, color=KEY)
        if eq.width > 6.0:
            eq.scale_to_fit_width(6.0)
        eq.move_to([3.7, 2.15, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (2)")))
        self.say("That is Hubble's law, key result (2): velocity proportional to distance. The slope, the Hubble constant, "
                 "is about 70 km/s per megaparsec: every extra megaparsec adds 70 km/s of recession speed.", extra=0.5)
        meaning = VGroup(T("units: (km/s)/Mpc = 1/time", size=20),
                         M(r"H_0=\frac{71\ \mathrm{km/s}}{3.09\times10^{19}\ \mathrm{km}}=2.3\times10^{-18}\ \mathrm{s^{-1}}", size=28)
                         ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.7, 0.6, 0])
        self.play(FadeIn(meaning))
        self.say("Notice the units: km/s per Mpc is a velocity per distance, so H₀ is really an inverse time, "
                 "2.3 × 10⁻¹⁸ per second. Keep that in mind: it will become the age of the Universe.")
        m31 = VGroup(Dot(plot.c2p(0.78, -300), radius=0.07, color=ACCENT),
                     T("Andromeda: blueshifted!", size=15, color=ACCENT).next_to(plot.c2p(0.78, -300), RIGHT, buff=0.15))
        ex = note_box("M31: −300 km/s heliocentric (≈ −110 km/s relative to the\nGalactic centre). It will merge with "
                      "the Milky Way in ~4–5 Gyr.", size=15, extra=True).move_to([3.7, -1.0, 0])
        self.play(FadeIn(m31), FadeIn(ex))
        self.say("The scatter around the line is real: galaxies also have their own 'peculiar' motions of a few hundred "
                 "km/s. For nearby galaxies that beats the Hubble flow: Andromeda is coming towards us.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def grid_mob(self, a, obs, s0=0.62, show_arrows=None, center=np.array([-2.85, 0.2, 0]), hl=None):
        """Galaxies at fixed comoving grid points (i, j); proper position = a · s0 · (i, j), drawn relative to the
        observer position obs() = (ox, oy) in grid units (may be fractional while the camera pans), which stays at
        `center`.  hl() gives the highlighted (observer) galaxy.  Velocity arrows are relative to the observer."""
        I = range(-11, 12)
        J = range(-8, 9)

        def build():
            av = a.get_value()
            ox, oy = obs()
            me = hl() if hl else (int(round(ox)), int(round(oy)))
            rad = 0.06 * min(1.0, 0.3 + av)
            g = VGroup()
            for i in I:
                for j in J:
                    p = center + av * s0 * np.array([i - ox, j - oy, 0])
                    if not inside(p, 0.08):
                        continue
                    isme = (i, j) == me
                    g.add(Dot(p, radius=1.5 * rad if isme else rad, color=ACCENT if isme else "#cfd6e4"))
            if show_arrows is not None and show_arrows.get_value() > 0.01:
                k = show_arrows.get_value()
                for i in I:
                    for j in J:
                        if (i, j) == me:
                            continue
                        p = center + av * s0 * np.array([i - ox, j - oy, 0])
                        q = p + 0.32 * k * s0 * np.array([i - ox, j - oy, 0])
                        if inside(p, 0.1) and inside(q, 0.0):
                            g.add(Arrow(p, q, buff=0, color=RED_SH, stroke_width=2.5, max_tip_length_to_length_ratio=0.3,
                                        max_stroke_width_to_length_ratio=12))
            return g
        return always_redraw(build)

    def grid(self):
        h = T("Interpretation: the grid picture", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        frame = Rectangle(width=BOX[1] - BOX[0], height=BOX[3] - BOX[2], color=GREY_D, stroke_width=1.5)
        frame.move_to([(BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, 0])
        a = ValueTracker(1.0)
        ox, oy = ValueTracker(0), ValueTracker(0)
        hl = [(0, 0)]
        arr = ValueTracker(0)
        g = self.grid_mob(a, lambda: (ox.get_value(), oy.get_value()), show_arrows=arr, hl=lambda: hl[0])
        self.play(Create(frame))
        self.add(g)
        self.say("Picture galaxies sitting at fixed points of a grid: 'spacetime'. The galaxies do not move through the "
                 "grid; the grid itself stretches, by a scale factor a that grows with time.")
        # mark galaxies x and y
        C = np.array([-2.85, 0.2, 0])
        s0 = 0.62
        brace_lines = always_redraw(lambda: VGroup(
            Line(C, C + a.get_value() * s0 * RIGHT * 1, color=GAS_COL, stroke_width=5),
            Line(C + DOWN * 0.25, C + DOWN * 0.25 + a.get_value() * s0 * RIGHT * 3, color=KEY, stroke_width=5),
            M("x", size=26, color=GAS_COL).move_to(C + a.get_value() * s0 * RIGHT * 0.5 + UP * 0.25),
            M("y", size=26, color=KEY).move_to(C + DOWN * 0.55 + a.get_value() * s0 * RIGHT * 1.5)))
        self.add(brace_lines)
        tl = always_redraw(lambda: T(f"a = {a.get_value():.2f}", size=24, color=ACCENT).move_to([3.6, 2.5, 0]))
        self.add(tl)
        self.say("Between times T₁ and T₂ let the spacing double. Watch two galaxies, one at grid distance x, one farther "
                 "away at distance y.", wait=0)
        self.play(a.animate.set_value(2.0), run_time=4, rate_func=smooth)
        self.catch_up()
        eqs = VGroup(M(r"x\to2x:\quad v_1=\frac{2x-x}{T_2-T_1}=\frac{x}{T_2-T_1}", size=30, color=GAS_COL),
                     M(r"y\to2y:\quad v_2=\frac{y}{T_2-T_1}>v_1", size=30, color=KEY),
                     M(r"\Rightarrow\ v\propto d", size=36, color=WHITE)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        eqs.move_to([4.15, 0.75, 0])
        for e in eqs:
            self.play(Write(e), run_time=1.2)
        self.say("The near galaxy moved by x in that time, the far one by y. The farther galaxy moved farther in the "
                 "same time, so it is faster, in exact proportion to its distance: Hubble's law falls out of uniform stretching.")
        self.play(FadeOut(brace_lines), a.animate.set_value(1.0), run_time=1.5)
        self.play(arr.animate.set_value(1), run_time=1)
        self.say("Draw every galaxy's velocity as seen from the yellow one: a perfect radial pattern, growing with "
                 "distance. It looks as if we are at the centre of an explosion...", wait=0)
        self.play(a.animate.set_value(1.3), run_time=4, rate_func=linear)
        self.catch_up()
        self.play(FadeOut(eqs))
        q = T("…but switch to a different galaxy:", size=22, color=ACCENT).move_to([4.0, 1.2, 0])
        self.play(FadeIn(q))
        C0 = np.array([-2.85, 0.2, 0])
        for o in [(3, 1), (-4, -2)]:
            hl[0] = o
            here = C0 + a.get_value() * 0.62 * np.array([o[0] - ox.get_value(), o[1] - oy.get_value(), 0])
            ring = Circle(radius=0.22, color=ACCENT, stroke_width=3).move_to(here)
            self.play(Create(ring), run_time=0.6)
            self.play(ox.animate.set_value(o[0]), oy.animate.set_value(o[1]),
                      ring.animate.move_to(C0), run_time=2.0)
            self.play(FadeOut(ring), a.animate.set_value(a.get_value() + 0.12), run_time=1.6, rate_func=linear)
        self.say("... and it sees exactly the same pattern, centred on itself. Every observer sees Hubble's law. "
                 "There is no centre and no edge: the Milky Way is not special.")
        bullets = VGroup(
            T("not an explosion from a point", size=21),
            T("but an expansion of space itself", size=21, color=ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([4.0, 0.0, 0])
        self.play(FadeIn(bullets))
        ana = note_box("Analogy: raisins in rising bread dough.\nEvery raisin sees all others recede,\n"
                       "faster the farther they are.", size=17).move_to([4.0, -1.35, 0])
        self.play(FadeIn(ana))
        self.say("The classic analogy is raisin bread rising in the oven: each raisin sees all the others move away, faster "
                 "the farther they are, and none of them is at the centre. (Unlike bread, the Universe need not have a crust.)")
        self.clear_stage()

    # ------------------------------------------------------------------
    def bound(self):
        h = T("Bound systems do not expand", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        frame = Rectangle(width=BOX[1] - BOX[0], height=BOX[3] - BOX[2], color=GREY_D, stroke_width=1.5)
        frame.move_to([(BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, 0])
        a = ValueTracker(1.0)
        g = self.grid_mob(a, lambda: (0, 0), s0=0.75, hl=lambda: (99, 99))
        tt = ValueTracker(0)
        C = np.array([-2.85, 0.2, 0])
        # a bound galaxy pair orbiting each other at fixed separation, and a solar system
        pair = always_redraw(lambda: VGroup(
            spiral_galaxy(R=0.42, n_knots=20, seed=1).rotate(tt.get_value()).move_to(C + 0.55 * np.array([np.cos(tt.get_value()), np.sin(tt.get_value()), 0])),
            spiral_galaxy(R=0.3, n_knots=14, seed=4).rotate(-tt.get_value()).move_to(C - 0.55 * np.array([np.cos(tt.get_value()), np.sin(tt.get_value()), 0]))))
        self.play(Create(frame))
        self.add(g, pair)
        lab = T("a bound pair keeps its size", size=17, color=ACCENT).move_to(C + DOWN * 1.25)
        self.play(FadeIn(lab))
        self.say("Does everything expand, then? No. Atoms, the Earth, the Solar System, galaxies and clusters are held "
                 "together by forces far stronger than the expansion. They keep their size while the space between them grows.", wait=0)
        self.play(a.animate.set_value(1.9), tt.animate.set_value(3 * TAU), run_time=9, rate_func=linear)
        self.catch_up()
        scale = VGroup(
            T("How strong is the expansion locally?", size=20, color=ACCENT),
            M(r"v=H_0d:\quad d=1\ \mathrm{AU}\ \Rightarrow\ v\approx10^{-8}\ \mathrm{km/s}", size=26),
            T("vs Earth's orbital speed 30 km/s", size=18, color=SOFT),
            M(r"d=1\ \mathrm{Mpc}\ \Rightarrow\ v=71\ \mathrm{km/s}", size=26),
            T("vs speeds in groups: few × 100 km/s", size=18, color=SOFT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.2, 0.5, 0])
        tag = extra_tag(13).next_to(scale, UP, aligned_edge=LEFT, buff=0.1)
        self.play(FadeIn(scale), FadeIn(tag))
        self.say("Orders of magnitude: across 1 AU, Hubble's law would give 10⁻⁸ km/s, nothing against the Earth's 30 km/s. "
                 "Only between groups and clusters, over many Mpc, does the Hubble flow take over.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def hubble_time(self):
        h = T("Running the film backwards: the Hubble time", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        frame = Rectangle(width=BOX[1] - BOX[0], height=BOX[3] - BOX[2], color=GREY_D, stroke_width=1.5)
        frame.move_to([(BOX[0] + BOX[1]) / 2, (BOX[2] + BOX[3]) / 2, 0])
        a = ValueTracker(1.0)
        g = self.grid_mob(a, lambda: (0, 0), s0=0.62)
        self.play(Create(frame))
        self.add(g)
        clock = always_redraw(lambda: T(f"time = {-(1 - a.get_value()) * 14:+.1f} Gyr" if a.get_value() < 0.999 else "time = today",
                                        size=22, color=ACCENT).move_to([-2.85, 2.45, 0]).add_background_rectangle(color=BG, opacity=0.9).set_z_index(20))
        self.add(clock)
        self.say("If every galaxy has kept its speed v, then a galaxy now at distance d left our position a time d/v ago. "
                 "Hubble's law says d/v = 1/H₀, the same for every galaxy!", wait=0)
        self.play(a.animate.set_value(0.02), run_time=6, rate_func=linear)
        self.catch_up()
        eq = VGroup(M(r"t_H=\frac{1}{H_0}=\frac{1\ \mathrm{Mpc}}{71\ \mathrm{km/s}}=\frac{3.09\times10^{19}}{71}\ \mathrm{s}", size=32, color=KEY),
                    M(r"=4.4\times10^{17}\ \mathrm{s}\approx1.4\times10^{10}\ \mathrm{yr}", size=32, color=KEY)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        eq[1].shift(RIGHT * 0.6)
        if eq.width > 5.4:
            eq.scale_to_fit_width(5.4)
        eq.move_to([4.0, 1.75, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (3)")))
        self.say("So all galaxies were on top of each other about one Hubble time ago: key result (3), t_H = 1/H₀ = "
                 "4.4 × 10¹⁷ s ≈ 14 billion years. (1 Mpc = 3.09 × 10¹⁹ km.) My calculation gives 13.8 Gyr: it matches.")
        cv = note_box("Constant speeds are an approximation: gravity slowed the expansion,\n"
                      "dark energy later sped it up (§5). With the notes' parameters the\n"
                      "true age comes out 13.4 Gyr, close to 1/H₀ by coincidence.", size=15, extra=True, width=5.4).move_to([4.0, 0.2, 0])
        self.play(FadeIn(cv))
        self.play(a.animate.set_value(1.0), run_time=2.5)
        self.say("The real expansion was not at constant speed, but the Hubble time is the right order of magnitude for "
                 "the age of the Universe. Can we check it independently?")
        self.play(FadeOut(VGroup(frame, g, clock)))
        # cosmic clocks
        ax = NumberLine(x_range=[0, 16, 2], length=6.4, include_numbers=False, color=GREY_B).move_to([-3.2, -1.3, 0])
        nums = VGroup(*[T(str(k), size=16, color=SOFT).next_to(ax.n2p(k), DOWN, buff=0.1) for k in range(0, 17, 2)])
        axl = T("age (Gyr)", size=17, color=SOFT).next_to(ax, DOWN, buff=0.4)
        items = [("globular clusters (turn-off masses)", 10, 13, ACCENT, False),
                 ("white-dwarf cooling", 8, 12, "#cfe0ff", True),
                 ("radioactive dating ²³⁵U/²³⁸U", 10, 16, "#7fd1b9", False)]
        bars = VGroup()
        for k, (nm, lo, hi, col, ex) in enumerate(items):
            y = 1.55 - 0.8 * k
            b = Rectangle(width=ax.n2p(hi)[0] - ax.n2p(lo)[0], height=0.3, stroke_width=0, fill_color=col, fill_opacity=0.8)
            b.move_to([(ax.n2p(lo)[0] + ax.n2p(hi)[0]) / 2, y, 0])
            if k == 2:
                b.set_fill(opacity=0.25)
                arrow = Arrow(ax.n2p(10) + UP * (y + 1.3), ax.n2p(15.8) + UP * (y + 1.3), buff=0, color=col, stroke_width=3)
                b = VGroup(b, arrow, T("lower limit ~10 Gyr", size=14, color=col).next_to(b, DOWN, buff=0.04))
            t = T(nm, size=17, color=col).next_to([ax.n2p(0)[0], y + 0.33, 0], RIGHT, buff=0)
            bars.add(VGroup(b, t))
        tH = DashedLine(ax.n2p(13.8) + UP * 0.1, ax.n2p(13.8) + UP * 3.3, color=KEY)
        tHl = T("1/H₀ = 13.8", size=17, color=KEY).next_to(tH, UP, buff=0.05)
        self.play(Create(ax), FadeIn(nums), FadeIn(axl))
        self.play(LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.4), run_time=2)
        self.play(Create(tH), FadeIn(tHl))
        wd = extra_tag(12).next_to(bars[1][1], RIGHT, buff=0.2)
        self.play(FadeIn(wd))
        self.say("Three independent cosmic clocks: the oldest globular clusters, 10–13 Gyr from their turn-off masses "
                 "(Part 3); the coolest white dwarfs; and radioactive uranium in old stars, at least ~10 Gyr.")
        self.say("All of them are younger than, but close to, the Hubble time. Nothing in the Universe is older than "
                 "the expansion: a remarkable consistency check.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def cluster(self):
        h = T("Example (Maoz Problem 8.2): weighing a distant cluster", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-4.2, 0.3, 0])
        rng = np.random.default_rng(21)
        cl = VGroup()
        for _ in range(45):
            r = abs(rng.normal(0, 0.55))
            th = rng.uniform(0, TAU)
            cl.add(galaxy_dot(rng.uniform(0.04, 0.09), seed=int(rng.integers(999))).move_to(C + r * np.array([np.cos(th), np.sin(th), 0])))
        circ = Circle(radius=1.35, color=ACCENT, stroke_width=2).move_to(C)
        dia = DoubleArrow(C + LEFT * 1.35 + DOWN * 1.6, C + RIGHT * 1.35 + DOWN * 1.6, buff=0, color=ACCENT, stroke_width=3)
        dl = T("0.5° on the sky", size=18, color=ACCENT).next_to(dia, DOWN, buff=0.08)
        self.play(LaggedStart(*[FadeIn(c, scale=0.3) for c in cl], lag_ratio=0.03), Create(circ), run_time=2)
        self.play(GrowFromCenter(dia), FadeIn(dl))
        steps = VGroup(
            M(r"\langle v\rangle\approx9000\ \mathrm{km/s}\ \Rightarrow\ d=\frac{v}{H_0}=\frac{9000}{70}\approx130\ \mathrm{Mpc}", size=28),
            M(r"R\approx d\times0.5^\circ=130\ \mathrm{Mpc}\times0.0087\approx1\ \mathrm{Mpc}", size=28),
            M(r"\sigma_v\sim700\ \mathrm{km/s}\ \Rightarrow\ M\sim\frac{\sigma_v^2R}{G}\sim10^{14}\,M_\odot", size=28, color=ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to([2.2, 0.7, 0])
        caps = ["The mean redshift of the cluster's galaxies gives v ≈ 9000 km/s. Hubble's law turns that into a distance: "
                "130 Mpc. This is rung 5 of the ladder in action.",
                "The cluster spans about half a degree on the sky (0.0087 rad), so at 130 Mpc it is about 1 Mpc across.",
                "The spread of the galaxies' velocities, σ_v ≈ 700 km/s, plus the virial theorem from Part 5, gives a mass "
                "of about 10¹⁴ solar masses."]
        for s_, c in zip(steps, caps):
            self.play(Write(s_), run_time=1.5)
            self.say(c)
        chk = check_box("My numbers: d = 128.6 Mpc, R = 1.1 Mpc (if 0.5° is the radius; 0.56 Mpc if\n"
                        "it is the diameter), M = σ_v²R/G = 1.3 × 10¹⁴ M☉: consistent with the notes.").move_to([2.2, -1.5, 0])
        self.play(FadeIn(chk))
        self.say("Redshift → distance → size → mass: Hubble's law lets one spectrum per galaxy do all of that.", extra=1.0)
        self.clear_stage()

    # ------------------------------------------------------------------
    def principle(self):
        h = T("The cosmological principle", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        st = T("On large scales the Universe is homogeneous and isotropic.", size=26, color=ACCENT).next_to(h, DOWN, buff=0.3)
        self.play(FadeIn(st))
        xs = [-4.4, 0, 4.4]
        rng = np.random.default_rng(2)
        R = 1.25
        panels = VGroup()
        # homogeneous but not isotropic: aligned streaks
        p1 = VGroup(*[Line(ORIGIN, RIGHT * 0.22, color="#cfd6e4", stroke_width=2.5).move_to([x, y, 0])
                      for x, y in rng.uniform(-R, R, (70, 2))])
        # isotropic (around the centre) but not homogeneous: rings
        p2 = VGroup()
        for rr in (0.3, 0.75, 1.2):
            for k in range(int(18 * rr)):
                th = TAU * k / int(18 * rr)
                p2.add(Dot([rr * np.cos(th), rr * np.sin(th), 0], radius=0.035, color="#cfd6e4"))
        p3 = VGroup(*[Dot([x, y, 0], radius=0.035, color="#cfd6e4") for x, y in rng.uniform(-R, R, (70, 2))])
        names = [("homogeneous,\nNOT isotropic", "same everywhere, but a\npreferred direction"),
                 ("isotropic (about one point),\nNOT homogeneous", "looks the same in all directions\nonly from the centre"),
                 ("homogeneous AND isotropic", "the cosmological principle:\nno special place, no special direction")]
        for k, (p, (a, b)) in enumerate(zip([p1, p2, p3], names)):
            fr = Square(2 * R + 0.3, color=GREY_D, stroke_width=1.5)
            grp = VGroup(fr, p).move_to([xs[k], 0.88, 0])
            ta = T(a, size=18, color=ACCENT if k == 2 else WHITE, line_spacing=0.8, weight=BOLD).next_to(fr, DOWN, buff=0.12)
            tb = T(b, size=15, color=SOFT, line_spacing=0.8).next_to(ta, DOWN, buff=0.08)
            panels.add(VGroup(grp, ta, tb))
        for pn in panels:
            self.play(FadeIn(pn), run_time=1.0)
        self.say("Homogeneous means the same at every place; isotropic means the same in every direction. A universe "
                 "can be one without the other. Ours, on scales of hundreds of Mpc, is both.")
        ev = T("evidence: isotropy of the CMB (to 10⁻⁵) · isotropy of distant galaxy counts · Hubble's law is the same for every observer",
               size=17, color=SOFT)
        ev.scale_to_fit_width(13).move_to([0, -2.12, 0])
        self.play(FadeIn(ev))
        self.say("The evidence: the microwave background is the same in all directions to one part in 10⁵, distant "
                 "galaxy counts are isotropic, and Hubble's law looks the same for every observer, as we just saw.")
        self.say("Isotropic about every point implies homogeneous. This principle is what lets us describe the whole "
                 "Universe with a single function of time, the scale factor. That is the job of Sections 4 and 5.", extra=0.5)
        self.clear_stage()
