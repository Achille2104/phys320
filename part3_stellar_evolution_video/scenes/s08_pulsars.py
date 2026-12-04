from common import *

ALPHA = np.radians(60)   # angle between magnetic and spin axes (for the drawing)


class S08_Pulsars(LessonScene):
    def construct(self):
        self.section(5, "Pulsars", "lecture Oct. 29 · Maoz §4.4")

        # ---------------- lighthouse --------------------------------------
        C = np.array([-4.4, -0.7, 0])
        phi = ValueTracker(0.0)
        tt = ValueTracker(0.0)
        OMEGA = 2 * PI / 1.6   # one turn every 1.6 s of video

        def pulsar():
            ph = phi.get_value()
            d = np.array([np.sin(ALPHA) * np.cos(ph), np.cos(ALPHA), 0])
            z = np.sin(ALPHA) * np.sin(ph)
            L = 2.3
            g = VGroup()
            for sgn in (1, -1):
                dd = sgn * d
                n = np.array([-dd[1], dd[0], 0])
                w = 0.22
                beam = Polygon(C, C + L * dd + w * n, C + L * dd - w * n, stroke_width=0,
                               fill_color="#9fd3ff", fill_opacity=0.25 + 0.35 * (sgn * z > 0))
                g.add(beam)
            spin = DashedLine(C + DOWN * 1.6, C + UP * 1.6, color=GREY_B, stroke_width=2)
            star = glow_star(0.22, "#cfe0ff", glow=1.8).move_to(C)
            mag = Arrow(C, C + 0.75 * d, buff=0, color=KEY, stroke_width=4, max_tip_length_to_length_ratio=0.3)
            return VGroup(spin, g, star, mag)

        psr = always_redraw(pulsar)
        earth_dir = np.array([np.sin(ALPHA), np.cos(ALPHA), 0])
        earth = VGroup(Dot(C + 3.4 * earth_dir, radius=0.12, color="#4ea8ff"),
                       T("Earth", size=18, color="#4ea8ff").next_to(C + 3.4 * earth_dir, UP, buff=0.15))
        oax = Axes(x_range=[0, 8, 1], y_range=[0, 1.2, 1], x_length=5.6, y_length=1.6, tips=False,
                   axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([3.4, 1.6, 0])
        olab = T("radio signal received at Earth", size=18, color=SOFT).next_to(oax, UP, buff=0.05)
        tl = T("time", size=16, color=SOFT).next_to(oax, DOWN, buff=0.05).align_to(oax, RIGHT)

        def pulse(t):
            ph = (OMEGA * t + PI) % (2 * PI) - PI
            return np.exp(-ph ** 2 / (2 * 0.12 ** 2))

        def trace():
            t = tt.get_value()
            W = 8.0
            if t < 0.05:
                return VMobject()
            t0 = max(0, t - W)
            return oax.plot(lambda x: pulse(x + t0), x_range=[0, min(t, W), 0.01], color=ACCENT, stroke_width=3,
                            use_smoothing=False)

        tr = always_redraw(trace)
        drv = Mobject()

        def drive(m, dt):
            tt.increment_value(dt)
            phi.set_value(OMEGA * tt.get_value())

        drv.add_updater(drive)
        self.add(drv, psr)
        self.play(FadeIn(earth), FadeIn(oax), FadeIn(olab), FadeIn(tl))
        self.add(tr)
        legend = VGroup(VGroup(DashedLine(ORIGIN, RIGHT * 0.4, color=GREY_B), T("spin axis", size=17)).arrange(RIGHT),
                        VGroup(Line(ORIGIN, RIGHT * 0.4, color=KEY, stroke_width=4), T("magnetic axis", size=17)).arrange(RIGHT),
                        VGroup(Square(0.25, fill_color="#9fd3ff", fill_opacity=0.5, stroke_width=0),
                               T("radio beams (along the magnetic poles)", size=17)).arrange(RIGHT)
                        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.4, -0.2, 0])
        self.play(FadeIn(legend))
        self.say("Pulsars are rotating, magnetized neutron stars. They beam radio waves along their magnetic poles, which "
                 "are tilted relative to the spin axis. Each rotation, a beam sweeps across Earth: a pulse. "
                 "The lighthouse effect.", extra=1.5)
        facts = bullet_list(["periods: milliseconds to seconds, extremely regular",
                             "P slowly increases:  Ṗ > 0  (they spin down)"], size=21).move_to([3.4, -1.5, 0])
        self.play(FadeIn(facts, lag_ratio=0.4))
        self.say("Periods range from milliseconds to seconds — and they get slowly longer (Ṗ > 0). Where does the energy go, "
                 "and why must these be neutron stars?")
        drv.clear_updaters()
        self.remove(drv)
        self.clear_stage()

        # ---------------- break-up -----------------------------------------
        h = T("Why a neutron star? The break-up limit", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C2 = np.array([-3.6, 0.4, 0])
        body = Circle(radius=1.5, fill_color="#3a4f7a", fill_opacity=1, stroke_color="#9fd3ff").move_to(C2)
        blob = Dot(C2 + RIGHT * 1.5, radius=0.1, color=ACCENT)
        g_arr = Arrow(C2 + RIGHT * 1.5, C2 + RIGHT * 0.6, buff=0, color=WHITE, stroke_width=4)
        g_l = M(r"\frac{GM}{R^2}", size=30).next_to(g_arr, DOWN, buff=0.12)
        c_l = T("gravity must supply the\ncentripetal acceleration ω²R", size=19, line_spacing=0.8).next_to(body, DOWN, buff=0.3)
        self.play(FadeIn(body), FadeIn(blob), GrowArrow(g_arr), FadeIn(g_l), FadeIn(c_l))
        eqs = VGroup(M(r"\omega^2R<\frac{GM}{R^2}", size=40),
                     M(r"\Rightarrow\;P_{\min}=2\pi\sqrt{\frac{R^3}{GM}}", size=40),
                     M(r"\text{NS }(1.4M_\odot,\,10\,{\rm km}):\;P_{\min}\approx0.5\ {\rm ms}", size=32, color=KEY),
                     M(r"\text{WD }(1M_\odot,\,6000\,{\rm km}):\;P_{\min}\approx8\ {\rm s}", size=32, color=SOFT)
                     ).arrange(DOWN, buff=0.3).move_to([2.8, 0.2, 0])
        self.play(Write(eqs[0]))
        self.say("A spinning star can't rotate faster than break-up: at the equator, gravity must provide the centripetal "
                 "acceleration, ω²R < GM/R².")
        self.play(Write(eqs[1]))
        self.play(FadeIn(eqs[2]), FadeIn(eqs[3]))
        self.say("For a neutron star, P_min ≈ 0.5 ms. A white dwarf would fly apart if it spun faster than once every ~8 s. "
                 "Pulsars with millisecond periods exist (the fastest: 1.4 ms), so only a neutron star will do.")
        self.clear_stage()

        # ---------------- 5.1 rotational energy ----------------------------
        h = T("5.1  Energy source: rotation", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lines = VGroup(
            M(r"I=\tfrac25MR^2=\tfrac25(1.4\times2\times10^{33})(10^6)^2\approx10^{45}\ {\rm g\,cm^2}", size=34),
            M(r"E_{\rm rot}=\tfrac12I\omega^2=\frac{2\pi^2I}{P^2},\qquad \omega=\frac{2\pi}{P}", size=34),
            M(r"\dot E_{\rm rot}=I\omega\dot\omega,\qquad \dot\omega=-\frac{2\pi\dot P}{P^2}", size=34),
            M(r"\dot E_{\rm rot}=-\frac{4\pi^2I\dot P}{P^3}", size=44, color=KEY),
        ).arrange(DOWN, buff=0.35).move_to(UP * 0.6)
        self.play(Write(lines[0]))
        self.say("Model the neutron star as a uniform sphere: I = ⅖MR² ≈ 10⁴⁵ g cm². Its rotational energy is ½Iω² with ω = 2π/P.")
        self.play(Write(lines[1]))
        self.play(Write(lines[2]))
        self.say("Differentiate in time: dE/dt = Iωω̇, and since ω = 2π/P, ω̇ = −2πṖ/P². Put them together:")
        self.play(Write(lines[3]), Create(key_box(lines[3])))
        self.say("Equation (7): measure just P and Ṗ, and you know how fast the pulsar is losing rotational energy.")
        self.clear_stage()
        # Crab
        neb = VGroup()
        rng = np.random.default_rng(2)
        for k in range(26):
            pts = [np.array([rng.normal(0, 1.1), rng.normal(0, 0.8), 0])]
            for _ in range(5):
                pts.append(pts[-1] + np.array([rng.normal(0, 0.35), rng.normal(0, 0.35), 0]))
            neb.add(VMobject(stroke_color=rng.choice(["#ff8a65", "#ffb74d", "#ef5350"]), stroke_width=2.5,
                             stroke_opacity=0.8).set_points_smoothly(pts))
        glow = VGroup(*[Ellipse(width=4.2 - 0.6 * i, height=3.0 - 0.45 * i, stroke_width=0, fill_color="#7fa7ff",
                                fill_opacity=0.08) for i in range(6)])
        crab = VGroup(glow, neb, glow_star(0.06, WHITE, glow=3)).move_to([-3.6, 0.4, 0])
        cl = T("Crab Nebula & pulsar\n(supernova of 1054 AD)", size=20, line_spacing=0.8).next_to(crab, DOWN, buff=0.1)
        self.play(FadeIn(crab), FadeIn(cl))
        cr = VGroup(M(r"P=0.033\ {\rm s},\quad\dot P=4.2\times10^{-13}", size=34),
                    M(r"|\dot E_{\rm rot}|=\frac{4\pi^2(10^{45})(4.2\times10^{-13})}{(0.033)^3}", size=34),
                    M(r"\approx5\times10^{38}\ {\rm erg\,s^{-1}}\;\approx\;10^5\,L_\odot", size=36, color=ACCENT)
                    ).arrange(DOWN, buff=0.3).move_to([2.9, 0.4, 0])
        self.play(Write(cr[0]))
        self.play(Write(cr[1]))
        self.play(Write(cr[2]))
        self.say("The Crab pulsar: P = 33 ms, Ṗ = 4.2 × 10⁻¹³. It loses ~5 × 10³⁸ erg/s of spin energy — about 10⁵ Suns — "
                 "exactly enough to power the whole glowing Crab Nebula around it.")
        self.clear_stage()

        # ---------------- 5.2 magnetic dipole radiation -------------------
        h = T("5.2  Magnetic dipole radiation and the surface field", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C3 = np.array([-4.3, -0.4, 0])
        ph = ValueTracker(0)

        def dip():
            p = ph.get_value()
            d = np.array([np.sin(ALPHA) * np.cos(p), np.cos(ALPHA), 0]) * 1.6
            star = Circle(radius=0.5, fill_color="#3a4f7a", fill_opacity=1, stroke_color="#9fd3ff").move_to(C3)
            om = Arrow(C3, C3 + UP * 2.2, buff=0, color=GREY_B, stroke_width=3)
            m = Arrow(C3, C3 + d, buff=0, color=KEY, stroke_width=5)
            mperp = Arrow(C3 + UP * d[1], C3 + d, buff=0, color=ACCENT, stroke_width=4,
                          max_tip_length_to_length_ratio=0.3) if abs(d[0]) > 0.08 else VMobject()
            arc = Arc(radius=0.9, start_angle=PI / 2, angle=-np.arctan2(abs(d[0]), d[1]) * np.sign(d[0] if d[0] != 0 else 1),
                      arc_center=C3, color=WHITE, stroke_width=2)
            return VGroup(star, om, m, mperp, arc)

        dm = always_redraw(dip)
        lab = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.4, color=GREY_B), M(r"\vec\Omega\ \text{spin}", size=26)).arrange(RIGHT),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color=KEY, stroke_width=4), M(r"\vec m\ \text{dipole, at }\alpha", size=26)).arrange(RIGHT),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color=ACCENT, stroke_width=4), M(r"m_\perp\ \text{rotating part}", size=26)).arrange(RIGHT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([-4.2, -2.25, 0])
        self.add(dm)
        self.play(FadeIn(lab))
        spinner = Mobject()
        spinner.add_updater(lambda m, dt: ph.increment_value(dt * 2.4))
        self.add(spinner)
        eqs = VGroup(
            M(r"B_{\rm surf}=\frac{m}{R^3}\ \ (\text{at the pole})", size=32),
            M(r"m_\perp=m\sin\alpha\,\sin\omega t\;\Rightarrow\;\ddot m_\perp=-\omega^2m_\perp", size=32),
            M(r"P_{\rm rad}=\frac{2}{3c^3}\ddot m_\perp^2=\frac{2}{3c^3}(B_{\rm surf}R^3\sin\alpha)^2\omega^4", size=32),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([2.2, 1.2, 0])
        self.play(Write(eqs[0]))
        self.say("The neutron star is a magnet with dipole moment m, tilted at angle α to the spin axis. The field at the "
                 "pole is B = m/R³.")
        self.play(Write(eqs[1]))
        self.say("The component along the spin axis is constant, but the perpendicular part m⊥ = m sin α sin ωt rotates — "
                 "an oscillating dipole. Its second derivative is −ω² m⊥.")
        self.play(Write(eqs[2]))
        self.say("An accelerating dipole radiates (Larmor's formula, magnetic version): P_rad = 2 m̈⊥²/(3c³) ∝ B² R⁶ ω⁴. "
                 "This radiation is what drains the spin.")
        eq4 = VGroup(M(r"P_{\rm rad}=-\dot E_{\rm rot}:\;\;\frac{2}{3c^3}(B_{\rm surf}R^3\sin\alpha)^2\frac{16\pi^4}{P^4}=\frac{4\pi^2I\dot P}{P^3}", size=32),
                     M(r"\Rightarrow\;B^2_{\rm surf}=\frac{3c^3I}{8\pi^2R^6\sin^2\alpha}P\dot P", size=34)).arrange(DOWN, buff=0.25)
        eq4.next_to(eqs, DOWN, buff=0.4).set_x(1.9)
        if eq4.width > 8.4:
            eq4.scale_to_fit_width(8.4)
        self.play(Write(eq4), run_time=2.5)
        self.say("Set the radiated power equal to the rotational energy loss (eq. 7) and solve for the field.")
        spinner.clear_updaters()
        self.remove(spinner)
        self.clear_stage()
        res = M(r"B_{\rm surf}\geq\Big(\frac{3c^3I}{8\pi^2R^6}P\dot P\Big)^{1/2}=3.2\times10^{19}\,(P\dot P)^{1/2}\ {\rm G}",
                size=42, color=KEY).move_to(UP * 2.0)
        self.play(Write(res), Create(key_box(res)))
        self.say("Since sin α ≤ 1, this gives a LOWER limit on the field (eq. 8). With I = 10⁴⁵ and R = 10⁶ cm the "
                 "prefactor is 3.2 × 10¹⁹.")
        crab = M(r"\text{Crab: }B\approx3.2\times10^{19}\sqrt{0.033\times4.2\times10^{-13}}\approx3.7\times10^{12}\ {\rm G}",
                 size=34).next_to(res, DOWN, buff=0.6)
        self.play(Write(crab))
        nl = NumberLine(x_range=[-1, 13, 1], length=11.5, color=GREY_B).move_to([0, -1.3, 0])
        nll = VGroup(*[M(r"10^{" + str(k) + "}", size=20, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.1) for k in range(-1, 14, 2)])
        gl = T("gauss", size=16, color=SOFT).next_to(nl, RIGHT, buff=0.1)
        self.play(Create(nl), FadeIn(nll), FadeIn(gl))
        items = [(0.5, "Earth\n0.5 G", "#4ea8ff"), (50, "fridge\nmagnet", WHITE), (3e4, "MRI\nscanner", WHITE),
                 (4.5e5, "strongest\nlab magnet", WHITE), (3.7e12, "Crab\npulsar", KEY)]
        mk = VGroup()
        for v, t, c in items:
            d = Dot(nl.n2p(np.log10(v)), color=c, radius=0.08)
            l = T(t, size=17, color=c, line_spacing=0.8).next_to(d, UP, buff=0.15)
            mk.add(VGroup(d, l))
        self.play(LaggedStart(*[FadeIn(m, shift=0.2 * DOWN) for m in mk], lag_ratio=0.3), run_time=2.5)
        self.say("For the Crab: B ≈ 4 × 10¹² gauss. Earth's field is 0.5 G; the strongest magnets humans can build reach "
                 "~10⁵–10⁶ G. A trillion-gauss field — just as flux conservation in the collapse predicted.")
        self.clear_stage()

        # ---------------- 5.3 characteristic age --------------------------
        h = T("5.3  Characteristic (spin-down) age", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        d = VGroup(M(r"B=\text{const}\;\Rightarrow\;P\dot P=\text{const}", size=32),
                   M(r"\int_{P_0}^{P}P\,dP=\int_0^{\tau}(P\dot P)\,dt\;\Rightarrow\;\tfrac12(P^2-P_0^2)=P\dot P\,\tau", size=32),
                   M(r"P\gg P_0:\qquad\tau=\frac{P}{2\dot P}", size=42, color=KEY)).arrange(DOWN, buff=0.5).move_to([0, 1.2, 0])
        self.play(Write(d[0]))
        self.say("From eq. (8), B² ∝ PṖ. If the field stays constant, PṖ is constant. Then P dP = (PṖ) dt integrates "
                 "directly from birth (P₀) to now.")
        self.play(Write(d[1]))
        kb_tau = key_box(d[2])
        self.play(Write(d[2]), Create(kb_tau))
        self.say("If the pulsar has spun down a lot since birth (P ≫ P₀), the age is just τ = P/(2Ṗ): the characteristic "
                 "age, eq. (9).")
        crab_t = M(r"\text{Crab: }\tau=\frac{0.033}{2\times4.2\times10^{-13}}\approx4\times10^{10}\ {\rm s}\approx1250\ {\rm yr}",
                   size=32).next_to(d, DOWN, buff=0.4)
        self.play(Write(crab_t))
        self.say("For the Crab, τ ≈ 1250 yr. But we KNOW its true age: Chinese astronomers recorded the supernova in 1054 AD, "
                 "~970 yr ago. Let's see why they differ.")
        self.play(FadeOut(VGroup(d, crab_t, kb_tau)))
        # P(t) plot with adjustable P0
        K = 0.033 * 4.2e-13 * 3.156e7     # P*Pdot in s^2 per year
        P_now, now = 0.033, 2024
        ax = Axes(x_range=[700, 2100, 100], y_range=[0, 40, 10], x_length=8.5, y_length=3.6, tips=False,
                  axis_config={"stroke_color": GREY_B}).move_to([-0.6, 0.3, 0])
        xn = VGroup(*[T(str(y), size=16, color=SOFT).next_to(ax.c2p(y, 0), DOWN, buff=0.1) for y in (800, 1000, 1200, 1400, 1600, 1800, 2000)])
        yn = VGroup(*[T(f"{v} ms", size=16, color=SOFT).next_to(ax.c2p(700, v), LEFT, buff=0.1) for v in (10, 20, 30, 40)])
        xl = T("calendar year", size=18, color=SOFT).next_to(xn, DOWN, buff=0.1)
        self.play(Create(ax), FadeIn(xn), FadeIn(yn), FadeIn(xl))
        P0 = ValueTracker(0.0)

        def birth():
            return now - (P_now ** 2 - P0.get_value() ** 2) / (2 * K)

        def curve():
            yb = birth()
            return ax.plot(lambda y: 1000 * np.sqrt(max(P0.get_value() ** 2 + 2 * K * (y - yb), 0)),
                           x_range=[yb, 2090, 2], color=ACCENT, stroke_width=4)

        cv = always_redraw(curve)
        nowd = Dot(ax.c2p(now, 33), color=WHITE)
        nowl = T("today: P = 33 ms", size=18).next_to(nowd, UL, buff=0.1)
        sn = DashedLine(ax.c2p(1054, 0), ax.c2p(1054, 38), color=KEY)
        snl = T("SN 1054", size=18, color=KEY).next_to(sn, UP, buff=0.05)
        bd = always_redraw(lambda: Dot(ax.c2p(birth(), 1000 * P0.get_value()), color=ACCENT, radius=0.09))
        info = always_redraw(lambda: T(f"birth period P₀ = {1000 * P0.get_value():.0f} ms  →  age = {now - birth():.0f} yr",
                                       size=24, color=ACCENT).move_to([0, 2.65, 0]))
        self.add(cv, bd)
        self.play(FadeIn(nowd), FadeIn(nowl), Create(sn), FadeIn(snl), FadeIn(info))
        self.say("Here is P versus time, assuming PṖ = const and passing through today's P and Ṗ. If the pulsar were born "
                 "spinning infinitely fast (P₀ = 0), it would have been born ~1250 years ago.")
        self.play(P0.animate.set_value(0.0155), run_time=5)
        self.say("Give it a realistic birth period of ~15 ms and the curve starts later — right at 1054 AD. The difference "
                 "reflects P₀ not being negligible, and the braking not being purely dipolar.")
        self.end_scene()
