from common import *


class S12_Summary(LessonScene):
    def construct(self):
        self.section(None, "Summary of Part 4")

        # ---------------- the story in one line --------------------------
        steps = [("cold, dense gas", MOLEC), ("Jeans collapse", "#b9a8ff"), ("fragments → cluster", "#ffcf8b"),
                 ("stars (IMF)", ACCENT), ("H II regions", IONIZED), ("disks → planets", PLANET)]
        row = VGroup()
        for name, col in steps:
            row.add(T(name, size=21, color=col, weight=BOLD))
        for i, r in enumerate(row):
            r.move_to([-4.2 + 4.2 * (i % 3), 1.3 if i < 3 else -0.35, 0])
        arrows = VGroup(*[Arrow(row[i].get_right(), row[i + 1].get_left(), buff=0.15, stroke_width=3, color=GREY_B,
                                max_tip_length_to_length_ratio=0.2) for i in (0, 1, 3, 4)])
        arrows.add(Arrow(row[2].get_bottom() + DOWN * 0.05, row[3].get_top() + UP * 0.05, buff=0.1,
                         stroke_width=3, color=GREY_B, max_tip_length_to_length_ratio=0.04))
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in row], lag_ratio=0.2), Create(arrows), run_time=3)
        sub = T("…and four ways to find the planets: Doppler wobble, transits, direct imaging, microlensing",
                size=21, color=SOFT).move_to([0, -1.6, 0])
        self.play(FadeIn(sub))
        self.say("Part 4 in one line. Cold, dense gas becomes Jeans-unstable, collapses and fragments into clusters of "
                 "stars with a universal mass distribution. Hot stars carve out H II regions; disks around young stars "
                 "make planets, and we have four ways to find them.", extra=1)
        self.clear_stage()

        # ---------------- methods table (synthesis of sections 6-9) --------
        h = T("The four detection methods side by side", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        tag = extra_tag(text="a synthesis of §6–9 (not a table in the notes)", size=13).next_to(h, DOWN, buff=0.12)
        self.play(FadeIn(h), FadeIn(tag))
        head = ["Method", "Measures", "Favours", "Main limitation"]
        rows = [["§6 Radial velocity", "m_p sin i, P   (eq. 7)", "massive, close-in planets", "only a minimum mass"],
                ["§7 Transits", "R_p, P, i ≈ 90°   (eq. 8)", "big, close-in planets", "P_tr ≈ R*/a is small"],
                ["§8 Direct imaging", "the planet's own light (eq. 10)", "young hot giants, wide orbits", "contrast ~10⁻⁹ in reflection"],
                ["§9 Microlensing", "a planet's spike in A(t) (eq. 12)", "planets at a few AU, faint hosts", "one-off, never repeats"]]
        xs = [-6.8, -4.1, -0.6, 2.95]
        tab = VGroup()
        for i, r in enumerate([head] + rows):
            cells = VGroup(*[T(c, size=16 if i == 0 else 17, color=SOFT if i == 0 else (ACCENT if j == 0 else WHITE),
                               weight=BOLD if (j == 0 and i) else NORMAL) for j, c in enumerate(r)])
            for c, x in zip(cells, xs):
                c.move_to([x, 1.6 - 0.66 * i, 0], aligned_edge=LEFT)
            tab.add(cells)
        rule = Line([-6.9, 1.27, 0], [6.9, 1.27, 0], color=GREY_B, stroke_width=1.5)
        self.play(FadeIn(tab[0]), Create(rule))
        for r in tab[1:]:
            self.play(FadeIn(r, shift=0.15 * UP), run_time=0.6)
        combo = T("Transit + RV together → true mass, radius and bulk density (eq. 9)", size=20, color="#7fdbca")
        combo.move_to([0, -1.75, 0])
        self.play(FadeIn(combo))
        self.say("Each method sees a different slice of the planet population, and they are strongest in combination: "
                 "transits plus radial velocities give the bulk density, the first clue to what a planet is made of.",
                 extra=1)
        self.clear_stage()

        # ---------------- key equations recap -----------------------------
        hh = T("Key results (red in your notes)", size=28, weight=BOLD, color=KEY).to_edge(UP, buff=0.65)
        eqs = [
            (r"M_J=\frac{3kT}{G\bar m}r,\ \ r_J=\frac{GM\bar m}{3kT}", "(1) Jeans mass & length"),
            (r"M_J=\left(\frac{3kT}{G\bar m}\right)^{3/2}\left(\frac{3}{4\pi\rho}\right)^{1/2}", "(2) ∝ T^(3/2) ρ^(−1/2)"),
            (r"\frac{dN}{dM}=\xi_0\left(\frac{M}{M_\odot}\right)^{-2.35}", "(3) Salpeter IMF"),
            (r"\frac{L}{M}=\frac{\alpha-2}{\beta+1-\alpha}\frac{m_2^{\beta+1-\alpha}-m_1^{\beta+1-\alpha}}{m_1^{2-\alpha}-m_2^{2-\alpha}}",
             "(4) L/M of a population"),
            (r"r_S=\left(\frac{3Q_*}{4\pi x^2n_{\rm H}^2\alpha}\right)^{1/3}", "(5) Strömgren radius"),
            (r"v_{\rm if}=\frac{Q_*}{4\pi r^2n}", "(6) ionization front"),
            (r"K=\left(\frac{2\pi G}{P}\right)^{1/3}\frac{m_p\sin i}{M_*^{2/3}}", "(7) RV semi-amplitude"),
            (r"\frac{\Delta F}{F}=\frac{R_p^2}{R_*^2},\ \mathcal P\approx\frac{R_*}{a},\ t_T\approx\frac{P}{\pi}\frac{R_*}{a}", "(8) transits"),
            (r"\bar\rho_p=\frac{m_p}{\frac43\pi R_p^3}", "(9) bulk density"),
            (r"\frac{L_p}{L_*}=\frac{A}{4}\left(\frac{R_p}{a}\right)^2,\ \theta=\frac ad", "(10) direct imaging"),
            (r"\theta_E=\left(\frac{4GM}{c^2}\frac{D_{LS}}{D_LD_S}\right)^{1/2}", "(11) Einstein radius"),
            (r"A=\frac{u^2+2}{u\sqrt{u^2+4}}", "(12) magnification"),
            (r"T_{\rm eq}=\left[\frac{L_*(1-A)}{16\pi\sigma a^2}\right]^{1/4}", "(13) equilibrium temperature"),
            (r"a_{\rm HZ}=\left[\frac{L_*(1-A)}{16\pi\sigma T^4}\right]^{1/2}\propto L_*^{1/2}", "(14) habitable zone"),
        ]
        cells = VGroup()
        for tex, lab in eqs:
            e = M(tex, size=28, color=KEY)
            if e.width > 3.15:
                e.scale_to_fit_width(3.15)
            if e.height > 0.7:
                e.scale_to_fit_height(0.7)
            l = T(lab, size=15, color=SOFT)
            cells.add(VGroup(e, l).arrange(DOWN, buff=0.08))
        cells.arrange_in_grid(rows=4, cols=4, buff=(0.25, 0.16)).move_to(UP * 0.3)
        self.play(FadeIn(hh))
        self.play(LaggedStart(*[FadeIn(c, shift=0.15 * UP) for c in cells], lag_ratio=0.12), run_time=5)
        self.say("And the fourteen key results, numbered as in your notes. Pause here: for each one, can you say where it "
                 "comes from, and what each factor does? If yes, you've got Part 4.", extra=4)
        self.clear_stage()
        fin = VGroup(T("Gravity builds the stars.", size=44, weight=BOLD),
                     T("Their light — and its tiny wobbles, dips and flickers — reveals their planets.", size=24,
                       color=SOFT)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(fin, shift=0.2 * UP))
        self.wait(3)
        self.play(FadeOut(VGroup(fin, self.header)))
        self.wait(0.5)
