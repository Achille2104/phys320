from common import *

LEDD1 = 1.3e38        # erg/s per solar mass (Part 2)


def delay_kernel(Rc, dt):
    """Arrival-time distribution for a sphere of light-crossing time Rc whose visible hemisphere brightens at once:
    delay u·Rc with u = 1 − cos θ, weight ∝ projected area ∝ (1 − u) on [0, 1]."""
    n = max(int(Rc / dt), 1)
    u = (np.arange(n) + 0.5) / n
    k = 1 - u
    return k / k.sum()


class S06_AGN(LessonScene):
    def construct(self):
        self.section(6, "Active galactic nuclei and quasars", "lectures Oct. 6 and Nov. 24 · Midterm 2 Q3c · Maoz §7.3")
        self.intro()
        self.causality()
        self.eddington()
        self.accretion()
        self.host()
        self.end_scene()

    # ------------------------------------------------------------------
    def intro(self):
        C = np.array([-3.2, 0.35, 0])
        gal = spiral_galaxy(R=2.0, pitch=14, bar=0.2, seed=6, n_knots=90).move_to(C).stretch(0.55, 1)
        logL = ValueTracker(42.0)
        core = always_redraw(lambda: glow_star(0.05 + 0.08 * (logL.get_value() - 42), "#fff6e6",
                                               layers=9, glow=2.5 + 0.4 * (logL.get_value() - 42)).move_to(C))
        jets = VGroup(*[Polygon(C, C + s * np.array([0.25, 2.3, 0]), C + s * np.array([-0.25, 2.3, 0]), stroke_width=0,
                                fill_color="#9fd3ff", fill_opacity=0.35) for s in (1, -1)])
        self.play(FadeIn(gal))
        self.add(core)
        nl = NumberLine(x_range=[42, 48, 1], length=5.4, include_numbers=False, color=GREY_B).move_to([3.6, -0.6, 0])
        nll = VGroup(*[M(r"10^{" + str(k) + "}", size=24, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.12) for k in range(42, 49)])
        nlt = T("nucleus luminosity (erg/s)", size=18, color=SOFT).next_to(nl, DOWN, buff=0.55)
        host = VGroup(Line(nl.n2p(44.6) + DOWN * 0.15, nl.n2p(44.6) + UP * 0.5, color=STAR_COL, stroke_width=3),
                      T("whole host galaxy\n~10¹¹ L☉", size=16, color=STAR_COL, line_spacing=0.8)).arrange(UP, buff=0.05)
        host.move_to(nl.n2p(44.6), aligned_edge=DOWN).shift(DOWN * 0.15)
        knob = always_redraw(lambda: Dot(nl.n2p(logL.get_value()), radius=0.1, color=WHITE))
        ratio = always_redraw(lambda: T("nucleus / host ≈ " + (lambda v: f"{v:.0f}" if v >= 10 else f"{v:.2g}")(10 ** (logL.get_value() - 44.6)), size=24, color=ACCENT).move_to([3.6, 1.6, 0]))
        self.play(Create(nl), FadeIn(nll), FadeIn(nlt), FadeIn(host))
        self.add(knob, ratio)
        self.say("Some galaxies have a nucleus that outshines everything else: an Active Galactic Nucleus (AGN). AGN emit "
                 "10⁴² to 10⁴⁸ erg/s from a tiny central region...", wait=0)
        self.play(logL.animate.set_value(48), run_time=6, rate_func=linear)
        self.catch_up()
        self.play(FadeIn(jets))
        props = T("emits over the whole spectrum (radio → γ-rays), often with jets", size=20, color=SOFT).move_to([0, -2.05, 0])
        self.play(FadeIn(props))
        self.say("... up to thousands of times the light of their entire host galaxy, across the whole electromagnetic spectrum, "
                 "often with jets. The most luminous are the quasars, seen at high redshift.")
        self.say("Three questions, three simple physics arguments: how BIG is the engine? How MASSIVE? And what POWERS it?")
        self.clear_stage()

    # ------------------------------------------------------------------
    def causality(self):
        self.sub("6.1", "Size from variability (causality)")
        C = np.array([-4.3, 0.55, 0])
        R = 1.25
        cs = 2.0                     # screen units per light-hour (=R/c for R = 1 light-hour... see below)
        xdet = 1.0
        sphere = Circle(radius=R, stroke_color="#fff6e6", stroke_width=2, fill_color="#fff6e6", fill_opacity=0.15).move_to(C)
        det = Line([xdet, -1.1, 0], [xdet, 2.2, 0], color=ACCENT, stroke_width=4)
        detl = T("to the observer", size=17, color=ACCENT).next_to(det, UP, buff=0.1)
        rl = T("R = 1 light-hour", size=18).next_to(sphere, DOWN, buff=0.15)
        self.play(FadeIn(sphere), Create(det), FadeIn(detl), FadeIn(rl))
        rng = np.random.default_rng(3)
        N = 420
        u = 1 - np.sqrt(1 - rng.random(N))      # pdf ∝ (1 − u) on [0, 1]  (projected-area weighting)
        cth = 1 - u
        sth = np.sqrt(1 - cth ** 2)
        phi = rng.uniform(0, TAU, N)
        x0 = C[0] + R * cth
        y0 = C[1] + R * sth * np.cos(phi)
        t = ValueTracker(0)
        Rh = R / cs                 # light-crossing time of R in "hours" of the animation clock
        arrive = (xdet - x0) / cs   # arrival times
        tfirst = arrive.min()

        def photons():
            g = VGroup()
            tv = t.get_value()
            for xi, yi, ai in zip(x0, y0, arrive):
                if tv < ai:
                    g.add(Dot([xi + cs * tv, yi, 0], radius=0.022, color=PHOTON))
            return g

        ph = always_redraw(photons)
        pl = Plot((0, 1.2), (0, 2.4), width=4.6, height=2.6, xticks=[(0, "0"), (0.5, "0.5"), (1, "R/c = 1 h")],
                  yticks=[], xlabel="arrival delay after the first photon", label_size=17).move_to([4.3, 0.3, 0])
        plt = T("observed flux", size=16, color=SOFT).rotate(PI / 2).next_to(pl, LEFT, buff=0.15)
        nb = 12

        def hist():
            tv = t.get_value()
            d = (arrive[arrive <= tv] - tfirst) / Rh
            hcount, edges = np.histogram(d, bins=nb, range=(0, 1))
            g = VGroup()
            for k in range(nb):
                hgt = hcount[k] / (N / nb)
                if hgt > 0:
                    p0, p1 = pl.c2p(edges[k], 0), pl.c2p(edges[k + 1], hgt)
                    g.add(Rectangle(width=p1[0] - p0[0] - 0.02, height=p1[1] - p0[1], stroke_width=0, fill_color=PHOTON,
                                    fill_opacity=0.75).move_to((p0 + p1) / 2))
            return g

        hh = always_redraw(hist)
        self.play(Create(pl), FadeIn(plt))
        self.add(ph, hh)
        self.say("Why does variability measure size? Imagine the whole surface of a sphere, 1 light-hour in radius, "
                 "flares at the same instant. Follow the photons heading towards us.", wait=0)
        self.play(t.animate.set_value(tfirst - 0.05), run_time=3, rate_func=linear)
        self.play(t.animate.set_value(arrive.max() + 0.05), run_time=7, rate_func=linear)
        self.catch_up()
        an = pl.plot(lambda x: 2 * (1 - x) if x <= 1 else 0, x_range=(0, 1.0), color=KEY, stroke_width=3)
        anl = T("expected: ∝ (1 − c·delay/R)", size=16, color=KEY).move_to(pl.c2p(0.75, 2.05))
        self.play(Create(an), FadeIn(anl))
        self.say("Light from the near side arrives first; light from the edge has an extra distance R to travel, so it "
                 "arrives R/c later. An instant flash is smeared over at least one light-crossing time.")
        self.remove(ph)
        self.clear_stage()

        # observed light curve of a flickering source vs size
        h = T("A source flickering every ~2 hours, seen through different sizes", size=24, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        dt = 0.02
        tt = np.arange(0, 24, dt)
        rng = np.random.default_rng(11)
        # intrinsic: smooth random flickering (sum of sinusoids with periods 1.5–6 h)
        intr = 1 + sum(0.35 / (k + 1) ** 0.3 * np.sin(2 * np.pi * tt / P + rng.uniform(0, TAU))
                       for k, P in enumerate([1.6, 2.1, 2.9, 4.0, 6.0]))
        Rc = ValueTracker(0.1)
        pl = Plot((0, 24), (0, 2.4), width=9.0, height=3.2, xticks=[(0, "0"), (6, "6"), (12, "12"), (18, "18"), (24, "24 h")],
                  yticks=[], xlabel="time (hours)", label_size=18).move_to([0, 0.2, 0])
        icur = pl.curve(tt, intr, color=GREY_B, stroke_width=2)
        il = T("intrinsic (what each bit of the source does)", size=17, color=GREY_B).move_to(pl.c2p(6.5, 2.35))

        def obs():
            k = delay_kernel(Rc.get_value(), dt)
            o = np.convolve(intr, k, mode="full")[:len(tt)]
            n0 = len(k)
            return pl.curve(tt[n0:], o[n0:], color=PHOTON, stroke_width=4)

        oc = always_redraw(obs)
        rd = always_redraw(lambda: T(f"source size R = {Rc.get_value():.1f} light-hours  =  {Rc.get_value() * 3600 * 3e10 / AU:.1f} AU",
                                     size=22, color=PHOTON).move_to([0, -1.95, 0]))
        self.play(Create(pl), Create(icur), FadeIn(il))
        self.add(oc, rd)
        self.say("Grey: how fast the gas actually varies. Yellow: what we observe, the intrinsic curve smeared over the "
                 "light-crossing time R/c (computed with the kernel we just measured).", wait=0)
        self.play(Rc.animate.set_value(0.5), run_time=3)
        self.play(Rc.animate.set_value(8.0), run_time=7)
        self.catch_up()
        self.say("A big source washes out the fast flickering. So if we SEE variations on a timescale Δt, the region "
                 "producing them must be smaller than about cΔt.", wait=0)
        self.play(Rc.animate.set_value(1.0), run_time=3)
        self.catch_up()
        self.clear_stage()
        eq = M(r"R\lesssim c\,\Delta t", size=56, color=KEY).move_to([0, 2.2, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (5)")))
        num = M(r"\Delta t\approx1\ {\rm h}:\quad R\lesssim3\times10^{10}\times3600=1.1\times10^{14}\ {\rm cm}\approx7\ {\rm AU}", size=34).move_to([0, 1.0, 0])
        self.play(Write(num))
        # solar system comparison
        Cs = np.array([-2.0, -1.0, 0])
        sc = 0.035  # screen units per AU
        orbits = VGroup(*[Circle(radius=a * sc, color=GREY_B, stroke_width=1.5).move_to(Cs) for a in (5.2, 9.5, 19.2, 30.1)])
        on = VGroup(*[T(n, size=14, color=GREY_B).next_to(Cs + RIGHT * a * sc, UR, buff=0.02) for n, a in (("Jupiter", 5.2), ("Neptune", 30.1))])
        agn = Circle(radius=7 * sc, stroke_width=0, fill_color=PHOTON, fill_opacity=0.6).move_to(Cs)
        agnl = T("the AGN engine\nR ≈ 7 AU", size=18, color=PHOTON, line_spacing=0.8).next_to(orbits, LEFT, buff=0.3)
        self.play(Create(orbits), FadeIn(on))
        self.play(FadeIn(agn, scale=0.3), FadeIn(agnl))
        lum = VGroup(T("luminosity:", size=22), M(r"L\sim10^{45}\ {\rm erg/s}\approx3\times10^{11}L_\odot", size=34, color=ACCENT),
                     T("more than the whole Milky Way, from a region\nsmaller than the solar system", size=20, color=SOFT, line_spacing=0.85)
                     ).arrange(DOWN, buff=0.15).move_to([3.6, -0.9, 0])
        self.play(FadeIn(lum, lag_ratio=0.3))
        self.say("AGN are seen to vary within hours. One hour of light travel is 1.1 × 10¹⁴ cm ≈ 7 AU: the engine is "
                 "smaller than Neptune's orbit, yet it emits ~3 × 10¹¹ L☉.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def eddington(self):
        self.sub("6.2", "Mass from the Eddington limit")
        C = np.array([-4.0, 0.35, 0])
        src = glow_star(0.25, "#fff6e6", glow=2.2).move_to(C)
        f = ValueTracker(0.4)     # L / L_Edd
        gas = C + RIGHT * 2.6
        e = Dot(gas, radius=0.09, color=GAS_COL)
        el = T("gas (p⁺ + e⁻)", size=17, color=GAS_COL).next_to(e, DOWN, buff=0.15)
        grav = Arrow(gas, gas + LEFT * 1.3, buff=0, color=KEY, stroke_width=5)
        gl = T("gravity  GMm_p/r²", size=17, color=KEY).next_to(grav, UP, buff=0.1)
        rad = always_redraw(lambda: Arrow(gas, gas + RIGHT * 1.3 * f.get_value(), buff=0, color=PHOTON, stroke_width=5,
                                          max_tip_length_to_length_ratio=0.3 / max(f.get_value(), 0.2)))
        radl = T("radiation  Lσ_T / 4πr²c", size=17, color=PHOTON).next_to(gas + RIGHT * 0.9, DOWN, buff=0.45)
        rays = VGroup(*[Line(C + 0.35 * np.array([np.cos(a), np.sin(a), 0]), C + 1.6 * np.array([np.cos(a), np.sin(a), 0]),
                             color=PHOTON, stroke_width=1.5, stroke_opacity=0.5) for a in np.linspace(0, TAU, 16, endpoint=False)])
        self.play(FadeIn(src), FadeIn(rays), FadeIn(e), FadeIn(el))
        self.play(GrowArrow(grav), FadeIn(gl))
        self.add(rad)
        self.play(FadeIn(radl))
        fl = always_redraw(lambda: T(f"L / L_Edd = {f.get_value():.2f}  →  " + ("gas falls in, source fed ✓" if f.get_value() <= 1 else
                                                                              "gas blown away ✗"), size=22,
                                     color=GREEN_B if f.get_value() <= 1 else KEY).move_to([-3.0, -1.6, 0]))
        self.add(fl)
        self.say("Recall Part 2. Radiation pushes on electrons (Thomson cross-section σ_T); gravity pulls on protons. Both "
                 "forces fall as 1/r², so their ratio does not depend on distance.", wait=0)
        self.play(f.animate.set_value(1.0), run_time=3)
        self.play(f.animate.set_value(1.5), run_time=2)
        self.catch_up()
        self.say("Above L_Edd = 4πGMm_p c/σ_T = 1.3 × 10³⁸ (M/M☉) erg/s, radiation blows the fuel supply away. A source "
                 "that shines steadily must have L ≤ L_Edd, so...", wait=0)
        self.play(f.animate.set_value(0.8), run_time=2)
        self.catch_up()
        eq = M(r"M\ \geq\ \frac{L}{1.3\times10^{38}\ {\rm erg\,s^{-1}}}\,M_\odot", size=44, color=KEY).move_to([3.4, 2.1, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (6)")))
        logL = ValueTracker(45.0)
        pl = Plot((42, 48), (3, 11), width=4.6, height=2.6, xticks=[(42, "$10^{42}$"), (45, "$10^{45}$"), (48, "$10^{48}$")],
                  yticks=[(4, "$10^{4}$"), (7, "$10^{7}$"), (10, "$10^{10}$")], xlabel="L (erg/s)", ylabel="minimum M (M☉)",
                  label_size=16, tick_size=16).move_to([3.7, -0.35, 0])
        line = pl.plot(lambda x: x - np.log10(LEDD1), color=WHITE, stroke_width=3)
        knob = always_redraw(lambda: Dot(pl.c2p(logL.get_value(), logL.get_value() - np.log10(LEDD1)), radius=0.08, color=ACCENT))
        rd = always_redraw(lambda: T(f"L = {sci(10 ** logL.get_value(), 0)} erg/s  →  M ≥ {sci(10 ** logL.get_value() / LEDD1, 1)} M☉",
                                     size=19, color=ACCENT).move_to([3.6, -2.15, 0]))
        self.play(FadeOut(fl), Create(pl), Create(line))
        self.add(knob, rd)
        self.say("Every 10⁴⁵ erg/s requires at least 8 × 10⁶ M☉. Slide the luminosity: the brightest quasars, "
                 "10⁴⁷–10⁴⁸ erg/s, need 10⁹–10¹⁰ M☉.", wait=0)
        self.play(logL.animate.set_value(47.5), run_time=3)
        self.play(logL.animate.set_value(45), run_time=2)
        self.catch_up()
        self.say("Millions to billions of solar masses inside a few AU: nothing but a SUPERMASSIVE BLACK HOLE can be that "
                 "massive and that small. Quasar black holes have 10⁶–10⁹ M☉ (up to 10¹⁰).")
        self.clear_stage()

    # ------------------------------------------------------------------
    def accretion(self):
        self.sub("6.3", "Power source: accretion")
        C = np.array([-3.4, 0.3, 0])
        tt = ValueTracker(0)
        rng = np.random.default_rng(2)
        blobs = VGroup()
        for _ in range(150):
            r0 = rng.uniform(0.45, 2.6)
            th0 = rng.uniform(0, TAU)
            col = interpolate_color(ManimColor("#ff5a1f"), ManimColor("#e8f0ff"), np.clip(1.2 - r0 / 2.4, 0, 1))
            b = Dot(radius=0.028, color=col)

            def upd(m, r0=r0, th0=th0):
                tv = tt.get_value()
                r = 0.45 + (r0 - 0.45) * np.exp(-0.015 * tv)        # slow inspiral
                th = th0 + 1.6 * tv * r ** -1.5                     # Keplerian angular speed
                m.move_to(C + np.array([r * np.cos(th), 0.33 * r * np.sin(th), 0]))
            b.add_updater(upd)
            blobs.add(b)
        disk = VGroup(*[Ellipse(width=2 * r, height=0.66 * r, stroke_width=0, fill_color=interpolate_color(
            ManimColor("#ff5a1f"), ManimColor("#fff3d6"), 1 - r / 2.7), fill_opacity=0.12).move_to(C) for r in np.linspace(2.7, 0.5, 9)])
        bh = Circle(radius=0.32, fill_color=BLACK, fill_opacity=1, stroke_color="#ffcc80", stroke_width=2).move_to(C)
        jets = VGroup(*[Polygon(C + s * UP * 0.3, C + s * np.array([0.22, 2.4, 0]), C + s * np.array([-0.22, 2.4, 0]),
                                stroke_width=0, fill_color="#9fd3ff", fill_opacity=0.4) for s in (1, -1)])
        self.play(FadeIn(disk), FadeIn(bh), FadeIn(jets))
        self.add(blobs)
        self.say("What powers it? Gas spirals into the black hole through an accretion disk (Part 3). Each gram falling "
                 "deep into the potential well releases a fraction η ≈ 0.1 of its rest-mass energy.", wait=0)
        self.play(tt.animate.set_value(10), run_time=7, rate_func=linear)
        self.catch_up()
        eq = M(r"L=\eta\dot Mc^2\ \Longrightarrow\ \dot M=\frac{L}{\eta c^2}", size=42, color=KEY).move_to([3.3, 2.2, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (7)")), tt.animate.set_value(12), run_time=2, rate_func=linear)
        num = M(r"\dot M\approx\frac{10^{46}}{0.1\times9\times10^{20}}\ {\rm g/s}\approx 2\,M_\odot\,{\rm yr}^{-1}", size=34).move_to([3.3, 0.9, 0])
        self.play(Write(num), tt.animate.set_value(14), run_time=2, rate_func=linear)
        self.say("For a bright quasar, L = 10⁴⁶ erg/s: Ṁ = L/ηc² ≈ 10²⁶ g/s ≈ 2 solar masses per year. A quasar eats a "
                 "couple of Suns every year.", wait=0)
        self.play(tt.animate.set_value(26), run_time=8, rate_func=linear)
        self.catch_up()
        comp = VGroup(T("same luminosity, by nuclear fusion instead (η = 0.007):", size=19, color=SOFT),
                      M(r"\dot M\approx 30\,M_\odot\,{\rm yr}^{-1}\ \text{of hydrogen fully burnt}", size=28, color=SOFT),
                      VGroup(extra_tag(13), T("η ranges from 0.057 (non-spinning) to 0.42 (max. spinning hole)", size=16,
                                              color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
                      ).arrange(DOWN, buff=0.15).move_to([3.3, -0.75, 0])
        self.play(FadeIn(comp, lag_ratio=0.3), tt.animate.set_value(30), run_time=2, rate_func=linear)
        self.say("Accretion is about 14 times more efficient than fusion (η ≈ 0.1 vs 0.007). That's why only black holes "
                 "can power quasars for millions of years.", wait=0)
        self.play(tt.animate.set_value(42), run_time=8, rate_func=linear)
        self.catch_up()
        for b in blobs:
            b.clear_updaters()
        self.clear_stage()

    # ------------------------------------------------------------------
    def host(self):
        h = T("Quasar versus host galaxy  (Midterm 2)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        d = VGroup(M(r"M_{\rm BH}=10^{9}M_\odot\ \text{at the Eddington limit:}\quad L=1.3\times10^{47}\ {\rm erg/s}=3.3\times10^{13}L_\odot", size=32),
                   M(r"\text{galaxy of }10^{11}\text{ Sun-like stars:}\quad L=10^{11}L_\odot", size=32),
                   M(r"\Rightarrow\ \text{the quasar outshines its whole galaxy by}\ \sim300", size=36, color=ACCENT)
                   ).arrange(DOWN, buff=0.3).move_to(UP * 1.6)
        for r in d:
            self.play(Write(r), run_time=1.5)
        # bars on a linear scale: 1 host vs 330 hosts
        unit = 0.032
        hostbar = Rectangle(width=unit, height=0.45, stroke_width=0, fill_color=STAR_COL, fill_opacity=1).move_to([-6.2, -0.45, 0], aligned_edge=LEFT)
        qbar = Rectangle(width=unit * 330, height=0.45, stroke_width=0, fill_color=PHOTON, fill_opacity=0.9).move_to([-6.2, -1.2, 0], aligned_edge=LEFT)
        hl = T("host galaxy", size=18, color=STAR_COL).next_to(hostbar, RIGHT, buff=0.15)
        ql = T("quasar (same linear scale)", size=18, color=BLACK, weight=BOLD).move_to(qbar.get_center())
        self.play(GrowFromEdge(hostbar, LEFT), FadeIn(hl))
        self.play(GrowFromEdge(qbar, LEFT), run_time=2.5)
        self.play(FadeIn(ql))
        self.say("On a linear scale the difference is brutal: the galaxy's 100 billion stars are the thin yellow sliver; "
                 "the quasar is the long bar. That's why quasars look like stars ('quasi-stellar').")
        self.clear_stage(keep=[h])
        self.play(FadeOut(h))
        # every bulge has a black hole: 1 in 1000
        h2 = T("Every galactic bulge harbours a central black hole", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        grid = VGroup(*[Square(0.105, stroke_width=0, fill_color=STAR_COL, fill_opacity=0.35) for _ in range(1000)])
        grid.arrange_in_grid(rows=20, cols=50, buff=0.03).move_to([-0.9, 0.25, 0])
        grid[525].set_fill(BLACK, opacity=1).set_stroke(KEY, width=3).set_z_index(2)
        self.play(FadeIn(grid, lag_ratio=0.0005), run_time=2)
        lab = VGroup(M(r"M_{\rm BH}\approx10^{-3}\,M_{\rm bulge}", size=40, color=ACCENT),
                     T("(and correlated with σ)", size=20, color=SOFT)).arrange(DOWN, buff=0.15).next_to(grid, RIGHT, buff=0.35)
        self.play(Indicate(grid[525], color=KEY, scale_factor=3), FadeIn(lab))
        self.say("Each square is 1/1000 of a bulge's mass; the black one is its black hole. This fixed ratio, and the "
                 "link with the stars' velocity dispersion σ, mean black holes and galaxies grow together.", extra=1)
