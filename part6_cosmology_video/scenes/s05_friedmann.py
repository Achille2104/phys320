from common import *

K_COL = {1: "#ff9f43", 0: "#7fd1b9", -1: "#c77dff"}


class S05a_Friedmann(LessonScene):
    """Sections 5.1–5.3."""

    def construct(self):
        self.section(5, "The Friedmann equations", "lectures Nov. 26, Dec. 1 · Maoz §9.2, §9.4")
        self.sub("5.1", "Newtonian derivation")
        self.derivation()
        self.three_fates()
        self.sub("5.2", "Critical density and Ω")
        self.critical()
        self.omega()
        self.sub("5.3", "Fluid equation (adiabatic expansion)")
        self.fluid()
        self.dilution()
        self.end_scene()

    # ------------------------------------------------------------------
    def derivation(self):
        C = np.array([-4.3, 0.2, 0])
        Rt = ValueTracker(1.3)
        rng = np.random.default_rng(1)
        pts = []
        while len(pts) < 70:
            p = rng.uniform(-1, 1, 2)
            if np.hypot(*p) < 0.95:
                pts.append(p)
        pts = np.array(pts)

        def sphere():
            R = Rt.get_value()
            g = VGroup(Circle(radius=R, stroke_color=COL_MAT, stroke_width=3, fill_color=COL_MAT,
                              fill_opacity=0.10 * (1.3 / R) ** 2).move_to(C))
            for p in pts:
                g.add(Dot(C + R * np.r_[p, 0], radius=0.03, color="#cfd6e4"))
            m = C + R * np.array([np.cos(0.6), np.sin(0.6), 0])
            g.add(Dot(m, radius=0.09, color=ACCENT), M("m", size=26, color=ACCENT).next_to(m, UR, buff=0.05))
            g.add(Arrow(m, m - 0.55 * np.array([np.cos(0.6), np.sin(0.6), 0]), buff=0, color=KEY, stroke_width=4))
            g.add(DashedLine(C, C + R * LEFT, color=SOFT, stroke_width=2), M("R(t)", size=24, color=SOFT).move_to(C + R * LEFT / 2 + UP * 0.25))
            return g
        S = always_redraw(sphere)
        shell = Annulus(inner_radius=1.75, outer_radius=2.1, fill_color=GREY_B, fill_opacity=0.08, stroke_width=0).move_to(C)
        self.add(S)
        self.say("Newton can get us almost all the way. Take a uniform sphere of radius R(t) and density ρ(t), cut out of "
                 "the expanding Universe, and a test mass m on its surface.", wait=0)
        self.play(Rt.animate.set_value(1.6), run_time=3)
        self.catch_up()
        sl = T("outside shells: no net force\n(Gauss / Newton's shell theorem)", size=15, color=SOFT, line_spacing=0.85).move_to(C + UP * 2.45 + RIGHT * 0.2)
        self.play(FadeIn(shell), FadeIn(sl))
        self.say("By Gauss's law (Newton's shell theorem), the matter outside the sphere exerts no net force: only the "
                 "interior mass M = (4/3)πR³ρ pulls on m. And as the sphere expands, M stays the same.")
        steps = VGroup(
            M(r"M=\tfrac43\pi R^3\rho=\text{const}\ \Rightarrow\ \rho=\frac{\rho_0}{R^3},\ \ \rho_0\equiv\rho R^3", size=30),
            M(r"\ddot R=-\frac{GM}{R^2}=-\frac{4\pi}{3}G\rho R=-\frac{4\pi G\rho_0}{3R^2}", size=30),
            M(r"\dot R\ddot R+\frac{4\pi G\rho_0}{3}\frac{\dot R}{R^2}=0", size=30),
            M(r"\frac{d}{dt}\Big[\dot R^2-\frac{8\pi G\rho_0}{3R}\Big]=0\ \Rightarrow\ \dot R^2-\frac{8\pi G\rho_0}{3R}=\text{const}", size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.32).move_to([2.25, 0.85, 0])
        if steps.width > 8.6:
            steps.scale_to_fit_width(8.6).move_to([2.25, 0.85, 0])
        caps = ["Mass is conserved, so ρR³ is a constant; the notes call it ρ₀. (Careful: here ρ₀ is ρR³, not today's density.)",
                "Newton's second law for the test mass: the acceleration of the surface is −GM/R². Write M in terms of ρ₀.",
                "The standard trick for an energy equation: multiply both sides by Ṙ.",
                "Now notice ṘR̈ = ½ d(Ṙ²)/dt and Ṙ/R² = −d(1/R)/dt. Everything is a total time derivative, so the bracket "
                "is conserved."]
        for s_, c in zip(steps, caps):
            self.play(Write(s_), run_time=1.4)
            self.say(c)
        en = VGroup(M(r"\tfrac12 mv^2-\frac{GMm}{R}=E", size=30, color=ACCENT),
                    T("the same statement: energy conservation, per unit mass (const = 2E/m)", size=17, color=ACCENT)
                    ).arrange(DOWN, buff=0.1).move_to([2.25, -1.4, 0])
        self.play(FadeIn(en))
        self.say("Physically this is just energy conservation for the test mass: kinetic plus gravitational potential "
                 "energy is constant. The constant is 2E/m.", extra=0.5)
        self.clear_stage()
        # first Friedmann equation
        h = T("The first Friedmann equation", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        s1 = M(r"\dot R^2-\frac{8\pi G\rho_0}{3R}=-kc^2", size=36).move_to(UP * 2.15)
        s2 = M(r"\div R^2:\qquad \Big(\frac{\dot R}{R}\Big)^2=\frac{8\pi G}{3}\frac{\rho_0}{R^3}-\frac{kc^2}{R^2}", size=36).move_to(UP * 1.0)
        self.play(Write(s1))
        self.say("Give the constant its general-relativity name, −kc². GR fixes its meaning: k is the curvature constant "
                 "of the FLRW metric. Then divide by R².")
        self.play(Write(s2))
        f1 = M(r"\Big(\frac{\dot R}{R}\Big)^2=H^2=\frac{8\pi G}{3}\rho-\frac{kc^2}{R^2}", size=48, color=KEY).move_to(DOWN * 0.85)
        self.play(Write(f1), Create(key_box(f1, "KEY RESULT  (6)   first Friedmann equation")))
        self.say("With ρ₀/R³ = ρ, this is the first Friedmann equation, key result (6): the expansion rate squared equals "
                 "a density term minus a curvature term. GR gives exactly the same equation (with ρ including all energy, ρ = ε/c²).",
                 extra=0.5)
        nb = note_box("Note (as flagged in your notes): the lecture wrote the constant as +k in one line and −k/R² in the next.\n"
                      "With the GR convention used here, k > 0 is closed and bound.", size=15, color="#ffb4a2").move_to(DOWN * 2.05)
        self.play(FadeIn(nb))
        self.wait(4)
        self.clear_stage()

    # ------------------------------------------------------------------
    def three_fates(self):
        h = T("Three fates, like a ball thrown upward", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # matter-only exact curves (Ω_Λ = 0): Ω_m = 2.5 (closed), 1 (flat), 0.25 (open)
        models = [(2.5, 1, "k = +1:  E < 0, bound, closed\nrecollapses (if Λ = 0)"),
                  (1.0, 0, "k = 0:  E = 0, critical, flat\nexpands forever, Ṙ → 0"),
                  (0.25, -1, "k = −1:  E > 0, unbound, open\nexpands forever")]
        plot = Plot(x_range=(-1, 3.2), y_range=(0, 3.2), width=6.6, height=4.2, xticks=((0, "today"), (1, "+1/H₀"), (2, "+2/H₀"), (3, "+3/H₀")),
                    yticks=((1, "1"), (2, "2"), (3, "3")), xlabel="time", ylabel="scale factor a", tick_size=16,
                    label_size=18).move_to([-2.4, 0.15, 0])
        self.play(FadeIn(plot))
        tt = ValueTracker(-1)
        curves = []
        for Om, k, _ in models:
            t, a = a_of_t(Om, 0.0, t_fwd=3.2)
            curves.append((t, a, k))
        def draw():
            g = VGroup()
            tv = tt.get_value()
            for t, a, k in curves:
                m = t <= tv
                if m.sum() > 2:
                    g.add(plot.curve(t[m], a[m], color=K_COL[k], stroke_width=4))
                    i = m.sum() - 1
                    if plot.x0 <= t[i] <= plot.x1 and 0 <= a[i] <= plot.y1:
                        g.add(Dot(plot.c2p(t[i], a[i]), radius=0.07, color=K_COL[k]))
            return g
        D = always_redraw(draw)
        self.add(D)
        labs = VGroup()
        for (Om, k, txt), y in zip(models, [1.75, 0.55, -0.65]):
            labs.add(T(txt, size=18, color=K_COL[k], line_spacing=0.85).move_to([4.25, y, 0]))
        today = DashedLine(plot.c2p(0, 0), plot.c2p(0, 3.2), color=SOFT, stroke_width=1.5)
        self.add(today)
        self.say("The sign of the constant decides everything, exactly like a ball thrown upward from the Earth. Same speed "
                 "today (the same H₀), different amounts of matter:", wait=0)
        self.play(tt.animate.set_value(3.2), run_time=7, rate_func=linear)
        self.catch_up()
        for l in labs:
            self.play(FadeIn(l), run_time=0.7)
        self.say("Too much matter (E < 0, k = +1): like a ball thrown slower than escape speed, the expansion stops and "
                 "reverses into a 'big crunch'. Exactly enough (E = 0, k = 0): it coasts to a halt only after infinite time.")
        self.say("Too little (E > 0, k = −1): it escapes, expanding forever. Geometry and destiny are linked: closed "
                 "universes recollapse, open ones don't (as long as there is no Λ).")
        ex = note_box("Curves: exact numerical solutions with Ω_m = 2.5, 1 and 0.25, Λ = 0, same H₀ today.\n"
                      "Denser universes are also younger: they decelerated more.", size=15, extra=True, width=4.6).move_to([4.35, -1.75, 0])
        self.play(FadeIn(ex))
        self.wait(3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def critical(self):
        h = T("The density that makes the Universe flat", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        s0 = M(r"k=0:\quad H^2=\frac{8\pi G}{3}\rho", size=34).move_to([-3.4, 2.1, 0])
        self.play(Write(s0))
        eq = M(r"\rho_c=\frac{3H^2}{8\pi G},\qquad \rho_{c,0}=\frac{3\,(2.3\times10^{-18}\,\mathrm{s^{-1}})^2}{8\pi\times6.67\times10^{-8}}"
               r"\approx9\times10^{-30}\ \mathrm{g\,cm^{-3}}", size=34, color=KEY)
        eq.scale_to_fit_width(min(eq.width, 12.6)).move_to(UP * 0.95)
        self.play(Write(eq), run_time=2)
        self.play(Create(key_box(eq, "KEY RESULT  (7)")))
        self.say("Set k = 0: the Friedmann equation defines the critical density ρ_c = 3H²/8πG, the density at which the "
                 "Universe is exactly flat. With today's H₀ = 2.3 × 10⁻¹⁸ s⁻¹: about 9 × 10⁻³⁰ grams per cubic centimetre.",
                 extra=0.5)
        rc = 3 * H0_S ** 2 / (8 * np.pi * G_N)
        chk = check_box(f"My calculation: {rc:.2e} g cm⁻³ ≈ 9.5 × 10⁻³⁰ (the notes round to 9). "
                        f"That is {rc * 1e6 / MP_G:.1f} protons per m³\nand {rc * MPC_CM ** 3 / MSUN_CGS:.2e} M☉ per Mpc³ — "
                        "both as in the notes.").move_to([0, -0.35, 0])
        self.play(FadeIn(chk))
        self.say("Orders of magnitude: that is about 5 protons per cubic metre, or 1.4 × 10¹¹ solar masses per cubic "
                 "megaparsec: roughly one Milky Way's worth of mass in every Mpc³.")
        # density scale
        nl = NumberLine(x_range=[-30, 0, 5], length=11.5, include_numbers=False, color=GREY_B).move_to([0, -1.55, 0])
        nums = VGroup(*[M(r"10^{" + str(k) + "}", size=20, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.1) for k in range(-30, 1, 5)])
        items = [(-29.0, "ρ_c", KEY), (-24, "interstellar gas\n(1 H atom / cm³)", GAS_COL), (-17, "best lab vacuum", SOFT),
                 (-3, "air", "#cfd6e4"), (0, "water", "#4ea8ff")]
        mk = VGroup()
        for x, nm, col in items:
            p = nl.n2p(x)
            mk.add(Dot(p, radius=0.07, color=col), T(nm, size=15, color=col, line_spacing=0.8).next_to(p, UP, buff=0.12))
        gu = T("g cm⁻³", size=15, color=SOFT).next_to(nl, RIGHT, buff=0.15)
        tag = extra_tag(12).next_to(nl, UP, buff=0.65).align_to(nl, LEFT)
        self.play(FadeOut(chk), Create(nl), FadeIn(nums), FadeIn(gu), FadeIn(tag))
        self.play(LaggedStart(*[FadeIn(m) for m in mk], lag_ratio=0.15), run_time=2)
        self.say("The Universe is astonishingly empty: the critical density is 10⁵ times thinner than interstellar gas and "
                 "10¹² times thinner than the best vacuum we can make in a lab.", extra=0.5)
        self.clear_stage()
        # slider: H0 -> rho_c
        h2 = T("ρ_c depends on the expansion rate", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        plot = Plot(x_range=(40, 100), y_range=(0, 20), width=5.6, height=3.4, xticks=((50, "50"), (70, "70"), (90, "90")),
                    yticks=((5, "5"), (10, "10"), (15, "15"), (20, "20")), xlabel="H₀ (km/s/Mpc)", ylabel="ρ_c (10⁻³⁰ g cm⁻³)",
                    tick_size=17, label_size=18).move_to([-2.6, 0.1, 0])
        rcf = lambda H: 3 * (H * 1e5 / MPC_CM) ** 2 / (8 * np.pi * G_N) / 1e-30
        cur = plot.plot(rcf, color=KEY, stroke_width=4)
        Hv = ValueTracker(71)
        dot = always_redraw(lambda: Dot(plot.c2p(Hv.get_value(), rcf(Hv.get_value())), radius=0.08, color=WHITE))
        rd = always_redraw(lambda: VGroup(T(f"H₀ = {Hv.get_value():.0f} km/s/Mpc", size=24),
                                          T(f"ρ_c = {rcf(Hv.get_value()):.1f} × 10⁻³⁰ g cm⁻³", size=24, color=KEY),
                                          T(f"= {rcf(Hv.get_value()) * 1e-30 * 1e6 / MP_G:.1f} protons per m³", size=20, color=SOFT)
                                          ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.6, 0.5, 0]))
        self.play(FadeIn(plot), Create(cur))
        self.add(dot, rd)
        self.say("Because ρ_c ∝ H², a faster-expanding Universe needs more matter to be flat: the gravity has to "
                 "match the kinetic energy of the expansion.", wait=0)
        self.play(Hv.animate.set_value(95), run_time=3)
        self.play(Hv.animate.set_value(50), run_time=3)
        self.play(Hv.animate.set_value(71), run_time=2)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def omega(self):
        h = T("The density parameter Ω", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        d1 = M(r"\Omega\equiv\frac{\rho}{\rho_c}", size=38).move_to([-4.0, 2.0, 0])
        d2 = M(r"H^2=\frac{8\pi G}{3}\rho-\frac{kc^2}{R^2}\quad\Big|\div H^2", size=32).move_to([2.2, 2.0, 0])
        self.play(Write(d1))
        self.play(Write(d2))
        res = M(r"1-\Omega(t)=-\frac{kc^2}{R^2H^2}\ \ \Longrightarrow\ \ \Omega=1\Leftrightarrow\text{flat},\ \ \Omega<1\Leftrightarrow\text{open},"
                r"\ \ \Omega>1\Leftrightarrow\text{closed}", size=32, color=KEY)
        res.scale_to_fit_width(min(res.width, 12.8)).move_to(UP * 0.85)
        self.play(Write(res), run_time=2)
        self.play(Create(key_box(res, "KEY RESULT  (8)")))
        self.say("Measure density in units of the critical density: Ω = ρ/ρ_c. Divide the Friedmann equation by H² and "
                 "it becomes key result (8): 1 − Ω = −kc²/R²H². The sign of 1 − Ω is the sign of −k.")
        # Omega slider with three tiles
        Om = ValueTracker(1.0)
        xs = [-4.3, 0, 4.3]
        tiles = VGroup()
        for x, k, nm in zip(xs, [-1, 0, 1], ["Ω < 1: open, k = −1", "Ω = 1: flat, k = 0", "Ω > 1: closed, k = +1"]):
            # a triangle with straight (flat), inward-bowed (open) or outward-bowed (closed) sides
            V = [np.array([x - 0.85, -1.2, 0]), np.array([x + 0.85, -1.2, 0]), np.array([x, 0.0, 0])]
            cen = sum(V) / 3
            sides = VGroup()
            for a, b in [(V[0], V[1]), (V[1], V[2]), (V[2], V[0])]:
                mid = (a + b) / 2
                ctrl = mid - 0.45 * k * (cen - mid)
                sides.add(VMobject(stroke_color=K_COL[k], stroke_width=4).set_points_smoothly(
                    [(1 - t) ** 2 * a + 2 * t * (1 - t) * ctrl + t * t * b for t in np.linspace(0, 1, 20)]))
            lab = T(nm, size=19, color=K_COL[k]).move_to([x, -1.62, 0])
            tiles.add(VGroup(sides, lab))
        def hl():
            o = Om.get_value()
            idx = 0 if o < 0.985 else (2 if o > 1.015 else 1)
            return SurroundingRectangle(tiles[idx], color=WHITE, buff=0.12, corner_radius=0.1, stroke_width=2)
        H = always_redraw(hl)
        ol = always_redraw(lambda: T(f"Ω = {Om.get_value():.2f}", size=30, color=ACCENT).move_to([5.7, 2.6, 0]))
        self.play(FadeIn(tiles))
        self.add(H, ol)
        self.play(Om.animate.set_value(0.3), run_time=2.5)
        self.play(Om.animate.set_value(1.8), run_time=3)
        self.play(Om.animate.set_value(1.0), run_time=2)
        self.say("Less than critical density: open, negatively curved. More: closed, positively curved. Exactly critical: "
                 "flat. Weighing the Universe tells you its shape.")
        fl = note_box("Since 1 − Ω ∝ 1/(RH)² = 1/Ṙ², and Ṙ falls as the Universe decelerates, any deviation from Ω = 1\n"
                      "grows (∝ a in the matter era, ∝ a² in the radiation era). Ω ≈ 1 today means Ω = 1 to ~10⁻¹⁶ at\n"
                      "nucleosynthesis: the 'flatness problem', one motivation for cosmic inflation.", size=15, extra=True)
        self.play(FadeOut(tiles), FadeOut(H), FadeOut(ol))
        fl.move_to(DOWN * 0.8)
        self.play(FadeIn(fl))
        self.say("A deep puzzle hides in (8): Ω = 1 is unstable, like a pencil balanced on its tip. Any deviation grows with "
                 "time. That Ω is so close to 1 today means it was fantastically close to 1 early on.", extra=1.0)
        self.clear_stage()

    # ------------------------------------------------------------------
    def fluid(self):
        h = T("How density changes as the Universe expands", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # piston picture: a box of gas pushing outward
        C = np.array([-4.3, 0.6, 0])
        w = ValueTracker(1.6)
        rng = np.random.default_rng(4)
        gp = rng.uniform(0, 1, (40, 2))
        def box():
            W = w.get_value()
            g = VGroup(Rectangle(width=W, height=1.6, color=WHITE, stroke_width=3, fill_color=COL_MAT, fill_opacity=0.18 * 1.6 / W)
                       .move_to(C + RIGHT * (W - 1.6) / 2))
            for p in gp:
                g.add(Dot(C + np.array([-0.8 + p[0] * W, -0.8 + p[1] * 1.6, 0]), radius=0.035, color="#cfd6e4"))
            g.add(Arrow(C + RIGHT * (W - 0.8 - 0.35), C + RIGHT * (W - 0.8 + 0.5), buff=0, color=ACCENT, stroke_width=4),
                  T("P dV", size=18, color=ACCENT).move_to(C + RIGHT * (W - 0.8 + 0.1) + UP * 0.35))
            return g
        B = always_redraw(box)
        self.add(B)
        self.say("Like gas in a cylinder pushing a piston, an expanding volume of the Universe does work P dV. No heat flows "
                 "in or out (dQ = 0): by homogeneity there is no 'outside' that is any different. The expansion is adiabatic.", wait=0)
        self.play(w.animate.set_value(2.6), run_time=4)
        self.catch_up()
        steps = VGroup(
            M(r"dE+P\,dV=0,\quad V=\tfrac43\pi R^3\ \Rightarrow\ \dot V=3V\frac{\dot R}{R},\quad E=V\varepsilon,\ \varepsilon=\rho c^2", size=28),
            M(r"\dot E=V\dot\varepsilon+\dot V\varepsilon=V\Big(\dot\varepsilon+3\frac{\dot R}{R}\varepsilon\Big)", size=30),
            M(r"\dot E+P\dot V=V\Big(\dot\varepsilon+3\frac{\dot R}{R}(\varepsilon+P)\Big)=0", size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        steps.scale_to_fit_width(min(steps.width, 8.3)).move_to([2.35, 0.95, 0])
        caps = ["First law of thermodynamics with dQ = 0. The volume grows as R³, and the energy is the energy density ε = ρc² "
                "times the volume.",
                "Differentiate E = Vε with the product rule...",
                "... and add P V̇. Setting it to zero gives the energy budget of an expanding box."]
        for s_, c in zip(steps, caps):
            self.play(Write(s_), run_time=1.4)
            self.say(c)
        res = M(r"\dot\rho=-3\frac{\dot R}{R}\Big(\rho+\frac{P}{c^2}\Big)", size=44, color=KEY).move_to([1.6, -1.38, 0])
        self.play(Write(res), Create(key_box(res, "KEY RESULT  (9)   fluid equation")))
        self.say("Divide by c²: the fluid equation, key result (9). Two effects dilute the density: the volume grows "
                 "(the ρ term), and the pressure does work as it expands (the P term).", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def dilution(self):
        h = T("Three kinds of stuff, three dilution laws", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        st = VGroup(M(r"P=w\rho c^2\ \Rightarrow\ \frac{\dot\rho}{\rho}=-3(1+w)\frac{\dot R}{R}\ \Rightarrow\ \rho\propto R^{-3(1+w)}", size=32)
                    ).move_to(UP * 2.25)
        self.play(Write(st))
        self.say("Give each component an equation of state, P = wρc². The fluid equation then integrates immediately: "
                 "ρ ∝ R^(−3(1+w)).")
        a = ValueTracker(1.0)
        xs = [-4.3, 0, 4.3]
        rng = np.random.default_rng(2)
        pp = rng.uniform(-0.5, 0.5, (16, 2))
        def boxes():
            av = a.get_value()
            s = 1.15 * av
            g = VGroup()
            # matter: fixed number of particles, box grows
            b1 = Square(s, color=COL_MAT, stroke_width=3).move_to([xs[0], 0.55, 0])
            g.add(b1, *[Dot([xs[0] + p[0] * s, 0.55 + p[1] * s, 0], radius=0.05, color=COL_MAT) for p in pp])
            # radiation: same number of photons, each wavelength stretched by a
            b2 = Square(s, color=COL_RAD, stroke_width=3).move_to([xs[1], 0.55, 0])
            g.add(b2)
            for p in pp[:9]:
                x0 = xs[1] + p[0] * s
                y0 = 0.55 + p[1] * s
                lam = 0.09 * av
                g.add(wave_path(x0 - 0.12 * av, x0 + 0.12 * av, y0, lam, amp=0.035, color=lam_color(450 * av), width=2))
            # Lambda: constant energy density: uniform fill with constant opacity
            b3 = Square(s, color=COL_DE, stroke_width=3, fill_color=COL_DE, fill_opacity=0.35).move_to([xs[2], 0.55, 0])
            g.add(b3)
            return g
        Bx = always_redraw(boxes)
        labs = VGroup(
            VGroup(T("matter (w = 0, P = 0)", size=19, color=COL_MAT, weight=BOLD), M(r"\rho\propto R^{-3}", size=30, color=COL_MAT),
                   T("same particles, bigger volume", size=15, color=SOFT)),
            VGroup(T("radiation (w = ⅓)", size=19, color=COL_RAD, weight=BOLD), M(r"\rho\propto R^{-4}", size=30, color=COL_RAD),
                   T("bigger volume AND each photon redshifted", size=15, color=SOFT)),
            VGroup(T("Λ (w = −1, P = −ρc²)", size=19, color=COL_DE, weight=BOLD), M(r"\rho=\text{const}", size=30, color=COL_DE),
                   T("energy of empty space itself", size=15, color=SOFT)))
        for l, x in zip(labs, xs):
            l.arrange(DOWN, buff=0.08).move_to([x, -1.55, 0])
        al = always_redraw(lambda: T(f"a = {a.get_value():.2f}", size=22, color=ACCENT).move_to([6.1, 1.95, 0]))
        self.add(Bx, al)
        self.play(FadeIn(labs))
        self.say("Matter: the same particles in a bigger box, so ρ ∝ R⁻³. Radiation: the photons dilute the same way, AND "
                 "each one is stretched to a longer wavelength, losing energy as 1/R: ρ ∝ R⁻⁴.", wait=0)
        self.play(a.animate.set_value(1.7), run_time=6)
        self.catch_up()
        self.say("A cosmological constant is the energy of empty space itself: make more space and you get more of it, "
                 "with the density unchanged. Its pressure is negative, P = −ρc².", wait=0)
        self.play(a.animate.set_value(1.0), run_time=3)
        self.catch_up()
        kb = M(r"\text{matter: }\rho\propto R^{-3};\quad\text{radiation: }\rho\propto R^{-4};\quad\Lambda:\ \rho=\text{const}", size=32, color=KEY)
        self.play(FadeOut(Bx), FadeOut(al), FadeOut(labs), FadeOut(st))
        kb.move_to(UP * 2.05)
        self.play(Write(kb), Create(key_box(kb, "KEY RESULT  (10)")))
        # log-log plot with real values
        plot = Plot(x_range=(-5, 1), y_range=(-2, 16), width=8.4, height=3.6,
                    xticks=[(k, f"$10^{{{k}}}$") for k in range(-5, 2)], yticks=[(k, f"$10^{{{k}}}$") for k in (0, 5, 10, 15)],
                    xlabel="scale factor a  (a = 1 today)", ylabel="ρ / ρ_c,0", tick_size=16, label_size=17).move_to([-0.8, -0.35, 0])
        la = np.linspace(-5, 1, 200)
        cr = plot.curve(la, np.log10(OM_R) - 4 * la, color=COL_RAD, stroke_width=4)
        cm = plot.curve(la, np.log10(OM_M) - 3 * la, color=COL_MAT, stroke_width=4)
        cl = plot.curve(la, np.log10(OM_L) + 0 * la, color=COL_DE, stroke_width=4)
        aeq = np.log10(OM_R / OM_M)
        aml = np.log10((OM_M / OM_L) ** (1 / 3))
        self.play(FadeIn(plot), Create(cr), Create(cm), Create(cl), run_time=2)
        ll = VGroup(T("radiation ∝ a⁻⁴", size=16, color=COL_RAD).move_to(plot.c2p(-2.2, 12.3)),
                    T("matter ∝ a⁻³", size=16, color=COL_MAT).move_to(plot.c2p(-2.2, 10.4)),
                    T("Λ = const", size=16, color=COL_DE).move_to(plot.c2p(-4.3, 0.6)))
        eqd = VGroup(DashedLine(plot.c2p(aeq, -2), plot.c2p(aeq, 16), color=WHITE, stroke_width=1.5),
                     T("equality\nz ≈ 3400", size=15, line_spacing=0.8).move_to(plot.c2p(aeq + 0.55, 14.6)))
        mld = VGroup(DashedLine(plot.c2p(aml, -2), plot.c2p(aml, 16), color=WHITE, stroke_width=1.5),
                     T(f"Λ takes over\nz ≈ {1 / 10 ** aml - 1:.2f}", size=15, line_spacing=0.8).move_to(plot.c2p(aml - 0.5, 14.6)))
        eras = VGroup(T("radiation era", size=17, color=COL_RAD).move_to(plot.c2p(-4.35, 4.0)),
                      T("matter era", size=17, color=COL_MAT).move_to(plot.c2p(-1.6, 8.5)),
                      T("Λ era", size=17, color=COL_DE).move_to(plot.c2p(0.55, 4.0)))
        self.play(FadeIn(ll))
        self.say("Plot all three on log scales, using today's measured amounts. Going back in time (smaller a), radiation "
                 "grows fastest, then matter. Λ never changes.")
        self.play(Create(eqd), Create(mld), FadeIn(eras))
        side = note_box(f"Ω_r = Ω_m/3401 ≈ {OM_R:.1e}\n(fixed by z_eq ≈ 3400 from §7)\nΩ_m = 0.286, Ω_Λ = 0.714", size=15, extra=True)
        side.move_to([5.6, -0.4, 0]).to_edge(RIGHT, buff=0.25)
        self.play(FadeIn(side))
        self.say("So the early Universe was radiation-dominated; after z ≈ 3400 matter took over; and only recently, at "
                 "z ≈ 0.36, did the constant Λ win. We live early in the Λ era.", extra=0.5)
        self.clear_stage()


class S05b_Friedmann(LessonScene):
    """Sections 5.4–5.6."""

    def construct(self):
        self.header = T("5   The Friedmann equations", size=22, color=SOFT).to_corner(UL, buff=0.28)
        self.add(self.header)
        self.sub("5.4", "Acceleration equation")
        self.acceleration()
        self.static()
        self.sub("5.5", "Solutions (flat, single component)")
        self.solutions()
        self.live_models()
        self.sub("5.6", "What the Universe is made of")
        self.composition()
        self.supernovae()
        self.end_scene()

    # ------------------------------------------------------------------
    def acceleration(self):
        h = T("Is the expansion slowing down or speeding up?", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        steps = VGroup(
            M(r"\dot R^2=\frac{8\pi G}{3}\rho R^2-kc^2\quad\Big|\ \frac{d}{dt}", size=32),
            M(r"2\dot R\ddot R=\frac{8\pi G}{3}\big(\dot\rho R^2+2\rho R\dot R\big)\ \Rightarrow\ "
              r"\frac{\ddot R}{R}=\frac{4\pi G}{3}\Big(\dot\rho\frac{R}{\dot R}+2\rho\Big)", size=32),
            M(r"\text{fluid eq. (9):}\quad \dot\rho\frac{R}{\dot R}=-3\Big(\rho+\frac{P}{c^2}\Big)", size=32),
        ).arrange(DOWN, buff=0.35)
        steps.scale_to_fit_width(min(steps.width, 12.5)).move_to(UP * 1.25)
        caps = ["Multiply the Friedmann equation by R² and differentiate with respect to time (k is a constant, so it drops out).",
                "Divide by 2ṘR: the acceleration depends on ρ and on how fast ρ changes...",
                "... and the fluid equation (9) tells us exactly how fast ρ changes."]
        for s_, c in zip(steps, caps):
            self.play(Write(s_), run_time=1.5)
            self.say(c)
        res = M(r"\frac{\ddot R}{R}=-\frac{4\pi G}{3}\Big(\rho+\frac{3P}{c^2}\Big)=-\frac{4\pi G}{3c^2}(\varepsilon+3P)", size=42, color=KEY)
        res.move_to(DOWN * 1.35)
        self.play(Write(res), Create(key_box(res, "KEY RESULT  (11)   acceleration equation")))
        self.say("Insert it and the 2ρ partly cancels: key result (11), the acceleration equation. Notice that pressure "
                 "gravitates too: in GR, pressure is a form of energy and adds to the pull.", extra=0.5)
        self.clear_stage()
        # w slider
        h2 = T("The sign of ρ + 3P/c² = ρ(1 + 3w)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        plot = Plot(x_range=(-1.2, 1.5), y_range=(0, 3.0), width=6.0, height=3.9, xticks=((-1, "−1/H₀"), (0, "today"), (1, "+1/H₀")),
                    yticks=((1, "1"), (2, "2"), (3, "3")), xlabel="time", ylabel="a", tick_size=16, label_size=18).move_to([-2.6, 0.15, 0])
        w = ValueTracker(0.0)

        def a_w(t, wv):
            # flat, single component with equation of state w, normalised to a = 1, ȧ = H0 = 1 at t = 0
            if abs(wv + 1) < 1e-3:
                return np.exp(t)
            p = 2 / (3 * (1 + wv))
            base = 1 + t / p
            return np.where(base > 0, np.abs(base) ** p, np.nan)
        def curve():
            wv = w.get_value()
            t = np.linspace(-1.2, 1.5, 300)
            a = a_w(t, wv)
            ok = np.isfinite(a)
            col = interpolate_color(ManimColor(COL_MAT), ManimColor(COL_DE), np.clip((1 / 3 - wv) / (4 / 3), 0, 1))
            return plot.curve(t[ok], a[ok], color=col, stroke_width=4)
        Cv = always_redraw(curve)
        tan = plot.curve(np.linspace(-1.0, 1.5, 10), 1 + np.linspace(-1.0, 1.5, 10), color=SOFT, stroke_width=1.5, smooth=False)
        tanl = T("constant speed (ä = 0)", size=15, color=SOFT).move_to(plot.c2p(0.95, 2.35))
        def info():
            wv = w.get_value()
            q = (1 + 3 * wv) / 2
            state = "DECELERATING" if wv > -1 / 3 + 0.01 else ("ACCELERATING" if wv < -1 / 3 - 0.01 else "coasting")
            col = COL_MAT if wv > -1 / 3 + 0.01 else (COL_DE if wv < -1 / 3 - 0.01 else WHITE)
            return VGroup(T(f"w = P/ρc² = {wv:+.2f}", size=24), T(f"ρ(1+3w): {'positive' if 1 + 3 * wv > 0.01 else ('negative' if 1 + 3 * wv < -0.01 else 'zero')}", size=20, color=SOFT),
                          T(state, size=26, color=col, weight=BOLD)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.6, 1.6, 0])
        I = always_redraw(info)
        self.play(FadeIn(plot), Create(tan), FadeIn(tanl))
        self.add(Cv, I)
        marks = VGroup(T("matter w = 0", size=16, color=COL_MAT), T("radiation w = ⅓", size=16, color=COL_RAD),
                       T("threshold w = −⅓", size=16, color=WHITE), T("Λ w = −1", size=16, color=COL_DE)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        marks.move_to([3.6, -0.5, 0])
        self.play(FadeIn(marks))
        self.say("For matter (w = 0) and radiation (w = ⅓), ρ and P are positive, so R̈ < 0: the expansion MUST decelerate. "
                 "The curve bends below the constant-speed line.", wait=0)
        self.play(w.animate.set_value(1 / 3), run_time=2.5)
        self.play(w.animate.set_value(0), run_time=2)
        self.catch_up()
        self.say("To accelerate, you need ρ + 3P/c² < 0: a component with pressure below −⅓ρc². Slide w down past −⅓ and "
                 "the curve bends upward. That component is called dark energy: 'repulsive gravity'.", wait=0)
        self.play(w.animate.set_value(-1 / 3), run_time=3)
        self.play(w.animate.set_value(-1.0), run_time=3)
        self.catch_up()
        lam = T("a cosmological constant:\nP = −ρ_Λc²  (w = −1)\n→ exponential growth", size=19, color=COL_DE, line_spacing=0.85).move_to([3.6, -1.65, 0])
        self.play(FadeIn(lam))
        self.say("A cosmological constant has w = −1 exactly, and gives exponential expansion.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def static(self):
        h = T("Einstein's static Universe and his 'biggest blunder'", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # ball on a hill: unstable equilibrium
        hill = FunctionGraph(lambda x: 1.2 - 0.5 * x * x, x_range=[-2.2, 2.2], color=SOFT, stroke_width=3).shift(LEFT * 3.3 + DOWN * 0.2)
        xb = ValueTracker(0.0)
        ball = always_redraw(lambda: Dot([-3.3 + xb.get_value(), 1.0 - 0.5 * xb.get_value() ** 2 + 0.22, 0], radius=0.18, color=ACCENT))
        self.play(Create(hill))
        self.add(ball)
        t1 = VGroup(T("1917: the Universe was believed static.", size=21),
                    M(r"\text{But (11): }\ \rho,P>0\ \Rightarrow\ \ddot R<0:\ \text{no static solution}", size=28),
                    T("Einstein added a cosmological constant Λ\nto balance gravity exactly.", size=21, line_spacing=0.85, color=COL_DE),
                    T("1929: Hubble finds the expansion.\nEinstein reportedly calls Λ his 'biggest blunder'.", size=21, line_spacing=0.85)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([2.9, 0.4, 0])
        for t in t1[:3]:
            self.play(FadeIn(t), run_time=0.8)
        self.say("Equation (11) says a universe of ordinary matter cannot stand still: Ṙ = R̈ = 0 is impossible. Since everyone "
                 "in 1917 believed the Universe was static, Einstein added a cosmological constant Λ to hold it up.")
        ex = note_box("Even then the balance is unstable, like a ball on a hilltop:\na tiny push and it collapses or runs away.",
                      size=16, extra=True).move_to([2.5, -1.68, 0])
        self.play(FadeIn(ex))
        self.play(xb.animate.set_value(2.0), run_time=2.5, rate_func=rate_functions.ease_in_quad)
        self.play(FadeIn(t1[3]))
        self.say("After Hubble showed the Universe expands, Einstein dropped Λ, reportedly calling it his biggest blunder. "
                 "The irony: in 1998, Λ came back, as the dark energy driving today's acceleration.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def solutions(self):
        h = T("Solving the Friedmann equation (k = 0)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        rows = VGroup(
            M(r"k=0:\quad \dot R^2\propto\rho R^2", size=32),
            M(r"\text{matter: }\rho\propto R^{-3}\Rightarrow\dot R^2\propto R^{-1}\Rightarrow R^{1/2}dR\propto dt\Rightarrow R^{3/2}\propto t", size=28, color=COL_MAT),
            M(r"\text{radiation: }\rho\propto R^{-4}\Rightarrow\dot R^2\propto R^{-2}\Rightarrow R\,dR\propto dt\Rightarrow R^{2}\propto t", size=28, color=COL_RAD),
            M(r"\Lambda:\ \rho=\text{const}\Rightarrow\dot R=HR\Rightarrow R\propto e^{Ht}", size=28, color=COL_DE),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(UP * 1.25)
        caps = ["With k = 0, the Friedmann equation says Ṙ² ∝ ρR². Plug in each dilution law and separate variables.",
                "Matter: Ṙ² ∝ 1/R, so √R dR ∝ dt, and integrating gives R^(3/2) ∝ t.",
                "Radiation: Ṙ² ∝ 1/R², so R dR ∝ dt and R² ∝ t: a slower start.",
                "Λ: Ṙ ∝ R with a constant rate H, so R grows exponentially, with no beginning."]
        for r_, c in zip(rows, caps):
            self.play(Write(r_), run_time=1.3)
            self.say(c)
        res = M(r"\text{matter: }R\propto t^{2/3},\ \ t_0=\frac{2}{3H_0}\approx9\ \mathrm{Gyr};\qquad\text{radiation: }R\propto t^{1/2};"
                r"\qquad\Lambda:\ R\propto e^{Ht}", size=32, color=KEY)
        res.scale_to_fit_width(min(res.width, 12.8)).move_to(DOWN * 1.2)
        self.play(Write(res), Create(key_box(res, "KEY RESULT  (12)")))
        self.say("Key result (12). For matter, R ∝ t^(2/3) gives H = Ṙ/R = 2/(3t), so today's age is t₀ = 2/(3H₀) "
                 f"≈ {2 / 3 * T_HUBBLE_GYR:.1f} Gyr with H₀ = 71. My calculation agrees with the notes' 9 Gyr.", extra=0.5)
        self.clear_stage()
        # ages picture
        h2 = T("Same H₀ today, different ages", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        TH = T_HUBBLE_GYR
        plot = Plot(x_range=(-16, 6), y_range=(0, 1.6), width=8.0, height=3.9, xticks=[(k, str(k)) for k in (-15, -10, -5, 0, 5)],
                    yticks=((0.5, "0.5"), (1, "1"), (1.5, "1.5")), xlabel="time from today (Gyr)", ylabel="a", tick_size=16,
                    label_size=18).move_to([-1.2, 0.2, 0])
        self.play(FadeIn(plot))
        t = np.linspace(-16, 6, 500)
        x = t / TH        # units of 1/H0
        rad = np.where(1 + 2 * x > 0, np.sqrt(np.clip(1 + 2 * x, 0, None)), np.nan)
        mat = np.where(1 + 1.5 * x > 0, np.clip(1 + 1.5 * x, 0, None) ** (2 / 3), np.nan)
        lam = np.exp(x)
        tl, al = a_of_t(OM_M, OM_L, OM_R, t_fwd=0.5)
        cs = [(rad, COL_RAD, f"radiation only: age 1/(2H₀) = {TH / 2:.1f} Gyr"),
              (mat, COL_MAT, f"matter only: age 2/(3H₀) = {2 * TH / 3:.1f} Gyr"),
              (lam, COL_DE, "Λ only: no beginning")]
        lab = VGroup()
        for k, (y, col, nm) in enumerate(cs):
            ok = np.isfinite(y)
            c = plot.curve(t[ok], y[ok], color=col, stroke_width=4)
            l = T(nm, size=17, color=col)
            lab.add(l)
            self.play(Create(c), run_time=1.5)
        lc = plot.curve(tl * TH, al, color=WHITE, stroke_width=4)
        lab.add(T(f"ΛCDM (notes' Ω values): age {-tl[0] * TH:.1f} Gyr", size=17, color=WHITE))
        lab.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        lab.move_to(plot.c2p(-15.6, 1.58), aligned_edge=UL)
        self.play(FadeIn(lab[:3]))
        self.say("Draw each solution with the same slope today (the same H₀). Decelerating universes curve down into the "
                 "past and hit a = 0 sooner: radiation-only would be 6.9 Gyr old, matter-only 9.2 Gyr.")
        self.play(Create(lc), FadeIn(lab[3]), run_time=1.5)
        gc = Rectangle(width=plot.c2p(-10, 0)[0] - plot.c2p(-13, 0)[0], height=0.25, stroke_width=0, fill_color=ACCENT,
                       fill_opacity=0.5).move_to([(plot.c2p(-13, 0)[0] + plot.c2p(-10, 0)[0]) / 2, plot.c2p(0, 0.1)[1], 0])
        gcl = T("oldest globular clusters: 10–13 Gyr", size=15, color=ACCENT).next_to(gc, UP, buff=0.05).add_background_rectangle(color=BG, opacity=0.85, buff=0.04).set_z_index(5)
        self.play(FadeIn(gc), FadeIn(gcl))
        self.say("But the oldest stars are 10–13 Gyr old: a matter-only Universe would be younger than its own stars! "
                 "Adding Λ, which decelerated less early on and accelerates now, gives about 13.4 Gyr. One of the hints for Λ.",
                 extra=0.5)
        hz = VGroup(M(r"H^2(z)=H_0^2\big[\Omega_r(1+z)^4+\Omega_m(1+z)^3", size=28, color=WHITE),
                    M(r"+\,\Omega_k(1+z)^2+\Omega_\Lambda\big]", size=28, color=WHITE)).arrange(DOWN, aligned_edge=RIGHT, buff=0.15)
        hz.scale_to_fit_width(min(hz.width, 3.9)).move_to([4.95, 0.6, 0])
        self.play(FadeIn(hz))
        self.say("With all components together, the Friedmann equation in terms of redshift (next section) reads H²(z) = "
                 "H₀²[Ω_r(1+z)⁴ + Ω_m(1+z)³ + Ω_k(1+z)² + Ω_Λ]: each term follows its own dilution law.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def live_models(self):
        h = T("Build your own universe", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        plot = Plot(x_range=(-1.2, 2.0), y_range=(0, 3.0), width=7.0, height=4.0, xticks=((-1, "−1/H₀"), (0, "today"), (1, "+1/H₀"), (2, "+2/H₀")),
                    yticks=((1, "1"), (2, "2"), (3, "3")), xlabel="time (units of 1/H₀ = 13.8 Gyr)", ylabel="a", tick_size=16,
                    label_size=18).move_to([-2.3, 0.1, 0])
        Om = ValueTracker(1.0)
        OL = ValueTracker(0.0)
        self.play(FadeIn(plot))
        cache = {}

        def sol():
            key = (round(Om.get_value(), 3), round(OL.get_value(), 3))
            if key not in cache:
                cache[key] = a_of_t(key[0], key[1], 0.0, t_fwd=2.0, a_min=0.01)
            return cache[key]
        def curve():
            t, a = sol()
            return plot.curve(t, a, color=ACCENT, stroke_width=4)
        def info():
            t, a = sol()
            om, ol = Om.get_value(), OL.get_value()
            ok = 1 - om - ol
            age = -t[0] * T_HUBBLE_GYR
            fate = "recollapses (big crunch)" if a[-1] < a[-2] else "expands forever"
            q = om / 2 - ol
            return VGroup(T(f"Ω_m = {om:.2f}    Ω_Λ = {ol:.2f}", size=22),
                          T(f"Ω_k = 1 − Ω_m − Ω_Λ = {ok:+.2f}", size=19, color=SOFT),
                          T(f"age = {age:.1f} Gyr", size=22, color=ACCENT),
                          T(f"today: {'accelerating' if q < 0 else 'decelerating'} (q₀ = Ω_m/2 − Ω_Λ = {q:+.2f})", size=17,
                            color=COL_DE if q < 0 else COL_MAT),
                          T(f"future: {fate}", size=18, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([4.1, 0.9, 0])
        Cv = always_redraw(curve)
        I = always_redraw(info)
        dot = Dot(plot.c2p(0, 1), radius=0.08, color=WHITE)
        self.add(Cv, I, dot)
        self.say("Now combine matter and Λ, and solve the Friedmann and acceleration equations numerically. Every curve "
                 "passes through today with the same slope H₀. Start with matter only, Ω_m = 1.")
        self.say("More matter: the Universe is younger and eventually recollapses.", wait=0)
        self.play(Om.animate.set_value(3.0), run_time=4)
        self.catch_up()
        self.say("Less matter: older, open, expanding forever.", wait=0)
        self.play(Om.animate.set_value(0.29), run_time=4)
        self.catch_up()
        self.say("Now add the measured dark energy, Ω_Λ ≈ 0.71: the curve bends upward at late times, the Universe is "
                 "accelerating today, and its age comes out at about 13.4 Gyr, comfortably older than the oldest stars.", wait=0)
        self.play(OL.animate.set_value(OM_L), Om.animate.set_value(OM_M), run_time=4)
        self.catch_up()
        ex = note_box("Ages here use the notes' H₀ = 71 km/s/Mpc.\nPlanck (2018) gives H₀ = 67.4 and an age of 13.8 Gyr.",
                      size=15, extra=True, width=4.4).move_to([4.5, -1.1, 0])
        self.play(FadeIn(ex))
        self.wait(3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def composition(self):
        h = T("The cosmic inventory", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # the notes' table
        hdr = ["", "Ω_baryon", "Ω_dark matter", "Ω_dark energy", "Ω_total"]
        val = ["Value", "0.046", "0.24", "0.71", "1.00 ± 0.02"]
        cols = [WHITE, COL_BAR, COL_DM, COL_DE, WHITE]
        tab = VGroup()
        for k, (a, b, c) in enumerate(zip(hdr, val, cols)):
            top = T(a or "Ω", size=20, color=c)
            if not a:
                top.set_opacity(0)
            cell = VGroup(top, T(b, size=22, color=c)).arrange(DOWN, buff=0.25)
            tab.add(cell)
        tab.arrange(RIGHT, buff=0.7).move_to([0, 2.1, 0])
        for c in tab:
            c[0].align_to(tab, UP)
            c[1].align_to(tab[1][1], DOWN)
        rule1 = Line(tab.get_corner(UL) + UP * 0.12 + LEFT * 0.2, tab.get_corner(UR) + UP * 0.12 + RIGHT * 0.2, color=WHITE, stroke_width=1.5)
        rule2 = Line(tab.get_corner(DL) + DOWN * 0.12 + LEFT * 0.2, tab.get_corner(DR) + DOWN * 0.12 + RIGHT * 0.2, color=WHITE, stroke_width=1.5)
        rule3 = Line(rule1.get_start() + DOWN * 0.48, rule1.get_end() + DOWN * 0.48, color=WHITE, stroke_width=0.8)
        tl = T("table from the notes (§5.6)", size=14, color=SOFT).next_to(rule2, DOWN, buff=0.08).align_to(rule2, RIGHT)
        self.play(FadeIn(tab), Create(rule1), Create(rule2), Create(rule3), FadeIn(tl))
        self.say("CMB anisotropies, supernovae and large-scale structure all point to the same answer: a flat Universe, "
                 "Ω_total = 1.00 ± 0.02, made of three ingredients.")
        # waffle chart 100 squares
        sq = VGroup(*[Square(0.27, stroke_width=1, stroke_color=BG) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.04)
        sq.move_to([-3.4, -0.55, 0])
        for s in sq:
            s.set_fill(GREY_D, 0.4)
        self.play(FadeIn(sq))
        parts = [(5, COL_BAR, "ordinary matter (baryons): 4.6%",
                  "Ordinary matter, everything made of atoms (stars, gas, planets, us), is under 5%."),
                 (24, COL_DM, "dark matter: 24%",
                  "Dark matter, the invisible mass of Part 5's rotation curves and clusters, is about a quarter."),
                 (71, COL_DE, "dark energy: 71%",
                  "And the largest share, 71%, is dark energy, the Λ-like component that makes the expansion accelerate.")]
        k = 0
        labs = VGroup()
        for n, col, nm, cap in parts:
            l = T(nm, size=21, color=col)
            labs.add(l)
            l.move_to([2.6, 0.85 - 0.6 * len(labs), 0], aligned_edge=LEFT)
            self.play(LaggedStart(*[s.animate.set_fill(col, 0.9) for s in sq[k:k + n]], lag_ratio=0.02), FadeIn(l), run_time=1.5)
            k += n
            self.say(cap)
        ex = note_box("Planck 2018: Ω_b = 0.049, Ω_DM = 0.265, Ω_Λ = 0.685. Of the baryons,\n"
                      "only ~10% are in stars; most are hot diffuse gas (Part 5's clusters).", size=15, extra=True)
        ex.scale_to_fit_width(min(ex.width, 4.6)).move_to([4.5, -1.5, 0])
        self.play(FadeIn(ex))
        self.say("95% of the Universe is in forms we have never seen in a laboratory. Everything you have studied in this "
                 "course, every star and galaxy, is the remaining few percent.", extra=1.0)
        self.clear_stage()

    # ------------------------------------------------------------------
    def supernovae(self):
        h = T("1998: distant supernovae are too faint", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # distance modulus relative to an empty (coasting) universe
        mu = lambda z, om, ol: 5 * np.log10(lum_dist(z, om, ol))
        zs = np.linspace(0.02, 1.2, 90)
        base = np.array([mu(z, 0.0, 0.0) for z in zs])
        plot = Plot(x_range=(0, 1.2), y_range=(-0.7, 0.4), width=7.0, height=3.9, xticks=((0.25, "0.25"), (0.5, "0.5"), (0.75, "0.75"), (1.0, "1.0")),
                    yticks=((-0.5, "−0.5"), (0, "0"), (0.25, "+0.25")), xlabel="redshift z",
                    ylabel="Δ(m − M) vs empty universe (mag)", tick_size=16, label_size=17).move_to([-2.2, 0.15, 0])
        self.play(FadeIn(plot))
        zero = DashedLine(plot.c2p(0, 0), plot.c2p(1.2, 0), color=SOFT, stroke_width=1.5)
        models = [((1.0, 0.0), COL_MAT, "matter only (Ω_m = 1)"), ((0.29, 0.0), "#7fd1b9", "Ω_m = 0.29, no Λ"),
                  ((0.29, 0.71), COL_DE, "Ω_m = 0.29, Ω_Λ = 0.71")]
        curves = VGroup()
        ll = VGroup()
        for (om, ol), col, nm in models:
            d = np.array([mu(z, om, ol) for z in zs]) - base
            curves.add(plot.curve(zs, d, color=col, stroke_width=4))
            ll.add(T(nm, size=17, color=col))
        ll.add(T("empty, coasting (Ω = 0)", size=17, color=SOFT))
        ll.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.3, 1.4, 0])
        self.play(Create(zero), FadeIn(ll[3]))
        for c, l in zip(curves, ll):
            self.play(Create(c), FadeIn(l), run_time=1.2)
        up = T("fainter ↑  (farther)", size=15, color=SOFT).move_to(plot.c2p(0.18, 0.33))
        self.play(FadeIn(up))
        self.say("Plot how much fainter each supernova is than it would be in an empty, coasting universe. Decelerating "
                 "models predict brighter (closer) supernovae, below the line. Accelerating models predict fainter ones, above.")
        rng = np.random.default_rng(5)
        zsn = np.sort(rng.uniform(0.05, 1.0, 34))
        dsn = np.array([mu(z, 0.29, 0.71) - mu(z, 0, 0) for z in zsn]) + rng.normal(0, 0.12, 34)
        pts = VGroup(*[Dot(plot.c2p(a, b), radius=0.05, color=WHITE) for a, b in zip(zsn, dsn)])
        self.play(LaggedStart(*[FadeIn(p, scale=2) for p in pts], lag_ratio=0.05), run_time=2.5)
        sim = T("simulated SN Ia (0.12 mag scatter), drawn from the Λ model", size=14, color=SOFT).move_to(plot.c2p(0.56, -0.61))
        self.play(FadeIn(sim))
        d1 = mu(0.5, 0.29, 0.71) - mu(0.5, 0.29, 0.0)
        self.say("Two teams measured dozens of Type Ia supernovae (Section 2's standard candles). At z ≈ 0.5 they were "
                 f"fainter than ANY decelerating model allows: about {d1:.2f} mag fainter than the same matter without Λ. "
                 "The expansion is accelerating.", extra=0.5)
        nob = note_box("Perlmutter, Schmidt and Riess shared the\n2011 Nobel Prize for this discovery.", size=15, extra=True)
        nob.move_to([4.5, -0.1, 0])
        self.play(FadeIn(nob))
        self.say("Combined with the CMB (Ω_total = 1) and clusters (Ω_m ≈ 0.3), the supernovae closed the case for "
                 "dark energy.", extra=0.5)
        self.clear_stage()
