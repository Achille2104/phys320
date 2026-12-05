from common import *

ALPHA, BETA = 2.35, 3.0
M1, M2 = 0.1, 100.0


def salpeter_sample(n, m1=M1, m2=M2, a=ALPHA, seed=11):
    """Inverse-CDF sampling of dN/dM ∝ M^-a between m1 and m2."""
    u = np.random.default_rng(seed).uniform(0, 1, n)
    e = 1 - a
    return (m1 ** e + u * (m2 ** e - m1 ** e)) ** (1 / e)


def L_over_M(m1, m2, a=ALPHA, b=BETA):
    """Eq. (4) of the notes, in L_sun / M_sun."""
    return (a - 2) / (b + 1 - a) * (m2 ** (b + 1 - a) - m1 ** (b + 1 - a)) / (m1 ** (2 - a) - m2 ** (2 - a))


def frac_below(p, mcut=1.0, m1=M1, m2=M2):
    """Fraction of ∫ m^p dm (p = -2.35 number, -1.35 mass, +0.65 light) lying below mcut."""
    q = p + 1
    F = lambda m: m ** q / q
    return (F(mcut) - F(m1)) / (F(m2) - F(m1))


def m2_of_t(t_yr):
    return np.minimum(M2, (t_yr / 1e10) ** (-1 / 2.5))


class S03_IMF(LessonScene):
    def construct(self):
        self.section(2, "The initial mass function (IMF)", "lecture Oct. 27 · HW3 Q2c · Midterm 2 Q4 · Maoz §5.1")
        rng = np.random.default_rng(4)
        self.sample = salpeter_sample(20000)
        self.ndots = 900
        pos = []
        while len(pos) < self.ndots:   # positions in a cluster-like blob
            x, y = rng.normal(0, 1.05), rng.normal(0, 0.95)
            if abs(x) < 2.7 and abs(y) < 2.2:
                pos.append((x, y))
        self.pos = np.array(pos)
        self.field_c = np.array([-3.65, 0.25, 0])
        self.definition()
        self.mass_and_light()
        self.light_to_mass()
        self.ageing()
        self.end_scene()

    def star_dot(self, i, mode="number", alive=True):
        m = self.sample[i]
        x, y = self.pos[i]
        col = temp_color(10 ** ms_logT(m))
        if mode == "number":
            r = 0.035
            op = 0.9
        elif mode == "mass":
            r = 0.02 + 0.03 * np.sqrt(m)
            op = 0.85
        else:   # light, L ∝ M^3, area ∝ L
            r = 0.012 + 0.0035 * m ** 1.5
            op = 0.95
        r = min(r, 0.55)
        d = Dot(self.field_c + np.array([x, y, 0]), radius=r, color=col).set_opacity(op if alive else 0)
        return d

    # ---------------------------------------------------------------- eq (3)
    def definition(self):
        eq = M(r"\frac{dN}{dM}=\xi_0\left(\frac{M}{M_\odot}\right)^{-\alpha},\qquad \alpha=2.35,"
               r"\qquad 0.1\lesssim M/M_\odot\lesssim100", size=36, color=KEY).move_to([0, 2.65, 0])
        kb = key_box(eq, "KEY RESULT  (3)  — Salpeter")
        self.play(Write(eq), Create(kb))
        self.say("Stars are not born with random masses. The initial mass function dN/dM — the number of stars formed per "
                 "unit mass interval — follows a power law, measured by counting stars in surveys of limited volumes.")
        self.play(VGroup(eq, kb).animate.scale(0.6).to_corner(UR, buff=0.3).shift(DOWN * 0.15))
        # live sampling
        cnt = ValueTracker(0)
        lp = LogPlot((0.1, 100), (1e-2, 1e6), width=5.2, height=3.6, x_label="mass M  (M☉)",
                     y_label="dN/dM  (stars per M☉)", x_ticks=[0.1, 1, 10, 100], y_ticks=[1e-2, 1, 1e2, 1e4, 1e6],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=17, color=SOFT))
        lp.move_to([3.6, -0.05, 0])
        edges = np.logspace(-1, 2, 13)
        dots = VGroup(*[self.star_dot(i) for i in range(self.ndots)])
        self.play(Create(lp))

        def hist():
            n = int(cnt.get_value())
            g = VGroup()
            if n < 5:
                return g
            h, _ = np.histogram(self.sample[:n], edges)
            for lo, hi, c in zip(edges[:-1], edges[1:], h):
                if c == 0:
                    continue
                y = c / (hi - lo)
                g.add(Rectangle(width=lp.c2p(hi, 1)[0] - lp.c2p(lo, 1)[0] - 0.03,
                                height=max(lp.c2p(1, y)[1] - lp.c2p(1, 1e-2)[1], 0.01),
                                stroke_width=0, fill_color=ACCENT, fill_opacity=0.65)
                      .move_to(lp.c2p(np.sqrt(lo * hi), 1e-2), aligned_edge=DOWN))
            g.add(T(f"{n:,} stars sampled".replace(",", " "), size=19, color=ACCENT).move_to(lp.c2p(3, 3e5)))
            return g

        hb = always_redraw(hist)
        self.add(hb)
        self.say("Let's 'form' a cluster by drawing masses at random from this law. Each dot is a star (colour = its "
                 "main-sequence surface temperature). On the right, the histogram of all the masses drawn so far.", wait=0)
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.004), cnt.animate.set_value(self.ndots),
                  run_time=5, rate_func=linear)
        self.play(cnt.animate.set_value(20000), run_time=4, rate_func=smooth)
        self.catch_up()
        xi0 = 20000 / ((M1 ** (1 - ALPHA) - M2 ** (1 - ALPHA)) / (ALPHA - 1))
        line = lp.plot(lambda m: xi0 * m ** -ALPHA, (0.1, 100), color=KEY, stroke_width=4)
        sl = M(r"{\rm slope}\;-2.35", size=28, color=KEY).move_to(lp.c2p(12, 3e2))
        self.play(Create(line), FadeIn(sl))
        self.say("On log–log axes the histogram follows a straight line of slope −2.35. Every factor of 10 in mass, "
                 "the number of stars drops by 10^2.35 ≈ 220.")
        nb = frac_below(-ALPHA)
        big = T(f"Most stars (by number) are low mass:\n{100 * nb:.1f}% of these stars are below 1 M☉",
                size=21, weight=BOLD, line_spacing=0.85).move_to([-3.65, 2.85, 0])
        self.play(FadeIn(big))
        self.say("Most stars, by number, are low mass. For every star like the Sun or heavier, about twenty smaller ones "
                 "are born. And only a handful in a thousand weigh more than 10 M☉.")
        self.dots = dots
        self.play(FadeOut(VGroup(lp, line, sl, big, eq, kb)), FadeOut(hb))
        self.remove(hb)

    # ---------------------------------------------------------------- 2.1
    def mass_and_light(self):
        h = T("2.1  Where is the mass? Where is the light?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.1, 100), (1e-3, 1e3), width=5.2, height=2.6, x_label="mass M  (M☉)",
                     y_label="per unit mass  (normalized at 1 M☉)", x_ticks=[0.1, 1, 10, 100], y_ticks=[1e-3, 1, 1e3],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=17, color=SOFT))
        lp.move_to([3.7, 1.0, 0])
        self.play(Create(lp))
        specs = [(-2.35, "#9fbfff", r"\frac{dN}{dM}\propto M^{-2.35}", "number", 0.2),
                 (-1.35, "#7fdbca", r"\frac{dM_{\rm tot}}{dM}=M\frac{dN}{dM}\propto M^{-1.35}", "mass", 0.2),
                 (0.65, ACCENT, r"\frac{dL_{\rm tot}}{dM}=L\frac{dN}{dM}\propto M^{3-2.35}=M^{+0.65}", "light", 25)]
        eqs = VGroup()
        curves = VGroup()
        for i, (p, col, tex, name, xl) in enumerate(specs):
            c = lp.plot(lambda m, p=p: m ** p, (0.1, 100), color=col, stroke_width=4)
            e = M(tex, size=28, color=col)
            curves.add(c)
            eqs.add(e)
        for e in eqs:
            e.scale(0.85).move_to([3.4, -1.55, 0])
        # field re-weighting
        modes = ["number", "mass", "light"]
        caps = ["Weight each star by 1 (counting): the small red dwarfs dominate the picture.",
                "Weight each star by its MASS: dM_tot = M dN ∝ M^(−1.35). The curve still falls: low-mass stars hold most of "
                "the mass, even though each one is light.",
                "Weight each star by its LIGHT, L ∝ M³ (for M > M☉): dL_tot/dM ∝ M^(+0.65) RISES. The rare, massive stars "
                "outshine everything else put together."]
        lbl = None
        for i, mode in enumerate(modes):
            newf = VGroup(*[self.star_dot(k, mode) for k in range(self.ndots)])
            tl = T(f"weighted by {mode}", size=22, color=[c for _, c, _, _, _ in specs][i]).move_to([-3.65, 2.7, 0])
            anims = [Create(curves[i]), FadeIn(eqs[i])]
            if i > 0:
                anims.append(FadeOut(eqs[i - 1]))
            if i > 0:
                anims.append(Transform(self.dots, newf))
            anims.append(FadeIn(tl) if lbl is None else Transform(lbl, tl))
            self.play(*anims, run_time=1.8)
            if lbl is None:
                lbl = tl
            self.say(caps[i], extra=0.5)
        self.play(FadeOut(VGroup(eqs[2], lbl)), Transform(self.dots, VGroup(*[self.star_dot(k) for k in range(self.ndots)])))
        # fractions below 1 Msun
        fr = [(frac_below(-2.35), "#9fbfff", "number"), (frac_below(-1.35), "#7fdbca", "mass"),
              (frac_below(0.65), ACCENT, "light")]
        bars = VGroup()
        W = 4.2
        for j, (f, col, name) in enumerate(fr):
            y = -1.72 - 0.33 * j
            base = Rectangle(width=W, height=0.25, stroke_color=GREY_B, stroke_width=1).move_to([3.4, y, 0])
            fill = Rectangle(width=max(W * f, 0.02), height=0.25, stroke_width=0, fill_color=col,
                             fill_opacity=0.85).move_to(base.get_left(), aligned_edge=LEFT)
            t = T(name, size=18, color=col).next_to(base, LEFT, buff=0.15)
            v = T(f"{100 * f:.3g}%", size=18, color=WHITE).next_to(base, RIGHT, buff=0.15)
            bars.add(VGroup(base, fill, t, v))
        ttl = T("share in stars below 1 M☉  (Salpeter, 0.1–100 M☉):", size=18, color=SOFT).next_to(bars, UP, buff=0.15)
        self.play(FadeIn(ttl), LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.3))
        self.say(f"Integrate each curve and the contrast is stark: stars below 1 M☉ are {100 * fr[0][0]:.0f}% of the stars and "
                 f"{100 * fr[1][0]:.0f}% of the mass, but only {100 * fr[2][0]:.2f}% of the light.", extra=1)
        self.say("So when you look at a galaxy, you SEE its rare massive stars, but you WEIGH its countless small ones. "
                 "This is why converting light into mass needs the IMF.")
        self.clear_stage(keep=[self.dots])

    # ---------------------------------------------------------------- 2.2
    def light_to_mass(self):
        h = T("2.2  Luminosity per unit mass of a population", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h), FadeOut(self.dots))
        X = 0.0
        l0 = M(r"L=L_\odot\left(M/M_\odot\right)^{\beta},\qquad m\equiv M/M_\odot\in[m_1,m_2]", size=32)
        l1 = M(r"M_{\rm tot}=\int_{m_1}^{m_2} m\,\xi_0m^{-\alpha}dm=\xi_0\,\frac{m_1^{2-\alpha}-m_2^{2-\alpha}}{\alpha-2}\,M_\odot",
               size=32)
        l2 = M(r"L_{\rm tot}=\int_{m_1}^{m_2} m^{\beta}\xi_0m^{-\alpha}dm=\xi_0\,"
               r"\frac{m_2^{\beta+1-\alpha}-m_1^{\beta+1-\alpha}}{\beta+1-\alpha}\,L_\odot", size=32)
        l3 = M(r"\frac{L_{\rm tot}}{M_{\rm tot}}=\frac{\alpha-2}{\beta+1-\alpha}\,"
               r"\frac{m_2^{\beta+1-\alpha}-m_1^{\beta+1-\alpha}}{m_1^{2-\alpha}-m_2^{2-\alpha}}\,\frac{L_\odot}{M_\odot}",
               size=38, color=KEY)
        VGroup(l0, l1, l2, l3).arrange(DOWN, buff=0.4).move_to([X, 0.55, 0])
        l3.shift(DOWN * 0.3)
        self.play(Write(l0))
        self.say("A classic exam question (Midterm 2, HW3): how much light does a population of stars give per unit mass? "
                 "Use L ∝ M^β and measure masses in solar units.")
        self.play(Write(l1))
        self.say("Total mass: weight the IMF by m and integrate. Since α > 2 the exponent 2 − α is negative, so the lower "
                 "limit m₁ dominates.")
        self.play(Write(l2))
        self.say("Total light: weight by m^β instead. With β = 3, the exponent β + 1 − α = 1.65 is positive, so the "
                 "UPPER limit m₂ dominates.")
        self.play(Write(l3))
        kb = key_box(l3, "KEY RESULT  (4)   (ξ₀ cancels)")
        self.play(Create(kb))
        self.say("Divide: the normalization ξ₀ cancels. Equation (4). The light comes from the top end, the mass from "
                 "the bottom end.")
        self.play(FadeOut(VGroup(l0, l1, l2)), VGroup(l3, kb).animate.scale(0.8).move_to([0, 2.2, 0]))
        nums = VGroup(
            M(r"[0.1,100]\,M_\odot:\;M_{\rm tot}=5.83\,\xi_0,\;L_{\rm tot}=1209\,\xi_0\;\Rightarrow\;L/M\approx210\,L_\odot/M_\odot",
              size=30),
            M(r"[0.1,250]\,M_\odot:\;L/M\approx920\,L_\odot/M_\odot", size=30)).arrange(DOWN, buff=0.25).move_to([0, 0.65, 0])
        self.play(FadeIn(nums[0]))
        self.say(f"With α = 2.35, β = 3 from 0.1 to 100 M☉: M_tot = {(M1 ** -0.35 - M2 ** -0.35) / 0.35:.2f} ξ₀ and "
                 f"L_tot = {(M2 ** 1.65 - M1 ** 1.65) / 1.65:.0f} ξ₀, so L/M ≈ {L_over_M(M1, M2):.0f} L☉/M☉.")
        self.play(FadeIn(nums[1]))
        # slider on the upper cutoff
        lm2 = ValueTracker(np.log10(100))
        s, k = slider("upper cutoff m₂", (np.log10(5), np.log10(300)), lm2, width=3.4,
                      fmt=lambda v: f"{v:.0f} M☉", log=True)
        s.move_to([-2.4, -0.55, 0])
        k.update()

        def ro():
            m2 = 10 ** lm2.get_value()
            v = L_over_M(M1, m2)
            fm = (M1 ** -0.35 - m2 ** -0.35) / (M1 ** -0.35 - 100 ** -0.35)
            return VGroup(T(f"L/M = {v:,.0f} L☉/M☉".replace(",", " "), size=28, color=KEY, weight=BOLD),
                          T(f"(the total mass changes by only {100 * (fm - 1):+.1f}% relative to m₂ = 100)", size=18,
                            color=SOFT)).arrange(DOWN, buff=0.12).move_to([0, -1.55, 0])

        r = always_redraw(ro)
        self.play(FadeIn(s), FadeIn(k), FadeIn(r))
        self.say("Move the upper cutoff. Going from 100 to 250 M☉ barely changes the mass, but multiplies L/M by more than four. "
                 "The answer is set by the upper cutoff, because the light is in the massive stars.", wait=0)
        self.play(lm2.animate.set_value(np.log10(250)), run_time=3)
        self.play(lm2.animate.set_value(np.log10(10)), run_time=3)
        self.play(lm2.animate.set_value(np.log10(100)), run_time=2)
        self.catch_up()
        self.clear_stage()

    def ageing(self):
        h = T("Ageing population: the light fades as massive stars die", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        eq = VGroup(M(r"\tau_{\rm MS}=10^{10}\,{\rm yr}\;m^{-2.5}\;<\;t\quad\Rightarrow\quad\text{dead}", size=30),
                    M(r"m_2(t)=\left(t/10^{10}\,{\rm yr}\right)^{-1/2.5}", size=30)).arrange(DOWN, buff=0.2)
        eq.move_to([3.4, 2.05, 0])
        self.play(FadeIn(eq))
        self.say("Now let the population age. A star dies once its main-sequence lifetime (Part 3) is shorter than t. "
                 "So the effective upper limit of the mass function slides down: m₂(t) = (t / 10¹⁰ yr)^(−1/2.5).")
        lt = ValueTracker(6.0)
        lp = LogPlot((1e6, 1.4e10), (0.1, 1e3), width=5.2, height=2.7, x_label="age t (yr)",
                     y_label="L/M  (L☉/M☉)", x_ticks=[1e6, 1e7, 1e8, 1e9, 1e10], y_ticks=[0.1, 1, 10, 100, 1e3])
        lp.move_to([3.6, -0.55, 0])
        curve = lp.plot(lambda t: L_over_M(M1, m2_of_t(t)), (1e6, 1.4e10), color=KEY, stroke_width=4)
        self.play(Create(lp), Create(curve))
        base = [self.star_dot(i) for i in range(self.ndots)]
        taus = 1e10 * self.sample[:self.ndots] ** -2.5

        def field():
            t = 10 ** lt.get_value()
            return VGroup(*[base[i].copy().set_opacity(0.9 if taus[i] > t else 0.07) for i in range(self.ndots)])

        fd = always_redraw(field)

        def ro():
            t = 10 ** lt.get_value()
            m2 = m2_of_t(t)
            v = L_over_M(M1, m2)
            g = VGroup(Dot(lp.c2p(t, v), color=WHITE, radius=0.08),
                       VGroup(T(f"t = {sci(t)} yr", size=18), T(f"m₂ = {m2:.3g} M☉", size=18),
                              T(f"L/M = {v:.3g} L☉/M☉", size=20, color=KEY, weight=BOLD)
                              ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to(lp.c2p(2e9, 120)))
            return g

        r = always_redraw(ro)
        self.play(FadeIn(fd), FadeIn(r))
        self.play(lt.animate.set_value(9.0), run_time=7, rate_func=linear)
        self.say(f"At t = 1 Gyr only stars below m₂ = 10^0.4 ≈ 2.5 M☉ survive, and L/M has dropped from hundreds to "
                 f"≈ {L_over_M(M1, 10 ** 0.4):.1f} L☉/M☉ (neglecting the remnants). The blue stars are gone first.", extra=1)
        self.play(lt.animate.set_value(np.log10(1.4e10)), run_time=3, rate_func=linear)
        self.say("A stellar population fades by orders of magnitude as its massive stars die — and, as the field shows, it "
                 "turns redder. (In a problem, use whatever lifetime exponent it gives.)", extra=1)
