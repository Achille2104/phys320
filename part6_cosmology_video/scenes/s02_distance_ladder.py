from common import *

# approximate observed zero-age main sequence (B−V, M_V), dwarf stars O9–M2 (Mamajek-style table)
MS_BV = np.array([-0.31, -0.16, 0.00, 0.16, 0.30, 0.43, 0.58, 0.65, 0.82, 0.98, 1.15, 1.40, 1.50])
MS_MV = np.array([-4.0, -1.1, 1.1, 1.9, 2.5, 3.4, 4.2, 4.8, 5.9, 6.6, 7.4, 8.9, 10.0])


def ms_mv(bv):
    return np.interp(bv, MS_BV, MS_MV)


def leavitt_MV(logP):
    """Galactic Cepheid P–L relation in V (Benedict et al. 2007, HST parallaxes)."""
    return -2.43 * (logP - 1.0) - 4.05


def ceph_shape(phi):
    """Typical Cepheid light curve (in magnitudes, relative): fast rise, slow decline; mean 0, brighter = negative."""
    phi = phi % 1.0
    return -0.42 * (np.sin(TAU * phi) + 0.32 * np.sin(2 * TAU * phi) + 0.12 * np.sin(3 * TAU * phi))


def sn_template(tau):
    """Type Ia B-band-like light curve (flux, peak = 1 at tau = 0 days)."""
    tau = np.asarray(tau, float)
    rise = np.exp(-tau ** 2 / 128.0)
    fall = 0.62 * np.exp(-tau ** 2 / 220.0) + 0.38 * np.exp(-tau / 32.0)
    return np.where(tau < 0, rise, fall)


class S02_DistanceLadder(LessonScene):
    def construct(self):
        self.section(2, "Extragalactic distances: the distance ladder", "HW5 Q1 · Maoz §8.2")
        self.overview()
        self.parallax_ms()
        self.cepheids()
        self.secondary()
        self.light_echo()
        self.worked_example()
        self.end_scene()

    # ------------------------------------------------------------------
    def overview(self):
        h = T("No single ruler reaches across the Universe", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        nl = NumberLine(x_range=[0, 10, 1], length=12.4, include_numbers=False, color=GREY_B).move_to([0, -0.7, 0])
        labs = VGroup()
        names = {0: "1 pc", 3: "1 kpc", 6: "1 Mpc", 9: "1 Gpc"}
        for k in range(0, 11):
            t = M(r"10^{" + str(k) + "}", size=22, color=SOFT) if k not in names else T(names[k], size=18, color=WHITE)
            labs.add(t.next_to(nl.n2p(k), DOWN, buff=0.12))
        axl = T("distance (pc, log scale)", size=17, color=SOFT).next_to(nl, DOWN, buff=0.55).set_x(-4.6)
        self.play(Create(nl), FadeIn(labs), FadeIn(axl))
        rungs = [("1  parallax", 0.0, 3.6, "#9fd3ff"),
                 ("2  main-sequence fitting", 1.0, 4.8, "#7fd1b9"),
                 ("3  Cepheid variables", 3.0, 7.45, ACCENT),
                 ("4  Tully–Fisher · fund. plane · SN Ia", 6.0, 9.7, "#ff9f43"),
                 ("5  Hubble's law", 7.5, 10.0, KEY)]
        bars = VGroup()
        for k, (name, a, b, col) in enumerate(rungs):
            y = -0.12 + 0.64 * k
            bar = RoundedRectangle(width=nl.n2p(b)[0] - nl.n2p(a)[0], height=0.36, corner_radius=0.1, stroke_width=0,
                                   fill_color=col, fill_opacity=0.75)
            bar.move_to([(nl.n2p(a)[0] + nl.n2p(b)[0]) / 2, y, 0])
            lab = T(name, size=18, color=BG if k != 4 else WHITE, weight=BOLD).move_to(bar)
            if lab.width > bar.width - 0.2:
                lab.next_to(bar, LEFT, buff=0.1).set_color(col)
            bars.add(VGroup(bar, lab))
        caps = ["Distances are the hardest measurement in astronomy. Each method works only over a limited range, so "
                "we build a ladder. Rung 1: parallax, pure geometry, out to about a kiloparsec with Gaia.",
                "Rung 2: main-sequence fitting of star clusters, calibrated with parallax stars.",
                "Rung 3: Cepheid variable stars, calibrated with nearby Cepheids, out to 20–30 Mpc.",
                "Rung 4: secondary indicators, calibrated in galaxies that host Cepheids: Tully–Fisher for spirals, "
                "the fundamental plane for ellipticals, and Type Ia supernovae, visible beyond z = 1.",
                "Rung 5: at large distances, Hubble's law d = v/H₀ itself becomes the ruler."]
        for k, (b, c) in enumerate(zip(bars, caps)):
            self.play(GrowFromEdge(b[0], LEFT), FadeIn(b[1]), run_time=1.0)
            if k > 0:
                y0, y1 = b[0].get_bottom()[1], bars[k - 1][0].get_top()[1]
                x = b[0].get_left()[0] + 0.25
                ar = Arrow([x, y1 - 0.02, 0], [x, y0 + 0.02, 0], buff=0, color=WHITE, stroke_width=3,
                           max_tip_length_to_length_ratio=0.5)
                self.play(GrowArrow(ar), run_time=0.4)
                bars[k].add(ar)
            self.say(c)
        lm = [("LMC", np.log10(50e3)), ("M31", np.log10(0.78e6)), ("Virgo", np.log10(17e6)), ("Coma", np.log10(100e6))]
        marks = VGroup()
        for nm, x in lm:
            p = nl.n2p(x)
            marks.add(VGroup(Line(p + DOWN * 0.45, p + UP * 3.25, color=WHITE, stroke_width=1.2, stroke_opacity=0.3),
                             T(nm, size=16, color=WHITE).move_to(p + DOWN * 0.62)))
        tag = extra_tag(13).move_to([2.0, -1.62, 0])
        self.play(FadeIn(marks), FadeIn(tag))
        self.say("For scale: the Large Magellanic Cloud is 50 kpc away, Andromeda 0.78 Mpc, the Virgo cluster 17 Mpc, "
                 "the Coma cluster about 100 Mpc. Each rung is calibrated on the one below it, so errors climb the ladder.",
                 extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def parallax_ms(self):
        h = T("Rungs 1–2: parallax, then main-sequence fitting", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # ---- parallax (recap from Part 1) ----
        S = np.array([-5.0, 0.75, 0])
        sun = glow_star(0.12, temp_color(5800)).move_to(S)
        orbit = Circle(radius=0.6, color=GREY_B, stroke_width=1.5).move_to(S)
        ang = ValueTracker(0)
        earth = always_redraw(lambda: Dot(S + 0.6 * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                          radius=0.06, color=GAS_COL))
        star = np.array([-5.0, 2.6, 0])
        st = glow_star(0.07, WHITE).move_to(star)
        sight = always_redraw(lambda: DashedLine(earth.get_center(), star + 2.0 * (star - earth.get_center()) /
                                                 np.linalg.norm(star - earth.get_center()) * 0.25, color=SOFT,
                                                 stroke_width=1.5))
        formula = M(r"d\,[\mathrm{pc}]=\frac{1}{p\,['']}", size=34).move_to([-3.0, 1.6, 0])
        self.play(FadeIn(sun), Create(orbit), FadeIn(st), FadeIn(formula))
        self.add(earth, sight)
        self.say("Parallax (Part 1): as the Earth orbits, a nearby star shifts against the background by an angle p; "
                 "d in parsecs is 1/p in arcseconds. Pure geometry, no physics assumed.", wait=0)
        self.play(ang.animate.set_value(2 * TAU), run_time=6, rate_func=linear)
        self.catch_up()
        # ---- main-sequence fitting ----
        plot = Plot(x_range=(-0.4, 1.6), y_range=(-5, 17), width=5.2, height=3.8,
                    xticks=((0, "0"), (0.5, "0.5"), (1.0, "1.0"), (1.5, "1.5")), yticks=(), xlabel="colour B − V",
                    ylabel="magnitude", tick_size=17, label_size=18).move_to([2.5, 0.45, 0])
        # magnitudes increase downward: map y -> -mag
        def P(bv, mag):
            return plot.c2p(bv, 12 - mag)
        ticks = VGroup()
        for m in (0, 5, 10, 15):
            p = P(-0.4, m)
            ticks.add(Line(p, p + 0.08 * RIGHT, color=GREY_B), T(str(m), size=15, color=SOFT).next_to(p, LEFT, buff=0.08))
        bvs = np.linspace(-0.3, 1.5, 120)
        ms = VMobject(stroke_color="#7fd1b9", stroke_width=4).set_points_smoothly([P(b, ms_mv(b)) for b in bvs])
        msl = T("calibrated MS:\nabsolute mag. M\n(parallax stars)", size=15, color="#7fd1b9", line_spacing=0.8).move_to(P(1.25, 3.2))
        self.play(FadeIn(plot), FadeIn(ticks), Create(ms), FadeIn(msl))
        rng = np.random.default_rng(3)
        cbv = rng.uniform(-0.15, 1.45, 70)
        cm = ms_mv(cbv) + rng.normal(0, 0.15, 70)
        dm_true = 5.65                  # Pleiades-like distance modulus
        off = ValueTracker(dm_true)
        cl = always_redraw(lambda: VGroup(*[Dot(P(b, m + off.get_value()), radius=0.045, color=ACCENT)
                                            for b, m in zip(cbv, cm)]))
        cll = T("cluster stars:\napparent mag. m", size=15, color=ACCENT, line_spacing=0.8).move_to(P(0.05, 12.0))
        rd = always_redraw(lambda: T(f"shift = {off.get_value():.2f} mag", size=20, color=WHITE)
                           .move_to(plot.c2p(1.15, 15.6)))
        self.add(cl)
        self.play(FadeIn(cll), FadeIn(rd))
        self.say("Main-sequence fitting: plot a star cluster's colour–magnitude diagram. Its main sequence has the same "
                 "shape as the calibrated one, but it sits lower: the cluster is farther, so its stars look fainter.", wait=0)
        self.wait(1)
        self.play(off.animate.set_value(0), run_time=3)
        self.play(off.animate.set_value(dm_true), run_time=2.5)
        self.catch_up()
        res = VGroup(M(r"m-M=5\log_{10}\frac{d}{10\,\mathrm{pc}}", size=30),
                     M(r"5.65\ \Rightarrow\ d=10^{5.65/5+1}\,\mathrm{pc}\approx135\,\mathrm{pc}", size=26, color=ACCENT)
                     ).arrange(DOWN, buff=0.15).move_to([-3.6, -1.45, 0])
        self.play(Write(res[0]))
        self.play(Write(res[1]))
        ex = note_box("Example values of the Pleiades cluster", size=14, extra=True).next_to(res, UP, buff=0.1)
        self.play(FadeIn(ex))
        self.say("Slide the cluster up until the two sequences match. The vertical offset is the distance modulus "
                 "m − M, and it gives the distance. This reaches clusters out to tens of kiloparsecs, where the Cepheids live.",
                 extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def cepheids(self):
        h = T("Rung 3: Cepheid variables, the standard candles", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        t = ValueTracker(0)
        Ps = [3.0, 10.0, 40.0]                          # days
        xs = [-5.4, -3.6, -1.6]
        stars = VGroup()
        for P, x in zip(Ps, xs):
            Mv = leavitt_MV(np.log10(P))
            base = 0.17 * (10 ** (-0.2 * (Mv + 3))) ** 0.6
            def mk(P=P, x=x, base=base):
                ph = t.get_value() / P
                dm = ceph_shape(ph)
                r = base * (1 + 0.12 * np.sin(TAU * (ph - 0.15)))
                col = interpolate_color(ManimColor("#ffd29a"), ManimColor("#fff6e6"), np.clip(-dm / 0.6 + 0.5, 0, 1))
                return glow_star(r, col, layers=5, glow=1.6 - 0.8 * dm).move_to([x, 1.45, 0])
            stars.add(always_redraw(mk))
        labs = VGroup(*[T(f"P = {P:g} d", size=18, color=SOFT).move_to([x, 0.6, 0]) for P, x in zip(Ps, xs)])
        self.add(stars)
        self.play(FadeIn(labs))
        self.say("Cepheids are pulsating yellow giants: they swell and shrink, brightening and dimming, with periods of "
                 "1 to 100 days.", wait=0)
        self.play(t.animate.set_value(40), run_time=8, rate_func=linear)
        self.catch_up()
        # light curve of the middle one
        lc = Plot(x_range=(0, 30), y_range=(-0.8, 0.8), width=4.6, height=1.4, xticks=((10, "10"), (20, "20"), (30, "30 d")),
                  yticks=(), xlabel="", ylabel="", tick_size=16).move_to([-3.6, -1.15, 0])
        lcl = T("light curve of the P = 10 d star (brighter ↑)", size=15, color=SOFT).next_to(lc, UP, buff=0.05)
        tt = ValueTracker(0)
        curve = always_redraw(lambda: lc.curve(np.linspace(0, max(0.05, tt.get_value()), 150),
                                               [-ceph_shape(x / 10.0) for x in np.linspace(0, max(0.05, tt.get_value()), 150)],
                                               color=ACCENT, stroke_width=3))
        self.play(FadeIn(lc), FadeIn(lcl))
        self.add(curve)
        self.play(tt.animate.set_value(30), t.animate.set_value(70), run_time=6, rate_func=linear)
        # P-L relation
        pl2 = Plot(x_range=(0, 2), y_range=(1, 7.5), width=4.6, height=3.3, xticks=((0, "1"), (1, "10"), (2, "100")),
                   yticks=((2, "−2"), (4, "−4"), (6, "−6")), xlabel="period (days, log scale)",
                   ylabel="absolute mag. M_V", tick_size=17, label_size=18).move_to([3.6, 0.2, 0])
        line = pl2.plot(lambda x: -leavitt_MV(x), color=ACCENT, stroke_width=4)
        dots = VGroup(*[Dot(pl2.c2p(np.log10(P), -leavitt_MV(np.log10(P))), radius=0.09, color=WHITE) for P in Ps])
        self.play(FadeIn(pl2), run_time=0.8)
        self.play(Create(line), LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.3))
        lw = M(r"M_V=-2.43\,(\log_{10}P_{\rm d}-1)-4.05", size=24, color=ACCENT)
        lw.move_to(pl2.c2p(0.08, 7.0), aligned_edge=UL)
        lwt = extra_tag(12).next_to(lw, UP, buff=0.05, aligned_edge=LEFT)
        self.play(FadeIn(lw), FadeIn(lwt))
        self.say("The key fact, the Leavitt law: brighter Cepheids pulsate more slowly. Measure the period, read off the "
                 "luminosity. A star whose true brightness you know is a standard candle.")
        self.say("The relation is calibrated with nearby Cepheids of known distance (parallax, clusters). "
                 "Bright giants (up to 10⁴–10⁵ L☉) can be picked out in galaxies 20–30 Mpc away.")
        hist = note_box("Henrietta Leavitt found the law in 1912 from Cepheids in the Small Magellanic Cloud,\n"
                        "all at the same distance. Hubble used it in 1924 to show Andromeda is a separate galaxy.\n"
                        "Calibration shown: HST parallaxes of galactic Cepheids (Benedict et al. 2007).",
                        size=15, extra=True, width=6.2)
        hist.to_edge(LEFT, buff=0.4).set_y(-1.25)
        self.play(FadeOut(lc), FadeOut(curve), FadeOut(lcl), FadeIn(hist))
        self.say("Why does it work? A bigger, more luminous star is less dense, and pulsation periods scale like "
                 "1/√(Gρ): low density means slow pulsation.", extra=1.0)
        self.clear_stage()

    # ------------------------------------------------------------------
    def secondary(self):
        h = T("Rung 4: secondary indicators", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # ---- Tully-Fisher ----
        tf = Plot(x_range=(1.9, 2.6), y_range=(9, 11.6), width=3.6, height=2.4,
                  xticks=((2, "100"), (2.3, "200"), (2.5, "300")), yticks=((9.5, "$10^{9.5}$"), (10.5, "$10^{10.5}$"), (11.5, "$10^{11.5}$")),
                  xlabel="rotation speed v_c (km/s, log)", ylabel="L (L☉)", tick_size=15, label_size=16).move_to([-3.9, 0.6, 0])
        rng = np.random.default_rng(5)
        lv = rng.uniform(1.95, 2.48, 26)
        lL = 10.4 + 4 * (lv - 2.25) + rng.normal(0, 0.12, 26)
        dots = VGroup(*[Dot(tf.c2p(x, y), radius=0.04, color="#9fc4ff") for x, y in zip(lv, lL)])
        fit = tf.plot(lambda x: 10.4 + 4 * (x - 2.25), x_range=(1.92, 2.52), color=WHITE, stroke_width=2)
        tfl = M(r"L\propto v_c^{4}", size=30, color="#9fc4ff").move_to(tf.c2p(2.05, 11.25))
        tft = T("spirals: Tully–Fisher", size=19, weight=BOLD).next_to(tf, UP, buff=0.12)
        self.play(FadeIn(tf), FadeIn(tft), LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.04), run_time=1.5)
        self.play(Create(fit), Write(tfl))
        fp = VGroup(T("ellipticals: fundamental plane /", size=17), T("Faber–Jackson  L ∝ σ⁴", size=17)).arrange(DOWN, buff=0.06)
        fp.next_to(tf, DOWN, buff=0.35).set_color(SOFT)
        self.play(FadeIn(fp))
        self.say("Tully–Fisher: a spiral's luminosity scales as its rotation speed to the fourth power. The rotation speed "
                 "comes from the width of its 21-cm line, which does not depend on distance. Compare L with the flux: distance.")
        self.say("Ellipticals have the same trick with their velocity dispersion σ (Faber–Jackson, refined into the "
                 "fundamental plane). Both were met in Part 5.")
        # ---- SN Ia ----
        sn = Plot(x_range=(-20, 60), y_range=(0, 1.5), width=5.0, height=2.5, xticks=((0, "0"), (20, "20"), (40, "40"), (60, "60 d")),
                  yticks=((0.5, "0.5"), (1.0, "1")), xlabel="days from peak", ylabel="flux (relative)", tick_size=15,
                  label_size=16).move_to([3.0, 0.7, 0])
        snt = T("Type Ia supernovae", size=19, weight=BOLD).next_to(sn, UP, buff=0.12)
        st = [0.8, 0.9, 1.0, 1.1, 1.2]
        cols = ["#4ea8ff", "#7fd1b9", WHITE, ACCENT, "#ff9f43"]
        corr = ValueTracker(0)

        def lcs():
            g = VGroup()
            c = corr.get_value()
            for s, col in zip(st, cols):
                peak = 10 ** (-0.4 * (-1.5 * (s - 1)))          # broader = brighter (Phillips-like, ~1.5 mag per unit stretch)
                xs = np.linspace(-20, 60, 120)
                eff_s = s ** (1 - c)
                amp = peak ** (1 - c)
                g.add(sn.curve(xs, amp * sn_template(xs / eff_s), color=col, stroke_width=3))
            return g
        L = always_redraw(lcs)
        self.play(FadeIn(sn), FadeIn(snt))
        self.add(L)
        self.say("Type Ia supernovae: exploding white dwarfs near the Chandrasekhar mass (Part 3), so nearly identical "
                 "bombs, and bright enough to see across the Universe, beyond z = 1.")
        wl = T("broader light curve = brighter peak", size=17, color=ACCENT).next_to(sn, DOWN, buff=0.3)
        self.play(FadeIn(wl))
        self.say("They are not perfectly uniform, but the peak luminosity correlates with the light-curve width. "
                 "Stretch each curve to a common width and rescale: they collapse onto one template.", wait=0)
        self.play(corr.animate.set_value(1), run_time=4)
        self.catch_up()
        ex = note_box("Width–luminosity ('Phillips') relation, 1993; after correction the peak\n"
                      "M_B ≈ −19.3 has a scatter of only ~0.15 mag (7% in distance).", size=15, extra=True)
        ex.next_to(wl, DOWN, buff=0.1)
        self.play(FadeIn(ex))
        self.say("After this correction, Type Ia supernovae are standard candles to about 7% in distance, calibrated in "
                 "nearby galaxies that also contain Cepheids.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def light_echo(self):
        h = T("A geometric check: SN 1987A's light echo", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-3.4, 0.4, 0])
        Rr = 1.6
        # ring seen inclined (i ≈ 43°), drawn as an ellipse; near side at the bottom
        inc = np.radians(43)
        ring = Ellipse(width=2 * Rr, height=2 * Rr * np.cos(inc), color="#5b6275", stroke_width=6).move_to(C)
        sn = glow_star(0.12, "#fff3b0").move_to(C)
        self.play(Create(ring), FadeIn(sn, scale=3))
        flash = ValueTracker(0)
        sph = always_redraw(lambda: Circle(radius=max(0.01, flash.get_value() * Rr), stroke_color="#fff3b0",
                                           stroke_width=2, stroke_opacity=max(0, 1 - flash.get_value() * 0.6)).move_to(C))
        lit = always_redraw(lambda: Ellipse(width=2 * Rr, height=2 * Rr * np.cos(inc), stroke_width=6,
                                            color=interpolate_color(ManimColor("#5b6275"), ManimColor("#ffd166"),
                                                                    np.clip(flash.get_value() - 0.9, 0, 0.1) * 10)).move_to(C))
        self.add(sph, lit)
        self.say("In 1987 a supernova exploded in the Large Magellanic Cloud. A ring of gas, thrown off by the star "
                 "thousands of years earlier, surrounded it.", wait=0)
        self.play(flash.animate.set_value(1.05), run_time=4, rate_func=linear)
        self.play(FadeOut(sph), run_time=0.5)
        self.catch_up()
        self.say("The flash took a time t to travel out to the ring and light it up. The ring started glowing about "
                 "240 days after the explosion, so its physical radius is R = c t.")
        # geometry triangle on the right
        E = np.array([4.8, -1.2, 0])
        top = np.array([0.6, 1.6, 0])
        bot = np.array([0.6, -0.2, 0])
        mid = (top + bot) / 2
        tri = VGroup(Line(E, top, color=SOFT), Line(E, bot, color=SOFT), Line(top, bot, color=ACCENT, stroke_width=5))
        Rl = M(r"R=ct", size=28, color=ACCENT).next_to(Line(top, bot), LEFT, buff=0.1)
        Dl = M(r"D", size=28).move_to((E + mid) / 2 + DOWN * 0.3)
        arc = Arc(radius=1.2, start_angle=np.arctan2(*(top - E)[[1, 0]]), angle=-0.36, arc_center=E, color=WHITE)
        th = M(r"\theta", size=26).move_to(E + 1.45 * (mid - E) / np.linalg.norm(mid - E) + UP * 0.05)
        el = T("Earth", size=16, color=SOFT).next_to(E, DOWN, buff=0.1)
        self.play(Create(tri), FadeIn(Rl), FadeIn(Dl), Create(arc), FadeIn(th), FadeIn(el))
        calc = VGroup(
            M(r"R=c\,t=(3\times10^{10})(240\times86400)\,\mathrm{cm}=6.2\times10^{17}\,\mathrm{cm}=0.20\,\mathrm{pc}", size=24),
            M(r"\theta=0.85''=4.1\times10^{-6}\,\mathrm{rad}", size=24),
            M(r"D_{\rm LMC}=\frac{ct}{\theta}=\frac{0.20\,\mathrm{pc}}{4.1\times10^{-6}}\approx 49\,\mathrm{kpc}\approx50\,\mathrm{kpc}",
              size=28, color=ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([2.2, -1.7, 0])
        calc.scale_to_fit_width(min(calc.width, 8.2))
        self.play(FadeOut(VGroup(tri, Rl, Dl, arc, th, el)))
        calc.move_to([2.6, 0.9, 0])
        for c in calc:
            self.play(Write(c), run_time=1.3)
        self.say("Its angular radius on the sky is 0.85 arcseconds. Physical size over angular size gives the "
                 "distance: about 49 kpc, which the notes round to 50 kpc. My calculation agrees.", extra=0.5)
        inc_note = note_box("The ring is tilted (~43°): its near side lights up first, its far side last.\n"
                            "Averaging the two delays gives R/c, the 240 d used here.", size=15, extra=True)
        inc_note.next_to(calc, DOWN, buff=0.35)
        self.play(FadeIn(inc_note))
        self.say("No candles, no calibration: pure geometry, and it agrees with the Cepheid distance to the LMC, "
                 "the anchor of the whole ladder.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def worked_example(self):
        h = T("HW5-type procedure: a Cepheid in an unknown galaxy", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        tag = T("illustrative numbers (not from the HW)", size=15, color=SOFT).next_to(h, DOWN, buff=0.08)
        self.play(FadeIn(tag))
        # (a) light curve with noisy points
        P, mbar = 30.0, 26.3
        lc = Plot(x_range=(0, 90), y_range=(-0.75, 0.75), width=5.4, height=2.2,
                  xticks=((30, "30"), (60, "60"), (90, "90 d")), yticks=((-0.5, "26.8"), (0, "26.3"), (0.5, "25.8")),
                  xlabel="", ylabel="m", tick_size=15, label_size=17).move_to([-3.3, 1.35, 0])
        rng = np.random.default_rng(2)
        obs_t = np.sort(rng.uniform(0, 90, 34))
        obs_m = -ceph_shape(obs_t / P) + rng.normal(0, 0.05, 34)
        dots = VGroup(*[Dot(lc.c2p(a, b), radius=0.045, color=WHITE) for a, b in zip(obs_t, obs_m)])
        a_lab = T("(a)", size=22, color=ACCENT, weight=BOLD).next_to(lc, LEFT, buff=0.7).shift(UP * 0.8)
        self.play(FadeIn(lc), FadeIn(a_lab))
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.06), run_time=2.5)
        fitc = lc.curve(np.linspace(0, 90, 300), [-ceph_shape(x / P) for x in np.linspace(0, 90, 300)], color=ACCENT)
        self.play(Create(fitc))
        aa = M(r"P=30\ \mathrm{d},\quad \langle m\rangle=26.3", size=28, color=ACCENT).next_to(lc, DOWN, buff=0.2)
        self.play(Write(aa))
        self.say("(a) Image the galaxy over a few months and measure the Cepheid's brightness each night: the light curve "
                 "gives the period, here 30 days, and the mean apparent magnitude, 26.3.")
        Mv = leavitt_MV(np.log10(P))
        bb = VGroup(M(r"M_V=-2.43(\log 30-1)-4.05=" + f"{Mv:.2f}", size=26),
                    M(r"m-M=26.3-(" + f"{Mv:.2f}" + r")=31.5", size=26),
                    M(r"d=10^{(m-M)/5+1}\,\mathrm{pc}=2.0\times10^{7}\,\mathrm{pc}=20\ \mathrm{Mpc}", size=26, color=ACCENT)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.4, 1.4, 0])
        b_lab = T("(b)", size=22, color=ACCENT, weight=BOLD).next_to(bb, LEFT, buff=0.2).align_to(bb, UP)
        self.play(FadeIn(b_lab))
        for b in bb:
            self.play(Write(b), run_time=1.1)
        self.say("(b) The calibrated period–luminosity relation gives its absolute magnitude, −5.2. The distance modulus "
                 "m − M = 31.5 gives d = 20 Mpc. (Equivalently, d = √(L/4πF) with L from the P–L relation.)")
        # (c) spectrum with Halpha shifted
        sp = Plot(x_range=(650, 665), y_range=(0, 1.2), width=5.4, height=1.7, xticks=((652, "652"), (656.3, "656.3"), (660, "660 nm")),
                  yticks=(), tick_size=15).move_to([-3.3, -1.25, 0])
        zz = 1420 / C_KMS
        lobs = 656.28 * (1 + zz)
        sh = ValueTracker(0)
        def spec_f():
            lc_ = 656.28 + sh.get_value() * (lobs - 656.28)
            xs = np.linspace(650, 665, 300)
            return sp.curve(xs, 0.15 + 0.85 * np.exp(-(xs - lc_) ** 2 / 0.06), color="#ef4444", stroke_width=3)
        spec = always_redraw(spec_f)
        rest = DashedLine(sp.c2p(656.28, 0), sp.c2p(656.28, 1.2), color=SOFT, stroke_width=2)
        c_lab = T("(c)", size=22, color=ACCENT, weight=BOLD).next_to(sp, LEFT, buff=0.35).shift(UP * 0.5)
        hal = T("Hα emission", size=15, color="#ef4444").move_to(sp.c2p(662.5, 1.0))
        self.play(FadeIn(sp), FadeIn(rest), FadeIn(c_lab), FadeIn(hal))
        self.add(spec)
        self.play(sh.animate.set_value(1), run_time=2)
        cc = M(r"z=\frac{\Delta\lambda}{\lambda}=\frac{3.1}{656.3}=4.7\times10^{-3},\quad v=cz=1420\ \mathrm{km\,s^{-1}}",
               size=24).move_to([3.2, -0.45, 0])
        self.play(Write(cc))
        self.say("(c) A spectrum of the galaxy: the hydrogen-alpha line, emitted at 656.3 nm, arrives at 659.4 nm. "
                 "z = Δλ/λ = 0.0047, so v = cz = 1420 km/s (fine for z ≪ 1).")
        dd = VGroup(M(r"H_0=\frac{v}{d}=\frac{1420\ \mathrm{km/s}}{20\ \mathrm{Mpc}}=71\ \mathrm{km\,s^{-1}\,Mpc^{-1}}", size=26, color=KEY),
                    M(r"t_0\sim\frac{1}{H_0}\approx 14\ \mathrm{Gyr}", size=26, color=KEY)).arrange(DOWN, buff=0.15)
        dd.move_to([3.2, -1.42, 0])
        d_lab = T("(d)", size=22, color=ACCENT, weight=BOLD).next_to(dd, LEFT, buff=0.2)
        self.play(FadeIn(d_lab), Write(dd[0]))
        self.play(Write(dd[1]))
        self.say("(d) Divide: H₀ = v/d = 71 km/s/Mpc, and the age of the Universe is roughly 1/H₀ ≈ 14 billion years. "
                 "Four measurements (time, brightness, wavelength, a calibration) give the age of everything.", extra=1.0)
        tens = note_box("Today's ladder (Cepheids + SN Ia) gives H₀ ≈ 73 km/s/Mpc, while the CMB with ΛCDM gives\n"
                        "67.4: the unresolved 'Hubble tension'. The notes use 70–71, in between.", size=15, extra=True)
        tens.move_to([0, 2.95, 0])
        self.play(FadeOut(tag), FadeOut(h), FadeIn(tens))
        self.say("Modern ladders and the microwave background disagree slightly on H₀, 73 versus 67: one of the "
                 "big open questions in cosmology today.", extra=1.0)
        self.clear_stage()
