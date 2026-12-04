from common import *


class S11_Summary(LessonScene):
    def construct(self):
        self.section(8, "Summary: stellar endpoints")

        # ---------------- mass ladder --------------------------------------
        nl = NumberLine(x_range=[-2, np.log10(200), 1], length=12, include_numbers=False, color=GREY_B).move_to([0, -0.6, 0])
        ticks = VGroup(*[T(t, size=18, color=SOFT).next_to(nl.n2p(np.log10(v)), DOWN, buff=0.12)
                         for v, t in [(0.01, "0.01"), (0.08, "0.08"), (1, "1"), (8, "8"), (20, "20"), (200, "200")]])
        tl = T("initial (ZAMS) mass  M☉", size=18, color=SOFT).next_to(nl, DOWN, buff=0.5)
        regions = [(0.01, 0.08, "#6d4c41", "brown dwarf", "no H ignition", None),
                   (0.08, 8, "#eef3ff", "white dwarf", "electron degeneracy", icon_wd(0.13)),
                   (8, 20, "#9fd3ff", "neutron star", "neutron degeneracy", icon_ns(0.07, 0.55)),
                   (20, 200, KEY, "black hole", "nothing can hold it", icon_bh(0.25))]
        self.play(Create(nl), FadeIn(ticks), FadeIn(tl))
        groups = VGroup()
        for lo, hi, col, name, sup, icon in regions:
            a, b = nl.n2p(np.log10(lo)), nl.n2p(np.log10(hi))
            band = Rectangle(width=b[0] - a[0], height=0.22, stroke_width=0, fill_color=col, fill_opacity=0.75)
            band.move_to((a + b) / 2)
            mid = (a + b) / 2
            band_mid = mid.copy()
            if name == "neutron star":
                mid = mid + LEFT * 0.45
            if name == "black hole":
                mid = mid + RIGHT * 0.5
            g = VGroup(band)
            if icon is None:
                icon = Circle(radius=0.12, fill_color="#6d4c41", fill_opacity=1, stroke_width=0)
            icon.move_to(mid + UP * 1.6)
            g.add(icon, T(name, size=22, weight=BOLD).next_to(mid + UP * 0.95, UP, buff=0).set_y(0.65 + 0.0),
                  T(sup, size=17, color=SOFT).move_to(mid + UP * 0.32))
            g[2].move_to(mid + UP * 0.75)
            groups.add(g)
        for g in groups:
            self.play(FadeIn(g, shift=0.2 * UP), run_time=0.9)
        self.say("Everything in one line. Below 0.08 M☉ hydrogen never ignites (brown dwarfs). Up to ~8 M☉: a white dwarf. "
                 "8–20 M☉: a neutron star. Above ~20 M☉: a black hole. (The boundaries are approximate.)", extra=1)
        self.clear_stage()

        # ---------------- endpoint table ---------------------------------
        head = ["Object", "Mass (M☉)", "Radius", "Supported by", "Progenitor (M☉)"]
        rows = [["MS star", "0.08 – 200", "10¹⁰ – 10¹² cm", "thermal gas pressure", "—"],
                ["White dwarf", "< 1.4", "6 × 10⁸ cm", "electron degeneracy", "< 8"],
                ["Neutron star", "1.4 – 3", "10⁶ cm", "neutron degeneracy", "8 – 20"],
                ["Black hole", "> 3 (up to > 10⁹)", "3 km (M/M☉)", "nothing", "> 20"]]
        xs = [-6.5, -4.3, -1.8, 0.9, 4.6]
        tab = VGroup()
        for i, r in enumerate([head] + rows):
            cells = VGroup(*[T(c, size=19 if i == 0 else 21, color=SOFT if i == 0 else (ACCENT if j == 0 else WHITE),
                               weight=BOLD if j == 0 and i else NORMAL) for j, c in enumerate(r)])
            for c, x in zip(cells, xs):
                c.move_to([x, 1.9 - 0.75 * i, 0], aligned_edge=LEFT)
            tab.add(cells)
        rule = Line([-6.6, 1.55, 0], [6.8, 1.55, 0], color=GREY_B, stroke_width=1.5)
        self.play(FadeIn(tab[0]), Create(rule))
        for r in tab[1:]:
            self.play(FadeIn(r, shift=0.15 * UP), run_time=0.6)
        self.say("The summary table from the notes. Notice the pattern down the 'supported by' column: thermal pressure, "
                 "then electron degeneracy, then neutron degeneracy, then... nothing.")
        self.clear_stage()

        # ---------------- key equations recap -----------------------------
        h = T("Key results (red in your notes)", size=28, weight=BOLD, color=KEY).to_edge(UP, buff=0.7)
        eqs = [
            (r"\tau_{\rm MS}\approx10^{10}\,{\rm yr}\,(M/M_\odot)^{-2.5}", "(1) MS lifetime"),
            (r"3\,{}^4{\rm He}\to{}^{12}{\rm C}+\gamma", "(2) triple-alpha"),
            (r"P_e=\frac{(3\pi^2)^{2/3}\hbar^2}{5m_e}n_e^{5/3}", "(3) degeneracy pressure"),
            (r"R\propto M^{-1/3}", "(4) WD mass–radius"),
            (r"M_{\rm Ch}\approx1.4\,M_\odot", "(5) Chandrasekhar"),
            (r"E\sim GM_{\rm NS}^2/R_{\rm NS}\approx5\times10^{53}\,{\rm erg}", "(6) supernova energy"),
            (r"\dot E_{\rm rot}=-4\pi^2I\dot P/P^3", "(7) spin-down power"),
            (r"B\geq3.2\times10^{19}(P\dot P)^{1/2}\,{\rm G}", "(8) pulsar field"),
            (r"\tau=P/2\dot P", "(9) characteristic age"),
            (r"r_s=2GM/c^2\approx3\,{\rm km}\,(M/M_\odot)", "(10) Schwarzschild radius"),
            (r"\alpha=4GM/(c^2b)=2r_s/b", "(11) light bending"),
            (r"L_{\rm acc}=\eta\dot Mc^2,\ \eta=r_s/2R", "(12) accretion"),
        ]
        cells = VGroup()
        for tex, lab in eqs:
            e = M(tex, size=33, color=KEY)
            if e.width > 4.1:
                e.scale_to_fit_width(4.1)
            l = T(lab, size=17, color=SOFT)
            cells.add(VGroup(e, l).arrange(DOWN, buff=0.1))
        cells.arrange_in_grid(rows=4, cols=3, buff=(0.35, 0.38)).move_to(DOWN * 0.1)
        self.play(FadeIn(h))
        self.play(LaggedStart(*[FadeIn(c, shift=0.15 * UP) for c in cells], lag_ratio=0.15), run_time=4)
        self.say("And the twelve key results, in the order of the notes. Pause here: for each one, can you say where it "
                 "comes from and what physics it encodes? If yes, you've got Part 3.", extra=3)
        self.clear_stage()
        fin = VGroup(T("Mass decides the fate.", size=46, weight=BOLD),
                     T("Gravity always wins — unless quantum mechanics holds it off.", size=26, color=SOFT)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(fin, shift=0.2 * UP))
        self.wait(3)
        self.play(FadeOut(VGroup(fin, self.header)))
        self.wait(0.5)
