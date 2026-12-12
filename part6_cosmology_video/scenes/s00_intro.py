from common import *


class S00_Intro(LessonScene):
    def construct(self):
        sky = bg(starfield(220, seed=6))
        self.add(sky)
        title = T("Cosmology", size=72, weight=BOLD)
        title2 = T("the Universe as a whole", size=40, color="#cfd6e4")
        sub = T("PHYS 320 · Part 6: a visual walkthrough of the course notes", size=24, color=SOFT)
        g = VGroup(title, title2, sub).arrange(DOWN, buff=0.3).shift(UP * 0.4)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(title2, shift=0.2 * UP), FadeIn(sub), run_time=1.0)
        self.wait(2)
        self.play(g.animate.scale(0.55).to_edge(UP, buff=0.35), run_time=1.0)

        # ---------- the scale ladder of the course: star -> galaxy -> cluster -> Universe ----------
        xs = [-5.0, -1.8, 1.6, 4.9]
        sun = glow_star(0.22, temp_color(5800)).move_to([xs[0], 0.6, 0])
        mw = spiral_galaxy(R=0.85, pitch=13, bar=0.3, seed=2).move_to([xs[1], 0.6, 0])
        cl = VGroup()
        rng = np.random.default_rng(4)
        for _ in range(22):
            r = abs(rng.normal(0, 0.45))
            th = rng.uniform(0, TAU)
            cl.add(galaxy_dot(rng.uniform(0.05, 0.11), seed=int(rng.integers(999)))
                   .move_to([xs[2] + r * np.cos(th), 0.6 + 0.8 * r * np.sin(th), 0]))
        web = VGroup()
        for k in range(160):
            # a crude "cosmic web": points concentrated along random filaments
            a, b = rng.uniform(-1.1, 1.1, 2), rng.uniform(-1.1, 1.1, 2)
            s = rng.random()
            p = a + s * (b - a) + rng.normal(0, 0.05, 2)
            if np.hypot(*p) < 1.15:
                web.add(Dot([xs[3] + p[0], 0.6 + p[1], 0], radius=0.018, color="#cfd6e4").set_opacity(0.7))
        circ = Circle(radius=1.2, color=CMB_COL, stroke_width=2).move_to([xs[3], 0.6, 0])
        labs = VGroup(T("star", size=22), T("galaxy", size=22), T("cluster", size=22),
                      T("observable Universe", size=22, color=CMB_COL))
        for l, x in zip(labs, xs):
            l.move_to([x, -1.1, 0])
        sizes = VGroup(*[T(s, size=17, color=SOFT) for s in ("Parts 1–4", "Part 5", "Part 5", "Part 6: ~10⁴ Mpc")])
        for s, l in zip(sizes, labs):
            s.next_to(l, DOWN, buff=0.12)
        self.play(FadeIn(sun, scale=0.5), FadeIn(labs[0]), FadeIn(sizes[0]))
        self.say("We have zoomed out all term: from single stars, to galaxies, to clusters of galaxies.", wait=0)
        self.play(FadeIn(mw, scale=0.3), FadeIn(labs[1]), FadeIn(sizes[1]), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(c, scale=0.3) for c in cl], lag_ratio=0.05), FadeIn(labs[2]), FadeIn(sizes[2]),
                  run_time=1.6)
        self.catch_up()
        self.play(Create(circ), LaggedStart(*[FadeIn(d) for d in web], lag_ratio=0.005), FadeIn(labs[3]),
                  FadeIn(sizes[3]), run_time=2.2)
        self.say("Part 6 takes the last step: the Universe as a single physical system. How old is it? How big? "
                 "What is it made of, and how does it change with time?")
        self.say("Remarkably, a handful of equations, mostly ones you already know (Newton's gravity, energy conservation, "
                 "thermodynamics, blackbodies), answer all of these.")
        self.play(FadeOut(VGroup(sun, mw, cl, web, circ, labs, sizes, g)), run_time=0.8)

        # ---------- roadmap ---------------------------------------------
        items = ["1  Olbers' paradox   (why is the night sky dark?)",
                 "2  Extragalactic distances: the distance ladder",
                 "3  Hubble's law and the expanding Universe",
                 "4  Relativity and spacetime geometry   (metrics · GR · the FLRW metric)",
                 "5  The Friedmann equations   (critical density · fluid · acceleration · solutions)",
                 "6  Cosmological redshift   (lookback · horizon)",
                 "7  The cosmic microwave background   (and Big Bang nucleosynthesis)"]
        rm = VGroup(*[T(s, size=23) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        rm.move_to(UP * 0.25)
        for r in rm:
            r[0].set_color(ACCENT)
        note = T("(numbers match the sections of your notes)", size=20, color=SOFT).next_to(rm, UP, buff=0.3)
        self.play(FadeIn(note))
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in rm], lag_ratio=0.12), run_time=2.5)
        self.say("Key results are boxed in red, like the red equations in your notes, and carry the same numbers (1)–(14).")
        tag = extra_tag(18).next_to(rm, DOWN, buff=0.3)
        self.play(FadeIn(tag))
        self.say("Anything beyond the notes (history, modern values, extra checks) carries this green tag. "
                 "Every curve you will see is computed from the actual equations.")
        self.say("Pause whenever a derivation is on screen and try to redo it yourself.")
        self.end_scene()
