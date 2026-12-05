from common import *


def K_rv(mp_g, P_s, Ms_g=MSUN_CGS, sini=1.0):
    """Eq. (7): RV semi-amplitude in cm/s."""
    return (2 * np.pi * G_CGS / P_s) ** (1 / 3) * mp_g * sini / Ms_g ** (2 / 3)


class S06_Detection(LessonScene):
    def construct(self):
        self.section(5, "Exoplanets: why detection is hard", "lecture Nov. 5 · Maoz §6.1")
        self.setup_view()
        self.contrast()
        self.separation()
        self.wobble()
        self.methods()
        self.end_scene()

    def setup_view(self):
        h = T("The test case: the Sun and Jupiter, seen from 10 pc", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        sun = glow_star(0.35, temp_color(5800)).move_to([-4.5, 0.3, 0])
        orb = Circle(radius=1.4, stroke_color=GREY_B, stroke_width=1.5).move_to(sun)
        jup = Dot(sun.get_center() + 1.4 * RIGHT, radius=0.12, color="#e0b070")
        jl = T("Jupiter: 5.2 AU, 11.9 yr", size=18, color="#e0b070").next_to(orb, DOWN, buff=0.15)
        eye = VGroup(Circle(radius=0.25, stroke_color=WHITE), Dot(radius=0.09, color=WHITE)).move_to([4.8, 0.3, 0])
        dl = DashedLine(sun.get_center() + RIGHT * 1.7, eye.get_left() + LEFT * 0.1, color=SOFT)
        dtxt = T("10 pc ≈ 2 × 10⁶ AU", size=20, color=SOFT).next_to(dl, UP, buff=0.12)
        self.play(FadeIn(sun), Create(orb), FadeIn(jup), FadeIn(jl))
        self.play(Create(dl), FadeIn(eye), FadeIn(dtxt))
        self.say("To see why finding planets is so hard, imagine looking at our own Solar System from 10 parsecs — a nearby "
                 "star by galactic standards. Jupiter is the easiest planet to find. What would we see?")
        self.clear_stage()

    def contrast(self):
        h = T("Problem 1 — contrast", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        e = M(r"\frac{L_{\rm J}}{L_\odot}=\frac{A}{4}\left(\frac{R_{\rm J}}{a}\right)^2"
              r"=\frac{0.5}{4}\left(\frac{7\times10^9\,{\rm cm}}{7.8\times10^{13}\,{\rm cm}}\right)^2\approx10^{-9}", size=34)
        e.move_to([0, 2.0, 0])
        ref = T("(this formula is derived in §8)", size=17, color=SOFT).next_to(e, DOWN, buff=0.12)
        self.play(Write(e), FadeIn(ref))
        ratio = 0.5 / 4 * (RJUP_CGS / (5.2 * AU_CGS)) ** 2
        # log brightness ruler
        nl = NumberLine(x_range=[-10, 0, 1], length=11, include_numbers=False, color=GREY_B).move_to([0, -0.4, 0])
        nums = VGroup(*[M(r"10^{" + str(k) + "}", size=22, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.12) for k in range(-10, 1, 2)])
        sun = glow_star(0.22, temp_color(5800)).move_to(nl.n2p(0) + UP * 0.6)
        jup = Dot(nl.n2p(np.log10(ratio)) + UP * 0.6, radius=0.08, color="#e0b070")
        jl = T(f"Jupiter (reflected light): {ratio:.1e}".replace("e-0", " × 10⁻").replace("e-", " × 10⁻"), size=18,
               color="#e0b070").next_to(jup, UP, buff=0.2)
        sl = T("Sun", size=18, color=ACCENT).next_to(sun, UP, buff=0.1)
        bl = T("brightness relative to the Sun (log scale)", size=18, color=SOFT).next_to(nl, DOWN, buff=0.55)
        self.play(Create(nl), FadeIn(nums), FadeIn(bl), FadeIn(sun), FadeIn(sl))
        self.play(FadeIn(jup, scale=2), FadeIn(jl))
        self.say("Jupiter only reflects the sunlight it intercepts. A quarter of the albedo A times (R/a)²: about one "
                 "billionth of the Sun. Nine orders of magnitude.")
        self.say("Analogy: trying to see a firefly sitting next to a stadium floodlight — from hundreds of kilometres away.")
        self.clear_stage()

    def separation(self):
        h = T("Problem 2 — the planet hides inside the star's blur", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        e = M(r"\theta=\frac{a}{d}=\frac{5.2\,{\rm AU}}{10\,{\rm pc}}\approx0.5''", size=38).move_to([-3.6, 2.2, 0])
        self.play(Write(e))
        self.say("The angle between them is a/d: 5.2 AU seen from 10 pc is about half an arcsecond. (1 AU at 1 pc is "
                 "1 arcsecond — that is the definition of the parsec.)")
        fwhm = 1.0
        sig = fwhm / 2.3548
        ratio = 0.5 / 4 * (RJUP_CGS / (5.2 * AU_CGS)) ** 2
        lp = LogPlot((0.0, 2.5), (1e-12, 2), width=6.2, height=3.5, xlog=False, x_label="angle from the star (arcsec)",
                     y_label="brightness (rel.)", x_ticks=[0, 0.5, 1, 1.5, 2, 2.5], y_ticks=[1e-12, 1e-9, 1e-6, 1e-3, 1],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([2.6, -0.1, 0])
        star = lp.plot(lambda x: np.exp(-x ** 2 / (2 * sig ** 2)), (0.0, 2.5), color=ACCENT, stroke_width=4, n=200)
        planet = lp.plot(lambda x: ratio * np.exp(-(x - 0.52) ** 2 / (2 * sig ** 2)) + 1e-13, (0.0, 2.5),
                         color="#e0b070", stroke_width=3, n=200)
        self.play(Create(lp), Create(star))
        self.say("Earth's turbulent atmosphere smears every star into a 'seeing disk' about 1″ across. Here is the star's "
                 "blurred profile, and the planet's own blurred image, 10⁻⁹ times fainter, at 0.52″.")
        self.play(Create(planet))
        pl = T("Jupiter's image", size=17, color="#e0b070").next_to(lp.c2p(0.52, ratio), UP, buff=0.1)
        sw = Dot(lp.c2p(0.52, np.exp(-0.52 ** 2 / (2 * sig ** 2))), color=ACCENT, radius=0.07)
        swl = T("star's light at the same spot:\n~half of its peak", size=17, color=ACCENT, line_spacing=0.8).next_to(sw, RIGHT, buff=0.15)
        self.play(FadeIn(pl), FadeIn(sw), FadeIn(swl))
        self.say("At the planet's position the star's own light is ~5 × 10⁸ times brighter than the planet. The planet sits "
                 "INSIDE the seeing disk, completely drowned.", extra=0.5)
        # image panel
        img = VGroup(*[Circle(radius=0.12 * k, stroke_width=0, fill_color=temp_color(5800), fill_opacity=0.2).move_to([-4.3, -0.4, 0])
                       for k in range(1, 9)])
        cross = VGroup(Dot([-4.3 + 0.5, -0.4, 0], radius=0.02, color="#e0b070"),
                       T("Jupiter is here", size=15, color="#e0b070").move_to([-3.4, -1.6, 0]))
        cl = Line(cross[1].get_top(), cross[0].get_center(), color="#e0b070", stroke_width=1.5)
        sc = T("1″ seeing disk", size=15, color=SOFT).move_to([-4.3, 0.85, 0])
        self.play(FadeIn(img), FadeIn(cross), Create(cl), FadeIn(sc))
        tag = extra_tag(text="EXTRA CONTEXT: seeing modelled as a 1″ Gaussian", size=13).move_to([-4.3, -2.2, 0])
        self.play(FadeIn(tag))
        self.wait(2)
        self.clear_stage()

    def wobble(self):
        h = T("Problem 3 — the star barely moves", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        P = 11.86 * YR_S
        a = 5.2 * AU_CGS
        vJ = 2 * np.pi * a / P
        vS = MJUP_CGS / MSUN_CGS * vJ
        e = VGroup(M(r"M_\odot v_\odot=m_{\rm J}v_{\rm J}\;\Rightarrow\;v_\odot=\frac{m_{\rm J}}{M_\odot}\,\frac{2\pi a}{P}", size=34),
                   M(r"=\frac{1}{1050}\times" + f"{vJ / 1e5:.1f}" + r"\ {\rm km/s}\approx" + f"{vS / 100:.1f}" + r"\ {\rm m/s}",
                     size=34, color=ACCENT)).arrange(DOWN, buff=0.25).move_to([0, 1.8, 0])
        self.play(Write(e[0]))
        self.say("Both bodies orbit their common centre of mass, so the Sun's momentum equals Jupiter's. Jupiter moves at "
                 "13 km/s; the Sun is 1050 times heavier...")
        self.play(Write(e[1]))
        comp = VGroup(
            T(f"Sun due to Jupiter:  {vS / 100:.1f} m/s  ≈ 45 km/h, a fast cyclist", size=22),
            T(f"Sun due to Earth:  {K_rv(MEARTH_CGS, YR_S) / 100:.2f} m/s  ≈ 9 cm/s — a slow walk is 15× faster",
              size=22, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([0, -0.4, 0])
        self.play(FadeIn(comp, lag_ratio=0.4))
        self.say("... so it swings around at only 12.5 m/s — over a 12-year cycle, measured from 10 pc away. The Earth "
                 "moves the Sun by under 10 cm/s.")
        self.clear_stage()

    def methods(self):
        h = T("Four main methods", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        xs = [-5.0, -1.7, 1.7, 5.0]
        names = ["§6 radial velocity", "§7 transits", "§8 direct imaging", "§9 microlensing"]
        what = ["the star's Doppler wobble", "the planet's shadow", "the planet's own light", "a lens star's gravity"]
        icons = VGroup()
        # RV: shifting spectral lines
        rv = VGroup(Rectangle(width=2.0, height=0.6, fill_color="#203050", fill_opacity=1, stroke_width=0),
                    *[Line([x, -0.3, 0], [x, 0.3, 0], color=BLACK, stroke_width=4) for x in (-0.6, -0.1, 0.5)])
        rv.add(Arrow(LEFT * 0.4 + DOWN * 0.55, RIGHT * 0.4 + DOWN * 0.55, buff=0, color=ACCENT, stroke_width=3))
        # transit: star with dark planet
        tr = VGroup(glow_star(0.45, temp_color(5800), glow=1.3), Dot(RIGHT * 0.15, radius=0.12, color=BLACK))
        # imaging
        im = VGroup(Circle(radius=0.6, fill_color=BLACK, fill_opacity=1, stroke_color=GREY_B),
                    Dot(radius=0.12, color=GREY_D), Dot(RIGHT * 0.42 + UP * 0.2, radius=0.06, color="#ff9f43"))
        # microlensing: light curve bump
        Au = lambda u: (u ** 2 + 2) / (u * np.sqrt(u ** 2 + 4))        # eq. (12), u0 = 0.3
        ml = VMobject(color=ACCENT, stroke_width=3).set_points_smoothly(
            [np.array([x, 0.3 * (Au(np.sqrt(0.09 + (2.5 * x) ** 2)) - 1) - 0.45, 0]) for x in np.linspace(-1, 1, 121)])
        for x, ic, n, w in zip(xs, [rv, tr, im, ml], names, what):
            ic.move_to([x, 0.6, 0])
            g = VGroup(ic, T(n, size=21, weight=BOLD).move_to([x, -0.7, 0]), T(w, size=17, color=SOFT).move_to([x, -1.15, 0]))
            icons.add(g)
        self.play(LaggedStart(*[FadeIn(g, shift=0.2 * UP) for g in icons], lag_ratio=0.25), run_time=2.5)
        self.say("So astronomers rarely see planets directly. There are four main methods: watch the star wobble (radial "
                 "velocity), watch it dim (transits), block the starlight and image the planet, or let a passing star "
                 "act as a gravitational lens. One section each.")
