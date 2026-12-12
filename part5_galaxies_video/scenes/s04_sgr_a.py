from common import *

D_CM = 8.3 * KPC
ARC = 1 / 2.06e5                 # radians per arcsec (as in the notes)
A_S2, E_S2, P_S2 = 0.125, 0.884, 16.05     # S2: semi-major axis (arcsec), eccentricity, period (yr)  [extra context]


def M_kepler(a_arcsec, P_yr):
    R = a_arcsec * ARC * D_CM
    return 4 * np.pi ** 2 * R ** 3 / (G_N * (P_yr * YR) ** 2)


class S04_SgrA(LessonScene):
    def construct(self):
        self.section(4, "The central black hole Sgr A*", "lecture Nov. 17 · Maoz §7.1")

        # ---------------- zoom into the centre ----------------------------
        gal = spiral_galaxy(R=2.2, pitch=13, bar=0.25, seed=5, n_knots=110).shift(UP * 0.45)
        self.play(FadeIn(gal, scale=0.8))
        box = Square(0.4, color=ACCENT, stroke_width=2).shift(UP * 0.45)
        lab = VGroup(T("Galactic centre, 8.3 kpc away", size=20, color=SOFT),
                     VGroup(extra_tag(13), T("visual extinction A_V ≈ 30 mag", size=16, color=SOFT)).arrange(RIGHT, buff=0.15)
                     ).arrange(DOWN, buff=0.1).move_to([0, -2.1, 0])
        self.play(Create(box), FadeIn(lab))
        self.say("We cannot see the Galactic centre in visible light because of the dust in the disk, but infrared light "
                 "gets through. Zoom in by a factor of a million...")
        self.play(gal.animate.scale(40).set_opacity(0), box.animate.scale(20).set_opacity(0), FadeOut(lab), run_time=2.5)
        self.remove(gal, box)

        # ---------------- S2's orbit ----------------------------------------
        C = np.array([0.9, 0.55, 0])
        s = 2.35 / A_S2                       # screen units per arcsec
        tt = ValueTracker(0)
        sky = bg(starfield(90, seed=21, opacity=0.4))
        self.add(sky)
        bh = VGroup(Dot(C, radius=0.05, color=WHITE), Cross(scale_factor=0.09, stroke_width=3, stroke_color=ACCENT).move_to(C))
        bhl = T("Sgr A*", size=20, color=ACCENT).next_to(C, DOWN, buff=0.15)
        ts = np.linspace(0, P_S2, 400)
        xy = np.array([kepler_xy(t, P_S2, A_S2, E_S2) for t in ts])
        orbit = VMobject(stroke_color=GREY_B, stroke_width=1.5).set_points_smoothly([C + s * np.array([x, y, 0]) for x, y in xy])
        orbit = DashedVMobject(orbit, num_dashes=90)
        self.play(FadeIn(bh), FadeIn(bhl))
        star = always_redraw(lambda: glow_star(0.07, "#bcd7ff", glow=2.2).move_to(
            C + s * np.array([*kepler_xy(tt.get_value(), P_S2, A_S2, E_S2), 0])))
        trail = always_redraw(lambda: VMobject(stroke_color="#bcd7ff", stroke_width=3, stroke_opacity=0.8).set_points_smoothly(
            [C + s * np.array([*kepler_xy(t, P_S2, A_S2, E_S2), 0]) for t in np.linspace(max(0, tt.get_value() - 2.5), tt.get_value() + 1e-3, 40)]))

        def vnow():
            x, y = kepler_xy(tt.get_value(), P_S2, A_S2, E_S2)
            r = np.hypot(x, y) * ARC * D_CM
            a = A_S2 * ARC * D_CM
            GM = 4 * np.pi ** 2 * a ** 3 / (P_S2 * YR) ** 2
            return np.sqrt(GM * (2 / r - 1 / a)) / 1e5, r / AU

        rd = always_redraw(lambda: VGroup(
            T(f"t = {tt.get_value() % P_S2:5.1f} yr", size=22, color=WHITE),
            T(f"distance = {vnow()[1]:,.0f} AU".replace(",", " "), size=20),
            T(f"speed = {vnow()[0]:,.0f} km/s".replace(",", " "), size=20, color=ACCENT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([5.0, 2.2, 0]))
        sb = VGroup(Line(ORIGIN, RIGHT * s * 0.1, color=WHITE, stroke_width=3),
                    T("0.1″ = 830 AU", size=17)).arrange(DOWN, buff=0.08).move_to([-5.6, -1.9, 0])
        self.add(trail, star, rd)
        self.play(Create(orbit), FadeIn(sb), run_time=1.5)
        self.say("This is the star S2, followed through complete orbits since the 1990s. Its orbit, computed here from "
                 "Kepler's laws, is a long thin ellipse with Sgr A* at one focus.", wait=0)
        self.play(tt.animate.set_value(P_S2 * 0.85), run_time=10, rate_func=linear)
        self.catch_up()
        ext = VGroup(extra_tag(14), T("S2: a = 0.125″, e = 0.88, P = 16.0 yr; orbit drawn face-on\n"
                                      "(on the sky it is also tilted). Pericentre 2018: 120 AU at\n"
                                      "7 700 km/s, 2.5 % of the speed of light.", size=16, color=SOFT, line_spacing=0.8)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.08).to_edge(RIGHT, buff=0.3).set_y(-1.2)
        self.play(FadeIn(ext))
        self.say("Watch the pericentre passage: the star whips around in a few months at thousands of km/s. "
                 "That speed at such a small distance already demands an enormous central mass.", wait=0)
        self.play(tt.animate.set_value(P_S2 * 1.1), run_time=8, rate_func=linear)
        self.catch_up()
        # yearly positions
        yr = VGroup(*[Dot(C + s * np.array([*kepler_xy(k, P_S2, A_S2, E_S2), 0]), radius=0.045, color=ACCENT) for k in range(16)])
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in yr], lag_ratio=0.1), run_time=2.5)
        yl = T("positions 1 yr apart", size=18, color=ACCENT).move_to(C + np.array([-2.6, 1.55, 0]))
        self.play(FadeIn(yl))
        self.say("Mark its position once a year: crowded at the far end, where the star crawls, and widely spaced near Sgr A*. "
                 "That is Kepler's second law (equal areas in equal times).")
        self.clear_stage()

        # ---------------- the notes' calculation ----------------------------
        rows = VGroup(
            M(r"R=0.1''\times\frac{1}{2.06\times10^5}\times8.3\times3.08\times10^{21}\,{\rm cm}=1.2\times10^{16}\,{\rm cm}\ (\approx800\,{\rm AU})", size=32),
            M(r"P=16.2\ {\rm yr}=5.1\times10^{8}\,{\rm s}\quad\Rightarrow\quad v=\frac{2\pi R}{P}\approx1.5\times10^{8}\,{\rm cm/s}\ (1500\ {\rm km/s})", size=32),
            M(r"M=\frac{4\pi^2R^3}{GP^2}=\frac{4\pi^2(1.2\times10^{16})^3}{6.67\times10^{-8}\,(5.1\times10^{8})^2}=3.9\times10^{39}\ {\rm g}\approx2\times10^{6}\,M_\odot", size=32, color=ACCENT),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(UP * 1.95)
        self.play(Write(rows[0]), run_time=2)
        self.say("The notes' example: a star with angular semi-major axis 0.1″. An arcsecond is 1/206 265 of a radian, so "
                 "at 8.3 kpc that's 1.2 × 10¹⁶ cm, about 800 AU.")
        self.play(Write(rows[1]), run_time=2)
        self.say("With a period of 16.2 years its average speed is 2πR/P ≈ 1500 km/s, five times faster than the Sun "
                 "orbits the Galaxy.")
        self.play(Write(rows[2]), run_time=2.5)
        self.say("Kepler's third law then gives 3.9 × 10³⁹ g, about two million solar masses, within a region the size "
                 "of a few solar systems.")
        # slider: M ∝ a^3
        a = ValueTracker(0.1)
        pl = Plot((0.06, 0.15), (0, 7), width=5.2, height=2.0, xticks=[(0.08, "0.08″"), (0.1, "0.10″"), (0.125, "0.125″"), (0.15, "0.15″")],
                  yticks=[(0, "0"), (2, "2"), (4, "4"), (6, "6")], xlabel="semi-major axis a (P = 16.2 yr)",
                  ylabel="M (10⁶ M☉)", label_size=16).move_to([-2.4, -1.15, 0])
        cur = pl.plot(lambda x: M_kepler(x, 16.2) / MSUN_CGS / 1e6, color=WHITE, stroke_width=3)
        knob = always_redraw(lambda: Dot(pl.c2p(a.get_value(), M_kepler(a.get_value(), 16.2) / MSUN_CGS / 1e6), radius=0.08, color=ACCENT))
        val = always_redraw(lambda: T(f"a = {a.get_value():.3f}″  →  M = {M_kepler(a.get_value(), 16.2) / MSUN_CGS / 1e6:.1f} × 10⁶ M☉",
                                      size=22, color=ACCENT).move_to([3.6, -0.3, 0]))
        cube = M(r"M\propto\frac{a^3D^3}{P^2}", size=36).move_to([3.6, -1.45, 0])
        self.play(Create(pl), Create(cur), FadeIn(knob), FadeIn(val), FadeIn(cube))
        self.say("The mass depends on the CUBE of the size: M ∝ a³D³/P². Slide a from 0.1″ to S2's actual 0.125″...", wait=0)
        self.play(a.animate.set_value(0.125), run_time=3)
        self.catch_up()
        res = M(r"M_{\rm Sgr\,A^*}\approx4\times10^{6}\,M_\odot", size=44, color=KEY)
        res.move_to([3.6, -2.0, 0]).shift(UP * 0.0)
        self.play(FadeOut(cube), Write(res.move_to([3.6, -1.45, 0])))
        self.play(Create(key_box(res)))
        self.say("... and the mass doubles to 4 × 10⁶ M☉. That's why the size and distance must be measured precisely: "
                 "a 10% error in D is a 30% error in M.")
        self.clear_stage()

        # ---------------- how compact? ---------------------------------------
        h = T("How compact is it?  (log scale)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        rs_cm = 2 * G_N * 4e6 * MSUN_CGS / C_CGS ** 2
        items = [(1037 * AU, "S2's orbit (semi-major axis)", "#bcd7ff"),
                 (120 * AU, "S2's closest approach", ACCENT),
                 (30 * AU, "Neptune's orbit", "#7fd1b9"),
                 (1 * AU, "Earth's orbit", "#4ea8ff"),
                 (rs_cm, "Schwarzschild radius r_s = 2GM/c²", KEY)]
        nl = NumberLine(x_range=[11, 17, 1], length=11, include_numbers=False, color=GREY_B).move_to(DOWN * 1.2)
        nlab = VGroup(*[M(r"10^{" + str(k) + r"}\,{\rm cm}", size=22, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.12) for k in range(11, 18)])
        self.play(Create(nl), FadeIn(nlab))
        g = VGroup()
        for k, (r, name, col) in enumerate(items):
            x = nl.n2p(np.log10(r))
            ln = Line(x, x + UP * (0.5 + 0.55 * k), color=col, stroke_width=3)
            t = T(name, size=18, color=col).next_to(ln.get_top(), RIGHT, buff=0.08).shift(UP * 0.02)
            if t.get_right()[0] > 6.9:
                t.shift(LEFT * (t.get_right()[0] - 6.9))
            if t.get_left()[0] < -6.9:
                t.shift(RIGHT * (-6.9 - t.get_left()[0]))
            g.add(VGroup(ln, Dot(x, radius=0.06, color=col), t))
        for gg in g:
            self.play(FadeIn(gg, shift=0.2 * UP), run_time=0.8)
        self.say(f"Four million solar masses lie inside S2's 120 AU pericentre. For that mass, r_s = 2GM/c² ≈ "
                 f"{rs_cm:.1e} cm ≈ 0.08 AU, about 17 solar radii (Part 3).".replace("e+12", " × 10¹²"))
        self.say("No cluster of stars or dark remnants could be packed that tightly and survive. Only a black hole can be "
                 "this compact. This work won the 2020 Nobel Prize in Physics.")
        self.clear_stage()

        # ---------------- the shadow (EHT, 2022) -----------------------------
        Cc = np.array([-3.0, 0.4, 0])
        rsu = 0.55
        ring = VGroup(*[Annulus(inner_radius=rsu * 2.6 + 0.04 * k, outer_radius=rsu * 2.6 + 0.04 * (k + 1), stroke_width=0,
                                fill_color="#ff9f43", fill_opacity=0.5 * np.exp(-k / 3)).move_to(Cc) for k in range(12)])
        ring2 = VGroup(*[Annulus(inner_radius=rsu * 2.6 - 0.04 * (k + 1), outer_radius=rsu * 2.6 - 0.04 * k, stroke_width=0,
                                 fill_color="#ff9f43", fill_opacity=0.35 * np.exp(-k / 2)).move_to(Cc) for k in range(6)])
        hor = Circle(radius=rsu, fill_color=BLACK, fill_opacity=1, stroke_color=KEY, stroke_width=2).move_to(Cc)
        self.play(FadeIn(ring), FadeIn(ring2), run_time=1.5)
        self.play(Create(hor))
        l1 = T("event horizon r_s (invisible)", size=18, color=KEY).next_to(Cc + DOWN * rsu, DOWN, buff=0.05).shift(DOWN * 0.2)
        l1.move_to(Cc + DOWN * 0.33)
        l2 = T("bright ring around the shadow, radius √27 GM/c² ≈ 2.6 r_s", size=18, color="#ffb36b").next_to(ring, DOWN, buff=0.2)
        txt = VGroup(extra_tag(15),
                     T("2022: the Event Horizon Telescope\nimaged the shadow of Sgr A*.", size=22, line_spacing=0.85),
                     T("Light rays passing within ~2.6 r_s\nare captured, so the hole casts a\nshadow 2.6 times wider than its horizon.",
                       size=19, color=SOFT, line_spacing=0.85),
                     T("Angular size: 2 × 2.6 r_s / 8.3 kpc ≈ 50 μas,\nlike a doughnut on the Moon seen from Earth.", size=19,
                       color=SOFT, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([3.0, 0.5, 0])
        self.play(FadeIn(l2), FadeIn(txt, lag_ratio=0.2), run_time=2)
        self.say("In 2022 the Event Horizon Telescope imaged it directly: a ring of hot gas around a dark shadow, of exactly "
                 "the size general relativity predicts for 4 × 10⁶ M☉.")
        self.say("Sgr A* is a quiet giant: it swallows almost nothing today. In Section 6 we meet its relatives that are "
                 "being fed and outshine their whole galaxies.", extra=1)
        self.end_scene()
