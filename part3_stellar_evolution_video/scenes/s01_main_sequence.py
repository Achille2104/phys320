from common import *


SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def sci(t, digits=1):
    e = int(np.floor(np.log10(t)))
    m = t / 10 ** e
    return f"{m:.{digits}f} × 10{str(e).translate(SUP)}"


class S01_MainSequence(LessonScene):
    def construct(self):
        self.section(1, "The main sequence and the role of mass", "lectures Oct. 15, 20 · Maoz §4.1")

        # ---------------- mass determines everything ---------------------
        masses = [0.5, 1.0, 10.0]
        xs = [-5.4, -3.6, -1.0]
        stars = VGroup()
        labels = VGroup()
        for m, x in zip(masses, xs):
            r = 0.3 * m ** 0.4
            col = temp_color(10 ** ms_logT(m))
            s = glow_star(r, col).move_to([x, 1.2, 0])
            stars.add(s)
            lab = T(f"{m:g} M☉", size=24, weight=BOLD).next_to(s, DOWN, buff=0.35).set_y(0.0)
            Ls = 10 ** ms_logL(m)
            info = T(f"L ≈ {Ls:,.2g} L☉\nT ≈ {10**ms_logT(m):,.0f} K".replace(",", " "), size=18,
                     color=SOFT, line_spacing=0.8).next_to(lab, DOWN, buff=0.15)
            labels.add(VGroup(lab, info))
        self.play(LaggedStart(*[FadeIn(s, scale=0.4) for s in stars], lag_ratio=0.3), run_time=1.5)
        self.play(FadeIn(labels))
        self.say("All main-sequence (MS) stars are powered by the same thing: hydrogen fusing into helium "
                 "in the core. Yet they look completely different — and the reason is their mass.")
        sets = bullet_list(["radius", "luminosity", "surface temperature", "MS lifetime",
                            "post-MS evolution", "final remnant"], size=22)
        head = T("Mass determines (almost) everything:", size=24, weight=BOLD, color=ACCENT)
        box = VGroup(head, sets).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.9, 1.0, 0])
        sec = T("secondary factors: composition (metals\nchange the opacity), rotation & B-fields,\n"
                "stellar winds (mass loss), binarity", size=17, color=SOFT, line_spacing=0.8)
        sec.next_to(box, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(FadeIn(head), LaggedStart(*[FadeIn(s, shift=0.2 * LEFT) for s in sets], lag_ratio=0.15))
        self.play(FadeIn(sec))
        self.say("Notice how steep the luminosity is: a 10 M☉ star is 10× heavier than the Sun but "
                 "about 3000× brighter. Roughly L ∝ M^α with α ≈ 3.5. That will decide the lifetime.")
        self.clear_stage()

        # ---------------- deriving the lifetime ---------------------------
        e1 = M(r"\tau_{\rm MS}\;\sim\;\frac{\text{fuel}}{\text{burning rate}}\;\propto\;\frac{M}{L}", size=46)
        e2 = M(r"L\propto M^{\alpha},\qquad \alpha\approx 3.5", size=40, color=SOFT)
        e3 = M(r"\tau_{\rm MS}\approx 10^{10}\,{\rm yr}\;\frac{M/M_\odot}{L/L_\odot}\;\propto\;M^{1-\alpha}"
               r"\;\approx\;10^{10}\,{\rm yr}\left(\frac{M}{M_\odot}\right)^{-2.5}", size=44, color=KEY)
        VGroup(e1, e2, e3).arrange(DOWN, buff=0.55).shift(UP * 0.8)
        self.play(Write(e1))
        self.say("The total fuel available scales with the mass M. The rate at which it is burnt is the "
                 "luminosity L. So the lifetime is simply fuel divided by burning rate: τ ∝ M/L.")
        self.play(FadeIn(e2, shift=0.2 * DOWN))
        self.say("Plug in the mass–luminosity relation L ∝ M^α ...")
        self.play(Write(e3), run_time=2)
        kb = key_box(e3)
        self.play(Create(kb))
        self.say("... and τ ∝ M^(1−α) ≈ M^−2.5. Massive stars have more fuel, but they burn it so "
                 "furiously that they die far sooner. Equation (1) of the notes.")

        # where does 10^10 yr come from?
        self.play(FadeOut(e1), FadeOut(e2), VGroup(e3, kb).animate.move_to(UP * 1.6))
        q = T("Where does the 10¹⁰ yr come from?  (the Sun)", size=24, color=ACCENT)
        d = M(r"\tau_\odot\approx\frac{(0.1\,M_\odot)\times 0.007\,c^2}{L_\odot}"
              r"=\frac{(2\times10^{32}\,{\rm g})(0.007)(9\times10^{20}\,{\rm cm^2s^{-2}})}{3.8\times10^{33}\,{\rm erg\,s^{-1}}}"
              r"\approx 3\times10^{17}\,{\rm s}\approx10^{10}\,{\rm yr}", size=30)
        VGroup(q, d).arrange(DOWN, buff=0.35).next_to(kb, DOWN, buff=0.5)
        self.play(FadeIn(q), Write(d), run_time=2)
        self.say("Only the core — about 10% of the star's hydrogen — is ever burnt on the MS, and H→He "
                 "fusion turns 0.7% of that mass into energy (E = 0.007 Mc²). Divide by L☉: ten billion years.",
                 extra=2)
        self.clear_stage()

        # ---------------- fuel tanks race ---------------------------------
        taus = [5e10, 1e10, 2e7]  # Maoz's detailed values
        Ls = [0.5 ** 3.5, 1.0, 10 ** 3.5]
        cols_x = [-4.0, 0.0, 4.0]
        tl = NumberLine(x_range=[6, 11, 1], length=11, include_numbers=False, color=GREY_B).move_to([0, -1.75, 0])
        tl_labels = VGroup(*[M(r"10^{" + str(k) + "}", size=24, color=SOFT).next_to(tl.n2p(k), DOWN, buff=0.12)
                             for k in range(6, 12)])
        tl_title = T("time (yr, log scale)", size=18, color=SOFT).next_to(tl, RIGHT, buff=0.15).shift(UP * 0.25)
        tl_title.next_to(tl.n2p(6), UP, buff=0.2).align_to(tl, LEFT)
        logt = ValueTracker(6.0)
        star_objs, tanks = VGroup(), VGroup()
        H = 1.5
        for m, x, L, tau in zip(masses, cols_x, Ls, taus):
            r = 0.3 * m ** 0.4
            s = glow_star(r, temp_color(10 ** ms_logT(m))).move_to([x - 0.5, 2.0, 0])
            lab = T(f"{m:g} M☉", size=22, weight=BOLD).next_to(s[1], LEFT, buff=0.35)
            rect = Rectangle(width=0.8, height=H, stroke_color=GREY_B).move_to([x - 0.5, 0.0, 0])

            def make_fill(rect=rect, tau=tau, m=m):
                f = float(np.clip(1 - 10 ** logt.get_value() / tau, 0, 1))
                hh = max(H * f, 1e-3)
                return Rectangle(width=0.8, height=hh, stroke_width=0, fill_color=EL["H"],
                                 fill_opacity=0.85).align_to(rect, DOWN).set_x(rect.get_x())

            fill = always_redraw(make_fill)
            tlab = T(f"fuel ∝ M\nburn rate L ≈ {L:,.2g} L☉".replace(",", " "), size=16, color=SOFT,
                     line_spacing=0.8).next_to(rect, RIGHT, buff=0.2)
            tmark = VGroup(Line(tl.n2p(np.log10(tau)) + DOWN * 0.1, tl.n2p(np.log10(tau)) + UP * 0.1,
                                color=temp_color(10 ** ms_logT(m)), stroke_width=4))
            star_objs.add(VGroup(s, lab))
            tanks.add(VGroup(rect, fill, tlab))
        self.play(FadeIn(star_objs), FadeIn(tanks), Create(tl), FadeIn(tl_labels), FadeIn(tl_title))
        marker = always_redraw(lambda: Triangle(fill_color=ACCENT, fill_opacity=1, stroke_width=0)
                               .scale(0.12).rotate(PI).next_to(tl.n2p(logt.get_value()), UP, buff=0.02))
        clock = always_redraw(lambda: T("t ≈ " + sci(10 ** logt.get_value()) + " yr", size=30, color=ACCENT)
                              .move_to([1.6, 3.2, 0]))
        self.add(marker, clock)
        self.say("Let's race them. Each tank is the hydrogen available for core fusion; it drains at a "
                 "rate set by L. Time runs on a logarithmic axis, from a million years onwards.")

        def become_giant(i):
            s = star_objs[i][0]
            g = glow_star(0.55, temp_color(3600)).move_to(s)
            tag = T("red giant", size=15, color=BLACK, weight=BOLD).move_to(s)
            tag.set_z_index(3)
            return AnimationGroup(Transform(s, g), FadeIn(tag)), tag

        self.play(logt.animate.set_value(np.log10(2e7) + 0.02), run_time=4, rate_func=linear)
        a, _ = become_giant(2)
        self.play(a)
        self.say("The 10 M☉ star is done after only ~2 × 10⁷ yr.", wait=0)
        self.play(logt.animate.set_value(10.0 + 0.005), run_time=5, rate_func=linear)
        a, _ = become_giant(1)
        self.play(a)
        self.say("The Sun empties its core after ~10¹⁰ yr.", wait=0)
        self.catch_up()
        age = Line(tl.n2p(np.log10(1.4e10)) + DOWN * 0.25, tl.n2p(np.log10(1.4e10)) + UP * 0.6,
                   color=KEY, stroke_width=3)
        age_lab = T("age of the Universe 1.4 × 10¹⁰ yr", size=18, color=KEY)
        age_lab.next_to(age.get_top(), LEFT, buff=0.12)
        left = T("~70% of its\nfuel left!", size=20, color=GREEN_B, line_spacing=0.8).next_to(tanks[0][0], LEFT, buff=0.25)
        self.play(logt.animate.set_value(np.log10(1.4e10)), run_time=1.5, rate_func=linear)
        self.play(Create(age), FadeIn(age_lab), FadeIn(left))
        self.say("Stop the clock at the present age of the Universe: the 0.5 M☉ star has used only ~30% "
                 "of its fuel (τ ≈ 5 × 10¹⁰ yr). Every such star ever born is still on the main sequence!")
        self.clear_stage()

        # ---------------- log-log plot -------------------------------------
        ax0 = Axes(x_range=[0, 3, 1], y_range=[6, 12, 1], x_length=7.5, y_length=4.4, tips=False,
                   axis_config={"stroke_color": GREY_B, "include_ticks": True}).shift(UP * 0.35 + LEFT * 0.8)

        class _Ax:  # log M in [-1, 2] mapped onto u = log M + 1 so the y-axis sits on the left
            y_length = ax0.y_length

            def c2p(self, x, y):
                return ax0.c2p(x + 1, y)

            def plot(self, f, x_range, **kw):
                return ax0.plot(lambda u: f(u - 1), x_range=[x_range[0] + 1, x_range[1] + 1], **kw)

        ax = _Ax()
        xl = VGroup(*[T(s, size=20, color=SOFT).next_to(ax.c2p(k, 6), DOWN, buff=0.15)
                      for k, s in zip([-1, 0, 1, 2], ["0.1", "1", "10", "100"])])
        yl = VGroup(*[M(r"10^{" + str(k) + "}", size=24, color=SOFT).next_to(ax.c2p(-1, k), LEFT, buff=0.15)
                      for k in [6, 8, 10, 12]])
        xt = T("mass  (M☉)", size=20, color=SOFT).next_to(ax0, DOWN, buff=0.55)
        yt = T("MS lifetime  (yr)", size=20, color=SOFT).rotate(PI / 2).next_to(ax0, LEFT, buff=0.85)
        self.play(Create(ax0), FadeIn(xl), FadeIn(yl), FadeIn(xt), FadeIn(yt))
        line = ax.plot(lambda x: 10 - 2.5 * x, x_range=[-0.8, 1.6], color=KEY, stroke_width=4)
        llab = M(r"\tau\propto M^{-2.5}", size=34, color=KEY).move_to(ax.c2p(1.45, 9.0))
        self.play(Create(line), FadeIn(llab), run_time=1.5)
        pts = VGroup()
        for m, t in zip(masses, taus):
            d = Dot(ax.c2p(np.log10(m), np.log10(t)), color=WHITE, radius=0.07)
            lab = T(f"{m:g} M☉: {sci(t, 0)} yr", size=17, color=WHITE).next_to(d, UR, buff=0.08)
            pts.add(VGroup(d, lab))
        self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in pts], lag_ratio=0.3))
        self.say("On log–log axes the power law is a straight line of slope −2.5. The dots are Maoz's "
                 "detailed model values (0.5 → 5×10¹⁰ yr, 1 → 10¹⁰ yr, 10 M☉ → 2×10⁷ yr).")
        yage = np.log10(1.4e10)
        hl = DashedLine(ax.c2p(-1, yage), ax.c2p(2, yage), color=ACCENT)
        hlab = T("age of the Universe", size=18, color=ACCENT).next_to(ax.c2p(2, yage), UP, buff=0.08).shift(LEFT * 1.0)
        xm = (10 - yage) / 2.5
        region = Rectangle(width=ax.c2p(xm, 6)[0] - ax.c2p(-1, 6)[0], height=ax.y_length,
                           stroke_width=0, fill_color=GREEN, fill_opacity=0.15)
        region.move_to(ax.c2p(-1, 6), aligned_edge=DL)
        rlab = T("these stars have\nnever left the MS", size=18, color=GREEN_B, line_spacing=0.8)
        rlab.move_to(ax.c2p((-1 + xm) / 2, 7.2))
        vline = DashedLine(ax.c2p(xm, 6), ax.c2p(xm, yage), color=GREEN_B)
        vlab = T("≈ 0.8 M☉", size=20, color=GREEN_B).next_to(ax.c2p(xm, 6), UP, buff=0.1).shift(RIGHT * 0.55)
        self.play(Create(hl), FadeIn(hlab))
        self.play(FadeIn(region), Create(vline), FadeIn(vlab), FadeIn(rlab))
        self.say("Where the line crosses 1.4 × 10¹⁰ yr: stars below ~0.8 M☉ have never left the main "
                 "sequence. And low-mass stars are by far the most numerous (the IMF, Part 4) — though "
                 "many are too faint to see.", extra=1)
        self.end_scene()
