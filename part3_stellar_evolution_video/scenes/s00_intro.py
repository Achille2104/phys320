from common import *


class S00_Intro(LessonScene):
    def construct(self):
        sky = starfield(180)
        self.add(sky)
        title = T("Stellar Evolution", size=68, weight=BOLD)
        title2 = T("and Stellar Remnants", size=44, color="#cfd6e4")
        sub = T("PHYS 320 · Part 3 — a visual walkthrough of the course notes", size=24, color=SOFT)
        g = VGroup(title, title2, sub).arrange(DOWN, buff=0.3).shift(UP * 0.4)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(title2, shift=0.2 * UP), FadeIn(sub), run_time=1.0)
        self.wait(2)
        self.play(g.animate.scale(0.55).to_edge(UP, buff=0.35), run_time=1.0)

        # ---------- the big picture: three life paths --------------------
        x0 = -5.6
        start = glow_star(0.32, temp_color(6000)).move_to([x0, 0.3, 0])
        start_lab = T("main-sequence\nstar", size=20, color=SOFT).next_to(start, DOWN, buff=0.35)
        rows_y = [1.75, 0.3, -1.15]
        mass_lbl = ["M ≲ 8 M☉", "8 – 20 M☉", "M ≳ 20 M☉"]
        paths = [
            [("red giant", glow_star(0.42, temp_color(3600))), ("planetary nebula", icon_pn(0.38)),
             ("white dwarf", icon_wd(0.12))],
            [("red supergiant", glow_star(0.5, temp_color(3400))), ("supernova", icon_sn(0.4)),
             ("neutron star", icon_ns(0.07, 0.6))],
            [("red supergiant", glow_star(0.5, temp_color(3400))), ("supernova", icon_sn(0.4)),
             ("black hole", icon_bh(0.22))],
        ]
        self.play(FadeIn(start, scale=0.5), FadeIn(start_lab))
        self.say("Every star spends most of its life on the main sequence, fusing hydrogen into helium "
                 "in its core. What happens next depends almost entirely on one number: its MASS.", wait=0)
        allrow = VGroup()
        for y, ml, path in zip(rows_y, mass_lbl, paths):
            xs = [-2.6, 0.6, 3.6]
            row = VGroup()
            arr0 = Arrow(start.get_center() + RIGHT * 0.45, [xs[0] - 0.75, y, 0], buff=0.05,
                         stroke_width=3, color=GREY_B, max_tip_length_to_length_ratio=0.08)
            mtxt = T(ml, size=19, color=ACCENT).next_to(arr0.get_end(), LEFT, buff=0.08).shift(UP * 0.28 + LEFT*0.1)
            row.add(arr0, mtxt)
            prev = None
            for x, (name, icon) in zip(xs, path):
                icon.move_to([x, y, 0])
                lab = T(name, size=18, color=SOFT).next_to(icon, DOWN, buff=0.12).set_y(y - 0.62)
                if prev is not None:
                    row.add(Arrow([prev + 0.75, y, 0], [x - 0.75, y, 0], buff=0, stroke_width=3,
                                  color=GREY_B, max_tip_length_to_length_ratio=0.12))
                row.add(icon, lab)
                prev = x
            allrow.add(row)
        for row in allrow:
            self.play(LaggedStart(*[FadeIn(m, shift=0.1 * RIGHT) for m in row], lag_ratio=0.15),
                      run_time=2.0)
        self.catch_up()
        self.say("Mass sets the star's radius, luminosity, surface temperature, how long it lives, how it "
                 "evolves after the main sequence, and which remnant it leaves behind.")
        self.say("Low- and intermediate-mass stars end as white dwarfs. Massive stars explode as supernovae "
                 "and leave neutron stars or black holes. This video follows the notes section by section.")
        self.play(FadeOut(VGroup(allrow, start, start_lab)), run_time=0.8)

        # ---------- roadmap ---------------------------------------------
        items = ["1  The main sequence & the role of mass   (1.1 star clusters & ages)",
                 "2  Post-main-sequence evolution   (low mass · massive stars: the onion)",
                 "3  White dwarfs   (degeneracy · mass–radius · Chandrasekhar limit)",
                 "4  Core collapse, supernovae & neutron stars",
                 "5  Pulsars   (spin-down · magnetic field · characteristic age)",
                 "6  Black holes", "7  Accreting compact objects",
                 "8  Summary: stellar endpoints"]
        rm = VGroup(*[T(s, size=24) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        rm.move_to(DOWN * 0.15)
        for r in rm:
            r[0].set_color(ACCENT)
        note = T("(numbers match the sections of your notes)", size=20, color=SOFT).next_to(rm, UP, buff=0.3)
        self.play(FadeIn(note))
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in rm], lag_ratio=0.12), run_time=2.5)
        self.say("Tip: key results are boxed in red, exactly like the red equations in your notes. "
                 "Pause whenever a derivation is on screen and try to reproduce it yourself.")
        self.end_scene()
