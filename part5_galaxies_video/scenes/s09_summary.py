from common import *


class S09_Summary(LessonScene):
    def construct(self):
        self.section("Σ", "Summary: weighing galaxies and dark matter")

        # ---------------- recap: one idea, many scales (not a table from the notes) -------------
        h = T("One idea, every scale: motion → mass", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        tag = T("RECAP (built from Sections 3–8; the notes have no summary table)", size=15, color=SOFT).next_to(h, DOWN, buff=0.1)
        self.play(FadeIn(h), FadeIn(tag))
        nl = NumberLine(x_range=[6, 15, 1], length=12, include_numbers=False, color=GREY_B).move_to([0, -1.0, 0])
        lab = VGroup(*[M(r"10^{" + str(k) + "}" + (r"\,M_\odot" if k == 6 else ""), size=24, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.12) for k in range(6, 16)])
        self.play(Create(nl), FadeIn(lab))
        m_lens = (300 * KMS) ** 2 * KPC / G_N / MSUN_CGS
        items = [
            (np.log10(4e6), "Sgr A*", "S2's Kepler orbit  §4", ACCENT),
            (8.5, "quasar black hole", "Eddington limit  §6", "#ff9f43"),
            (np.log10(m_lens), "galaxy inside R_E", "Einstein ring  §8", "#9fd3ff"),
            (np.log10(1.1e11), "Milky Way < R₀", "rotation curve  §3", STAR_COL),
            (np.log10(2.2e11), "Milky Way halo", "escape speed  §3", DM_COL),
            (14.0, "rich cluster", "virial theorem  §7", KEY),
        ]
        g = VGroup()
        for k, (x, name, how, col) in enumerate(items):
            p = nl.n2p(x)
            hgt = [0.5, 1.1, 1.7, 2.3, 2.9, 0.5][k]
            ln = Line(p, p + UP * hgt, color=col, stroke_width=3)
            t = VGroup(T(name, size=19, color=col, weight=BOLD), T(how, size=15, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
            t.next_to(ln.get_top(), RIGHT, buff=0.08).shift(DOWN * 0.12)
            if k in (2, 3):     # labels to the left, so the taller lines next to them don't cross them
                t.next_to(ln.get_top(), LEFT, buff=0.08).shift(DOWN * 0.12)
                for m in t:
                    m.align_to(t, RIGHT)
            if t.get_right()[0] > 6.9:
                t.next_to(ln.get_top(), LEFT, buff=0.08).shift(DOWN * 0.12)
            g.add(VGroup(ln, Dot(p, radius=0.06, color=col), t))
        for gg in g:
            self.play(FadeIn(gg, shift=0.2 * UP), run_time=0.7)
        self.say("Every mass in Part 5 came from the same move: measure a speed (or a deflection) and a size, and let "
                 "gravity tell you the mass, from 4 million M☉ to 10¹⁴ M☉.", extra=1)
        lum = VGroup(T("…and where we can compare with the light: the mass is always LARGER.", size=20, color=ACCENT),
                     T("rotation curves (§3) · cluster dynamics + X-ray gas (§7) · lensing (§8)  →  dark matter",
                       size=18, color=DM_COL)).arrange(DOWN, buff=0.1).move_to([0, -2.15, 0])
        self.play(FadeIn(lum))
        self.say("And wherever we can compare dynamical mass with luminous mass, the dynamics win: that is the case for "
                 "dark matter.", extra=1)
        self.clear_stage()

        # ---------------- key equations ------------------------------------------------
        h = T("Key results (red in your notes)", size=28, weight=BOLD, color=KEY).to_edge(UP, buff=0.7)
        eqs = [
            (r"N(>f)=\tfrac43\pi r^3n\propto f^{-3/2}", "(1) star counts, uniform space"),
            (r"M(<r)=\frac{r\,v_{\rm rot}^2}{G}", "(2) mass from rotation"),
            (r"\rho=\frac{v_c^2}{4\pi Gr^2}\propto r^{-2}", "(3) flat curve: isothermal halo"),
            (r"v_{\rm esc}^2=2v_c^2\Big(1+\ln\frac{R}{r}\Big)", "(4) escape speed, flat curve"),
            (r"R\lesssim c\,\Delta t", "(5) AGN size from variability"),
            (r"M\geq\frac{L}{1.3\times10^{38}\,{\rm erg\,s^{-1}}}\,M_\odot", "(6) Eddington: minimum mass"),
            (r"L=\eta\dot Mc^2,\ \ \dot M=\frac{L}{\eta c^2}", "(7) accretion power"),
            (r"M_{\rm vir}\sim\frac{\sigma_v^2R}{G}", "(8) virial mass of a cluster"),
            (r"\theta_E=\alpha\frac{D_{LS}}{D_S}=2\Big(\frac{v_c}{c}\Big)^2", "(9) Einstein radius"),
        ]
        cells = VGroup()
        for tex, l in eqs:
            e = M(tex, size=32, color=KEY)
            if e.width > 4.0:
                e.scale_to_fit_width(4.0)
            cells.add(VGroup(e, T(l, size=17, color=SOFT)).arrange(DOWN, buff=0.1))
        cells.arrange_in_grid(rows=3, cols=3, buff=(0.45, 0.45)).move_to(DOWN * 0.1)
        self.play(FadeIn(h))
        self.play(LaggedStart(*[FadeIn(c, shift=0.15 * UP) for c in cells], lag_ratio=0.15), run_time=4)
        self.say("The nine key results, numbered as in the notes. Pause here: for each one, can you say where it comes from "
                 "and which measurement it turns into a size or a mass? If yes, you've got Part 5.", extra=3)
        self.clear_stage()
        fin = VGroup(T("Weigh it by how things move.", size=46, weight=BOLD),
                     T("Galaxies and clusters weigh far more than they shine.", size=26, color=SOFT)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(fin, shift=0.2 * UP))
        self.wait(3)
        self.play(FadeOut(VGroup(fin, self.header)))
        self.wait(0.5)
