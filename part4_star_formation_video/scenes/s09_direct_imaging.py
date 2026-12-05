from common import *


def refl_contrast(a_au, Rp=RJUP_CGS, A=0.5):
    """Eq. (10): reflected-light contrast L_p/L_*."""
    return A / 4 * (Rp / (a_au * AU_CGS)) ** 2


class S09_DirectImaging(LessonScene):
    def construct(self):
        self.section(8, "Direct imaging")
        self.geometry()
        self.tradeoff()
        self.infrared()
        self.end_scene()

    def geometry(self):
        C = np.array([-3.8, 0.1, 0])
        a = 2.0
        star = glow_star(0.25, temp_color(5800)).move_to(C)
        sph = Circle(radius=a, stroke_color=GREY_B, stroke_width=1.5).move_to(C)
        sl = M(r"4\pi a^2", size=26, color=SOFT).next_to(sph, UP, buff=0.05).shift(LEFT * 1.4)
        rays = VGroup(*[Line(C + 0.3 * np.array([np.cos(t), np.sin(t), 0]), C + (a - 0.05) * np.array([np.cos(t), np.sin(t), 0]),
                             color=PHOTON, stroke_width=1.5, stroke_opacity=0.6) for t in np.linspace(0, 2 * PI, 36, endpoint=False)])
        pdisk = Line(C + RIGHT * a + UP * 0.22, C + RIGHT * a + DOWN * 0.22, color=PLANET, stroke_width=8)
        pl = M(r"\pi R_p^2", size=26, color=PLANET).next_to(pdisk, RIGHT, buff=0.1)
        refl = VGroup(*[Arrow(C + RIGHT * a, C + RIGHT * a + 0.8 * np.array([np.cos(t), np.sin(t), 0]), buff=0.05,
                              color=PLANET, stroke_width=2, max_tip_length_to_length_ratio=0.2)
                        for t in np.linspace(-PI / 2.5, PI / 2.5, 5)])
        self.play(FadeIn(star), Create(sph), FadeIn(sl))
        self.play(LaggedStart(*[Create(r) for r in rays], lag_ratio=0.02), run_time=1.5)
        self.play(Create(pdisk), FadeIn(pl))
        self.say("The star's light spreads over a sphere of area 4πa² at the planet's distance. The planet intercepts only "
                 "its cross-section πR_p², and reflects a fraction A (the albedo) of that.")
        self.play(LaggedStart(*[GrowArrow(r) for r in refl], lag_ratio=0.1))
        e = VGroup(M(r"\frac{L_p}{L_*}=A\,\frac{\pi R_p^2}{4\pi a^2}=\frac{A}{4}\left(\frac{R_p}{a}\right)^2", size=38, color=KEY),
                   M(r"\theta=\frac{a}{d}=0.1''\left(\frac{a}{1\,{\rm AU}}\right)\left(\frac{d}{10\,{\rm pc}}\right)^{-1}",
                     size=36, color=KEY)).arrange(DOWN, buff=0.45).move_to([3.0, 0.6, 0])
        self.play(Write(e[0]))
        self.play(Write(e[1]))
        kb = key_box(e, "KEY RESULT  (10)")
        self.play(Create(kb))
        jup = T(f"Jupiter (A ≈ 0.5, 5.2 AU): L_p/L☉ ≈ {refl_contrast(5.2):.0e}".replace("e-0", " × 10⁻").replace("e-", " × 10⁻"),
                size=20).next_to(kb, DOWN, buff=0.3)
        self.play(FadeIn(jup))
        self.say("Equation (10): the contrast and the angular separation. For Jupiter, ~10⁻⁹, as in §5. The separation "
                 "uses the parsec's definition: 1 AU at 1 pc subtends 1″, so 1 AU at 10 pc is 0.1″.")
        self.clear_stage()

    def tradeoff(self):
        h = T("The imaging dilemma: wide orbits are easier to separate, but fainter", size=26, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        la = ValueTracker(np.log10(5.2))
        lp = LogPlot((0.1, 100), (1e-12, 1e-6), width=5.6, height=3.4, x_label="orbital distance a (AU)",
                     y_label="reflected contrast L_p/L_*", x_ticks=[0.1, 1, 10, 100], y_ticks=[1e-12, 1e-10, 1e-8, 1e-6],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([-2.6, 0.45, 0])
        cJ = lp.plot(lambda a: refl_contrast(a), (0.1, 100), color="#e0b070", stroke_width=3)
        cE = lp.plot(lambda a: refl_contrast(a, REARTH_CGS, 0.3), (0.1, 100), color=PLANET, stroke_width=3)
        lJ = T("Jupiter-size, A = 0.5", size=15, color="#e0b070").move_to(lp.c2p(0.5, 3e-7))
        lE = T("Earth-size, A = 0.3", size=15, color=PLANET).move_to(lp.c2p(0.45, 4e-10))
        self.play(Create(lp), Create(cJ), Create(cE), FadeIn(lJ), FadeIn(lE))
        # sky view at 10 pc
        S = np.array([3.9, 0.5, 0])
        sky = Square(side_length=3.6, stroke_color=GREY_B, fill_color=BLACK, fill_opacity=1).move_to(S)
        seeing = VGroup(*[Circle(radius=0.09 * k, stroke_width=0, fill_color=temp_color(5800), fill_opacity=0.2).move_to(S)
                          for k in range(1, 7)])
        scale = T("view from 10 pc  ·  box = 3.6″ wide  ·  blur ≈ 1″ seeing", size=15, color=SOFT).next_to(sky, DOWN, buff=0.12)

        def live():
            a = 10 ** la.get_value()
            th = a / 10
            c = refl_contrast(a)
            px = S + RIGHT * min(th, 1.75)
            g = VGroup(Dot(px, radius=0.05, color="#e0b070"), Dot(lp.c2p(a, c), radius=0.08, color=WHITE))
            g.add(T(f"a = {a:.3g} AU   θ = {th:.2g}″   contrast = {sci(c)}", size=20).move_to([0, -2.05, 0]))
            return g

        lv = always_redraw(live)
        self.play(FadeIn(sky), FadeIn(seeing), FadeIn(scale), FadeIn(lv))
        self.say("Slide the planet outwards. The angle θ = a/d grows linearly, so the planet escapes the star's glare... "
                 "but the reflected light falls as 1/a². Reflected light alone is a losing game.", wait=0)
        self.play(la.animate.set_value(np.log10(30)), run_time=4)
        self.play(la.animate.set_value(np.log10(0.5)), run_time=4)
        self.play(la.animate.set_value(np.log10(15)), run_time=3)
        self.catch_up()
        self.clear_stage()

    def infrared(self):
        h = T("The way out: young, hot, self-luminous giants, in the infrared", size=26, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.4, 10), (1e-14, 1e-2), width=6.2, height=3.6, x_label="wavelength (μm)",
                     y_label="planet / star brightness", x_ticks=[0.5, 1, 2, 5, 10], y_ticks=[1e-14, 1e-10, 1e-6, 1e-2],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([2.3, 0.1, 0])
        self.play(Create(lp))
        k2 = (RJUP_CGS / RSUN_CGS) ** 2
        refl = refl_contrast(5.2)
        curves = [
            (lambda l: refl, GREY_B, "reflected light (Jupiter, 5.2 AU)", (3.3, 1.5e-8)),
            (lambda l: k2 * planck_lam(l * 1e-4, 1000) / planck_lam(l * 1e-4, 5800) + refl, "#ff9f43",
             "young giant, 1000 K, glowing by its own heat", (2.0, 3e-3)),
            (lambda l: k2 * planck_lam(l * 1e-4, 120) / planck_lam(l * 1e-4, 5800) + refl, "#e0b070",
             "old Jupiter (~120 K) + reflection", (5.0, 3e-12)),
        ]
        objs = VGroup()
        for f, col, lab, pos in curves:
            c = lp.plot(f, (0.4, 10), color=col, stroke_width=4)
            t = T(lab, size=15, color=col).move_to(lp.c2p(*pos))
            objs.add(VGroup(c, t))
        self.play(Create(objs[0][0]), FadeIn(objs[0][1]))
        self.say("Here is the planet-to-star contrast versus wavelength, from Planck's law. Reflected light is ~10⁻⁹ at "
                 "all wavelengths (it is the star's own spectrum, scaled).")
        self.play(Create(objs[2][0]), FadeIn(objs[2][1]))
        self.play(Create(objs[1][0]), FadeIn(objs[1][1]))
        self.say("A young giant planet is still hot from its formation and glows by itself. In the infrared, where its "
                 "black body peaks and the star's falls off, the contrast improves to ~10⁻⁴ — a hundred thousand times "
                 "better than reflected light.", extra=1)
        tag = extra_tag(text="EXTRA CONTEXT: illustrative temperatures; the HR 8799 example", size=13).move_to([2.3, 2.45, 0])
        self.play(FadeIn(tag))
        recipe = bullet_list(["young, hot, self-luminous giants", "large separations", "observe in the IR",
                              "adaptive optics: undo the\natmosphere's blur", "coronagraph: block the starlight"], size=19)
        recipe.move_to([-4.6, 0.2, 0])
        rh = T("What works best:", size=21, weight=BOLD, color=ACCENT).next_to(recipe, UP, buff=0.25, aligned_edge=LEFT)
        self.play(FadeIn(rh), FadeIn(recipe, lag_ratio=0.3))
        self.say("So direct imaging works best for young, hot giants far from their star, observed in the infrared with "
                 "adaptive optics (which corrects the seeing blur) and a coronagraph (a mask that blocks the star's light). "
                 "Example: the four giant planets of HR 8799, imaged in 2008.", extra=1)
