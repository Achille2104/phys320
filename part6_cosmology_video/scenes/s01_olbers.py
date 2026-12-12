from common import *


class S01_Olbers(LessonScene):
    def construct(self):
        self.section(1, "Olbers' paradox", "lectures Nov. 17, 19 · Maoz §8.1")
        self.question()
        self.shells()
        self.lines_of_sight()
        self.resolution()
        self.end_scene()

    # ------------------------------------------------------------------
    def question(self):
        sky = bg(starfield(260, seed=11, opacity=0.9))
        q = T("Why is the night sky dark?", size=46, weight=BOLD).move_to(UP * 1.6)
        self.play(FadeIn(sky), Write(q), run_time=1.5)
        self.say("It sounds like a children's question. But if you take the simplest picture of the Universe seriously, "
                 "the answer is: it should not be.")
        assum = VGroup(
            T("Assume:", size=26, color=ACCENT, weight=BOLD),
            bullet_list(["(1) the Universe is infinite in extent and in age, and static",
                         "(2) it is homogeneous and isotropic: a uniform density n₀ of stars, each of luminosity L₀"],
                        size=24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to(DOWN * 0.3)
        self.play(FadeIn(assum, shift=0.2 * UP))
        self.say("These were the natural assumptions for centuries (Newton and Kepler worried about them). "
                 "Let us compute how much starlight reaches an observer at the centre.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def shells(self):
        C = np.array([-3.6, 0.35, 0])
        obs = VGroup(Dot(C, radius=0.07, color=WHITE), T("you", size=16, color=SOFT).next_to(C, LEFT, buff=0.12))
        r = ValueTracker(0.6)
        dr = 0.22
        rng = np.random.default_rng(3)
        # pre-sample a uniform distribution of stars (area density in the drawing ∝ r² per unit r for a 3D shell:
        # we draw N_shell ∝ r² stars along the annulus so the count matches a 3D shell)
        def shell_stars():
            rr = r.get_value()
            n = int(round(14 * rr ** 2))
            g = VGroup()
            rg = np.random.default_rng(int(rr * 1000))
            for k in range(n):
                th = rg.uniform(0, TAU)
                rad = rr + rg.uniform(0, dr)
                b = min(1, 0.36 / rr ** 2)            # brightness per star ∝ 1/r²
                g.add(Dot(C + rad * np.array([np.cos(th), np.sin(th), 0]), radius=0.05,
                          color=interpolate_color(ManimColor("#6b5a2e"), ManimColor("#fff3b0"), b ** 0.7)))
            return g
        ring = always_redraw(lambda: Annulus(inner_radius=r.get_value(), outer_radius=r.get_value() + dr,
                                             fill_color=ACCENT, fill_opacity=0.12, stroke_width=1,
                                             stroke_color=ACCENT).move_to(C))
        st = always_redraw(shell_stars)
        rl = always_redraw(lambda: VGroup(
            Line(C, C + RIGHT * r.get_value(), color=SOFT, stroke_width=2),
            M("r", size=26, color=SOFT).move_to(C + RIGHT * r.get_value() / 2 + UP * 0.2)))
        self.play(FadeIn(obs), FadeIn(ring), FadeIn(rl))
        self.add(st)
        self.say("Slice space into thin shells centred on you, each of radius r and thickness dr.")

        # bars on the right: number of stars, flux per star, product
        x0 = 1.2
        names = ["stars in the shell  ∝ r²", "flux from each star  ∝ 1/r²", "light from the shell  =  product"]
        cols = [GAS_COL, STAR_COL, KEY]
        fns = [lambda v: 0.55 * v ** 2, lambda v: 0.75 / v ** 2, lambda v: 0.55 * 0.75 * 3.4 / 1.0]
        bars = VGroup()
        for k, (nm, col, fn) in enumerate(zip(names, cols, fns)):
            y = 2.2 - 1.25 * k
            lab = T(nm, size=20, color=col).move_to([x0, y + 0.32, 0], aligned_edge=LEFT)
            bar = always_redraw(lambda fn=fn, y=y, col=col: Rectangle(
                width=max(0.02, min(5.4, fn(r.get_value()))), height=0.3,
                stroke_width=0, fill_color=col, fill_opacity=0.85).move_to([x0, y - 0.05, 0], aligned_edge=LEFT))
            bars.add(VGroup(lab, bar))
        self.play(FadeIn(bars[0]), FadeIn(bars[1]))
        self.say("Two effects compete. A shell at larger r contains more stars, in proportion to its area 4πr². "
                 "But each of those stars looks fainter, as 1/r² (the inverse-square law).", wait=0)
        self.play(r.animate.set_value(2.3), run_time=5, rate_func=smooth)
        self.play(r.animate.set_value(0.9), run_time=3, rate_func=smooth)
        self.catch_up()
        self.play(FadeIn(bars[2]))
        self.say("The two factors cancel exactly: every shell sends you the same amount of light, no matter how far "
                 "away it is.", wait=0)
        self.play(r.animate.set_value(2.4), run_time=5, rate_func=smooth)
        self.catch_up()
        self.clear_stage()

        # ---------- the derivation ----------
        h = T("Adding up the shells", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        e1 = M(r"dE", r"=", r"\underbrace{\frac{L_0}{4\pi r^2}}_{\text{flux per star}}",
               r"\;\underbrace{n_0\,4\pi r^2\,dr}_{\text{stars in shell}}", r"=", r"L_0 n_0\,dr", size=42)
        e1.move_to(UP * 1.75)
        self.play(Write(e1[:3]), run_time=1.5)
        self.play(Write(e1[3]), run_time=1.2)
        self.say("Flux from one star at distance r is L₀/4πr². The number of stars in the shell is the density n₀ times "
                 "the shell's volume 4πr² dr.")
        self.play(Write(e1[4:]))
        self.say("The r² cancels: each shell contributes L₀ n₀ dr, independent of r.")
        e2 = M(r"E=\int_0^{r_{\max}} L_0 n_0\,dr = L_0 n_0\, r_{\max}", size=42).move_to(UP * 0.1)
        self.play(Write(e2))
        res = M(r"E\;\propto\; r_{\max}\;\longrightarrow\;\infty\quad\text{as}\quad r_{\max}\to\infty", size=46, color=KEY)
        res.move_to(DOWN * 1.35)
        self.play(Write(res), Create(key_box(res, "KEY RESULT  (1)")))
        self.say("Integrate out to a maximum distance r_max: the total grows linearly with r_max. "
                 "In an infinite Universe, the sky should be infinitely bright. That is key result (1).", extra=0.5)
        self.clear_stage(keep=(h,))

        # ---------- live: E grows linearly with r_max ----------
        plot = Plot(x_range=(0, 10), y_range=(0, 10), width=5.0, height=3.4, xticks=((5, "5"), (10, "10")),
                    yticks=((5, "5"), (10, "10")), xlabel="r_max (arbitrary units)", ylabel="E  (units of L₀n₀)",
                    tick_size=18, label_size=19).move_to([2.9, 0.25, 0])
        rm = ValueTracker(0.01)
        line = always_redraw(lambda: plot.curve([0, rm.get_value()], [0, rm.get_value()], color=KEY, smooth=False))
        dot = always_redraw(lambda: Dot(plot.c2p(rm.get_value(), rm.get_value()), color=WHITE, radius=0.07))
        C = np.array([-3.6, 0.25, 0])
        S = 0.26

        def rings():
            g = VGroup()
            n = int(rm.get_value())
            for k in range(1, n + 1):
                g.add(Circle(radius=S * k, stroke_color=ACCENT, stroke_width=2, stroke_opacity=0.5).move_to(C))
            g.add(Circle(radius=max(0.01, S * rm.get_value()), stroke_color=KEY, stroke_width=3).move_to(C))
            return g
        rg = always_redraw(rings)
        you = Dot(C, radius=0.06, color=WHITE)
        self.play(FadeIn(plot), FadeIn(you))
        self.add(rg, line, dot)
        self.say("Each new shell adds the same amount of light, so the total keeps growing in a straight line, without "
                 "limit.", wait=0)
        self.play(rm.animate.set_value(10), run_time=6, rate_func=linear)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def lines_of_sight(self):
        h = T("Every line of sight ends on a star", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # Monte-Carlo sky patch. A star at distance r (units of the drawing) has angular radius s/r; the number of
        # stars per unit r in the patch is k r² (uniform density). Covered area per unit r = k π s² = const, so the
        # covered fraction is 1 - exp(-r/λ) with λ = A / (k π s²).
        A_side = 4.2
        s = 0.55
        lam = 3.0
        k = A_side ** 2 / (np.pi * s * s * lam)
        rmax_all = 11.0
        rng = np.random.default_rng(7)
        N = int(k * rmax_all ** 3 / 3)
        rr = rmax_all * rng.random(N) ** (1 / 3)
        rr = rr[rr > 0.6]
        xy = rng.uniform(-A_side / 2, A_side / 2, (len(rr), 2))
        order = np.argsort(-rr)       # far stars drawn first (behind)
        C = np.array([-3.3, 0.15, 0])
        frame = Square(A_side, color=GREY_B, stroke_width=2).move_to(C)
        clipbg = Square(A_side, stroke_width=0, fill_color="#05070d", fill_opacity=1).move_to(C)
        disks = VGroup()
        temps = rng.choice([3500, 4500, 5800, 7500, 10000], len(rr))
        for i in order:
            rad = s / rr[i]
            x, y = xy[i]
            # clip discs to the patch by shrinking ones that spill (cheap: skip centres too close to the edge)
            if abs(x) + rad > A_side / 2 or abs(y) + rad > A_side / 2:
                rad = min(rad, A_side / 2 - max(abs(x), abs(y)))
                if rad < 0.004:
                    continue
            d = Circle(radius=rad, stroke_width=0, fill_color=temp_color(temps[i]), fill_opacity=0).move_to(C + [x, y, 0])
            d.r = rr[i]
            disks.add(d)
        # covered fraction on a grid of sample points
        gx = np.linspace(-A_side / 2, A_side / 2, 120)
        GX, GY = np.meshgrid(gx, gx)
        first = np.full(GX.shape, np.inf)
        for i in range(len(rr)):
            rad = s / rr[i]
            m = (GX - xy[i, 0]) ** 2 + (GY - xy[i, 1]) ** 2 < rad ** 2
            first[m] = np.minimum(first[m], rr[i])
        rm = ValueTracker(0.6)

        def upd(g):
            v = rm.get_value()
            for d in g:
                d.set_fill(opacity=1.0 if d.r < v else 0.0)
        disks.add_updater(upd)
        self.play(FadeIn(clipbg), Create(frame))
        self.add(disks)
        plab = T("a small patch of sky", size=18, color=SOFT).next_to(frame, DOWN, buff=0.12)
        self.play(FadeIn(plab))
        plot = Plot(x_range=(0, 11), y_range=(0, 1), width=4.6, height=2.6, xticks=((3, "λ"), (6, "2λ"), (9, "3λ")),
                    yticks=((0.5, "50%"), (1, "100%")), xlabel="r_max", ylabel="sky covered",
                    tick_size=18, label_size=19).move_to([3.4, 0.6, 0])
        theo = plot.plot(lambda x: 1 - np.exp(-max(x - 0.6, 0) / lam), color=GREY_B, stroke_width=2)
        tl = T("1 − e^(−Δr/λ)", size=17, color=GREY_B).move_to(plot.c2p(8.6, 0.78))
        meas = always_redraw(lambda: plot.curve(np.linspace(0.6, max(0.62, rm.get_value()), 60),
                                                [np.mean(first < x) for x in np.linspace(0.6, max(0.62, rm.get_value()), 60)],
                                                color=STAR_COL, stroke_width=4))
        rd = always_redraw(lambda: T(f"r_max = {rm.get_value() / lam:.1f} λ    covered: {100 * np.mean(first < rm.get_value()):4.1f} %",
                                     size=20, color=STAR_COL).next_to(plot, DOWN, buff=0.75))
        self.play(FadeIn(plot), Create(theo), FadeIn(tl))
        self.add(meas, rd)
        self.say("Another way to see it. Look at a small patch of sky and add stars shell by shell. Far stars look "
                 "smaller, but there are more of them: each shell covers the same extra area of sky.", wait=0)
        self.play(rm.animate.set_value(4.0), run_time=6, rate_func=linear)
        self.catch_up()
        self.say("Like standing in a big forest: in every direction your line of sight eventually hits a trunk. "
                 "The patch fills up, and the sky would be as bright as the surface of a star, everywhere.", wait=0)
        self.play(rm.animate.set_value(11), run_time=8, rate_func=linear)
        self.catch_up()
        disks.clear_updaters()
        lamtxt = note_box("λ = 1/(n σ) is the mean free path of a line of sight: on average it travels λ before hitting a\n"
                          "star (cross-section σ = πR*²). Real Universe: n ≈ 10⁹ stars Mpc⁻³, R* ≈ R☉ give\n"
                          "λ ~ 10⁴¹ – 10⁴² cm, i.e. ~10²⁴ years of light travel, 10¹⁴ times the age of the Universe.",
                          size=16, extra=True, width=7.4)
        lamtxt.move_to([2.95, -1.7, 0])
        self.play(FadeOut(rd), FadeIn(lamtxt))
        self.say("How far is that in reality? Stars are tiny compared to the space between them, so a line of sight would "
                 "have to travel about 10²⁴ years before it hits one.", extra=1.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def resolution(self):
        h = T("The sky is dark, so an assumption is wrong", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-3.2, 0.45, 0])
        RS = 2.1
        rng = np.random.default_rng(12)
        pts = []
        while len(pts) < 340:
            p = rng.uniform(-RS, RS, 2)
            if np.hypot(*p) < RS:
                pts.append(p)
        pts = np.array(pts)
        tt = ValueTracker(0.05)
        S = RS / 3.0

        def stars():
            g = VGroup()
            R = tt.get_value() * S
            for p in pts:
                d = np.hypot(*p)
                inside = d < R
                g.add(Dot(C + [p[0], p[1], 0], radius=0.028,
                          color=STAR_COL if inside else "#2b3142").set_opacity(1 if inside else 0.6))
            return g
        st = always_redraw(stars)
        hor = always_redraw(lambda: Circle(radius=max(0.01, tt.get_value() * S), stroke_color=CMB_COL, stroke_width=3).move_to(C))
        hl = always_redraw(lambda: T(f"light has travelled c·t = {tt.get_value():.1f} (×10¹⁰ ly)", size=18, color=CMB_COL)
                           .next_to(C + DOWN * RS, DOWN, buff=0.12))
        you = Dot(C, radius=0.06, color=WHITE)
        self.add(st, you, hor, hl)
        res = VGroup(T("Resolution", size=26, color=ACCENT, weight=BOLD),
                     T("The Universe has a finite age t₀:", size=22),
                     T("we only see light from within r_max ∼ c t₀", size=22, color=CMB_COL),
                     T("Stars also live finite lives (~10¹⁰ yr ≪ 10²⁴ yr)", size=20, color=SOFT),
                     T("Expansion redshifts and dims distant light (§6)", size=20, color=SOFT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.2, 1.0, 0])
        self.play(FadeIn(res[0]), FadeIn(res[1]), FadeIn(res[2]))
        self.say("Resolution: the Universe has a finite age. Light from a star more than c t₀ away has not had time to "
                 "reach us yet, so we only see the stars inside a sphere of radius about c t₀.", wait=0)
        self.play(tt.animate.set_value(1.4), run_time=6, rate_func=linear)
        self.catch_up()
        self.play(FadeIn(res[3]), FadeIn(res[4]))
        self.say("Inside that sphere, a line of sight almost never hits a star (λ is 10¹⁴ times longer). And even "
                 "if the Universe were older, stars burn out long before the sky could fill up. Expansion helps too.")
        self.play(FadeOut(res))
        # dust is not a solution
        D = np.array([3.0, 0.6, 0])
        grain = Circle(radius=0.45, stroke_width=0, fill_color="#30343f", fill_opacity=1).move_to(D)
        dl = T("dust grain", size=18, color=SOFT).move_to(D + LEFT * 2.25 + UP * 0.9)
        rays = VGroup(*[Arrow(D + 1.7 * np.array([np.cos(a), np.sin(a), 0]), D + 0.55 * np.array([np.cos(a), np.sin(a), 0]),
                              buff=0, color=STAR_COL, stroke_width=3) for a in np.linspace(0, TAU, 9)[:-1]])
        self.play(FadeIn(grain), FadeIn(dl))
        self.play(LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.1), run_time=1.5)
        heat = ValueTracker(0)
        grain.add_updater(lambda m: m.set_fill(interpolate_color(ManimColor("#30343f"), ManimColor("#ffcf6b"), heat.get_value())))
        tl = always_redraw(lambda: T(f"absorbs starlight → heats up → T_dust → T_star ({100 * heat.get_value():.0f}%)",
                                     size=17, color=ACCENT).move_to(D + DOWN * 2.0))
        self.add(tl)
        self.say("What about dust hiding the distant stars? Dust absorbs starlight, so it heats up...", wait=0)
        self.play(heat.animate.set_value(1), run_time=4)
        grain.clear_updaters()
        out = VGroup(*[Arrow(D + 0.55 * np.array([np.cos(a), np.sin(a), 0]), D + 1.6 * np.array([np.cos(a), np.sin(a), 0]),
                             buff=0, color="#ffcf6b", stroke_width=3) for a in np.linspace(0, TAU, 9)[:-1] + 0.35])
        self.play(LaggedStart(*[GrowArrow(r) for r in out], lag_ratio=0.1), run_time=1.5)
        self.catch_up()
        self.say("... until it re-emits as much as it absorbs, glowing as brightly as the stars themselves. "
                 "Dust absorption is NOT a solution: in an infinitely old Universe everything reaches equilibrium.")
        hist = note_box("Edgar Allan Poe (1848) guessed the finite-age answer first; Kelvin (1901)\n"
                        "made it quantitative. Olbers' paper dates from 1823.", size=16, extra=True).move_to([3.0, -1.6, 0])
        self.play(FadeOut(tl), FadeIn(hist))
        self.say("So a simple observation, darkness at night, already tells us the Universe had a beginning.", extra=1.0)
        self.clear_stage()
