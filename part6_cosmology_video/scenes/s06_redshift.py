from common import *
from scipy.optimize import brentq

C_H0_GLY = C_KMS / H0_KMS * MPC_CM / LY / 1e9          # c/H0 = 13.8 Gly
T0_LCDM = age_at_z(0)                                  # 13.45 Gyr with the notes' parameters
T0_EDS = 2 / 3 * T_HUBBLE_GYR                          # 9.18 Gyr


class S06_Redshift(LessonScene):
    """Section 6: cosmological redshift, time dilation, surface brightness, Doppler vs expansion, lookback, horizon."""

    def construct(self):
        self.section(6, "Cosmological redshift", "lectures Nov. 24, Dec. 1 · Maoz §10.1")
        self.stretching()
        self.derivation()
        self.time_dilation()
        self.surface_brightness()
        self.doppler()
        self.multiply()
        self.lookback()
        self.horizon()
        self.end_scene()

    # ------------------------------------------------------------------
    def stretching(self):
        h = T("Light waves stretch along with space", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        a_em = 1 / 3
        a = ValueTracker(a_em)
        XO, Y, L0 = 5.7, 1.05, 10.0          # observer x, strip height, comoving length (scene units at a = 1)
        lam0 = 0.30                           # emitted wavelength on screen at a = a_em

        def scene_strip():
            av = a.get_value()
            u = (av - a_em) / (1 - a_em)
            g = VGroup()
            for k in range(0, 40):
                x = XO - av * k * 0.5
                if x < -7.0:
                    break
                g.add(Line([x, Y - 0.75, 0], [x, Y + 0.75, 0], color=GREY_D, stroke_width=1))
            xe = XO - av * L0
            g.add(galaxy_dot(0.28, "#ffe7c4", seed=3).move_to([xe, Y, 0]))
            g.add(T("emitting galaxy", size=16, color=SOFT).move_to([xe, Y - 1.0, 0]))
            xp = XO - av * L0 * (1 - u)
            lam = lam0 * av / a_em
            x0 = max(xe, xp - 3 * lam)
            if xp - x0 > 0.05:
                col = lam_color(400 * av / a_em)
                g.add(wave_path(x0, xp, Y, lam, amp=0.28, phase=-TAU * (xp - x0) / lam, color=col, width=4))
            return g
        S = always_redraw(scene_strip)
        me = VGroup(galaxy_dot(0.22, "#cfe0ff", seed=7), T("us", size=16, color=SOFT).shift(DOWN * 1.0)).move_to([XO, Y - 0.5, 0])
        me[0].move_to([XO, Y, 0])
        self.add(S, me)
        # readouts and spectrum bar
        def readout():
            av = a.get_value()
            return VGroup(T(f"scale factor a = {av:.2f}", size=22, color=ACCENT),
                          T(f"λ = {400 * av / a_em:.0f} nm", size=22, color=lam_color(400 * av / a_em)),
                          T(f"λ / λ_em = {av / a_em:.2f}", size=22)).arrange(RIGHT, buff=0.8).move_to([0, -0.45, 0])
        R = always_redraw(readout)
        lo, hi = 350, 1300
        bar = VGroup(*[Rectangle(width=11 / 95, height=0.3, stroke_width=0, fill_opacity=1,
                                 fill_color=lam_color(lo + (hi - lo) * (i + 0.5) / 95)).move_to([-5.5 + 11 * (i + 0.5) / 95, -1.35, 0])
                       for i in range(95)])
        lx = lambda l: -5.5 + 11 * (l - lo) / (hi - lo)
        bt = VGroup(*[VGroup(Line([lx(l), -1.5, 0], [lx(l), -1.58, 0], color=SOFT),
                             T(f"{l}", size=14, color=SOFT).move_to([lx(l), -1.72, 0])) for l in (400, 600, 800, 1000, 1200)])
        vis = VGroup(T("visible", size=14, color=SOFT).move_to([lx(550), -1.0, 0]),
                     T("infrared", size=14, color=SOFT).move_to([lx(1050), -1.0, 0]))
        bl = T("wavelength (nm)", size=15, color=SOFT).move_to([lx(1200) + 0.9, -1.72, 0])
        mk = always_redraw(lambda: Triangle(color=WHITE, fill_opacity=1).scale(0.09).rotate(PI)
                           .move_to([lx(400 * a.get_value() / a_em), -1.08, 0]))
        self.play(FadeIn(R), FadeIn(bar), FadeIn(bt), FadeIn(vis), FadeIn(bl), FadeIn(mk))
        self.say("A galaxy emits violet light at 400 nm when the Universe is a third of its present size. Watch the wave "
                 "as it travels towards us through expanding space.", wait=0)
        self.wait(1.5)
        self.play(a.animate.set_value(1.0), run_time=9, rate_func=linear)
        self.catch_up()
        self.say("Its wavelength grew in exact proportion to the scale factor: space tripled, so the wave tripled, "
                 "from 400 nm violet to 1200 nm infrared. That is the cosmological redshift.")
        self.say("Intuition: draw a wave on a rubber band and stretch the band. Nothing 'Doppler shifts' it at emission; "
                 "the stretching happens during the whole journey.", extra=0.3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def derivation(self):
        h = T("Why λ ∝ R: two successive crests", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        steps = VGroup(
            M(r"ds^2=0,\ \ d\Omega=0:\quad c\,dt=R(t)\,dr", size=32),
            M(r"\int_{t_{\rm em}}^{t_0}\frac{c\,dt}{R(t)}=r\quad(\text{fixed: comoving galaxies})", size=32),
            M(r"\int_{t_{\rm em}+\delta t_{\rm em}}^{t_0+\delta t_0}\frac{c\,dt}{R(t)}=r\ \Rightarrow\ \frac{c\,\delta t_{\rm em}}{R(t_{\rm em})}=\frac{c\,\delta t_0}{R(t_0)}", size=32),
            M(r"\lambda=c\,\delta t\quad\Rightarrow\quad\frac{\lambda_{\rm obs}}{\lambda_{\rm em}}=\frac{R(t_0)}{R(t_{\rm em})}", size=32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        if steps.width > 8.6:
            steps.scale_to_fit_width(8.6)
        if steps.height > 3.05:
            steps.scale_to_fit_height(3.05)
        steps.move_to([-2.2, 2.62, 0], aligned_edge=UP)
        caps = ["Light travels on null paths, ds = 0. For a radial ray the FLRW metric gives c dt = R(t) dr: in a time dt "
                "light crosses a comoving distance c dt / R.",
                "Add up the comoving steps from emission to reception. The total is the comoving distance r between the "
                "galaxies, which does not change.",
                "The next crest leaves δt_em later and arrives δt₀ later, and covers the same r. Subtract the two integrals: "
                "only the thin slices at the two ends survive.",
                "A crest spacing in time δt is a wavelength λ = c δt. So wavelengths scale with R."]
        for s_, c in zip(steps, caps):
            self.play(Write(s_), run_time=1.4)
            self.say(c)
        key = M(r"1+z\equiv\frac{\lambda_{\rm obs}}{\lambda_{\rm em}}=\frac{R(t_0)}{R(t_{\rm em})}=\frac{1}{a(t_{\rm em})}",
                size=44, color=KEY).move_to([-2.2, -1.5, 0])
        self.play(Write(key), Create(key_box(key, "KEY RESULT  (13)")))
        self.say("Key result (13): one plus the redshift is the factor by which the Universe has grown since the light left. "
                 "Measuring a spectrum tells you directly how big the Universe was then.", extra=0.5)
        rows = [("z", "a = 1/(1+z)", ""), ("0.1", "0.91", "nearby clusters"), ("1", "0.50", "half today's size"),
                ("3", "0.25", "young galaxies"), ("1100", "0.0009", "the CMB (§7)")]
        tab = VGroup()
        for i, (z, a_, d) in enumerate(rows):
            col = ACCENT if i == 0 else WHITE
            tab.add(VGroup(T(z, size=20, color=col).move_to([3.3, 0, 0]), T(a_, size=20, color=col).move_to([4.6, 0, 0]),
                           T(d, size=16, color=SOFT).move_to([6.0, 0, 0])).shift(UP * (1.9 - 0.5 * i)))
        tab.shift(LEFT * 0.35)
        line = Line([2.75, 1.65, 0], [6.85, 1.65, 0], color=GREY_D, stroke_width=1.5)
        self.play(FadeIn(tab[0]), Create(line))
        for r_ in tab[1:]:
            self.play(FadeIn(r_, shift=0.1 * LEFT), run_time=0.5)
        self.say("Orders of magnitude: at z = 1 the Universe was half its present size; the microwave background, at "
                 "z ≈ 1100, comes from when it was a thousand times smaller.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def time_dilation(self):
        h = T("Time intervals stretch too: (1 + z) time dilation", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # pulses: emitted every 1 unit, received every (1+z)
        z = 1.0
        top, bot = 1.95, 0.95
        e_line = Line([-3.6, top, 0], [6.4, top, 0], color=GREY_D)
        o_line = Line([-3.6, bot, 0], [6.4, bot, 0], color=GREY_D)
        el = T("emitted\n(galaxy's clock)", size=16, color=SOFT, line_spacing=0.85).next_to(e_line, LEFT, buff=0.3)
        ol = T("received (our clock)\nz = 1", size=16, color=SOFT, line_spacing=0.85).next_to(o_line, LEFT, buff=0.3)
        self.play(Create(e_line), Create(o_line), FadeIn(el), FadeIn(ol))
        ticks_e = VGroup(*[Line([-3.3 + 0.95 * k, top - 0.12, 0], [-3.3 + 0.95 * k, top + 0.12, 0], color=ACCENT, stroke_width=4)
                           for k in range(11)])
        ticks_o = VGroup(*[Line([-3.3 + 0.95 * (1 + z) * k, bot - 0.12, 0], [-3.3 + 0.95 * (1 + z) * k, bot + 0.12, 0], color=RED_SH,
                                stroke_width=4) for k in range(6)])
        conn = VGroup(*[DashedLine(ticks_e[k].get_center(), ticks_o[k].get_center(), color=GREY_B, stroke_width=1.2,
                                   dash_length=0.06) for k in range(6)])
        self.say("The same argument works for any two events, not just wave crests. If the galaxy sends a flash every "
                 "second, we receive them every (1 + z) seconds.", wait=0)
        self.play(LaggedStart(*[Create(t) for t in ticks_e], lag_ratio=0.15), run_time=2)
        self.play(LaggedStart(*[AnimationGroup(Create(c), Create(t)) for c, t in zip(conn, ticks_o)], lag_ratio=0.3), run_time=3)
        self.catch_up()
        # SN light curve stretching
        plot = Plot(x_range=(-20, 120), y_range=(0, 1.1), width=6.8, height=2.4,
                    xticks=((0, "0"), (40, "40"), (80, "80"), (120, "120")), yticks=((1, "peak"),),
                    xlabel="observed days since peak", ylabel="brightness", tick_size=15, label_size=16).move_to([-2.2, -1.0, 0])
        tmpl = lambda t: np.where(t < 0, np.exp(-(t / 9.0) ** 2), 0.72 * np.exp(-t / 28.0) + 0.28 * np.exp(-(t / 10.0) ** 2))
        zt = ValueTracker(0.0)
        ref = plot.plot(lambda t: float(tmpl(np.array(t))), color=GREY_B, stroke_width=2)
        live = always_redraw(lambda: plot.plot(lambda t: float(tmpl(np.array(t) / (1 + zt.get_value()))), color=RED_SH,
                                               stroke_width=4))
        zl = always_redraw(lambda: T(f"z = {zt.get_value():.2f}:  width × {1 + zt.get_value():.2f}", size=20, color=RED_SH)
                           .move_to(plot.c2p(85, 0.95)))
        rl = T("z = 0 (nearby)", size=15, color=GREY_B).move_to(plot.c2p(85, 0.72))
        self.play(FadeIn(plot), Create(ref), FadeIn(rl))
        self.add(live, zl)
        nb = note_box("Seen for real: Type Ia supernova light curves\nat z ≈ 0.5–1 are broader by exactly (1 + z)\n"
                      "(Goldhaber et al. 2001; Blondin et al. 2008).\nA 'tired light' theory would not do this.",
                      size=15, extra=True).move_to([4.6, -0.95, 0])
        self.say("A clean test: supernova light curves. A Type Ia supernova rises and fades in a few weeks; at z = 1 "
                 "the whole movie plays twice as slowly.", wait=0)
        self.play(zt.animate.set_value(1.0), run_time=5)
        self.catch_up()
        self.play(FadeIn(nb))
        self.say("This is exactly what is observed. It proves the redshift really is a stretching of everything that "
                 "travels to us, and not light losing energy on the way.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def surface_brightness(self):
        h = T("Surface brightness dims as (1 + z)⁻⁴", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        factors = [("each photon arrives with\nless energy", r"\frac{1}{1+z}"),
                   ("photons arrive\nless often", r"\frac{1}{1+z}"),
                   ("source looks bigger (it was closer\nwhen the light left): light spread\nover a larger patch of sky",
                    r"\frac{1}{(1+z)^2}")]
        tiles = VGroup()
        for txt, tex in factors:
            tiles.add(VGroup(M(tex, size=40, color=ACCENT), T(txt, size=16, color=SOFT, line_spacing=0.85)).arrange(DOWN, buff=0.15))
        times = [M(r"\times", size=40) for _ in range(2)]
        eq = M(r"=\ \frac{1}{(1+z)^4}", size=44, color=KEY)
        row = VGroup(tiles[0], times[0], tiles[1], times[1], tiles[2], eq).arrange(RIGHT, buff=0.35).move_to([0, 1.55, 0])
        for k, m in enumerate([tiles[0], times[0], tiles[1], times[1], tiles[2], eq]):
            self.play(FadeIn(m, shift=0.1 * UP), run_time=0.6)
            if k == 0:
                self.say("Surface brightness, the flux per unit solid angle, loses four powers of (1 + z). Two come from "
                         "the photons: each one is redshifted, and they arrive spread out in time.", wait=0)
            if k == 4:
                self.catch_up()
                self.say("Two more come from geometry: the galaxy was closer when the light left, so it covers a larger "
                         "angle than its present distance suggests, diluting the light over more sky.", wait=0)
        self.catch_up()
        # a dimming galaxy with a z slider and a bar chart
        zt = ValueTracker(0.0)
        gal = spiral_galaxy(R=0.95, seed=4)
        gal.move_to([-3.6, -0.95, 0])
        cover = Circle(radius=1.15, stroke_width=0, fill_color=BG).move_to(gal)
        cover.add_updater(lambda m: m.set_fill(BG, opacity=1 - max(0.03, (1 + zt.get_value()) ** -4) ** 0.5))
        self.add(gal, cover)
        plot = Plot(x_range=(0, 3), y_range=(0, 1.05), width=4.4, height=1.9, xticks=(0, 1, 2, 3), yticks=((1, "1"), (0.5, "0.5")),
                    xlabel="z", ylabel="relative SB", tick_size=15, label_size=16).move_to([2.6, -1.0, 0])
        curve = plot.plot(lambda z: (1 + z) ** -4, color=KEY, stroke_width=3)
        dot = always_redraw(lambda: Dot(plot.c2p(zt.get_value(), (1 + zt.get_value()) ** -4), radius=0.07, color=KEY))
        rd = always_redraw(lambda: T(f"z = {zt.get_value():.1f}:  SB × {(1 + zt.get_value()) ** -4:.3f}", size=20, color=KEY)
                           .move_to([-3.6, 0.35, 0]))
        self.play(FadeIn(plot), Create(curve), FadeIn(rd), FadeIn(dot))
        self.say("At z = 1 a galaxy's surface brightness is already 16 times lower; at z = 3, 256 times. This is why "
                 "distant galaxies are so hard to see.", wait=0)
        self.play(zt.animate.set_value(3.0), run_time=6, rate_func=linear)
        self.catch_up()
        nb = note_box("The 'Tolman test' checks this law against\ngalaxies; it confirms (1 + z)⁻⁴ once galaxy\n"
                      "evolution is allowed for (Lubin & Sandage 2001).", size=14, extra=True).move_to([2.8, 1.55 - 2.35, 0])
        nb.next_to(plot, UP, buff=0.1).shift(RIGHT * 0.2)
        cover.clear_updaters()
        self.play(FadeOut(row), FadeIn(nb))
        self.say("In a static Universe surface brightness would not depend on distance at all (that was the heart of "
                 "Olbers' paradox in §1). Expansion is another reason the night sky is dark.", extra=0.3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def doppler(self):
        h = T("Cosmological redshift vs the Doppler effect", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        sr = M(r"\text{SR Doppler:}\ \ \lambda_{\rm obs}=\lambda_{\rm em}\sqrt{\frac{1+\beta}{1-\beta}},\ \ \beta=\frac vc",
               size=32).move_to([-3.2, 2.15, 0])
        lim = M(r"z\ll1:\ \ z\approx\frac vc\ \Rightarrow\ cz=H_0d", size=32).next_to(sr, RIGHT, buff=0.7)
        self.play(Write(sr))
        self.say("Compare the special-relativistic Doppler shift of a source moving away at speed v. Expand it for small β: "
                 "z ≈ v/c. Same for the cosmological redshift, so for nearby galaxies cz = H₀d.")
        self.play(Write(lim))
        # plot z vs present proper distance d (Gly)
        plot = Plot(x_range=(0, 30), y_range=(0, 5), width=6.4, height=3.0, xticks=(0, 10, 20, 30), yticks=(1, 2, 3, 4, 5),
                    xlabel="distance today  d  (billion light years)", ylabel="redshift z", tick_size=15,
                    label_size=16).move_to([-2.6, -0.3, 0])
        zz = np.linspace(0, 5, 260)
        dd = np.array([comoving_dist(z) * C_H0_GLY for z in zz])
        lin = plot.plot(lambda d: d / C_H0_GLY, color=GREY_B, stroke_width=2.5)
        dop = plot.curve(*zip(*[(d, np.sqrt((1 + d / C_H0_GLY) / (1 - d / C_H0_GLY)) - 1)
                                for d in np.linspace(0, C_H0_GLY * 0.995, 300)]), color=BLUE_SH, stroke_width=3)
        cos = plot.curve(dd, zz, color=RED_SH, stroke_width=4)
        labs = VGroup(T("cz = H₀d (linear law)", size=16, color=GREY_B), T("SR Doppler with v = H₀d", size=16, color=BLUE_SH),
                      T("expanding Universe (ΛCDM)", size=16, color=RED_SH)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        labs.scale(0.9).move_to(plot.c2p(0.8, 4.3), aligned_edge=LEFT)
        self.play(FadeIn(plot), Create(lin), FadeIn(labs[0]))
        self.play(Create(dop), FadeIn(labs[1]))
        self.play(Create(cos), FadeIn(labs[2]))
        self.say("Near the origin the three agree. Far away they part: the Doppler formula, forced to give v < c, shoots "
                 "to infinity at d = c/H₀; the true redshift grows smoothly.", extra=0.3)
        zc = brentq(lambda z: comoving_dist(z) - 1, 0.5, 3)
        vline = DashedLine(plot.c2p(C_H0_GLY, 0), plot.c2p(C_H0_GLY, 5), color=ACCENT, stroke_width=2)
        vl = T(f"v_rec = H₀d = c\nd = c/H₀ = {C_H0_GLY:.1f} Gly", size=15, color=ACCENT, line_spacing=0.85).next_to(vline.get_top(), RIGHT, buff=0.1).shift(DOWN * 0.35)
        cd = Dot(plot.c2p(C_H0_GLY, zc), color=ACCENT, radius=0.07)
        cl = T(f"z = {zc:.2f}", size=16, color=ACCENT).next_to(cd, RIGHT, buff=0.1)
        self.play(Create(vline), FadeIn(vl), FadeIn(cd), FadeIn(cl))
        # slider with readouts
        zt = ValueTracker(0.2)
        dot = always_redraw(lambda: Dot(plot.c2p(comoving_dist(zt.get_value()) * C_H0_GLY, zt.get_value()), radius=0.08, color=RED_SH))

        def rd():
            z = zt.get_value()
            d = comoving_dist(z)
            b_sr = ((1 + z) ** 2 - 1) / ((1 + z) ** 2 + 1)
            return VGroup(T(f"z = {z:.2f}", size=22, color=RED_SH),
                          T(f"d today = {d * C_H0_GLY:.1f} Gly", size=20),
                          T(f"recession speed H₀d = {d:.2f} c", size=20, color=ACCENT if d > 1 else WHITE),
                          T(f"(naive SR reading: v = {b_sr:.2f} c)", size=17, color=BLUE_SH)
                          ).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([4.6, -0.35, 0])
        R = always_redraw(rd)
        self.add(dot, R)
        self.say(f"The rate at which a galaxy's distance grows is H₀d. It reaches c at d = c/H₀, which is z ≈ {zc:.2f}. "
                 "Beyond that, galaxies recede faster than light, and we still see them.", wait=0)
        self.play(zt.animate.set_value(4.8), run_time=8, rate_func=linear)
        self.catch_up()
        nb = note_box("No contradiction with relativity: nothing\noutruns light locally. It is space between us\n"
                      "that grows; z is not a velocity in the SR sense.", size=16, color=ACCENT)
        nb.scale_to_fit_width(min(nb.width, 4.4)).move_to([4.6, -1.75, 0])
        self.play(FadeIn(nb))
        self.say("No contradiction with relativity: nothing ever passes a local light ray. At large z the redshift is not "
                 "a velocity at all, so 'recession speeds' larger than c are allowed, exactly as the notes say.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def multiply(self):
        h = T("Redshifts multiply", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        eq = M(r"1+z_{\rm tot}=(1+z_{\rm cosm})\,(1+z_{\rm Doppler})\,(1+z_{\rm grav})", size=40, color=ACCENT).move_to(UP * 2.1)
        self.play(Write(eq))
        self.say("Different redshifts do not add, they multiply: each one stretches the wavelength by a factor, one after "
                 "the other. Follow light from a star in a galaxy in the Coma cluster.")
        stages = [("leaves the star's surface", "gravitational:  1 + 2×10⁻⁶  (Sun-like star, GM/Rc²)", 1.0, 1.0),
                  ("the galaxy moves within Coma", "Doppler:  1 + v/c = 1.0033  (v = 1000 km/s away)", 1.25, 1.0033),
                  ("crosses expanding space to us", "cosmological:  1 + z = 1.023  (Coma, d ≈ 100 Mpc)", 1.6, 1.023)]
        y = 1.1
        lam = 0.42
        prev = wave_path(-5.8, -3.2, y, lam, amp=0.18, color=lam_color(450))
        lab0 = T("emitted", size=16, color=SOFT).next_to(prev, LEFT, buff=0.2)
        self.play(Create(prev), FadeIn(lab0))
        tot = 1.0
        for k, (what, fac, vis, f) in enumerate(stages):
            tot *= f
            yy = y - 0.85 * (k + 1)
            w = wave_path(-5.8, -3.2, yy, lam * vis, amp=0.18, color=lam_color(450 * vis))
            arr = Arrow([-4.5, yy + 0.65, 0], [-4.5, yy + 0.25, 0], buff=0, color=GREY_B, stroke_width=3, max_tip_length_to_length_ratio=0.35)
            t1 = T(what, size=17, color=WHITE).move_to([0.2, yy + 0.12, 0], aligned_edge=LEFT)
            t2 = T(fac, size=16, color=SOFT).move_to([0.2, yy - 0.18, 0], aligned_edge=LEFT)
            self.play(Create(arr), TransformFromCopy(prev, w), FadeIn(t1), FadeIn(t2), run_time=1.2)
            prev = w
        ex = T("(stretching exaggerated on screen)", size=14, color=SOFT).move_to([-4.5, -2.05, 0])
        res = M(r"1+z_{\rm tot}=1.000002\times1.0033\times1.023=1.0264", size=34, color=KEY).move_to([3.0, -2.0, 0])
        self.play(FadeIn(ex), Write(res))
        self.say("Multiply: 1 + z_tot = 1.0264. For such small shifts the z's very nearly add (0.023 + 0.0033), but at "
                 "large z only the product is right.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def lookback(self):
        h = T("Looking far away = looking back in time", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        items = [("the Sun", "8.3 light-minutes", "as it was 8 min ago"),
                 ("Andromeda", "2.5 million ly", "2.5 Myr ago"),
                 ("Coma cluster", "z = 0.023", "0.3 Gyr ago"),
                 ("a distant galaxy", "z = 1", f"{T0_LCDM - age_at_z(1):.1f} Gyr ago"),
                 ("the CMB", "z ≈ 1100", "13.4 Gyr ago")]
        row = VGroup()
        for k, (a, b, c) in enumerate(items):
            row.add(VGroup(T(a, size=18, color=ACCENT), T(b, size=15, color=SOFT), T(c, size=17)).arrange(DOWN, buff=0.08))
        row.arrange(RIGHT, buff=0.55).move_to(UP * 2.15)
        arrows = VGroup(*[Arrow(row[k].get_right(), row[k + 1].get_left(), buff=0.08, color=GREY_D, stroke_width=2,
                                max_tip_length_to_length_ratio=0.2) for k in range(4)])
        self.say("Light takes time to reach us, so the farther we look, the older the light. A telescope is a time "
                 "machine: lookback time t₀ − t_em.", wait=0)
        for k, r_ in enumerate(row):
            self.play(FadeIn(r_, shift=0.1 * LEFT), *([Create(arrows[k - 1])] if k else []), run_time=0.6)
        self.catch_up()
        # age of the Universe when the light left, vs z (log axis)
        lz = lambda z: np.log10(1 + z)
        plot = Plot(x_range=(0, lz(1100)), y_range=(0, 14), width=7.0, height=2.9,
                    xticks=[(lz(z), f"{z:g}") for z in (0, 1, 3, 10, 100, 1100)], yticks=(0, 4, 8, 12),
                    xlabel="redshift z of the source", ylabel="age when light left (Gyr)", tick_size=15,
                    label_size=15).move_to([-2.2, -0.45, 0])
        zz = np.r_[np.linspace(0, 3, 70), np.geomspace(3.05, 1100, 90)]
        ages = np.array([age_at_z(z) for z in zz])
        eds = plot.plot(lambda x: T0_EDS * (10 ** x) ** -1.5, color=COL_MAT, stroke_width=3)
        lc = plot.curve(lz(zz), ages, color=COL_DE, stroke_width=4)
        l1 = M(r"\text{flat, matter only: } t=t_0(1+z)^{-3/2}", size=24, color=COL_MAT)
        l2 = T("ΛCDM, notes' parameters (t₀ = 13.45 Gyr)", size=16, color=COL_DE)
        lg = VGroup(l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(plot.c2p(2.1, 12.0))
        self.play(FadeIn(plot), Create(eds), FadeIn(l1))
        self.say("In a flat matter-only Universe R ∝ t^(2/3), and 1 + z = R₀/R gives t = t₀(1 + z)^(−3/2), as in the "
                 "notes. Light from z = 3 left when the Universe was only 1/8 of its present age.", extra=0.3)
        self.play(Create(lc), FadeIn(l2), FadeIn(extra_tag(13).next_to(l2, DOWN, buff=0.05, aligned_edge=LEFT)))
        zt = ValueTracker(0.0)
        dot = always_redraw(lambda: Dot(plot.c2p(lz(zt.get_value()), age_at_z(zt.get_value())), radius=0.08, color=COL_DE))
        vl = always_redraw(lambda: DashedLine(plot.c2p(lz(zt.get_value()), 0), plot.c2p(lz(zt.get_value()), age_at_z(zt.get_value())),
                                              color=GREY_B, stroke_width=1.5))

        def rd():
            z = zt.get_value()
            t = age_at_z(z)
            ts = f"{t:.2f} Gyr" if t > 0.1 else f"{t * 1e3:.1f} Myr" if t > 0.001 else f"{t * 1e6:.0f} 000 yr".replace(" 000", ",000")
            return VGroup(T(f"z = {z:.1f}" if z < 10 else f"z = {z:.0f}", size=22, color=COL_DE),
                          T(f"light left at age {ts}", size=19),
                          T(f"travelled for {T0_LCDM - t:.2f} Gyr", size=19, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.7, -0.5, 0])
        R = always_redraw(rd)
        self.add(vl, dot, R)
        self.say("With the real mixture of matter and dark energy (pink, extra context), the Universe is older. Slide "
                 "out in redshift: the light we catch left ever closer to the Big Bang.", wait=0)
        self.play(zt.animate.set_value(1100), run_time=9, rate_func=lambda u: (np.expm1(u * np.log(1101)) / 1100))
        self.catch_up()
        ck = check_box(f"My number: {age_at_z(1100) * 1e9 / 1e3:.0f},000 yr with the notes' parameters;\n"
                       "the notes quote the standard 380,000 yr (Planck values).\nThe difference comes from H₀ and Ω_m, not the physics.",
                       size=14)
        ck.scale_to_fit_width(min(ck.width, 4.4)).move_to([4.7, -1.75, 0])
        self.play(FadeIn(ck))
        self.say("At z = 1100, the cosmic microwave background, the light left when the Universe was a few hundred thousand "
                 "years old (the notes say 380,000; see the check). We cannot see farther back with light: that is §7.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def horizon(self):
        h = T("The particle horizon: how far can we see?", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # Einstein–de Sitter, units t0 = 1, c = 1: a = t^(2/3); photon emitted at t ≈ 0 from comoving distance 3.
        tt = ValueTracker(0.001)
        plot = Plot(x_range=(0, 3.1), y_range=(0, 1.0), width=5.0, height=3.4, xticks=((0, "0"), (1, "ct₀"), (2, "2ct₀"), (3, "3ct₀")),
                    yticks=((0.5, "t₀/2"), (1, "t₀")), xlabel="proper distance from us", ylabel="time",
                    tick_size=15, label_size=16).move_to([3.4, 0.35, 0])
        ts = np.linspace(1e-4, 1, 400)
        ph = 3 * ts ** (2 / 3) * (1 - ts ** (1 / 3))
        src = 3 * ts ** (2 / 3)
        self.play(FadeIn(plot))
        live = always_redraw(lambda: VGroup(
            plot.curve(ph[ts <= tt.get_value()], ts[ts <= tt.get_value()], color=PHOTON, stroke_width=4) if (ts <= tt.get_value()).sum() > 2 else VGroup(),
            plot.curve(src[ts <= tt.get_value()], ts[ts <= tt.get_value()], color="#ffd9a8", stroke_width=3) if (ts <= tt.get_value()).sum() > 2 else VGroup()))
        self.add(live)
        # 1-D strip
        Y, X0, S = 1.6, -6.2, 2.0             # our position on screen, scene units per ct0

        def strip():
            t = tt.get_value()
            a = t ** (2 / 3)
            g = VGroup(Line([X0, Y, 0], [X0 + 3.05 * S, Y, 0], color=GREY_D, stroke_width=1.5))
            for k in range(1, 13):
                x = X0 + a * 0.25 * k * S
                g.add(Dot([x, Y, 0], radius=0.035, color="#8892a6"))
            xs = X0 + 3 * a * S
            g.add(galaxy_dot(0.13, "#ffd9a8", seed=2).move_to([xs, Y, 0]))
            xp = X0 + 3 * a * (1 - t ** (1 / 3)) * S
            g.add(Dot([xp, Y, 0], radius=0.07, color=PHOTON))
            g.add(T("source", size=15, color="#ffd9a8").move_to([xs, Y - 0.35, 0]))
            g.add(T(f"t = {t:.2f} t₀", size=20, color=ACCENT).move_to([X0 + 1.2, Y - 0.85, 0]))
            return g
        me = VGroup(galaxy_dot(0.14, "#cfe0ff", seed=7).move_to([X0, Y, 0]), T("us", size=15, color=SOFT).move_to([X0, Y + 0.35, 0]))
        St = always_redraw(strip)
        self.add(St, me)
        self.say("Follow a photon that set off towards us right after the Big Bang, in a flat matter-only Universe. "
                 "Watch its distance from us (yellow) and the distance of its source.", wait=0)
        self.play(tt.animate.set_value(0.3), run_time=4, rate_func=linear)
        self.catch_up()
        self.say("Surprise: at first the photon's distance from us grows! Space between us is expanding faster than light "
                 "can cover it. Only later does the photon start to gain ground.", wait=0)
        self.play(tt.animate.set_value(1.0), run_time=6, rate_func=linear)
        self.catch_up()
        der = VGroup(M(r"c\,dt=R\,dr,\qquad R=R_0\Big(\frac{t}{t_0}\Big)^{2/3}", size=30),
                     M(r"R_0\,r=\int_0^{t_0}\frac{c\,dt}{(t/t_0)^{2/3}}=3ct_0", size=30)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([-3.5, 0.5, 0], aligned_edge=UP)
        self.play(Write(der[0]))
        self.say("Quantitatively: integrate c dt = R dr from the Big Bang to today, with R ∝ t^(2/3).")
        self.play(Write(der[1]))
        self.say("The source's present distance is 3ct₀ (Maoz Problem 9.1), three times the naive ct₀, because space "
                 "kept expanding while the light was on its way.", extra=0.3)
        nums = VGroup(T(f"matter only (H₀ = 71):  t₀ = {T0_EDS:.1f} Gyr,  ct₀ = {T0_EDS:.1f} Gly,  3ct₀ = {3 * T0_EDS:.1f} Gly", size=17),
                      note_box(f"With the notes' ΛCDM parameters the horizon is {quad(lambda x: 1 / Ez(x), 0, np.inf, limit=500)[0] * C_H0_GLY:.1f} Gly "
                               f"away\n(age {T0_LCDM:.2f} Gyr): the observable Universe is ~90 Gly across.", size=16, extra=True)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        nums.next_to(der, DOWN, buff=0.25).align_to([-6.6, 0, 0], LEFT)
        self.play(FadeIn(nums))
        self.say("With H₀ = 71 that is 27.5 billion light years for a matter-only Universe; with dark energy included, "
                 "about 46 billion. This sphere is the observable Universe.", extra=0.5)
        self.clear_stage()
