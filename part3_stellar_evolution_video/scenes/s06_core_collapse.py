from common import *


def particle(kind, r=0.07):
    col = {"p": PROTON, "n": NEUTRON, "e": ELECTRON, "nu": NEUTRINO}[kind]
    return Circle(radius=r, fill_color=col, fill_opacity=1, stroke_color=BLACK, stroke_width=1)


class S06_CoreCollapse(LessonScene):
    def construct(self):
        self.section(4, "Core collapse, supernovae and neutron stars", "lectures Oct. 22, 27 · Maoz §4.3")

        # ---------------- 4.1 core collapse --------------------------------
        cen = np.array([-3.4, -0.1, 0])
        shells = VGroup(*[Circle(radius=r, fill_color=c, fill_opacity=0.9, stroke_color=BLACK, stroke_width=1).move_to(cen)
                          for r, c in [(2.5, EL["He"]), (2.0, EL["C"]), (1.6, EL["O"]), (1.25, EL["Si"])]])
        fe = Circle(radius=0.9, fill_color=EL["Fe"], fill_opacity=1, stroke_color=BLACK, stroke_width=1).move_to(cen)
        fel = T("Fe core", size=22, weight=BOLD).move_to(cen)
        self.play(FadeIn(shells), FadeIn(fe), FadeIn(fel))
        t1 = VGroup(T("Once the Fe core exceeds ~M_Ch ...", size=24, color=ACCENT),
                    T("it collapses on a free-fall time", size=22),
                    M(r"\tau_{\rm ff}\sim\frac{1}{\sqrt{G\rho}}\sim0.1\ {\rm s}", size=36)).arrange(DOWN, buff=0.2)
        t1.move_to([3.3, 1.6, 0])
        self.play(FadeIn(t1, lag_ratio=0.3), run_time=1.5)
        self.say("Once the iron core grows past ~1.4 M☉, electron degeneracy can no longer hold it up. It collapses — "
                 "in about a tenth of a second, the free-fall time at these densities (ρ ~ 10⁹–10¹⁰ g cm⁻³).")
        self.say("As it collapses it heats up, and two processes kick in that REMOVE pressure support, making the "
                 "collapse run away:")
        self.play(FadeOut(VGroup(shells, fe, fel, t1)))

        # photodisintegration
        h1 = T("① photodisintegration", size=28, weight=BOLD, color=PHOTON).move_to([0, 2.7, 0])
        r1 = M(r"\gamma+{}^{56}{\rm Fe}\;\to\;13\,{}^4{\rm He}+4n,\qquad \gamma+{}^4{\rm He}\;\to\;2p+2n", size=36)
        r1.next_to(h1, DOWN, buff=0.25)
        self.play(FadeIn(h1), Write(r1))
        fe56 = nucleus(26, 30, r=0.1, seed=5).move_to([-3.5, -0.6, 0])
        g = photon_wave([-6.5, 0.6, 0], fe56.get_center() + LEFT * 0.5 + UP * 0.2, waves=7)
        self.play(FadeIn(fe56))
        self.play(Create(g), run_time=0.8)
        self.remove(g)
        rng = np.random.default_rng(1)
        pieces = VGroup()
        for k in range(13):
            hh = nucleus(2, 2, r=0.07, seed=k).move_to(fe56.get_center())
            pieces.add(hh)
        ns = VGroup(*[particle("n", 0.07).move_to(fe56.get_center()) for _ in range(4)])
        self.remove(fe56)
        self.add(pieces, ns)
        anims = []
        for k, m in enumerate(list(pieces) + list(ns)):
            ang = 2 * PI * k / 17 + rng.uniform(-0.1, 0.1)
            d = rng.uniform(1.0, 1.9)
            anims.append(m.animate.shift(d * np.array([np.cos(ang), np.sin(ang) * 0.75, 0])))
        self.play(*anims, run_time=1.3)
        lab = T("13 ⁴He + 4 n", size=22).move_to([-3.5, 1.25, 0])
        self.play(FadeIn(lab))
        # He -> 2p + 2n
        he = nucleus(2, 2, r=0.12, seed=3).move_to([2.6, -0.6, 0])
        self.play(FadeIn(he))
        g2 = photon_wave([0.4, 0.4, 0], he.get_center() + LEFT * 0.25, waves=6)
        self.play(Create(g2), run_time=0.6)
        self.remove(g2, he)
        bits = VGroup(particle("p", 0.12), particle("p", 0.12), particle("n", 0.12), particle("n", 0.12))
        for b in bits:
            b.move_to([2.6, -0.6, 0])
        self.add(bits)
        self.play(*[b.animate.shift(1.0 * np.array([np.cos(a), np.sin(a), 0])) for b, a in
                    zip(bits, [0.4, 2.0, 3.6, 5.2])], run_time=1)
        self.say("Photodisintegration: the core is so hot that its gamma rays smash iron back into helium, and helium "
                 "into free protons and neutrons. This UNDOES millions of years of fusion — and costs a lot of energy.")
        self.play(FadeOut(VGroup(pieces, ns, lab, bits, h1, r1)))

        # neutronization
        h2 = T("② neutronization", size=28, weight=BOLD, color=NEUTRINO).move_to([0, 2.7, 0])
        r2 = M(r"e^-+p\;\to\;n+\nu_e", size=44).next_to(h2, DOWN, buff=0.25)
        self.play(FadeIn(h2), Write(r2))
        e = particle("e", 0.08).move_to([-4, -0.6, 0])
        p = particle("p", 0.15).move_to([0, -0.6, 0])
        el = M("e^-", size=30, color=ELECTRON).next_to(e, UP)
        pl = M("p", size=30, color=PROTON).next_to(p, UP)
        self.play(FadeIn(e), FadeIn(p), FadeIn(el), FadeIn(pl))
        self.play(e.animate.move_to(p.get_center()), el.animate.move_to(p.get_center() + UP * 0.45), run_time=1.2)
        n = particle("n", 0.15).move_to(p.get_center())
        nu = particle("nu", 0.06).move_to(p.get_center())
        self.remove(e, p, el)
        nl = M("n", size=30).next_to(n, DOWN)
        nul = M(r"\nu_e", size=30, color=NEUTRINO)
        self.add(n, nu)
        self.play(Transform(pl, nl), nu.animate.move_to([5.5, 0.4, 0]), run_time=1.3)
        nul.next_to(nu, UP)
        self.play(FadeIn(nul))
        escape = T("escapes the star", size=18, color=NEUTRINO).next_to(nu, DOWN)
        self.play(FadeIn(escape))
        self.say("Neutronization: electrons are squeezed into protons, making neutrons and neutrinos (which fly away). "
                 "This removes the very electrons whose degeneracy pressure was supporting the core!")
        why = VGroup(T("Both processes absorb energy (they undo the binding built up by fusion)", size=22),
                     T("and neutronization deletes the electrons that held the core up", size=22),
                     T("→ the collapse accelerates", size=24, color=KEY)).arrange(DOWN, buff=0.15).move_to([0, -1.9, 0])
        self.play(FadeOut(VGroup(n, nu, pl, nul, escape)), FadeIn(why, lag_ratio=0.3))
        self.wait(2)
        self.clear_stage()

        # collapse + bounce + supernova
        C = np.array([0, 0.1, 0])
        core = Circle(radius=1.3, fill_color=EL["Fe"], fill_opacity=1, stroke_width=0).move_to(C)
        rng = np.random.default_rng(3)
        env = VGroup()
        angs = rng.uniform(0, 2 * PI, 160)
        rads = rng.uniform(1.6, 3.0, 160)
        for a, r in zip(angs, rads):
            env.add(Dot(C + r * np.array([np.cos(a), np.sin(a), 0]), radius=0.035, color=EL["Si"] if r < 2.2 else EL["O"]))
        tt = ValueTracker(0)
        clock = always_redraw(lambda: T(f"t = {tt.get_value() * 1000:.0f} ms", size=28, color=ACCENT).move_to([5.0, 2.5, 0]))
        self.play(FadeIn(core), FadeIn(env))
        self.add(clock)
        self.say("Now watch the whole collapse. The inner core falls in at a good fraction of the speed of light...",
                 wait=0)
        inward = [d.animate.move_to(C + 0.55 * (d.get_center() - C)) for d in env]
        self.play(core.animate.scale(0.09).set_fill(NEUTRON), tt.animate.set_value(0.1), *inward, run_time=3,
                  rate_func=rush_into)
        self.catch_up()
        nsl = T("neutron star\n(R ~ 10 km)", size=20, line_spacing=0.8).next_to(core, DOWN, buff=0.15)
        self.play(Flash(core, color=WHITE, flash_radius=0.4), FadeIn(nsl))
        st = VGroup(T("stops at nuclear density:", size=22),
                    T("neutron degeneracy pressure", size=22, color=ACCENT),
                    M(r"P_n\propto\frac{n_n^{5/3}}{m_n}", size=36)).arrange(DOWN, buff=0.12).move_to([4.6, 0.6, 0])
        self.play(FadeIn(st))
        self.say("The collapse halts only at nuclear density (~10¹⁴ g cm⁻³), where NEUTRON degeneracy pressure takes "
                 "over — the same physics as in white dwarfs, but with neutrons. A neutron star is born.")
        shock = Circle(radius=0.3, stroke_color=WHITE, stroke_width=6).move_to(C)
        self.play(GrowFromCenter(shock), run_time=0.3)
        outward = [d.animate.move_to(C + 2.6 * (d.get_center() - C)).set_opacity(0.4) for d in env]
        self.play(shock.animate.scale(13).set_stroke(opacity=0), *outward, run_time=2.5, rate_func=rush_from)
        sn = icon_sn(1.0).move_to(C)
        self.play(FadeIn(sn, scale=0.3), run_time=0.5)
        self.play(sn.animate.scale(1.6).set_opacity(0), run_time=1.5)
        snl = T("core-collapse supernova\n(Types II, Ib, Ic)", size=26, color=ACCENT, weight=BOLD, line_spacing=0.8).move_to([-4.3, 2.3, 0])
        self.play(FadeIn(snl))
        self.say("The infalling envelope slams into the rigid new neutron star and BOUNCES: an outward shock blows the "
                 "rest of the star apart. This is a core-collapse supernova (spectral Types II, Ib and Ic).")
        self.clear_stage()

        # ---------------- 4.2 energy budget --------------------------------
        h = T("4.2  Energy budget", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        e1 = M(r"E\approx 8.8\ {\rm MeV}\times\frac{10\times2\times10^{33}}{1.67\times10^{-24}}\times1.6\times10^{-6}"
               r"\ \frac{\rm erg}{\rm MeV}=1.7\times10^{53}\ {\rm erg}\ \ \text{in}\sim0.1\ {\rm s}", size=32)
        l1 = T("lecture estimate: unbind ~10 M☉ of Fe nuclei into free nucleons (8.8 MeV each)", size=20, color=SOFT)
        e2 = M(r"E\sim\frac{GM_{\rm NS}^2}{R_{\rm NS}}\approx\frac{6.7\times10^{-8}\,(2.8\times10^{33})^2}{10^6}"
               r"\approx5\times10^{53}\ {\rm erg}", size=38, color=KEY)
        l2 = T("more fundamentally: the gravitational binding energy of the newborn neutron star", size=20, color=SOFT)
        g1 = VGroup(l1, e1).arrange(DOWN, buff=0.15)
        g2 = VGroup(l2, e2).arrange(DOWN, buff=0.45)
        VGroup(g1, g2).arrange(DOWN, buff=0.6).move_to(UP * 0.6)
        self.play(FadeIn(l1), Write(e1), run_time=2)
        self.say("Lecture estimate: count the nucleons in ~10 M☉ (mass / m_p) and multiply by the 8.8 MeV per nucleon "
                 "needed to unbind iron: ~2 × 10⁵³ erg, released in a tenth of a second.")
        self.play(FadeIn(l2), Write(e2), run_time=2)
        kb = key_box(e2)
        self.play(Create(kb))
        self.say("More fundamentally, the energy comes from gravity: collapsing 1.4 M☉ to a 10 km ball releases its "
                 "binding energy GM²/R ≈ 5 × 10⁵³ erg (eq. 6).")
        sun = M(r"\frac{E}{L_\odot}\sim10^{20}\ {\rm s}\sim10^{12}\ {\rm yr}", size=36).next_to(g2, DOWN, buff=0.45)
        self.play(Write(sun))
        self.say("For scale: the Sun would need 10²⁰ s — a thousand billion years, 100× its lifetime — to radiate that much.")
        self.clear_stage()

        # 10 000-cell picture of the energy split
        side = 4.6
        big = Square(side_length=side, fill_color=NEUTRINO, fill_opacity=0.85, stroke_width=0).move_to([-3.2, -0.1, 0])
        cell = side / 100
        row = Rectangle(width=side, height=cell, fill_color=ORANGE, fill_opacity=1, stroke_width=0)
        row.move_to(big.get_corner(UL), aligned_edge=UL)
        light = Square(side_length=cell, fill_color=PHOTON, fill_opacity=1, stroke_width=0).move_to(row.get_corner(UL), aligned_edge=UL)
        title = T("the energy of one supernova = 10 000 squares", size=22, color=SOFT).next_to(big, UP, buff=0.2)
        self.play(FadeIn(big), FadeIn(title))
        lg = VGroup(VGroup(Square(0.3, fill_color=NEUTRINO, fill_opacity=1, stroke_width=0), T("~99%  neutrinos", size=24)).arrange(RIGHT),
                    VGroup(Square(0.3, fill_color=ORANGE, fill_opacity=1, stroke_width=0), T("~1%  kinetic energy of ejecta (10⁵¹ erg)", size=24)).arrange(RIGHT),
                    VGroup(Square(0.3, fill_color=PHOTON, fill_opacity=1, stroke_width=0), T("~0.01%  light", size=24)).arrange(RIGHT)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.2, 1.8, 0])
        self.play(FadeIn(lg[0]))
        self.play(FadeIn(row), FadeIn(lg[1]))
        self.play(FadeIn(light), FadeIn(lg[2]))
        # zoom inset
        zoom_src = Square(side_length=cell * 10, stroke_color=WHITE, stroke_width=2).move_to(big.get_corner(UL), aligned_edge=UL)
        inset = VGroup()
        zc = 0.24
        for i in range(10):
            for j in range(10):
                col = PHOTON if (i == 0 and j == 0) else (ORANGE if i == 0 else NEUTRINO)
                inset.add(Square(side_length=zc, fill_color=col, fill_opacity=1, stroke_color=BG, stroke_width=1)
                          .move_to([1.4 + j * zc, -0.6 - i * zc, 0]))
        frame = SurroundingRectangle(inset, buff=0, color=WHITE, stroke_width=2)
        l1_ = Line(zoom_src.get_corner(UR), frame.get_corner(UL), stroke_width=1, color=WHITE)
        l2_ = Line(zoom_src.get_corner(DR), frame.get_corner(DL), stroke_width=1, color=WHITE)
        zl = T("zoom ×10", size=18, color=SOFT).next_to(frame, RIGHT, buff=0.2)
        self.play(Create(zoom_src), Create(l1_), Create(l2_), FadeIn(inset), Create(frame), FadeIn(zl))
        self.say("Split the energy into 10 000 squares. ~9 900 go into neutrinos, ~100 into the kinetic energy of the "
                 "ejecta (10⁵¹ erg), and just ONE square is light — yet that light outshines the whole host galaxy for weeks.",
                 extra=1)
        self.say("Not just theory: neutrinos from SN 1987A (in the Large Magellanic Cloud) were detected on Earth — "
                 "about two dozen events, a few hours before the light arrived.")
        self.clear_stage()

        # ---------------- neutrino escape: random walk ---------------------
        h = T("Neutrino escape (Midterm 2)", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        R = 2.4
        C = np.array([-3.4, -0.25, 0])
        ns_c = Circle(radius=R, fill_color="#1d2a4a", fill_opacity=1, stroke_color="#9fb7ff", stroke_width=3).move_to(C)
        rl = T("R = 12 km", size=20, color="#9fb7ff").next_to(ns_c, DOWN, buff=0.1)
        self.play(FadeIn(ns_c), FadeIn(rl))
        eqs = VGroup(M(r"n\approx\frac{M}{m_n\,\frac43\pi R^3}\approx2\times10^{38}\ {\rm cm^{-3}}", size=32),
                     M(r"\ell=\frac{1}{n\sigma_\nu}\approx4\times10^{3}\ {\rm cm}\ll R\quad(\sigma_\nu\sim10^{-42}\,{\rm cm^2})", size=30),
                     M(r"N\sim\Big(\frac{R}{\ell}\Big)^2\ \text{steps}\ \Rightarrow\ t\approx\frac{N\ell}{c}=\frac{R^2}{\ell c}", size=32),
                     M(r"t\approx\frac{(1.2\times10^6)^2}{4\times10^3\times3\times10^{10}}\sim10^{-2}\ {\rm s}", size=32, color=KEY)
                     ).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([3.3, 0.2, 0])
        eqs.scale_to_fit_width(min(eqs.width, 6.6))
        self.play(Write(eqs[0]))
        self.say("Even neutrinos — which pass through the whole Earth without noticing — get trapped in a newborn neutron "
                 "star. For M = 1.4 M☉, R = 12 km, the nucleon density is n ≈ 2 × 10³⁸ cm⁻³.")
        self.play(Write(eqs[1]))
        self.say("With a cross-section σ ~ 10⁻⁴² cm², the mean free path ℓ = 1/(nσ) is only ~40 m — tiny compared to R. "
                 "So each neutrino random-walks its way out.")
        step = 0.12
        rng = np.random.default_rng(11)
        walks = []
        for _ in range(60):
            p = np.zeros(2)
            path = [p.copy()]
            while np.linalg.norm(p) < R and len(path) < 1500:
                a = rng.uniform(0, 2 * PI)
                p = p + step * np.array([np.cos(a), np.sin(a)])
                path.append(p.copy())
            if np.linalg.norm(p) >= R and 250 < len(path) < 900:
                walks.append(path)
            if len(walks) >= 4:
                break
        vm = []
        for k, wpath in enumerate(walks):
            v = VMobject(stroke_color=[NEUTRINO, "#80deea", "#f48fb1", "#fff59d"][k % 4], stroke_width=2 if k == 0 else 1.2,
                         stroke_opacity=1 if k == 0 else 0.6)
            v.set_points_as_corners([C + np.array([x, y, 0]) for x, y in wpath])
            vm.append(v)
        straight = DashedLine(C, C + R * np.array([np.cos(0.5), np.sin(0.5), 0]) , color=WHITE)
        self.play(Create(vm[0]), run_time=7, rate_func=linear)
        self.play(*[Create(v) for v in vm[1:]], run_time=4, rate_func=linear)
        self.play(Write(eqs[2]))
        self.say("A random walk of N steps of length ℓ only gets you a distance ℓ√N. To cover R you need N ~ (R/ℓ)² "
                 "steps, taking a total time Nℓ/c = R²/(ℓc).")
        self.play(Write(eqs[3]), Create(key_box(eqs[3], label="ESCAPE TIME")))
        self.say("Numbers: ~10 ms. Real numbers: R/ℓ ≈ 300, so each neutrino scatters ~10⁵ times on its way out — "
                 "still fast enough to carry away the energy in seconds.")
        self.clear_stage()

        # ---------------- Type Ia ----------------------------------------
        h = T("Type Ia supernovae: a different beast", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        giant = glow_star(1.1, temp_color(3800), glow=1.3).move_to([-4.0, 0.5, 0])
        wdp = np.array([-0.6, 0.5, 0])
        disk = VGroup(*[Ellipse(width=1.2 - 0.2 * i, height=0.35 - 0.06 * i, stroke_width=0,
                                fill_color=interpolate_color(ManimColor(ORANGE), WHITE, i / 4), fill_opacity=0.6).move_to(wdp)
                        for i in range(5)])
        wdd = icon_wd(0.1).move_to(wdp)
        stream = VMobject(stroke_color=ORANGE, stroke_width=4).set_points_smoothly(
            [[-2.9, 0.5, 0], [-2.0, 0.65, 0], [-1.2, 0.75, 0], [-0.6, 0.62, 0]])
        self.play(FadeIn(giant), FadeIn(wdd), FadeIn(disk))
        self.play(Create(stream))
        lab = T("C/O white dwarf\naccreting from a companion", size=20, line_spacing=0.8).next_to(wdp, DOWN, buff=0.45)
        self.play(FadeIn(lab))
        mt = ValueTracker(1.0)
        meter = NumberLine(x_range=[0.9, 1.5, 0.1], length=4, include_numbers=False, color=GREY_B).move_to([4.0, 1.4, 0])
        tick = Line(meter.n2p(1.4) + DOWN * 0.15, meter.n2p(1.4) + UP * 0.15, color=KEY, stroke_width=4)
        tl = T("M_Ch", size=20, color=KEY).next_to(tick, UP, buff=0.05)
        fillb = always_redraw(lambda: Line(meter.n2p(0.9), meter.n2p(mt.get_value()), color="#eef3ff", stroke_width=10))
        ml = always_redraw(lambda: T(f"M_WD = {mt.get_value():.2f} M☉", size=24).next_to(meter, DOWN, buff=0.2))
        self.play(FadeIn(meter), FadeIn(tick), FadeIn(tl))
        self.add(fillb, ml)
        self.say("Type Ia supernovae are different. A carbon–oxygen white dwarf in a binary gains mass (by accretion or a "
                 "merger) and approaches the Chandrasekhar mass...", wait=0)
        self.play(mt.animate.set_value(1.39), run_time=4)
        self.catch_up()
        boom = icon_sn(0.6).move_to(wdp)
        self.play(FadeIn(boom, scale=0.2), FadeOut(wdd), FadeOut(disk), FadeOut(stream), run_time=0.6)
        self.play(boom.animate.scale(3).set_opacity(0), run_time=1.5)
        nothing = T("no remnant!", size=26, color=KEY, weight=BOLD).move_to(wdp)
        self.play(FadeIn(nothing))
        self.say("... carbon ignites in a runaway thermonuclear explosion that disrupts the WHOLE white dwarf. Nothing is "
                 "left behind: no neutron star, no black hole.")
        self.remove(fillb, ml)
        self.play(FadeOut(VGroup(giant, nothing, lab, meter, tick, tl)))
        ax = Axes(x_range=[0, 60, 10], y_range=[0, 1.1, 0.5], x_length=6, y_length=3, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([-1.5, -0.2, 0])
        xl = T("days", size=18, color=SOFT).next_to(ax, DOWN, buff=0.1)
        yl = T("luminosity", size=18, color=SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.1)
        curves = VGroup()
        for k, (w, c) in enumerate([(1.0, ACCENT), (0.85, "#80deea"), (1.15, "#f48fb1")]):
            f = lambda t, w=w: np.exp(-((t - 18) / (6 * w)) ** 2) if t < 18 else np.exp(-(t - 18) / (25 * w)) * 0.98 + 0.02 * np.exp(-((t - 18) / 6) ** 2)
            curves.add(ax.plot(f, x_range=[2, 60], color=c, stroke_width=3))
        pk = DashedLine(ax.c2p(0, 1), ax.c2p(60, 1), color=WHITE, stroke_width=1.5)
        self.play(Create(ax), FadeIn(xl), FadeIn(yl))
        self.play(LaggedStart(*[Create(c) for c in curves], lag_ratio=0.3), Create(pk), run_time=2.5)
        sc = T("nearly uniform peak luminosity\n→ 'standard candles':\ncompare with the observed flux\n→ distance (Part 6)",
               size=22, line_spacing=0.85).move_to([4.3, 0.0, 0])
        self.play(FadeIn(sc))
        self.say("Because they always blow up near the same mass, Type Ia supernovae reach nearly the same peak luminosity. "
                 "That makes them distance indicators — the standard candles of Part 6.")
        self.end_scene()
