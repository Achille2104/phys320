from common import *

SPIRAL_TYPES = {  # pitch angle (deg), bulge fraction of R, gas/young-star richness
    "a": (7, 0.30, 0.45),
    "b": (13, 0.20, 0.85),
    "c": (22, 0.12, 1.3),
}


def irregular(R=0.6, seed=8, n=60):
    rng = np.random.default_rng(seed)
    g = VGroup()
    for _ in range(5):
        c = rng.normal(0, R * 0.35, 2)
        g.add(Circle(radius=rng.uniform(0.2, 0.45) * R, stroke_width=0, fill_color="#bcd7ff", fill_opacity=0.12).move_to([*c, 0]))
    for _ in range(n):
        c = rng.normal(0, R * 0.38, 2) * np.array([1.3, 0.8])
        g.add(Dot([*c, 0], radius=rng.uniform(0.01, 0.03), color="#cfe0ff").set_opacity(rng.uniform(0.4, 1)))
    return g


def e_class(q):
    return int(round(10 * (1 - q)))


class S05_Demographics(LessonScene):
    def construct(self):
        self.section(5, "Galaxy demographics", "lecture Nov. 17 (“see Hubble tuning fork”) · Maoz §7.2")
        self.tuning_fork()
        self.ellipticals()
        self.spirals()
        self.scaling()
        self.end_scene()

    # ------------------------------------------------------------------
    def tuning_fork(self):
        h = T("The Hubble tuning fork", size=30, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        y0 = 0.15
        es = VGroup()
        for k, n in enumerate([0, 3, 5, 7]):
            q = 1 - n / 10
            g = VGroup(elliptical_galaxy(0.42, q, layers=12), T(f"E{n}", size=20, color=SOFT))
            g[1].next_to(g[0], DOWN, buff=0.12).set_y(y0 - 0.65)
            g.move_to([-6.0 + 1.15 * k, y0, 0], coor_mask=[1, 0, 0])
            es.add(g)
        s0 = VGroup(VGroup(*[Ellipse(width=1.0 * f, height=0.32 * f, stroke_width=0, fill_color="#ffd9a0", fill_opacity=0.16)
                             for f in (1, 0.8, 0.6, 0.4)]), glow_star(0.06, "#ffe2a8", glow=2.4))
        s0 = VGroup(s0, T("S0", size=20, color=SOFT).move_to(DOWN * 0.65)).move_to([-1.0, y0, 0], coor_mask=[1, 0, 0])
        sp, sb = VGroup(), VGroup()
        for k, t in enumerate("abc"):
            pitch, bul, gas = SPIRAL_TYPES[t]
            g1 = spiral_galaxy(R=0.55, pitch=pitch, bulge=bul, gas=gas, n_knots=60, seed=k + 1)
            g2 = spiral_galaxy(R=0.55, pitch=pitch, bulge=bul * 0.8, bar=0.42, gas=gas, n_knots=60, seed=k + 7)
            sp.add(VGroup(g1, T(f"S{t}", size=20, color=SOFT).next_to(g1, DOWN, buff=0.05)).move_to([1.0 + 1.85 * k, 1.7, 0]))
            sb.add(VGroup(g2, T(f"SB{t}", size=20, color=SOFT).next_to(g2, DOWN, buff=0.05)).move_to([1.0 + 1.85 * k, -1.35, 0]))
        fork = VGroup(Line([-6.4, y0 - 1.0, 0], [-1.4, y0 - 1.0, 0], color=GREY_D, stroke_width=6),
                      Line([-1.4, y0 - 1.0, 0], [0.2, 1.0, 0], color=GREY_D, stroke_width=6),
                      Line([-1.4, y0 - 1.0, 0], [0.2, -2.05, 0], color=GREY_D, stroke_width=6),
                      Line([0.2, 1.0, 0], [6.5, 1.0, 0], color=GREY_D, stroke_width=6),
                      Line([0.2, -2.05, 0], [6.5, -2.05, 0], color=GREY_D, stroke_width=6)).set_opacity(0.5)
        self.play(Create(fork), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(e, shift=0.2 * UP) for e in es], lag_ratio=0.2))
        self.say("Hubble's classification arranges galaxies by their appearance. On the handle: ellipticals, E0 (round) to "
                 "E7 (most flattened).", wait=0)
        self.play(FadeIn(s0))
        self.play(LaggedStart(*[FadeIn(s) for s in sp], lag_ratio=0.25), run_time=1.5)
        self.play(LaggedStart(*[FadeIn(s) for s in sb], lag_ratio=0.25), run_time=1.5)
        self.catch_up()
        self.say("At the fork: lenticulars, S0. Then two prongs: normal spirals Sa → Sc and barred spirals SBa → SBc. From "
                 "a to c the bulge shrinks and the arms open up and get richer in gas and young stars.")
        irr = VGroup(irregular(0.55), T("Irr", size=20, color=SOFT).move_to(DOWN * 0.7)).move_to([-5.9, -1.75, 0])
        irl = T("irregular (e.g. the Magellanic Clouds)", size=17, color=SOFT).next_to(irr, RIGHT, buff=0.2)
        self.play(FadeIn(irr), FadeIn(irl))
        warn = T("a classification, NOT an evolutionary sequence", size=22, color=KEY).move_to([-3.6, 2.35, 0])
        self.play(FadeIn(warn))
        self.say("And the irregulars, with no regular structure. Careful: the fork is only a classification. Galaxies "
                 "do not evolve along it from left to right.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def ellipticals(self):
        h = T("Ellipticals:  En with n = 10 (1 − b/a)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        q = ValueTracker(1.0)
        C = np.array([-3.5, 0.55, 0])
        gal = always_redraw(lambda: elliptical_galaxy(1.7, q.get_value(), layers=16).move_to(C))
        lab = always_redraw(lambda: VGroup(T(f"b/a = {q.get_value():.2f}", size=26),
                                          T(f"E{e_class(q.get_value())}", size=44, weight=BOLD, color=ACCENT)
                                          ).arrange(DOWN, buff=0.15).move_to(C + DOWN * 2.15 + RIGHT * 0.0))
        ab = always_redraw(lambda: VGroup(
            DoubleArrow(C + LEFT * 1.7, C + RIGHT * 1.7, buff=0, color=SOFT, stroke_width=2, tip_length=0.15),
            DoubleArrow(C + DOWN * 1.7 * q.get_value(), C + UP * 1.7 * q.get_value(), buff=0, color=SOFT, stroke_width=2, tip_length=0.15)))
        self.add(gal, ab)
        self.play(FadeIn(lab))
        self.add(lab)
        self.say("Ellipticals are classified by how flattened they LOOK: b/a is the apparent axis ratio. The light profile "
                 "drawn here is the real one for ellipticals, de Vaucouleurs' law I ∝ exp(−7.67 (R/R_e)^¼).", wait=0)
        self.play(q.animate.set_value(0.3), run_time=5)
        self.catch_up()
        props = bullet_list(["smooth, red: old stars", "little gas or dust, little star formation",
                             "supported by RANDOM stellar motions", "  (velocity dispersion σ), not rotation",
                             "from dwarfs to the most massive galaxies,", "  often in the centres of clusters"], size=21, buff=0.16)
        props.move_to([3.3, 0.6, 0])
        self.play(FadeIn(props, lag_ratio=0.2), run_time=2)
        self.say("Their stars are old and red, there is little cold gas, so few new stars form. They hold their shape with "
                 "random orbits, measured by the velocity dispersion σ, like the bees in a swarm.")
        self.clear_stage(keep=[h])
        # the class is apparent: an oblate spheroid seen from different angles
        self.play(FadeOut(h))
        h2 = T("…but the class is only the APPARENT shape", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        qi = 0.3
        inc = ValueTracker(90 * DEGREES)
        C = np.array([-3.4, 0.2, 0])
        qa = lambda: np.sqrt(qi ** 2 * np.sin(inc.get_value()) ** 2 + np.cos(inc.get_value()) ** 2)
        gal = always_redraw(lambda: elliptical_galaxy(1.6, qa(), layers=16).move_to(C))
        # a small 3-D icon showing the viewing direction
        eye = always_redraw(lambda: VGroup(
            Ellipse(width=1.2, height=1.2 * qi, color=GREY_B, stroke_width=2).move_to([3.9, 0.9, 0]),
            Arrow([3.9, 0.9, 0] + 1.5 * np.array([np.sin(inc.get_value()), np.cos(inc.get_value()), 0]),
                  [3.9, 0.9, 0] + 0.4 * np.array([np.sin(inc.get_value()), np.cos(inc.get_value()), 0]),
                  buff=0, color=ACCENT, stroke_width=3),
            T("true shape (side view)\n+ our line of sight", size=16, color=SOFT, line_spacing=0.8).move_to([3.9, -0.6, 0])))
        rd = always_redraw(lambda: T(f"viewing angle {inc.get_value() / DEGREES:.0f}°  →  b/a = {qa():.2f}  →  E{e_class(qa())}",
                                     size=24, color=ACCENT).move_to([0, -1.95, 0]))
        form = M(r"\Big(\frac{b}{a}\Big)_{\rm app}^2=q^2\sin^2 i+\cos^2 i", size=32).move_to([3.9, 2.45, 0])
        self.add(gal, eye, rd)
        self.play(FadeIn(form))
        self.say("Take one galaxy, a flattened spheroid with true axis ratio q = 0.3 (an E7 seen edge-on), and turn it. "
                 "Seen down its short axis it looks perfectly round: an E0.", wait=0)
        self.play(inc.animate.set_value(0), run_time=6)
        self.play(inc.animate.set_value(55 * DEGREES), run_time=3)
        self.catch_up()
        self.say("So an E0 might be truly round, or a flat galaxy seen face-on. Classification describes what we see, not "
                 "what the galaxy is.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def spirals(self):
        h = T("Spirals: Sa → Sb → Sc", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        p = ValueTracker(0.0)   # 0 = Sa, 1 = Sb, 2 = Sc

        def params():
            x = p.get_value()
            keys = np.array([0, 1, 2])
            pitch = np.interp(x, keys, [7, 13, 22])
            bul = np.interp(x, keys, [0.30, 0.20, 0.12])
            gas = np.interp(x, keys, [0.45, 0.85, 1.3])
            return pitch, bul, gas

        C = np.array([-3.3, 0.25, 0])
        gal = always_redraw(lambda: spiral_galaxy(R=2.1, pitch=params()[0], bulge=params()[1], gas=params()[2], seed=3,
                                                  n_knots=110).move_to(C))
        rd = always_redraw(lambda: VGroup(
            T("S" + "abc"[int(round(p.get_value()))], size=44, weight=BOLD, color=ACCENT),
            T(f"pitch angle of the arms ≈ {params()[0]:.0f}°", size=21),
            T(f"bulge radius ≈ {params()[1] * 100:.0f} % of the disk", size=21),
            T(f"gas & young stars: {'low' if params()[2] < 0.7 else ('medium' if params()[2] < 1.1 else 'high')}", size=21),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([3.4, 1.1, 0]))
        self.add(gal, rd)
        self.say("A spiral is a rotating disk with spiral arms of young blue stars, gas and dust, plus a central bulge of "
                 "older stars. The arms here are logarithmic spirals, r ∝ e^(θ tan φ), with pitch angle φ.", wait=0)
        self.play(p.animate.set_value(2), run_time=7)
        self.catch_up()
        self.say("From Sa to Sc the bulge gets smaller and the arms more open and gas-rich. The arms are blue because "
                 "they are where new, massive, short-lived stars are forming (the colour clock of Section 1).")
        s0 = VGroup(T("S0 (lenticular): disk + bulge, no spiral arms, little gas", size=21),
                    T("barred spirals SBa–SBc: same sequence, with a central bar", size=21),
                    VGroup(extra_tag(13), T("the Milky Way is a barred spiral, roughly SBbc", size=17, color=SOFT)).arrange(RIGHT, buff=0.15)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).to_edge(RIGHT, buff=0.3).set_y(-1.3)
        self.play(FadeIn(s0, lag_ratio=0.2))
        self.play(p.animate.set_value(1), run_time=2)
        self.catch_up()
        self.say("Lenticulars (S0) have a disk and a bulge but no arms and little gas: halfway between E and S.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def scaling(self):
        h = T("Scaling relations", size=30, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        tf = VGroup(T("Tully–Fisher (spirals):", size=26), M(r"L\propto v_c^4", size=44, color=ACCENT)).arrange(RIGHT, buff=0.3)
        fj = VGroup(T("Faber–Jackson (ellipticals):", size=26), M(r"L\propto \sigma^4", size=44, color=ACCENT)).arrange(RIGHT, buff=0.3)
        VGroup(tf, fj).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, 2.0, 0])
        self.play(FadeIn(tf))
        self.play(FadeIn(fj))
        self.say("Two famous empirical laws: brighter galaxies spin faster (spirals) or have faster random motions "
                 "(ellipticals), with luminosity rising as the 4th power of the speed.")
        steps = VGroup(
            M(r"\text{constant } M/L:\quad M\propto L", size=32),
            M(r"\text{constant surface brightness } L/r^2:\quad L\propto r^2", size=32),
            M(r"v_c^2=\frac{GM}{r}\ \propto\ \frac{L}{L^{1/2}}=L^{1/2}\quad\Rightarrow\quad L\propto v_c^4", size=36, color=ACCENT),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to([-2.6, -0.45, 0])
        rough = T("a rough “derivation” (Maoz Problem 8.1)", size=18, color=SOFT).next_to(steps, UP, buff=0.2, aligned_edge=LEFT)
        self.play(FadeIn(rough), Write(steps[0]))
        self.say("Why the 4th power? A rough argument. Suppose all spirals have the same mass-to-light ratio, so M ∝ L...")
        self.play(Write(steps[1]))
        self.say("... and the same surface brightness (light per unit area), so L ∝ r²: bigger galaxies are brighter "
                 "because they have more area.")
        self.play(Write(steps[2]))
        self.say("Then v² = GM/r ∝ L / L^½ = L^½, and squaring again, L ∝ v⁴. Double the rotation speed and the galaxy "
                 "is 16 times more luminous.")
        self.clear_stage(keep=[h])
        # live: grow a toy galaxy, its point moves along the slope-4 line
        s = ValueTracker(1.0)        # size in units of a reference galaxy
        C = np.array([-4.2, 0.0, 0])
        gal = always_redraw(lambda: spiral_galaxy(R=0.55 * s.get_value(), pitch=13, n_knots=int(30 * s.get_value() ** 2),
                                                  seed=2).move_to(C))
        pl = Plot((0, 0.75), (0, 3.0), width=4.6, height=3.6,
                  xticks=[(0, "1"), (np.log10(2), "2"), (np.log10(4), "4")],
                  yticks=[(0, "1"), (1, "10"), (2, "100"), (3, "1000")],
                  xlabel="v_c (relative)", ylabel="L (relative)", label_size=18).move_to([2.7, 0.0, 0])
        line = pl.plot(lambda x: 4 * x, x_range=(0, 0.75), color=ACCENT, stroke_width=3)
        sl = M(r"\text{slope }4", size=28, color=ACCENT).move_to(pl.c2p(0.3, 2.2))

        def pt():
            L = s.get_value() ** 2
            v = np.sqrt(L / s.get_value())       # v^2 ∝ M/r with M ∝ L ∝ r^2
            return pl.c2p(np.log10(v), np.log10(L))

        dot = always_redraw(lambda: Dot(pt(), radius=0.09, color=WHITE))
        rd = always_redraw(lambda: T(f"r × {s.get_value():.1f}   L × {s.get_value() ** 2:.1f}   v_c × {np.sqrt(s.get_value()):.2f}",
                                     size=21).move_to([-3.6, -2.05, 0]))
        tag = T("toy galaxies obeying the two assumptions", size=16, color=SOFT).move_to([-4.0, 2.75, 0])
        self.add(gal)
        self.play(Create(pl), Create(line), FadeIn(sl), FadeIn(tag))
        self.add(dot, rd)
        self.say("Grow a toy galaxy obeying both assumptions. Its radius goes up, L ∝ r², v_c ∝ r^½, and the point "
                 "slides along a line of slope 4 in log L vs log v.", wait=0)
        self.play(s.animate.set_value(4.0), run_time=6)
        self.catch_up()
        self.clear_stage(keep=[h])
        # why it matters: distance indicator
        chain = VGroup(T("measure v_c\n(Doppler: no\ndistance needed)", size=20, line_spacing=0.85),
                       T("Tully–Fisher\n→ L", size=20, line_spacing=0.85, color=ACCENT),
                       T("measure\nthe flux f", size=20, line_spacing=0.85),
                       M(r"d=\sqrt{\frac{L}{4\pi f}}", size=36, color=KEY)).arrange(RIGHT, buff=0.9).move_to(UP * 1.2)
        arrs = VGroup(*[Arrow(chain[i].get_right(), chain[i + 1].get_left(), buff=0.12, color=GREY_B, stroke_width=3)
                        for i in range(3)])
        for i, c in enumerate(chain):
            self.play(FadeIn(c, shift=0.2 * RIGHT), *( [GrowArrow(arrs[i - 1])] if i else []), run_time=0.8)
        self.say("Why it matters: the speed is measured from Doppler shifts, independent of distance. The relation gives "
                 "L, the flux gives the distance. Both laws are distance indicators (Part 6).")
        ml = VGroup(T("Mass-to-light ratio  M/L  (in solar units M☉/L☉)", size=24, weight=BOLD),
                    T("stars alone give M/L of order 1;  on large scales M/L ≫ 1  →  dark matter again", size=22, color=ACCENT),
                    VGroup(extra_tag(13), T("typical: stellar populations 1–5 · whole galaxies with halos 10–100 · clusters ~100–300",
                                            size=17, color=SOFT)).arrange(RIGHT, buff=0.15)
                    ).arrange(DOWN, buff=0.22).move_to(DOWN * 0.9)
        self.play(FadeIn(ml, lag_ratio=0.2))
        self.say("Finally, M/L: mass (from dynamics) divided by light. A population of stars like the Sun's neighbours has "
                 "M/L ~ 1. Galaxies and clusters have M/L ≫ 1: most of their mass emits no light.", extra=1)
