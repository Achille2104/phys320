from common import *

HC_K = 1.4388e7   # hc/k in nm·K


def planck(lam_nm, T):
    x = HC_K / (lam_nm * T)
    return lam_nm ** -5 / np.expm1(np.clip(x, 1e-6, 700))


def colour_temperature(ratio):
    """Temperature of the black body with the same B(440 nm)/B(550 nm) ratio (bisection)."""
    lo, hi = 2000.0, 60000.0
    for _ in range(60):
        mid = np.sqrt(lo * hi)
        if planck(440, mid) / planck(550, mid) < ratio:
            lo = mid
        else:
            hi = mid
    return np.sqrt(lo * hi)


class Population:
    """Toy stellar population: Salpeter IMF, main-sequence stars only (R, T from the MS relations in common)."""

    def __init__(self, n=5000, seed=1):
        rng = np.random.default_rng(seed)
        a, m0, m1 = -2.35, 0.1, 60.0                     # dN/dM ∝ M^-2.35
        u = rng.random(n)
        k = a + 1
        self.m = (m0 ** k + u * (m1 ** k - m0 ** k)) ** (1 / k)
        self.lam = np.linspace(100, 2000, 120)
        R = 10 ** ms_logR(self.m)
        T = 10 ** ms_logT(self.m)
        self.spec = (R[:, None] ** 2) * planck(self.lam[None, :], T[:, None])   # ∝ L_λ of each star
        self.tau = tau_ms(self.m)
        self.f440 = (R ** 2) * planck(440, T)
        self.f550 = (R ** 2) * planck(550, T)
        self.L = 10 ** ms_logL(self.m)
        self.L0 = self.L[self.alive(1e7)].sum()     # reference: the light at 10 Myr

    def alive(self, age):
        return self.tau > age

    def spectrum(self, age):
        return self.spec[self.alive(age)].sum(axis=0)

    def colour_T(self, age):
        al = self.alive(age)
        return colour_temperature(self.f440[al].sum() / self.f550[al].sum())

    def Lfrac(self, age):
        return self.L[self.alive(age)].sum() / self.L0


class S01_Galaxies(LessonScene):
    def construct(self):
        self.section(1, "Galaxies as collections of stars", "lecture Nov. 10 · Maoz §7.1")

        # ---------------- the Milky Way band ------------------------------
        rng = np.random.default_rng(7)
        band = VGroup()
        ang = 0.32
        for _ in range(700):
            s = rng.uniform(-7.5, 7.5)
            h = rng.laplace(0, 0.32)
            p = np.array([s * np.cos(ang) - h * np.sin(ang), s * np.sin(ang) + h * np.cos(ang) + 0.6, 0])
            if -3.6 < p[1] < 3.6:
                band.add(Dot(p, radius=rng.uniform(0.005, 0.02), color=WHITE).set_opacity(rng.uniform(0.2, 0.9)))
        glow = VGroup(*[Rectangle(width=17, height=0.25 + 0.3 * i, stroke_width=0, fill_color="#c8d4ff",
                                  fill_opacity=0.035).rotate(ang).move_to([0, 0.6, 0]) for i in range(5)])
        sky = bg(starfield(120, seed=11))
        self.play(FadeIn(sky), FadeIn(glow), LaggedStart(*[FadeIn(d) for d in band], lag_ratio=0.002), run_time=2.5)
        word = VGroup(T("galaxy", size=40, weight=BOLD), T("←", size=40, color=SOFT),
                      T("γάλακτος  (galaktos) = milk", size=36, color=ACCENT)).arrange(RIGHT, buff=0.3).move_to([0, 2.7, 0])
        self.play(FadeIn(word, shift=0.2 * DOWN))
        self.say("On a dark night you see a faint milky band across the sky. That is our own galaxy, seen from inside "
                 "its disk. The word 'galaxy' comes from the Greek for milk.")
        self.clear_stage()

        # ---------------- definition --------------------------------------
        d = VGroup(T("A galaxy is a gravitationally bound system of", size=30),
                   M(r"\sim10^{7}\text{ -- }10^{12}\ \text{stars}", size=46, color=ACCENT),
                   T("plus gas, dust and dark matter", size=30)).arrange(DOWN, buff=0.3).move_to(UP * 1.7)
        self.play(FadeIn(d[0]), Write(d[1]), FadeIn(d[2]))
        nl = NumberLine(x_range=[6, 13, 1], length=10, include_numbers=False, color=GREY_B).move_to(DOWN * 0.6)
        nlab = VGroup(*[M(r"10^{" + str(k) + "}", size=26, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.15) for k in range(6, 14)])
        ttl = T("number of stars", size=20, color=SOFT).next_to(nl, DOWN, buff=0.6)
        rng_band = Line(nl.n2p(7), nl.n2p(12), color=ACCENT, stroke_width=10, stroke_opacity=0.6)
        self.play(Create(nl), FadeIn(nlab), FadeIn(ttl))
        self.play(Create(rng_band))
        ex = VGroup(
            VGroup(elliptical_galaxy(0.18, 0.8, layers=8), T("dwarf galaxies", size=18)).arrange(DOWN, buff=0.1).next_to(nl.n2p(7.2), UP, buff=0.25),
            VGroup(spiral_galaxy(R=0.38, pitch=13, bar=0.3, n_knots=30, seed=3), T("Milky Way ~10¹¹", size=18)).arrange(DOWN, buff=0.1).next_to(nl.n2p(10.8), UP, buff=0.25),
            VGroup(elliptical_galaxy(0.42, 0.85, layers=12), T("giant ellipticals", size=18)).arrange(DOWN, buff=0.1).next_to(nl.n2p(12.45), UP, buff=0.25))
        ext = extra_tag(14).next_to(nl, DOWN, buff=1.05)
        self.play(LaggedStart(*[FadeIn(e, shift=0.2 * UP) for e in ex], lag_ratio=0.3), FadeIn(ext))
        self.say("Five orders of magnitude separate the smallest dwarf galaxies from the giant ellipticals. "
                 "The Milky Way, with roughly a hundred billion stars, sits towards the upper end.")
        self.clear_stage()

        # ---------------- stellar diagnostics still apply ------------------
        h = T("Galaxies are made of stars, so the stellar toolbox still works", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        tools = bullet_list(["colours  (blue = young hot stars, red = old cool stars)",
                             "spectra  (absorption lines, emission lines from gas, Doppler shifts)",
                             "luminosity and flux:  f = L / 4πd²",
                             ], size=26).next_to(h, DOWN, buff=0.45)
        self.play(FadeIn(h))
        self.play(LaggedStart(*[FadeIn(t, shift=0.2 * RIGHT) for t in tools], lag_ratio=0.3), run_time=2)
        self.say("We usually cannot resolve individual stars in a distant galaxy. We see the summed light of billions "
                 "of them. So the galaxy's spectrum is the sum of the spectra of all of its stars.")
        self.clear_stage()

        # ---------------- toy population synthesis ------------------------
        pop = Population()
        age = ValueTracker(np.log10(1e7))
        pl = Plot((100, 2000), (0, 1.08), width=7.0, height=3.9,
                  xticks=[(v, f"{v}") for v in (200, 500, 1000, 1500, 2000)],
                  yticks=[(0, "0"), (1, "1")], xlabel="wavelength (nm)", ylabel="λ Lλ  (normalised)").move_to([-2.6, 0.45, 0])
        vis = VGroup()
        for lam in np.linspace(380, 750, 40):
            # rough rainbow strip under the axis
            hue = np.interp(lam, [380, 440, 490, 510, 580, 645, 750], [0.78, 0.66, 0.5, 0.33, 0.16, 0.0, 0.0])
            from colorsys import hsv_to_rgb
            r, g_, b = hsv_to_rgb(hue, 0.8, 0.9)
            p0, p1 = pl.c2p(lam, 0), pl.c2p(lam + 9.5, 0.04)
            vis.add(Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], stroke_width=0, fill_color=rgb_to_color((r, g_, b)),
                              fill_opacity=0.7).move_to((p0 + p1) / 2))
        vl = T("visible", size=16, color=SOFT).next_to(vis, UP, buff=0.05)

        def spec_curve():
            sp = pop.spectrum(10 ** age.get_value()) * pop.lam
            sp = sp / sp.max()
            return pl.curve(pop.lam, sp, color=WHITE, stroke_width=4, clip=False)

        curve = always_redraw(spec_curve)
        self.play(Create(pl), FadeIn(vis), FadeIn(vl))
        self.add(curve)

        def gal_col():
            return temp_color(pop.colour_T(10 ** age.get_value()))

        blob = always_redraw(lambda: elliptical_galaxy(1.05, 0.7, col=gal_col(), layers=12).move_to([4.3, 1.75, 0]))
        tag = extra_tag(15).move_to([4.3, 3.2, 0])
        info = always_redraw(lambda: VGroup(
            T(f"age  ≈ {sci(10 ** age.get_value(), 1)} yr", size=22, color=ACCENT),
            T(f"turn-off mass ≈ {(1e10 / 10 ** age.get_value()) ** 0.4:.1f} M☉", size=20),
            T(f"colour temperature ≈ {pop.colour_T(10 ** age.get_value()):,.0f} K".replace(",", " "), size=20),
            T(f"total light ≈ {pop.Lfrac(10 ** age.get_value()):.2g} × the 10 Myr value", size=20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([4.2, -0.5, 0]))
        cav = T("toy model: Salpeter IMF, main-sequence stars only", size=16, color=SOFT).next_to(pl, UP, buff=0.12)
        sl = NumberLine(x_range=[7, 10, 1], length=3.4, include_numbers=False, color=GREY_B).move_to([4.3, -2.05, 0])
        sll = VGroup(*[M(r"10^{" + str(k) + "}", size=20, color=SOFT).next_to(sl.n2p(k), DOWN, buff=0.08) for k in range(7, 11)])
        sln = T("age (yr)", size=16, color=SOFT).next_to(sl, LEFT, buff=0.15)
        knob = always_redraw(lambda: Dot(sl.n2p(age.get_value()), radius=0.09, color=ACCENT))
        self.play(FadeIn(blob), FadeIn(info), FadeIn(tag), FadeIn(cav), FadeIn(sl), FadeIn(sll), FadeIn(sln), FadeIn(knob))
        self.add(blob, info)
        self.say("Let's build a galaxy's spectrum. Take 5000 stars with the mass distribution of Part 4. Give each one a "
                 "black-body spectrum with the R and T of a main-sequence star of its mass, and add them all up.")
        self.say("At 10 million years the most massive stars still live. They are few, but L ∝ M^3.5 lets them "
                 "dominate the light: the spectrum peaks in the ultraviolet, and the galaxy looks blue.", wait=0)
        self.catch_up()
        self.say("Now let time run. Each star dies when the age passes its lifetime τ ≈ 10¹⁰ yr (M/M☉)^−2.5 (Part 3).",
                 wait=0)
        self.play(age.animate.set_value(10.0), run_time=9, rate_func=linear)
        self.catch_up()
        self.say("As the hot stars die one after the other, the peak slides to the red and the galaxy fades by a factor of "
                 "hundreds. Colour is a clock: blue means recent star formation, red means old stars.")
        self.say("(Real old populations are even redder: red giants, which this toy model leaves out, add a lot of "
                 "red light.)")
        self.clear_stage()

        # ---------------- the new tool: structure --------------------------
        h = T("One new tool: STRUCTURE", size=32, weight=BOLD, color=ACCENT).to_edge(UP, buff=0.75)
        s1 = T("morphology: the shape", size=24).move_to([-3.4, 2.0, 0])
        s2 = T("kinematics: how the stars move", size=24).move_to([3.4, 2.0, 0])
        self.play(FadeIn(h), FadeIn(s1), FadeIn(s2))
        tt = ValueTracker(0)
        rng = np.random.default_rng(3)
        cL, cR = np.array([-3.4, -0.2, 0]), np.array([3.4, -0.2, 0])
        disk = VGroup()
        for _ in range(140):
            r = 0.2 + 1.6 * np.sqrt(rng.random())
            th0 = rng.uniform(0, TAU)
            dd = Dot(radius=0.03, color="#bcd7ff").set_opacity(0.85)
            # flat rotation curve: angular speed ∝ 1/r
            dd.add_updater(lambda m, r=r, th0=th0: m.move_to(cL + r * np.array([np.cos(th0 + 0.9 * tt.get_value() / r),
                                                                              0.45 * np.sin(th0 + 0.9 * tt.get_value() / r), 0])))
            disk.add(dd)
        ell = VGroup()
        for _ in range(140):
            A = rng.normal(0, 0.75, 3)
            ph = rng.uniform(0, TAU, 3)
            dd = Dot(radius=0.03, color="#ffcf99").set_opacity(0.85)
            # orbits in a harmonic (uniform-density) core, random orientations: random motions
            dd.add_updater(lambda m, A=A, ph=ph: m.move_to(cR + np.array([A[0] * np.cos(0.8 * tt.get_value() + ph[0]),
                                                                          0.8 * A[1] * np.cos(0.8 * tt.get_value() + ph[1]), 0])))
            ell.add(dd)
        lab1 = T("disk: ordered rotation", size=20, color="#bcd7ff").move_to([-3.4, -2.05, 0])
        lab2 = T("spheroid: random motions (dispersion σ)", size=20, color="#ffcf99").move_to([3.4, -2.05, 0])
        self.add(disk, ell)
        self.play(FadeIn(lab1), FadeIn(lab2))
        self.say("What stars cannot tell us is how they are arranged and how they move. For galaxies this is the key new "
                 "information: morphology (the shape) and kinematics (the motions).", wait=0)
        self.play(tt.animate.set_value(14), run_time=12, rate_func=linear)
        self.catch_up()
        self.say("Kinematics will turn out to be the most powerful tool: from how fast things move we can weigh a "
                 "galaxy, and that is how dark matter was discovered (Section 3).", wait=0)
        self.play(tt.animate.set_value(22), run_time=7, rate_func=linear)
        self.catch_up()
        for m in list(disk) + list(ell):
            m.clear_updaters()
        self.end_scene()
