from common import *

S = 0.2           # screen units per kpc for the Milky Way drawings
R0 = 8.3          # kpc
VC = 240.0        # km/s
TAU_YR = 2 * np.pi * R0 * KPC / (VC * KMS) / YR


class S02_MilkyWay(LessonScene):
    def construct(self):
        self.section(2, "Structure of the Milky Way", "lecture Nov. 17 · Maoz §7.1")
        self.edge_on()
        self.sun_orbit()
        self.star_counts()
        self.end_scene()

    # ------------------------------------------------------------------
    def edge_on(self):
        C = np.array([0, 0.35, 0])
        rng = np.random.default_rng(1)
        h = T("Edge-on, to scale", size=24, color=SOFT).move_to([4.6, 3.1, 0])
        bar = VGroup(Line(ORIGIN, RIGHT * 10 * S, color=WHITE, stroke_width=3),
                     T("10 kpc", size=18).shift(DOWN * 0.22 + RIGHT * 5 * S)).move_to([-5.2, -1.95, 0])
        # dark-matter halo (faint, much bigger than everything else)
        dm = bg(VGroup(*[Circle(radius=r, stroke_width=0, fill_color=DM_COL, fill_opacity=0.035).move_to(C)
                         for r in np.linspace(3.0, 0.6, 9)]))
        # disk: exponential in R (scale 3 kpc), thin in z (scale height 0.3 kpc)
        disk = VGroup()
        for _ in range(650):
            Rk = min(rng.exponential(3.5), 15)
            x = Rk * rng.choice([-1, 1]) * abs(np.cos(rng.uniform(0, PI / 2)))
            z = rng.laplace(0, 0.3)
            disk.add(Dot(C + S * np.array([x, z, 0]), radius=rng.uniform(0.006, 0.016), color="#cfe0ff").set_opacity(rng.uniform(0.4, 1)))
        disk_glow = VGroup(*[Ellipse(width=6.0 * f, height=0.12 * f + 0.02, stroke_width=0, fill_color="#9fc4ff",
                                     fill_opacity=0.12).move_to(C) for f in (1.0, 0.8, 0.6, 0.4)])
        bulge = VGroup(*[Ellipse(width=0.8 * f, height=0.55 * f, stroke_width=0, fill_color="#ffd9a0",
                                 fill_opacity=0.18).move_to(C) for f in (1.0, 0.8, 0.6, 0.45, 0.3)])
        sun = Dot(C + S * np.array([R0, 0, 0]), radius=0.05, color=YELLOW)
        sgr = Dot(C, radius=0.035, color=WHITE)
        self.play(FadeIn(disk_glow), LaggedStart(*[FadeIn(d) for d in disk], lag_ratio=0.001), FadeIn(h), FadeIn(bar), run_time=2)
        lab_d = VGroup(T("DISK", size=22, weight=BOLD, color="#9fc4ff"),
                       T("young & intermediate-age stars, gas, dust,\nspiral arms; nearly circular rotation", size=17,
                         line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([-4.2, 2.35, 0])
        arr_d = Arrow(lab_d.get_bottom() + DOWN * 0.05, C + S * np.array([-9, 0.5, 0]), buff=0.05, color="#9fc4ff", stroke_width=2.5)
        self.play(FadeIn(lab_d), GrowArrow(arr_d))
        self.say("The disk: young and intermediate-age stars, gas, dust and the spiral arms, all in nearly circular "
                 "rotation. It is about 15 kpc in radius but only ~0.3 kpc thick: drawn to scale here.")
        # zoom on thickness
        zoom = VGroup(T("radius 15 kpc   vs   scale height 0.3 kpc", size=20, color=ACCENT),
                      T("→ aspect ratio 1 : 50, thinner than a CD (1 : 100 is a sheet of paper)", size=17, color=SOFT)
                      ).arrange(DOWN, buff=0.08).move_to([1.6, -1.35, 0])
        self.play(FadeIn(zoom))
        self.wait(2.5)
        self.play(FadeIn(bulge), FadeIn(sgr))
        lab_b = VGroup(T("BULGE", size=22, weight=BOLD, color="#ffd9a0"),
                       T("central, older stars, random motions;\nblack hole Sgr A* at the very centre", size=17,
                         line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([1.3, 2.35, 0])
        arr_b = Arrow(lab_b.get_bottom() + DOWN * 0.05, C + UP * 0.25, buff=0.05, color="#ffd9a0", stroke_width=2.5)
        self.play(FadeIn(lab_b), GrowArrow(arr_b))
        self.say("The bulge: a central concentration of older stars on random orbits. At its very centre is a black hole "
                 "of four million solar masses, Sgr A* (Section 4).")
        self.play(FadeOut(zoom))
        # halo: globular clusters on randomly oriented orbits
        tt = ValueTracker(0)
        gcs = VGroup()
        for _ in range(36):
            a = rng.uniform(1.0, 12.0)
            n = rng.normal(size=3)
            n /= np.linalg.norm(n)
            e1 = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.95 else np.array([1.0, 0, 0])
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(n, e1)
            ph = rng.uniform(0, TAU)
            w = 1.6 / a   # flat rotation curve: Ω ∝ 1/r
            d = Dot(radius=0.04, color="#ffb36b")
            d.add_updater(lambda m, a=a, e1=e1, e2=e2, ph=ph, w=w: m.move_to(
                C + S * a * (np.cos(ph + w * tt.get_value()) * e1 + np.sin(ph + w * tt.get_value()) * e2) * np.array([1, 0, 0])
                + S * a * ((np.cos(ph + w * tt.get_value()) * e1 + np.sin(ph + w * tt.get_value()) * e2)[2]) * UP))
            gcs.add(d)
        lab_h = VGroup(T("HALO", size=22, weight=BOLD, color="#ffb36b"),
                       T("old, metal-poor stars and ~150 globular\nclusters on randomly oriented orbits", size=17,
                         line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).to_edge(RIGHT, buff=0.3).set_y(1.15)
        self.add(gcs)
        self.play(FadeIn(lab_h), FadeIn(dm), tt.animate.set_value(2), run_time=1.5, rate_func=linear)
        self.say("The halo: old, metal-poor stars and about 150 globular clusters, on orbits tilted at every angle, "
                 "unlike the orderly disk.", wait=0)
        self.play(tt.animate.set_value(12), run_time=7, rate_func=linear)
        self.catch_up()
        lab_dm = T("dark-matter halo\n(much more massive, invisible)", size=18, color=DM_COL, line_spacing=0.8).move_to([4.6, -1.0, 0])
        self.play(FadeIn(lab_dm), tt.animate.set_value(15), run_time=1.5, rate_func=linear)
        self.say("And everything is embedded in a much more massive halo of dark matter. We'll see in Section 3 how we know "
                 "it is there, even though it emits no light.", wait=0)
        self.play(tt.animate.set_value(24), run_time=6, rate_func=linear)
        self.catch_up()
        lab_s = T("Sun, R₀ = 8.3 kpc", size=18, color=YELLOW).next_to(sun, DOWN, buff=0.18).shift(RIGHT * 0.3)
        self.play(FadeIn(sun, scale=3), FadeIn(lab_s))
        ext = VGroup(extra_tag(14), T("Shapley (1918) located the centre from the globular clusters: their\n"
                                      "distribution is centred ~8 kpc away, not on the Sun.", size=17, color=SOFT,
                                      line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([-3.0, -1.2, 0])
        self.play(FadeIn(ext), tt.animate.set_value(27), run_time=1.5, rate_func=linear)
        self.say("We live in the disk, about 8.3 kpc from the centre, roughly halfway out. The halo's globular clusters "
                 "are centred on the true centre of the Galaxy, not on us.", wait=0)
        self.play(tt.animate.set_value(34), run_time=6, rate_func=linear)
        self.catch_up()
        for d in gcs:
            d.clear_updaters()
        self.clear_stage()

    # ------------------------------------------------------------------
    def sun_orbit(self):
        C = np.array([-3.4, 0.1, 0])
        Sf = 0.17   # screen units per kpc, face-on
        gal = spiral_galaxy(R=15 * Sf, pitch=13, arms=2, bar=0.25, seed=5, n_knots=120).move_to(C)
        orbit = DashedVMobject(Circle(radius=R0 * Sf, color=YELLOW, stroke_width=1.5).move_to(C), num_dashes=60)
        ang = ValueTracker(0)
        sun = always_redraw(lambda: Dot(C + R0 * Sf * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                        radius=0.07, color=YELLOW))
        vel = always_redraw(lambda: Arrow(C + R0 * Sf * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                          C + R0 * Sf * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0])
                                          + 0.75 * np.array([-np.sin(ang.get_value()), np.cos(ang.get_value()), 0]),
                                          buff=0, color=ACCENT, stroke_width=3, max_tip_length_to_length_ratio=0.25))
        self.play(FadeIn(gal, scale=0.8), run_time=1.5)
        self.play(Create(orbit), FadeIn(sun), FadeIn(vel))
        lab = T("face-on view", size=18, color=SOFT).next_to(gal, UP, buff=0.05)
        self.play(FadeIn(lab))
        eq = VGroup(
            M(r"\tau=\frac{2\pi R_0}{v_c}", size=44),
            M(r"=\frac{2\pi\times 8.3\times3.08\times10^{21}\,{\rm cm}}{2.4\times10^{7}\,{\rm cm/s}}", size=34),
            M(r"\approx6.7\times10^{15}\ {\rm s}\approx2\times10^{8}\ {\rm yr}", size=40, color=ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.3, 1.8, 0])
        self.say("The Sun orbits the centre at v_c ≈ 240 km/s, on a nearly circular orbit of radius R₀ = 8.3 kpc. "
                 "How long does one lap take?")
        self.play(Write(eq[0]))
        self.say("One lap is a distance 2πR₀ at speed v_c. Convert kpc to cm (1 kpc = 3.08 × 10²¹ cm) and km/s to cm/s...", wait=0)
        self.play(Write(eq[1]), run_time=2)
        self.catch_up()
        self.play(Write(eq[2]))
        self.say("... and one 'galactic year' is about 200 million years.")
        note = VGroup(T("Note from the notes:", size=18, color=KEY, weight=BOLD),
                      T("one page says “125 million years”;\nthe calculation gives ~2 × 10⁸ yr.", size=18, line_spacing=0.8)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).next_to(eq, DOWN, buff=0.4, aligned_edge=LEFT)
        self.play(FadeIn(note))
        self.wait(2)
        # run the clock
        tcount = always_redraw(lambda: T(f"t = {ang.get_value() / TAU * TAU_YR / 1e9:.2f} Gyr   ·   "
                                         f"{ang.get_value() / TAU:.1f} orbits", size=22, color=YELLOW).move_to([3.3, -1.2, 0]))
        self.add(tcount)
        self.play(ang.animate.set_value(TAU), run_time=4, rate_func=linear)
        ext = VGroup(extra_tag(14),
                     T("In the Sun's 4.6 Gyr it has made ~22 laps.\nThe dinosaurs died (66 Myr ago) one third of a lap ago.",
                       size=17, color=SOFT, line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([3.3, -1.95, 0])
        self.play(FadeIn(ext))
        self.say("Even at 240 km/s (Montreal to Toronto in about 2 seconds) the Galaxy is so big that the Sun has made only "
                 "~20 laps in its whole life.", wait=0)
        self.play(ang.animate.set_value(TAU * 4600e6 / TAU_YR), run_time=8, rate_func=smooth)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def star_counts(self):
        self.say("Star counts (Maoz Problem 7.1): can we learn the shape of the Galaxy just by counting stars brighter than "
                 "some flux limit? Assume stars of luminosity L, uniformly spread with number density n.")
        d = VGroup(M(r"f=\frac{L}{4\pi r^2}\ \Rightarrow\ \text{stars brighter than } f \text{ lie within } r=\Big(\frac{L}{4\pi f}\Big)^{1/2}", size=34),
                   M(r"N(>f)=\tfrac43\pi r^3 n", r"\ \propto\ f^{-3/2}", size=46, color=KEY)).arrange(DOWN, buff=0.5).move_to(UP * 1.2)
        self.play(Write(d[0]), run_time=2)
        self.say("A star is brighter than f if it is closer than r = (L/4πf)^½. So the stars we count fill a sphere of that "
                 "radius.")
        self.play(Write(d[1]))
        kb = key_box(d[1], "KEY RESULT  (1)")
        self.play(Create(kb))
        self.say("Their number is the sphere's volume times n: N ∝ r³ ∝ (f^−½)³ = f^−3/2. Halve the flux limit and you "
                 "count 2^1.5 ≈ 2.8 times more stars.")
        anyL = M(r"\text{many classes } L_i:\quad N(>f)=\sum_i \tfrac43\pi n_i\Big(\frac{L_i}{4\pi f}\Big)^{3/2}\ \propto\ f^{-3/2}", size=32, color=SOFT)
        anyL.next_to(kb, DOWN, buff=0.45)
        self.play(FadeIn(anyL))
        self.say("With a mix of luminosities, each class gives its own f^−3/2 and so does the sum. The slope does not depend "
                 "on the luminosity function, as long as it is the same everywhere.")
        self.clear_stage()

        # ---- live: growing sphere + counts plot ----------------------------
        Cv = np.array([-4.3, 0.3, 0])
        FR = 2.45                    # screen radius of the drawn star field
        sc = FR / 4.125              # screen units per model unit (field radius = 4.125 model units)
        rng = np.random.default_rng(2)
        pts = []
        while len(pts) < 520:
            p = rng.uniform(-FR, FR, 2)
            if np.hypot(*p) < FR:
                pts.append(p)
        pts = np.array(pts) / sc     # model units
        lf = ValueTracker(0.0)       # log10(f / f0); f0 = flux at r = 0.3
        mode = {"edge": None, "ext": None}
        R_EDGE, ELL = 1.6, 0.9

        def r_of(x, edge=None, ext=None):
            if ext:
                # solve (0.3/r)^2 exp(-(r-0.3)/ell) = 10^x
                lo, hi = 1e-3, 50.0
                for _ in range(60):
                    m = 0.5 * (lo + hi)
                    if (0.3 / m) ** 2 * np.exp(-(m - 0.3) / ext) > 10 ** x:
                        lo = m
                    else:
                        hi = m
                return 0.5 * (lo + hi)
            return 0.3 * 10 ** (-x / 2)

        def logN(x, edge=None, ext=None):
            r = r_of(x, edge, ext)
            if edge:
                r = min(r, edge)
            return 3 * np.log10(r / 0.3)

        dots = VGroup(*[Dot(Cv + sc * np.array([p[0], p[1], 0]), radius=0.025, color=GREY_B) for p in pts])
        frame = Circle(radius=FR, color=GREY_D, stroke_width=1).move_to(Cv)
        obs = Dot(Cv, radius=0.06, color=WHITE)
        obs_l = T("you", size=16).next_to(obs, DOWN, buff=0.05)

        def sphere():
            r = r_of(lf.get_value(), ext=mode["ext"])
            return Circle(radius=min(sc * r, FR), color=ACCENT, stroke_width=3).move_to(Cv)

        def lit():
            r = r_of(lf.get_value(), ext=mode["ext"])
            e = mode["edge"] or 99
            g = VGroup()
            for p in pts:
                rr = np.hypot(*p)
                if rr < r and rr < e:
                    g.add(Dot(Cv + sc * np.array([p[0], p[1], 0]), radius=0.032, color=YELLOW))
            return g

        sph = always_redraw(sphere)
        litd = always_redraw(lit)
        cap = T("slice through a uniform star field", size=17, color=SOFT).next_to(frame, UP, buff=0.1)
        pl = Plot((-2.2, 0.2), (-0.3, 3.6), width=5.6, height=4.1,
                  xticks=[(0, "$f_0$"), (-1, "$f_0/10$"), (-2, "$f_0/100$")],
                  yticks=[(0, "$1$"), (1, "$10$"), (2, "$10^2$"), (3, "$10^3$")],
                  xlabel="flux limit f  (fainter →, log scale)", ylabel="N(>f)  (log)").move_to([2.9, 0.45, 0])
        # flip x so fainter is to the right: we plot u = -x
        def P(x, y):
            return pl.c2p(-x - 2.0, y)

        line_u = VMobject(stroke_color=KEY, stroke_width=4).set_points_as_corners(
            [P(x, logN(x)) for x in np.linspace(0, -2.0, 50)])
        slope = M(r"\text{slope }-3/2", size=28, color=KEY).move_to(P(-1.5, 1.45))
        # Monte Carlo with a lognormal luminosity function (0.5 dex): same slope, shifted up
        Lmc = 10 ** rng.normal(0, 0.5, 60000)
        rmc = 12 * rng.random(60000) ** (1 / 3)
        fmc = Lmc * (0.3 / rmc) ** 2
        nscale = 60000 / ((12 / 0.3) ** 3)   # normalise like the analytic curve (N = 1 inside r = 0.3 for L = 1)
        mc = VGroup()
        for x in np.linspace(0, -2.0, 11):
            n = (fmc > 10 ** x).sum() / nscale
            mc.add(Dot(P(x, np.log10(n)), radius=0.05, color="#7fd1b9"))
        mcl = T("Monte Carlo, lognormal L-spread", size=16, color="#7fd1b9").move_to(P(-0.75, 3.35))
        marker = always_redraw(lambda: Dot(P(lf.get_value(), logN(lf.get_value(), mode["edge"], mode["ext"])),
                                           radius=0.08, color=ACCENT))
        trail = always_redraw(lambda: VMobject(stroke_color=ACCENT, stroke_width=4).set_points_as_corners(
            [P(x, logN(x, mode["edge"], mode["ext"])) for x in np.linspace(0, min(lf.get_value(), -0.001), 40)]))
        self.play(FadeIn(dots), Create(frame), FadeIn(obs), FadeIn(obs_l), FadeIn(cap), Create(pl))
        self.add(sph, litd, trail, marker)
        self.say("Left: you, in a uniform field of stars (a 2-D slice of it). Right: the count N(>f) as we push the flux "
                 "limit fainter. Fainter limit means a bigger sphere.", wait=0)
        self.play(lf.animate.set_value(-2.0), run_time=7, rate_func=linear)
        self.catch_up()
        self.play(Create(line_u), FadeIn(slope))
        self.play(LaggedStart(*[FadeIn(m) for m in mc], lag_ratio=0.1), FadeIn(mcl))
        self.say("A straight line of slope −3/2 on log–log axes. The green points use stars with a broad spread of "
                 "luminosities: a different height but the same slope, as predicted.")
        self.remove(trail, marker, sph, litd)
        # --- edge of the disk
        mode["edge"] = R_EDGE
        edge = DashedVMobject(Circle(radius=sc * R_EDGE, color=KEY, stroke_width=2).move_to(Cv), num_dashes=40)
        el = T("edge of the stellar\ndistribution", size=16, color=KEY, line_spacing=0.8).move_to(Cv + np.array([1.75, -1.75, 0]))
        self.play(FadeOut(VGroup(*[dots[i] for i in range(len(pts)) if np.hypot(*pts[i]) > R_EDGE])), Create(edge), FadeIn(el))
        lf.set_value(0)
        self.add(sph, litd, trail, marker)
        self.say("Now give the distribution an edge, like the edge of the disk. Watch what happens when the sphere reaches "
                 "it.", wait=0)
        self.play(lf.animate.set_value(-2.0), run_time=7, rate_func=linear)
        self.catch_up()
        self.say("Beyond the edge there is nothing new to count, so the counts flatten. The flux at which the curve bends "
                 "tells you how far away the edge is.")
        self.remove(trail, marker)
        keep_edge = VMobject(stroke_color="#ff9f9f", stroke_width=3).set_points_as_corners(
            [P(x, logN(x, R_EDGE)) for x in np.linspace(0, -2.0, 60)])
        kel = T("edge", size=18, color="#ff9f9f").move_to(P(-1.85, logN(-1.8, R_EDGE) - 0.3))
        self.add(keep_edge, kel)
        # --- extinction
        self.remove(sph, litd)
        mode["edge"] = None
        mode["ext"] = ELL
        self.play(FadeOut(edge), FadeOut(el), FadeIn(VGroup(*[dots[i] for i in range(len(pts)) if np.hypot(*pts[i]) > R_EDGE])))
        fog = bg(VGroup(*[Annulus(inner_radius=r, outer_radius=r + 0.25, stroke_width=0, fill_color="#6d4c41",
                                  fill_opacity=0.06).move_to(Cv) for r in np.arange(0.2, FR, 0.25)]))
        self.play(FadeIn(fog))
        lf.set_value(0)
        self.add(sph, litd, trail, marker)
        exl = M(r"f=\frac{L}{4\pi r^2}e^{-r/\ell}", size=30, color="#c8a27a").move_to([-1.3, 2.85, 0])
        self.play(FadeIn(exl))
        self.say("Finally, uniform stars but dusty space: the light is dimmed by e^(−r/ℓ). Distant stars look fainter than "
                 "they are, so the sphere grows more slowly...", wait=0)
        self.play(lf.animate.set_value(-2.0), run_time=7, rate_func=linear)
        self.catch_up()
        xl = T("extinction", size=18, color="#c8a27a").move_to(P(-1.6, logN(-1.6, None, ELL) - 0.35))
        self.play(FadeIn(xl))
        self.say("... and the counts again fall below f^−3/2. Departures from −3/2 mean the stars are not uniform "
                 "(an edge) or that there is extinction, and the two can be confused.")
        self.clear_stage()
        hist = VGroup(extra_tag(16),
                      T("This is exactly what happened historically. Herschel (1785) and Kapteyn (1922) counted stars\n"
                        "and found the counts falling off the same in every direction along the disk. They concluded that\n"
                        "the Galaxy is a small disk with the Sun near its centre.", size=22, line_spacing=0.9),
                      T("They were fooled by dust. Interstellar extinction (Trumpler, 1930) limits the view to a few kpc\n"
                        "in every direction of the disk, so every direction looks like an edge.", size=22, line_spacing=0.9,
                        color=ACCENT)).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(UP * 0.6)
        self.play(FadeIn(hist[0]), FadeIn(hist[1]))
        self.wait(5)
        self.play(FadeIn(hist[2]))
        self.say("Extinction is the trap in star counts: it mimics an edge. The way out was to use globular clusters in the "
                 "halo, far from the dusty disk.", extra=2)
