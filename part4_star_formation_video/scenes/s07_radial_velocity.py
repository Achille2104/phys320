from common import *
from s06_detection import K_rv

PLANETS = [  # name, mass (g), period (yr), colour
    ("Mercury", 3.30e26, 0.241, "#b0a090"), ("Venus", 4.87e27, 0.615, "#e8c890"), ("Earth", MEARTH_CGS, 1.0, PLANET),
    ("Mars", 6.42e26, 1.881, "#d06040"), ("Jupiter", MJUP_CGS, 11.86, "#e0b070"), ("Saturn", 5.68e29, 29.46, "#e8d8a0"),
    ("Uranus", 8.68e28, 84.0, "#9fe0e0"), ("Neptune", 1.02e29, 164.8, "#6080ff"),
]


class S07_RadialVelocity(LessonScene):
    def construct(self):
        self.section(6, "Radial velocity (Doppler wobble)")
        self.wobble()
        self.derive()
        self.inclination()
        self.numbers()
        self.end_scene()

    def wobble(self):
        C = np.array([-4.0, 0.3, 0])
        rp, rs = 2.0, 0.42           # exaggerated mass ratio, for visibility
        th = ValueTracker(0.0)
        period_video = 5.0
        eye = VGroup(Circle(radius=0.2, stroke_color=WHITE), Dot(radius=0.07, color=WHITE)).move_to(C + DOWN * 2.6)
        eyel = T("to Earth", size=16, color=SOFT).next_to(eye, RIGHT, buff=0.1)
        los = DashedLine(C + DOWN * 2.35, C + UP * 0.2, color=GREY_D, stroke_width=1.5)
        orbs = VGroup(Circle(radius=rp, stroke_color=GREY_D, stroke_width=1).move_to(C),
                      Circle(radius=rs, stroke_color=GREY_B, stroke_width=1).move_to(C))
        com = Cross(scale_factor=0.08, stroke_color=WHITE, stroke_width=2).move_to(C)
        coml = T("centre of mass", size=14, color=SOFT).next_to(com, LEFT, buff=0.75)

        def vr(t):   # velocity away from Earth (Earth is towards -y): star moves opposite to the planet
            return -np.cos(t)          # star at -rs (cos, sin): v_y ∝ -cos(theta)

        def system():
            t = th.get_value()
            u = np.array([np.cos(t), np.sin(t), 0])
            v = vr(t)
            col = interpolate_color(ManimColor("#7fb0ff"), ManimColor("#ff7f6f"), (v + 1) / 2)
            star = glow_star(0.28, temp_color(5800)).move_to(C - rs * u)
            tint = Circle(radius=0.28, stroke_color=col, stroke_width=4).move_to(C - rs * u)
            pl = Dot(C + rp * u, radius=0.1, color="#e0b070")
            return VGroup(star, tint, pl)

        sysm = always_redraw(system)
        # spectrum strip with shifting absorption lines
        S0 = np.array([2.8, 2.25, 0])
        rainbow = VGroup(*[Rectangle(width=0.06, height=0.55, stroke_width=0,
                                     fill_color=interpolate_color(ManimColor("#5050ff"), ManimColor("#ff4040"), k / 99),
                                     fill_opacity=0.85).move_to(S0 + RIGHT * (k - 49.5) * 0.06) for k in range(100)])
        rest = VGroup(*[Line(S0 + np.array([x, -0.42, 0]), S0 + np.array([x, -0.3, 0]), color=WHITE, stroke_width=2)
                        for x in (-1.9, -0.7, 0.4, 1.6)])

        def lines():
            sh = 0.18 * vr(th.get_value())
            return VGroup(*[Line(S0 + np.array([x + sh, -0.27, 0]), S0 + np.array([x + sh, 0.27, 0]), color=BLACK,
                                 stroke_width=5) for x in (-1.9, -0.7, 0.4, 1.6)])

        spec = always_redraw(lines)
        specl = T("star's spectrum (ticks: rest wavelengths; shift exaggerated)", size=15, color=SOFT).next_to(rainbow, UP, buff=0.1)
        ax = Axes(x_range=[0, 2.0, 0.5], y_range=[-1.3, 1.3, 1], x_length=5.6, y_length=2.4, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([2.8, -0.65, 0])
        axl = T("time (orbits)", size=15, color=SOFT).next_to(ax, DOWN, buff=0.08).align_to(ax, RIGHT)
        vl = T("radial velocity\n(+ = away, red)", size=15, color=SOFT, line_spacing=0.8).next_to(ax, LEFT, buff=0.1)

        def curve():
            t = th.get_value()
            if t < 0.02:
                return VMobject()
            tt = np.linspace(0, min(t, 4 * np.pi), 200)
            return VMobject(stroke_color=ACCENT, stroke_width=3).set_points_smoothly(
                [ax.c2p(x / (2 * np.pi), vr(x)) for x in tt])

        cv = always_redraw(curve)
        Kl = VGroup(DashedLine(ax.c2p(0, 1), ax.c2p(2, 1), color=KEY, stroke_width=1.5),
                    T("K", size=20, color=KEY).next_to(ax.c2p(2, 1), RIGHT, buff=0.08))
        self.play(FadeIn(orbs), FadeIn(com), FadeIn(coml), FadeIn(eye), FadeIn(eyel), Create(los), FadeIn(sysm),
                  FadeIn(rainbow), FadeIn(rest), FadeIn(spec), FadeIn(specl), Create(ax), FadeIn(axl), FadeIn(vl))
        self.add(cv)
        self.say("Star and planet both orbit their common centre of mass. The planet makes a big circle; the star a tiny "
                 "one (exaggerated here). As the star moves towards and away from us, its spectral lines shift: the "
                 "Doppler effect.", wait=0)
        self.play(th.animate.set_value(4 * np.pi), run_time=2 * period_video, rate_func=linear)
        self.catch_up()
        self.play(FadeIn(Kl))
        self.say("The radial velocity traces a sine curve with the orbital period P. Its semi-amplitude K is what we "
                 "measure. Blue-shifted when approaching, red-shifted when receding.")
        self.clear_stage()

    def derive(self):
        h = T("Deriving the semi-amplitude K", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        l = VGroup(
            M(r"a^3=\frac{G(M_*+m_p)P^2}{4\pi^2},\qquad M_*v_*=m_pv_p,\qquad v_p=\frac{2\pi a}{P}", size=34),
            M(r"m_p\ll M_*:\quad a\simeq\left(\frac{GM_*P^2}{4\pi^2}\right)^{1/3},\qquad v_*=\frac{m_p}{M_*}\,\frac{2\pi a}{P}", size=34),
            M(r"v_*=\frac{m_p}{M_*}\,\frac{2\pi}{P}\left(\frac{GM_*P^2}{4\pi^2}\right)^{1/3}"
              r"=\left(\frac{2\pi G}{P}\right)^{1/3}\frac{m_p}{M_*^{2/3}}", size=34),
            M(r"K\equiv v_*\sin i=\left(\frac{2\pi G}{P}\right)^{1/3}\frac{m_p\sin i}{M_*^{2/3}}", size=44, color=KEY),
        ).arrange(DOWN, buff=0.33).move_to([0, 0.25, 0])
        caps = ["Three ingredients: Kepler's third law for the separation a, momentum balance about the centre of mass, and "
                "the planet's orbital speed.",
                "Planets are light, so drop m_p next to M* in Kepler's law. The star's speed is the planet's speed scaled "
                "down by the mass ratio.",
                "Substitute a: the powers of P combine to P^(−1/3), and those of M* to M*^(−2/3)."]
        for line, c in zip(l[:3], caps):
            self.play(Write(line))
            self.say(c)
        self.play(Write(l[3]))
        kb = key_box(l[3], "KEY RESULT  (7)")
        kb[1].next_to(kb[0], LEFT, buff=0.15, aligned_edge=UP)
        self.play(Create(kb))
        self.say("We only see the velocity component along the line of sight, so multiply by sin i, where i is the orbit's "
                 "inclination (i = 90° edge-on). Equation (7).")
        self.clear_stage()

    def inclination(self):
        h = T("The sin i problem: only a minimum mass", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        inc = ValueTracker(90.0)
        C = np.array([-3.8, 0.2, 0])

        def orbit():
            i = np.radians(inc.get_value())
            e = Ellipse(width=4.0, height=max(4.0 * np.cos(i), 0.02), stroke_color="#e0b070", stroke_width=2).move_to(C)
            star = glow_star(0.18, temp_color(5800)).move_to(C)
            t = T(f"i = {inc.get_value():.0f}°", size=24, color=ACCENT).move_to(C + UP * 2.3)
            return VGroup(e, star, t)

        ob = always_redraw(orbit)
        eye = T("the orbit as seen from Earth (axis ratio cos i;\ni = 90°: edge-on, i = 0°: face-on)", size=16, color=SOFT,
                line_spacing=0.8)
        eye.move_to(C + DOWN * 2.3)
        ax = Axes(x_range=[0, 2, 0.5], y_range=[-1.2, 1.2, 1], x_length=5.2, y_length=2.6, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([3.2, 0.6, 0])

        def rv():
            s = np.sin(np.radians(inc.get_value()))
            c = ax.plot(lambda x: s * np.sin(2 * np.pi * x), x_range=[0, 2, 0.01], color=ACCENT, stroke_width=3)
            t = T(f"K = K_true × sin i = {s:.2f} K_true", size=20, color=ACCENT).next_to(ax, DOWN, buff=0.2)
            return VGroup(c, t)

        r = always_redraw(rv)
        self.play(FadeIn(ob), FadeIn(eye), Create(ax), FadeIn(r))
        self.say("Tilt the orbit. Edge-on (i = 90°) the star moves straight towards and away from us: full amplitude. "
                 "Face-on (i = 0°) it moves across the sky only, and the Doppler signal vanishes.", wait=0)
        self.play(inc.animate.set_value(10), run_time=5)
        self.play(inc.animate.set_value(60), run_time=2.5)
        self.catch_up()
        msg = M(r"\text{RV measures }m_p\sin i\;\le\;m_p\quad(\text{a minimum mass})", size=34, color=KEY).move_to([3.2, -1.6, 0])
        self.play(FadeIn(msg))
        self.say("A light planet on an edge-on orbit and a heavier one on a tilted orbit give the same K. RV alone only "
                 "gives m_p sin i, a MINIMUM mass. (Transits will fix this, §7.)")
        self.clear_stage()

    def numbers(self):
        h = T("How small is the signal?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((1e-2, 300), (1e-3, 300), width=6.6, height=4.1, x_label="orbital period P  (yr)",
                     y_label="K  (m/s)  around a Sun-like star", x_ticks=[1e-2, 0.1, 1, 10, 100], y_ticks=[1e-3, 1e-2, 0.1, 1, 10, 100],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT),
                     tick_fmt_y=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([1.3, 0.05, 0])
        self.play(Create(lp))
        for mp, col, lab in ((MJUP_CGS, "#e0b070", "1 Jupiter mass"), (MEARTH_CGS, PLANET, "1 Earth mass")):
            Pl = 1.0 if mp == MJUP_CGS else 0.08
            c = lp.plot(lambda P, mp=mp: K_rv(mp, P * YR_S) / 100, (1e-2, 300), color=col, stroke_width=2)
            c.set_stroke(opacity=0.6)
            t = T(lab, size=15, color=col).move_to(lp.c2p(Pl, K_rv(mp, Pl * YR_S) / 100) + UP * 0.25).rotate(-0.2)
            self.add(c, t)
        dots = VGroup()
        for name, m, P, col in PLANETS:
            K = K_rv(m, P * YR_S) / 100
            d = Dot(lp.c2p(P, K), radius=0.07, color=col)
            where = {"Mars": DR, "Venus": DL, "Uranus": UL}.get(name, UR)
            lab = T(f"{name} {K:.2g}", size=14, color=col).next_to(d, where, buff=0.05)
            dots.add(VGroup(d, lab))
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.15), run_time=2)
        self.say(f"Equation (7) for the Solar System seen edge-on from outside: Jupiter gives K ≈ {K_rv(MJUP_CGS, 11.86 * YR_S) / 100:.1f} m/s, "
                 f"Earth only {K_rv(MEARTH_CGS, YR_S) / 100:.2f} m/s. The lines are K ∝ P^(−1/3) for fixed planet mass.", extra=1)
        e9 = lp.c2p(1e-2, 0.09)
        fl = DashedLine(e9, lp.c2p(300, 0.09), color=KEY, stroke_width=1.5)
        fll = VGroup(M(r"9\ {\rm cm/s}", size=24, color=KEY), M(r"\Delta\lambda/\lambda=3\times10^{-10}", size=22, color=KEY)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).next_to(lp.c2p(300, 0.09), RIGHT, buff=0.15)
        self.play(Create(fl), FadeIn(fll))
        self.say("To find an Earth twin, a spectrograph must detect Δλ/λ = v/c = 3 × 10⁻¹⁰ — measuring a wavelength to a "
                 "third of a billionth, and keep that precision for years.")
        pb = lp.c2p(4.23 / 365.25, 56)
        peg = VGroup(Star(n=5, outer_radius=0.13, inner_radius=0.06, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(pb),
                     T("51 Peg b (1995): 0.47 M_J sin i,\n4.2-day orbit, K ≈ 56 m/s", size=15, line_spacing=0.8).next_to(pb, DR, buff=0.08))
        peg.add_to_back(BackgroundRectangle(peg[1], color=BG, fill_opacity=0.85, buff=0.05))
        tag = extra_tag(text="EXTRA CONTEXT", size=13).next_to(peg[2], DOWN, buff=0.08, aligned_edge=LEFT)
        self.play(FadeIn(peg), FadeIn(tag))
        self.say("RV favours massive, close-in planets: K ∝ m_p P^(−1/3). Fittingly, the first planet found around a Sun-like "
                 "star (51 Pegasi b, 1995, Nobel Prize 2019) was a 'hot Jupiter' orbiting in 4 days.", extra=1)
