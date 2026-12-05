from common import *


def cloud_blob(center, rx, ry, color, n=26, seed=1, opacity=0.10):
    """Soft, irregular gas cloud made of overlapping translucent ellipses."""
    rng = np.random.default_rng(seed)
    g = VGroup()
    for _ in range(n):
        dx, dy = rng.normal(0, rx * 0.35), rng.normal(0, ry * 0.35)
        e = Ellipse(width=rng.uniform(0.5, 1.0) * rx * 1.6, height=rng.uniform(0.5, 1.0) * ry * 1.6,
                    stroke_width=0, fill_color=color, fill_opacity=opacity)
        e.rotate(rng.uniform(0, PI)).move_to(np.array(center) + [dx, dy, 0])
        g.add(e)
    return g


class S00_Intro(LessonScene):
    def construct(self):
        sky = starfield(180)
        self.add(sky)
        title = T("Star Formation, the ISM", size=62, weight=BOLD)
        title2 = T("and Exoplanets", size=46, color="#cfd6e4")
        sub = T("PHYS 320 · Part 4 — a visual walkthrough of the course notes", size=24, color=SOFT)
        g = VGroup(title, title2, sub).arrange(DOWN, buff=0.3).shift(UP * 0.4)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(title2, shift=0.2 * UP), FadeIn(sub), run_time=1.0)
        self.wait(2)
        self.play(g.animate.scale(0.55).to_edge(UP, buff=0.35), run_time=1.0)

        # ---------- the story of Part 4 as a cycle --------------------------
        pos = {"cloud": np.array([-5.0, 0.4, 0]), "star": np.array([-1.7, 0.4, 0]),
               "hii": np.array([1.7, 0.4, 0]), "planets": np.array([5.0, 0.4, 0])}
        cloud = cloud_blob(pos["cloud"], 1.1, 0.8, MOLEC, seed=2, opacity=0.18)
        cores = VGroup(*[Dot(pos["cloud"] + d, radius=0.05, color="#ffb36b")
                         for d in ([-0.3, 0.2, 0], [0.25, -0.15, 0], [0.1, 0.35, 0])])
        lab_c = T("cold molecular cloud\n10–20 K", size=18, color=SOFT, line_spacing=0.8)
        # protostar with disk and jets
        disk = Ellipse(width=1.5, height=0.28, stroke_width=0, fill_color="#ffb36b", fill_opacity=0.55)
        jets = VGroup(*[Polygon(ORIGIN, [0.12 * s, 1.0 * s2, 0], [-0.12 * s, 1.0 * s2, 0], stroke_width=0,
                                fill_color="#9fd3ff", fill_opacity=0.5) for s, s2 in ((1, 1), (1, -1))])
        proto = VGroup(jets, disk, glow_star(0.13, temp_color(4000))).move_to(pos["star"])
        lab_s = T("protostar + disk\n+ jets", size=18, color=SOFT, line_spacing=0.8)
        # H II region
        hii = VGroup(Circle(radius=0.95, stroke_width=0, fill_color=IONIZED, fill_opacity=0.25),
                     Circle(radius=0.95, stroke_color=IONIZED, stroke_width=2),
                     glow_star(0.12, temp_color(35000))).move_to(pos["hii"])
        lab_h = T("hot star ionizes its\nsurroundings (H II)", size=18, color=SOFT, line_spacing=0.8)
        # planetary system
        orb = VGroup(*[Circle(radius=r, stroke_color=GREY_B, stroke_width=1, stroke_opacity=0.6)
                       for r in (0.35, 0.6, 0.9)])
        pl = VGroup(*[Dot(radius=0.05 + 0.02 * i, color=c).move_to(pos["planets"] + r * np.array([np.cos(a), np.sin(a), 0]))
                      for i, (r, a, c) in enumerate([(0.35, 0.5, "#c0a080"), (0.6, 2.4, PLANET), (0.9, 4.3, "#e0b070")])])
        sysm = VGroup(orb.move_to(pos["planets"]), glow_star(0.12, temp_color(5800)).move_to(pos["planets"]), pl)
        lab_p = T("planets — can we\ndetect them?", size=18, color=SOFT, line_spacing=0.8)
        items = [(VGroup(cloud, cores), lab_c), (proto, lab_s), (hii, lab_h), (sysm, lab_p)]
        for obj, lab in items:
            lab.next_to(obj, DOWN, buff=0.35).set_y(-0.9)
        arrows = VGroup(*[Arrow(pos[a] + RIGHT * 1.05, pos[b] + LEFT * 1.05, buff=0, stroke_width=3, color=GREY_B,
                                max_tip_length_to_length_ratio=0.12)
                          for a, b in (("cloud", "star"), ("star", "hii"), ("hii", "planets"))])
        self.play(FadeIn(items[0][0], scale=0.8), FadeIn(items[0][1]))
        self.say("Part 3 followed stars from the main sequence to their death. Part 4 goes back to the beginning: "
                 "where do stars come from? It starts in cold, dense clouds of gas.", wait=0)
        for k in range(1, 4):
            self.play(GrowArrow(arrows[k - 1]), FadeIn(items[k][0], scale=0.8), FadeIn(items[k][1]), run_time=1.1)
        self.catch_up()
        self.say("Gravity wins against pressure and the cloud collapses into stars (§1). The stars are born with a "
                 "universal spread of masses (§2). The hot ones light up their surroundings (§3–4).")
        self.say("And the leftovers of star formation become planets. The second half of Part 4 asks how we find "
                 "planets around other stars (§5–9), and which of them could hold liquid water (§10).")
        back = CurvedArrow(pos["planets"] + DOWN * 1.85, pos["cloud"] + DOWN * 1.85, angle=-0.25, color=SOFT,
                           stroke_width=2)
        back_l = T("dying stars return enriched gas to the interstellar medium (Part 3)", size=17, color=SOFT)
        back_l.next_to(back, DOWN, buff=0.08)
        self.play(Create(back), FadeIn(back_l))
        self.say("It is a cycle: supernovae and planetary nebulae return gas, enriched with heavy elements, to the "
                 "interstellar medium, and the next generation of stars forms from it.")
        self.play(FadeOut(VGroup(*[o for o, _ in items], *[l for _, l in items], arrows, back, back_l)), run_time=0.8)

        # ---------- roadmap ---------------------------------------------
        rows = ["1  Gravitational instability & the Jeans criterion   (collapse, fragmentation, birth)",
                "2  The initial mass function (IMF)   (mass, light, L/M of a population)",
                "3  H II regions & the Strömgren sphere",
                "4  Components of the interstellar medium",
                "5  Exoplanets: why detection is hard",
                "6  Radial velocity        7  Transits",
                "8  Direct imaging          9  Gravitational microlensing",
                "10  Equilibrium temperature & the habitable zone"]
        rm = VGroup(*[T(s, size=23) for s in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        rm.move_to(DOWN * 0.2)
        for r, s in zip(rm, rows):
            n = 2 if s.startswith("10") else 1
            r[:n].set_color(ACCENT)
        for r, s in zip(rm[5:7], rows[5:7]):          # second section number on the line
            j = s.replace(" ", "").index("7" if "7" in s else "9")
            r[j].set_color(ACCENT)
        note = T("(numbers match the sections of your notes)", size=20, color=SOFT).next_to(rm, UP, buff=0.3)
        self.play(FadeIn(note))
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in rm], lag_ratio=0.12), run_time=2.5)
        self.say("Key results are boxed in red, like the red equations in your notes, with the same equation numbers. "
                 "Anything I add beyond the notes is tagged EXTRA CONTEXT in yellow.")
        tag = extra_tag(text="EXTRA CONTEXT (not in the notes)").next_to(rm, DOWN, buff=0.35)
        self.play(FadeIn(tag))
        self.say("Pause whenever a derivation is on screen and try to reproduce it yourself.")
        self.end_scene()
