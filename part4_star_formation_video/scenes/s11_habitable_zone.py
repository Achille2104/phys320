from common import *


def T_eq(a_au, L=1.0, A=0.3):
    """Eq. (13), kelvin."""
    return (L * LSUN_CGS * (1 - A) / (16 * np.pi * SIGMA_SB * (a_au * AU_CGS) ** 2)) ** 0.25


def a_HZ(Tk, L=1.0, A=0.3):
    """Eq. (14), AU."""
    return np.sqrt(L * LSUN_CGS * (1 - A) / (16 * np.pi * SIGMA_SB * Tk ** 4)) / AU_CGS


class S11_HabitableZone(LessonScene):
    def construct(self):
        self.section(10, "Equilibrium temperature and the habitable zone", "lecture Nov. 10 · Maoz §6.4")
        self.energy_balance()
        self.slider_scene()
        self.hz()
        self.kepler22b()
        self.end_scene()

    def energy_balance(self):
        S = np.array([-5.6, 0.3, 0])
        P = np.array([-2.6, 0.3, 0])
        star = glow_star(0.5, temp_color(5800)).move_to(S)
        rays = VGroup(*[Arrow(S + RIGHT * 0.7 + UP * y, P + LEFT * 0.5 + UP * y, buff=0, color=PHOTON, stroke_width=2,
                              max_tip_length_to_length_ratio=0.06) for y in np.linspace(-0.45, 0.45, 5)])
        planet = Circle(radius=0.5, fill_color=PLANET, fill_opacity=1, stroke_width=0).move_to(P)
        night = AnnularSector(inner_radius=0, outer_radius=0.5, angle=PI, start_angle=-PI / 2, fill_color=BLACK,
                              fill_opacity=0.45, stroke_width=0).move_to(P + RIGHT * 0.25)
        cs = DashedLine(P + UP * 0.5, P + DOWN * 0.5, color=WHITE, stroke_width=2)
        csl = M(r"\pi R_p^2", size=26).next_to(cs, DOWN, buff=0.6).shift(LEFT * 0.3)
        out = VGroup(*[Arrow(P + 0.55 * np.array([np.cos(t), np.sin(t), 0]), P + 1.25 * np.array([np.cos(t), np.sin(t), 0]),
                             buff=0, color="#ff7f6f", stroke_width=2, max_tip_length_to_length_ratio=0.25)
                       for t in np.linspace(0, 2 * PI, 12, endpoint=False)])
        outl = M(r"4\pi R_p^2\,\sigma T_{\rm eq}^4", size=26, color="#ff7f6f").next_to(P, UP, buff=1.3)
        self.play(FadeIn(star), FadeIn(planet), FadeIn(night))
        self.play(LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.1), Create(cs), FadeIn(csl))
        self.say("How warm is a planet? Radiative equilibrium. It absorbs the starlight falling on its cross-section πR_p² "
                 "(a fraction 1 − A; the rest is reflected)...")
        self.play(LaggedStart(*[GrowArrow(o) for o in out], lag_ratio=0.05), FadeIn(outl))
        self.say("... and re-radiates as a black body from its WHOLE surface 4πR_p² (assuming it rotates fast enough to "
                 "spread the heat around). Input = output.")
        X = 2.9
        e = VGroup(
            M(r"L_*(1-A)\,\frac{\pi R_p^2}{4\pi a^2}=4\pi R_p^2\,\sigma T_{\rm eq}^4", size=34),
            M(r"T_{\rm eq}=\left[\frac{L_*(1-A)}{16\pi\sigma a^2}\right]^{1/4}=T_*(1-A)^{1/4}\left(\frac{R_*}{2a}\right)^{1/2}",
              size=34, color=KEY),
        ).arrange(DOWN, buff=0.6).move_to([X, 1.4, 0])
        self.play(Write(e[0]))
        self.say("The flux at distance a is L*/4πa²; times the cross-section and (1 − A). The planet's radius R_p appears "
                 "on both sides and cancels: a pebble and a giant at the same distance get the same temperature.")
        self.play(Write(e[1]))
        kb = key_box(e[1], "KEY RESULT  (13)")
        self.play(Create(kb))
        self.say("Solve for T: equation (13). With L* = 4πR*²σT*⁴, the second form shows T_eq ∝ T* (R*/a)^(1/2): it falls as "
                 "a^(−1/2).")
        norm = VGroup(M(r"T_{\rm eq}=255\,{\rm K}\left(\frac{1-A}{0.7}\right)^{1/4}\left(\frac{L_*}{L_\odot}\right)^{1/4}"
                        r"\left(\frac{a}{1\,{\rm AU}}\right)^{-1/2}", size=30),
                      T(f"A = 0.3 (Earth): {T_eq(1, 1, 0.3):.0f} K      A = 0: {T_eq(1, 1, 0.0):.0f} K at 1 AU", size=20, color=ACCENT)
                      ).arrange(DOWN, buff=0.25).next_to(kb, DOWN, buff=0.4)
        self.play(FadeIn(norm))
        nt = note_tag("the boxed T_eq in the lecture shows 12π (correct: 16π),\nand the scaled form needs (a/1 AU)^(−1/2)",
                      size=15).move_to([-4.0, -1.85, 0])
        self.play(FadeIn(nt))
        self.say("Normalized to Earth (A = 0.3): 255 K, well below freezing! Careful: the boxed formula in the lecture shows 12π "
                 "— the derivation gives 16π — and the scaled formula needs a to the power −1/2.", extra=1)
        self.clear_stage()

    def slider_scene(self):
        h = T("Move the planet: where can water be liquid?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.2, 3.0), (100, 700), width=6.2, height=3.6, x_label="distance from a Sun-like star  a (AU)",
                     y_label="T_eq (K)", x_ticks=[0.2, 0.5, 1, 2, 3], y_ticks=[100, 200, 300, 500, 700],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT), tick_fmt_y=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([2.6, 0.2, 0])
        band = Polygon(lp.c2p(0.2, 273), lp.c2p(3, 273), lp.c2p(3, 373), lp.c2p(0.2, 373), stroke_width=0,
                       fill_color="#3ddbd9", fill_opacity=0.18)
        bl = T("liquid water: 273–373 K", size=16, color="#3ddbd9").move_to(lp.c2p(1.9, 330))
        cA = lp.plot(lambda a: T_eq(a, 1, 0.3), (0.2, 3), color=ACCENT, stroke_width=4)
        c0 = lp.plot(lambda a: T_eq(a, 1, 0.0), (0.2, 3), color=GREY_B, stroke_width=2)
        lA = T("A = 0.3", size=16, color=ACCENT).move_to(lp.c2p(0.3, 400))
        l0 = T("A = 0", size=16, color=GREY_B).move_to(lp.c2p(0.42, 520))
        self.play(Create(lp), FadeIn(band), FadeIn(bl))
        self.play(Create(cA), Create(c0), FadeIn(lA), FadeIn(l0))
        la = ValueTracker(np.log10(0.35))
        S = np.array([-5.8, 0.3, 0])
        star = glow_star(0.35, temp_color(5800)).move_to(S)

        def planet():
            a = 10 ** la.get_value()
            Tq = T_eq(a, 1, 0.3)
            x = S[0] + 0.6 + 1.6 * np.log10(a / 0.2) / np.log10(15)
            if Tq > 373:
                col, state = "#ff7f50", "too hot: water boils"
            elif Tq < 273:
                col, state = "#e8f4ff", "too cold: water freezes"
            else:
                col, state = "#3d8bff", "liquid water possible"
            p = Dot([x, S[1], 0], radius=0.16, color=col)
            g = VGroup(p, T(f"a = {a:.2f} AU", size=18).next_to(p, UP, buff=0.2),
                       T(f"T_eq = {Tq:.0f} K", size=22, color=col, weight=BOLD).move_to([-4.6, -1.0, 0]),
                       T(state, size=19, color=col).move_to([-4.6, -1.45, 0]),
                       Dot(lp.c2p(a, Tq), radius=0.08, color=WHITE))
            return g

        pl = always_redraw(planet)
        self.play(FadeIn(star), FadeIn(pl))
        self.say("Slide a planet outwards from a Sun-like star (A = 0.3). Close in, it is hot enough to boil water; far "
                 "out, everything freezes. In between: the habitable zone.", wait=0)
        self.play(la.animate.set_value(np.log10(2.5)), run_time=8, rate_func=linear)
        self.play(la.animate.set_value(np.log10(1.0)), run_time=3)
        self.catch_up()
        self.say("Note the Earth itself: T_eq = 255 K, below freezing. Yet the oceans are liquid. The difference is the "
                 "greenhouse effect: the real surface is at 288 K, 33 K warmer than T_eq.")
        self.clear_stage()

    def hz(self):
        h = T("The habitable zone", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        e = M(r"a_{\rm HZ}=\left[\frac{L_*(1-A)}{16\pi\sigma T^4}\right]^{1/2}\propto L_*^{1/2}", size=40, color=KEY)
        e.move_to([0, 1.75, 0])
        self.play(Write(e))
        kb = key_box(e, "KEY RESULT  (14)")
        self.play(Create(kb))
        self.say("Invert equation (13) for a: the distance at which the equilibrium temperature equals T. Liquid water "
                 "needs 273 K < T < 373 K. Equation (14).")
        sub = M(r"\text{Sun},\ A=0.3:\quad a=\left(\frac{255\,{\rm K}}{T}\right)^2\,{\rm AU}", size=32).next_to(kb, DOWN, buff=0.35)
        self.play(FadeIn(sub))
        head = ["", "Inner edge (373 K)", "Outer edge (273 K)"]
        rows = [["No greenhouse", f"{(255 / 373) ** 2:.2f} AU", f"{(255 / 273) ** 2:.2f} AU"],
                ["Earth-like (+33 K greenhouse)", f"{(255 / 340) ** 2:.2f} AU", f"{(255 / 240) ** 2:.2f} AU"]]
        xs = [-3.0, 1.2, 4.0]
        tab = VGroup()
        for i, r in enumerate([head] + rows):
            cells = VGroup(*[T(c, size=21, color=SOFT if i == 0 else (ACCENT if j == 0 else WHITE)) for j, c in enumerate(r)])
            for c, x in zip(cells, xs):
                c.move_to([x, -0.55 - 0.55 * i, 0])
            tab.add(cells)
        rule = Line([-5.4, -0.83, 0], [5.4, -0.83, 0], color=GREY_B, stroke_width=1.5)
        self.play(FadeIn(tab[0]), Create(rule))
        self.play(FadeIn(tab[1]))
        self.say("Without a greenhouse effect, the habitable zone of the Sun runs from (255/373)² = 0.47 AU to "
                 "(255/273)² = 0.87 AU — and the Earth would be outside it!")
        self.play(FadeIn(tab[2]))
        self.say("With an Earth-like greenhouse adding 33 K, we need T_eq between 340 K and 240 K: 0.56 to 1.13 AU. Earth "
                 "is comfortably inside. (These are the numbers of the table in your notes.)")
        self.clear_stage()

        # HZ vs luminosity
        h = T("Brighter stars, wider orbits:  a_HZ ∝ L*^(1/2)", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.03, 10), (1e-3, 100), width=7.0, height=4.0, x_label="orbital distance a (AU)",
                     y_label="stellar luminosity  L*/L☉", x_ticks=[0.03, 0.1, 0.3, 1, 3, 10], y_ticks=[1e-3, 1e-2, 0.1, 1, 10, 100],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT), tick_fmt_y=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([-0.5, 0.0, 0])
        self.play(Create(lp))
        Ls = np.logspace(-3, 2, 60)

        def bandpoly(Tin, Tout, col, op):
            pts = [lp.c2p(a_HZ(Tin, L), L) for L in Ls] + [lp.c2p(a_HZ(Tout, L), L) for L in Ls[::-1]]
            return Polygon(*pts, stroke_width=0, fill_color=col, fill_opacity=op)

        b1 = bandpoly(373, 273, "#3ddbd9", 0.25)
        b2 = bandpoly(340, 240, "#7fdbca", 0.25)
        l1 = T("no greenhouse", size=15, color="#3ddbd9").move_to(lp.c2p(0.06, 3e-3)).rotate(0.5)
        l2 = T("+33 K greenhouse", size=15, color="#7fdbca").move_to(lp.c2p(0.4, 0.03)).rotate(0.5)
        self.play(FadeIn(b1), FadeIn(l1))
        self.play(FadeIn(b2), FadeIn(l2))
        pts = VGroup()
        for name, a, col in (("Venus", 0.72, "#e8c890"), ("Earth", 1.0, PLANET), ("Mars", 1.52, "#d06040")):
            d = Dot(lp.c2p(a, 1), radius=0.08, color=col)
            pts.add(VGroup(d, T(name, size=15, color=col).next_to(d, UP if name != "Earth" else DOWN, buff=0.08)))
        self.play(FadeIn(pts))
        self.say("Equation (14) for every star: the habitable band shifts as L^(1/2). Around a dim red dwarf (L ~ 10⁻² L☉) it "
                 "sits at ~0.1 AU, ten times closer than for the Sun; around a bright A star, several AU out.", extra=1)
        self.hz_plot = lp
        self.hz_group = VGroup(b1, b2, l1, l2, pts)

    def kepler22b(self):
        lp = self.hz_plot
        box = VGroup(
            T("Example: Kepler-22b", size=22, weight=BOLD, color=ACCENT),
            M(r"P=289.86\ {\rm d},\ M_*\approx M_\odot", size=26),
            M(r"a/{\rm AU}=(P/{\rm yr})^{2/3}=0.857", size=26),
            M(r"L_*\approx L_\odot(M_*/M_\odot)^{3.5}\approx L_\odot", size=26),
            M(r"T_{\rm eq}=(F/4\sigma)^{1/4}=" + f"{T_eq(0.857, 1, 0.0):.0f}" + r"\ {\rm K}\ (A=0)", size=26, color=KEY),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([5.0, 0.3, 0])
        box.scale_to_fit_width(min(box.width, 3.4))
        bg = panel(box)
        a22 = (289.86 / 365.25) ** (2 / 3)
        d = Star(n=5, outer_radius=0.14, inner_radius=0.06, fill_color=ACCENT, fill_opacity=1, stroke_width=0).move_to(lp.c2p(a22, 1))
        dl = T("Kepler-22b", size=15, color=ACCENT).next_to(d, UP, buff=0.35)
        self.play(FadeIn(bg), FadeIn(box[0]), FadeIn(box[1]))
        self.say("A real example: Kepler-22b, found by transits, orbits a Sun-like star every 289.86 days.")
        self.play(FadeIn(box[2]))
        self.say(f"Kepler's third law with M* ≈ M☉ in solar units: a = (P/yr)^(2/3) = {a22:.3f} AU = 1.28 × 10¹³ cm.")
        self.play(FadeIn(box[3]), FadeIn(box[4]))
        self.play(FadeIn(d, scale=2), FadeIn(dl))
        self.say(f"With L* ≈ L☉, the flux is F = L*/4πa², and T_eq = (F/4σ)^(1/4) ≈ {T_eq(0.857, 1, 0.0):.0f} K for A = 0. "
                 "Inside the habitable zone — whether it actually has liquid water depends on its atmosphere, which "
                 "equation (13) knows nothing about.", extra=1)
