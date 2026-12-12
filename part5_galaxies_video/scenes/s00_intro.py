from common import *


class S00_Intro(LessonScene):
    def construct(self):
        sky = bg(starfield(200))
        self.add(sky)
        title = T("Galaxies, Dark Matter", size=64, weight=BOLD)
        title2 = T("and Active Galactic Nuclei", size=44, color="#cfd6e4")
        sub = T("PHYS 320 · Part 5: a visual walkthrough of the course notes", size=24, color=SOFT)
        g = VGroup(title, title2, sub).arrange(DOWN, buff=0.3).shift(UP * 0.4)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(title2, shift=0.2 * UP), FadeIn(sub), run_time=1.0)
        self.wait(2)
        self.play(g.animate.scale(0.55).to_edge(UP, buff=0.35), run_time=1.0)

        # ---------- zooming out: star -> galaxy -> cluster ----------------
        sun = glow_star(0.25, temp_color(5800)).move_to([-4.6, 0.5, 0])
        mw = spiral_galaxy(R=1.1, pitch=13, bar=0.3, seed=2).move_to([-0.2, 0.5, 0])
        cl = VGroup()
        rng = np.random.default_rng(4)
        for _ in range(26):
            r = abs(rng.normal(0, 0.55))
            th = rng.uniform(0, 2 * PI)
            if rng.random() < 0.6:
                gal = elliptical_galaxy(rng.uniform(0.07, 0.16), rng.uniform(0.5, 1), layers=6)
            else:
                gal = spiral_galaxy(R=rng.uniform(0.1, 0.17), pitch=15, n_knots=8, seed=int(rng.integers(99))).rotate(rng.uniform(0, PI))
                gal.stretch(rng.uniform(0.4, 1), 1)
            cl.add(gal.move_to([4.4 + r * np.cos(th), 0.5 + 0.8 * r * np.sin(th), 0]))
        labs = VGroup(T("a star", size=22).next_to(sun, DOWN, buff=0.6).set_y(-1.1),
                      T("a galaxy: 10⁷ – 10¹² stars", size=22).next_to(mw, DOWN, buff=0.3).set_y(-1.1),
                      T("a cluster: 100s – 1000s\nof galaxies", size=22, line_spacing=0.8).move_to([4.4, -1.3, 0]))
        sizes = VGroup(T("~10¹¹ cm", size=18, color=SOFT).next_to(labs[0], DOWN, buff=0.15),
                       T("~30 kpc ≈ 10²³ cm", size=18, color=SOFT).next_to(labs[1], DOWN, buff=0.15),
                       T("a few Mpc ≈ 10²⁵ cm", size=18, color=SOFT).next_to(labs[2], DOWN, buff=0.15))
        arrows = VGroup(Arrow([-3.9, 0.5, 0], [-1.6, 0.5, 0], color=GREY_B, stroke_width=3),
                        Arrow([1.2, 0.5, 0], [3.2, 0.5, 0], color=GREY_B, stroke_width=3))
        az = VGroup(T("×10¹²", size=18, color=ACCENT).next_to(arrows[0], UP, buff=0.08),
                    T("×100", size=18, color=ACCENT).next_to(arrows[1], UP, buff=0.08))
        self.play(FadeIn(sun, scale=0.5), FadeIn(labs[0]), FadeIn(sizes[0]))
        self.say("Parts 1–4 were about single stars. Part 5 zooms out by a factor of a trillion, "
                 "to the systems that stars live in.", wait=0)
        self.play(GrowArrow(arrows[0]), FadeIn(az[0]), FadeIn(mw, scale=0.3), FadeIn(labs[1]), FadeIn(sizes[1]), run_time=2)
        self.play(GrowArrow(arrows[1]), FadeIn(az[1]), LaggedStart(*[FadeIn(c, scale=0.3) for c in cl], lag_ratio=0.05),
                  FadeIn(labs[2]), FadeIn(sizes[2]), run_time=2.5)
        self.catch_up()
        self.say("Galaxies are made of stars, so all of our stellar tools still work. But a new surprise appears at "
                 "these scales: most of the mass is invisible.")
        self.say("And in the centre of almost every galaxy sits a black hole of millions to billions of solar masses, "
                 "which can outshine the whole galaxy when it is fed.")
        self.play(FadeOut(VGroup(sun, mw, cl, labs, sizes, arrows, az, g)), run_time=0.8)

        # ---------- roadmap ---------------------------------------------
        items = ["1  Galaxies as collections of stars",
                 "2  Structure of the Milky Way   (the Sun's orbit · star counts)",
                 "3  Rotation curves and the mass of a galaxy   (dark matter · MoND · escape speed)",
                 "4  The central black hole Sgr A*",
                 "5  Galaxy demographics   (Hubble tuning fork · Tully–Fisher)",
                 "6  Active galactic nuclei and quasars   (size · mass · accretion)",
                 "7  Groups and clusters of galaxies   (virial mass)",
                 "8  Gravitational lensing by galaxies   (Einstein rings)"]
        rm = VGroup(*[T(s, size=23) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        rm.move_to(UP * 0.25)
        for r in rm:
            r[0].set_color(ACCENT)
        note = T("(numbers match the sections of your notes)", size=20, color=SOFT).next_to(rm, UP, buff=0.3)
        self.play(FadeIn(note))
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in rm], lag_ratio=0.12), run_time=2.5)
        self.say("Key results are boxed in red, like the red equations in your notes, and carry the same numbers (1)–(9).")
        tag = extra_tag(18).next_to(rm, DOWN, buff=0.3)
        self.play(FadeIn(tag))
        self.say("Anything beyond the notes (history, extra numbers, extra checks) carries this green tag.")
        self.say("Pause whenever a derivation is on screen and try to redo it yourself.")
        self.end_scene()
