from common import *

OC = np.array([-3.4, -0.15, 0])
# (label, colour, radius, fuel row text, duration text, typical core T)
STAGES = [
    ("H", EL["H"], 2.55, "H → He", "10⁷ yr", "4 × 10⁷ K"),
    ("He", EL["He"], 1.95, "He → C, O", "10⁶ yr", "2 × 10⁸ K"),
    ("C", EL["C"], 1.45, "C → Ne, Na, Mg", "300 yr", "8 × 10⁸ K"),
    ("O/Ne", EL["O"], 1.0, "Ne, O → Si", "1 yr", "2 × 10⁹ K"),
    ("Si", EL["Si"], 0.62, "Si → Fe", "~days", "3.5 × 10⁹ K"),
    ("Fe", EL["Fe"], 0.3, "Fe: no fusion", "—", ""),
]

BE = [(1, 0.0), (2, 1.112), (3, 2.573), (4, 7.074), (6, 5.332), (7, 5.606), (9, 6.463), (10, 6.475),
      (11, 6.928), (12, 7.680), (14, 7.476), (16, 7.976), (20, 8.032), (24, 8.261), (28, 8.448), (32, 8.493),
      (40, 8.551), (56, 8.790), (62, 8.795), (84, 8.717), (120, 8.504), (138, 8.393), (208, 7.868), (238, 7.570)]


class S04_Massive(LessonScene):
    def construct(self):
        self.section("2.2", "Massive stars (M ≳ 8 M☉): the onion", "lectures Oct. 20, 22 · Maoz §4.1")

        # ---------------- build the onion ----------------------------------
        disks = VGroup()
        for name, col, r, *_ in STAGES:
            disks.add(Circle(radius=r, stroke_color=BLACK, stroke_width=1.5, fill_color=col,
                             fill_opacity=0.92).move_to(OC))
        title = T("20 M☉ star, late in life (not to scale)", size=20, color=SOFT).move_to(OC + UP * 2.95)
        rows = VGroup()
        hdr = VGroup(T("core burning", size=20, color=SOFT), T("duration", size=20, color=SOFT),
                     T("core T", size=20, color=SOFT))
        for i, (name, col, r, fuel, dur, Tc) in enumerate(STAGES[:5]):
            d = Dot(radius=0.09, color=col)
            f = T(fuel, size=22)
            du = T(dur, size=22, color=ACCENT)
            tc = T(Tc, size=20, color=SOFT)
            rows.add(VGroup(VGroup(d, f).arrange(RIGHT, buff=0.15), du, tc))
        grid = VGroup(hdr, *rows)
        for j, (xx, al) in enumerate([(0.9, LEFT), (4.05, LEFT), (5.4, LEFT)]):
            for k, row in enumerate(grid):
                row[j].move_to([xx, 2.3 - 0.55 * k, 0], aligned_edge=al)
        self.play(FadeIn(title), FadeIn(hdr))
        self.play(DrawBorderThenFill(disks[0]))
        self.play(FadeIn(rows[0]))
        self.say("A massive star starts like any other, burning H → He in its core. But its core is hot enough to "
                 "go much further: it ignites successively heavier fuels.")
        for i in range(1, 6):
            core = disks[i]
            self.play(GrowFromCenter(core), run_time=1.3)
            if i < 5:
                self.play(FadeIn(rows[i], shift=0.2 * LEFT))
            if i == 1:
                self.say("Each time a fuel runs out in the core, the core contracts and heats (virial theorem again) "
                         "until the ashes of the previous stage ignite. The old fuel keeps burning in a shell outside.")
            if i == 2:
                rx = VGroup(
                    M(r"{}^{12}{\rm C}+{}^{12}{\rm C}\to{}^{20}{\rm Ne}+{}^4{\rm He},\;\;{}^{23}{\rm Na}+p,\;\;{}^{23}{\rm Mg}+n",
                      size=30),
                    M(r"{}^4{\rm He}+{}^{16}{\rm O}\to{}^{20}{\rm Ne}", size=30),
                    T("then Ne burning, O burning → Si;  Si burning → ⁵⁶Fe", size=20, color=SOFT),
                ).arrange(DOWN, buff=0.18)
                if rx.width > 6.6:
                    rx.scale_to_fit_width(6.6)
                rx.move_to([3.55, -1.5, 0])
                rbg = panel(rx, buff=0.15)
                self.play(FadeIn(rbg), Write(rx[0]), FadeIn(rx[1:]), run_time=1.6)
                self.say("Carbon burning, for example, fuses two ¹²C nuclei into ²⁰Ne + ⁴He, or ²³Na + p, or "
                         "²³Mg + n. Then neon burning, oxygen burning → silicon, and finally silicon → iron.")
        labels = VGroup()
        for i, (name, col, r, *_) in enumerate(STAGES):
            rin = STAGES[i + 1][2] if i < 5 else 0
            rm = (r + rin) / 2 if i < 5 else 0
            ang = 0.55 + 0.0 * i
            p = OC + rm * np.array([np.cos(ang), np.sin(ang), 0]) if i < 5 else OC
            lab = T(name, size=18, weight=BOLD, color=BLACK).move_to(p)
            labels.add(lab)
        self.play(FadeIn(labels))
        self.say("The result is an 'onion-skin' structure: an iron core, wrapped in shells of Si, O/Ne, C, He "
                 "and H — each shell burning the fuel that the layer below has already exhausted.")
        self.clear_stage()

        # ---------------- durations ---------------------------------------
        names = ["H", "He", "C", "O", "Si"]
        durs = [1e7, 1e6, 300, 1, 0.01]
        cols = [EL["H"], EL["He"], EL["C"], EL["O"], EL["Si"]]
        head = T("How long does each core-burning stage last?  (20 M☉ star)", size=26, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(head))
        x0, scale = -4.4, 0.5  # bar length per decade, starting at 10^-3 yr
        bars = VGroup()
        for k, (n_, d, c) in enumerate(zip(names, durs, cols)):
            y = 1.7 - 0.72 * k
            L = (np.log10(d) + 3) * scale
            bar = Rectangle(width=L, height=0.45, stroke_width=0, fill_color=c, fill_opacity=0.9)
            bar.move_to([x0, y, 0], aligned_edge=LEFT)
            nm = T(n_, size=24, weight=BOLD).next_to([x0, y, 0], LEFT, buff=0.25)
            val = T({1e7: "10⁷ yr", 1e6: "10⁶ yr", 300: "300 yr", 1: "1 yr", 0.01: "~days (0.01 yr)"}[d],
                    size=22).next_to(bar, RIGHT, buff=0.15)
            bars.add(VGroup(nm, bar, val))
        axis_lab = T("bar length ∝ log(duration)", size=18, color=SOFT).next_to(bars, DOWN, buff=0.25).align_to(bars, LEFT)
        for b in bars:
            self.play(FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2]), run_time=0.7)
        self.play(FadeIn(axis_lab))
        self.say("The stages get DRAMATICALLY shorter: ten million years of hydrogen, a million of helium, three "
                 "hundred years of carbon, one year of oxygen... and silicon burning is over in days.")
        an = VGroup(T("If H burning lasted 1 day:", size=22, color=ACCENT),
                    T("He  →  2.4 hours", size=22), T("C   →  2.6 seconds", size=22),
                    T("O   →  9 milliseconds", size=22), T("Si  →  0.09 milliseconds", size=22)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([4.6, 0.6, 0])
        self.play(FadeIn(an[0]))
        self.play(LaggedStart(*[FadeIn(a, shift=0.2 * LEFT) for a in an[1:]], lag_ratio=0.4), run_time=2)
        self.say("Scaled to a human day, that's hours, then seconds, then milliseconds. Two reasons: each stage "
                 "releases LESS energy per nucleon, and late stages lose energy rapidly to neutrinos.")
        self.clear_stage()

        # ---------------- binding energy per nucleon ----------------------
        ax0 = Axes(x_range=[0, 2.45, 0.5], y_range=[0, 9.5, 1], x_length=8.2, y_length=4.6, tips=False,
                   axis_config={"stroke_color": GREY_B}, x_axis_config={"include_ticks": False}).move_to([-1.5, 0.25, 0])

        class _LogA:   # x axis = log10(A)
            def c2p(self, a, b):
                return ax0.c2p(np.log10(a), b)

        ax = _LogA()
        xl = T("mass number A  (log scale)", size=20, color=SOFT).next_to(ax0, DOWN, buff=0.45)
        yl = T("binding energy per nucleon (MeV)", size=20, color=SOFT).rotate(PI / 2).next_to(ax0, LEFT, buff=0.45)
        ynums = VGroup(*[T(str(k), size=16, color=SOFT).next_to(ax.c2p(1, k), LEFT, buff=0.1) for k in (0, 2, 4, 6, 8)])
        xnums = VGroup()
        for k in (1, 4, 12, 28, 56, 100, 238):
            xnums.add(Line(ax.c2p(k, 0), ax.c2p(k, 0) + UP * 0.08, color=GREY_B),
                      T(str(k), size=16, color=SOFT).next_to(ax.c2p(k, 0), DOWN, buff=0.1))
        self.play(Create(ax0), FadeIn(xl), FadeIn(yl), FadeIn(ynums), FadeIn(xnums))
        light = VMobject(stroke_color=GREY_B, stroke_width=2).set_points_as_corners([ax.c2p(a, b) for a, b in BE[:10]])
        heavy = VMobject(stroke_color=WHITE, stroke_width=3).set_points_smoothly([ax.c2p(a, b) for a, b in BE[9:]])
        self.play(Create(light), Create(heavy), run_time=2)
        special = {1: ("H", EL["H"]), 4: ("He", EL["He"]), 12: ("C", EL["C"]), 16: ("O", EL["O"]),
                   20: ("Ne", EL["Ne"]), 28: ("Si", EL["Si"]), 56: ("Fe", EL["Fe"]), 238: ("U", GREY_B)}
        dots = VGroup()
        for a, b in BE:
            if a in special:
                n_, c = special[a]
                d = Dot(ax.c2p(a, b), radius=0.07, color=c)
                lab = T(n_, size=18, color=c, weight=BOLD).next_to(d, UP if a not in (1, 12) else (RIGHT if a == 1 else DR), buff=0.08)
                dots.add(VGroup(d, lab))
        self.play(FadeIn(dots, lag_ratio=0.1))
        self.say("Here is the binding energy per nucleon. Fusion releases energy only while it climbs this curve. "
                 "The first step, H → He, is a huge climb: ~7 MeV per nucleon...")
        steps = [(1, 0.0, 4, 7.074, "7.1"), (4, 7.074, 12, 7.68, "0.6"), (12, 7.68, 20, 8.032, "0.35"),
                 (16, 7.976, 28, 8.448, "0.5"), (28, 8.448, 56, 8.79, "0.34")]
        tbl = VGroup(T("MeV released per nucleon:", size=19, color=ACCENT))
        for (a1, b1, a2, b2, v), nm in zip(steps, ["H → He", "He → C", "C → Ne", "O → Si", "Si → Fe"]):
            tbl.add(T(f"{nm}:  {v}", size=19))
        tbl.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([5.0, 1.55, 0])
        self.play(FadeIn(tbl[0]))
        for (a1, b1, a2, b2, v), row in zip(steps, tbl[1:]):
            ar = Arrow(ax.c2p(a1, b1), ax.c2p(a2, b2), buff=0.06, color=ACCENT, stroke_width=3,
                       max_tip_length_to_length_ratio=0.2)
            self.play(GrowArrow(ar), FadeIn(row), run_time=0.7)
        self.say("... but every later step gains only a few tenths of an MeV. The curve flattens towards iron, so "
                 "each fuel stage has less energy to give and burns through faster.")
        peak = Circle(radius=0.22, color=KEY, stroke_width=4).move_to(ax.c2p(56, 8.79))
        pk = VGroup(T("⁵⁶Fe: ≈ 8.8 MeV per nucleon — the peak", size=20, color=KEY),
                    T("fusing iron releases NO energy", size=20, color=KEY)).arrange(DOWN, buff=0.08)
        pk.move_to(ax.c2p(18, 3.3))
        self.play(Create(peak), FadeIn(pk))
        foot = T("(strictly, ⁶²Ni is higher by 0.005 MeV — same conclusion)", size=15, color=SOFT).next_to(pk, DOWN, buff=0.1)
        self.play(FadeIn(foot))
        self.say("Iron sits at the top of the curve. Fusing iron would cost energy rather than release it — "
                 "so an iron core is dead ash. Nothing can be burnt there any more.")
        nu = VGroup(T("+ neutrino losses:", size=19, color=NEUTRINO),
                    T("at T ≳ 10⁹ K, photons make e⁺e⁻ pairs\n→ ν ν̄ that escape freely, carrying\n"
                      "energy away → burn even faster", size=17, line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT,
                                                                                           buff=0.08)
        nu.next_to(tbl, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(nu))
        self.say("The second reason: in late stages the core is so hot that it emits neutrinos copiously. They "
                 "escape straight out, so the star must burn fuel even faster to keep up.")
        self.clear_stage()

        # ---------------- Fe core grows ----------------------------------
        onion = VGroup(*[Circle(radius=r, stroke_color=BLACK, stroke_width=1.5, fill_color=c, fill_opacity=0.92)
                         .move_to(ORIGIN + DOWN * 0.1) for (_, c, r, *_) in STAGES])
        self.play(FadeIn(onion))
        meter_ax = NumberLine(x_range=[0, 1.6, 0.2], length=5, include_numbers=False, color=GREY_B).move_to([0, -2.2, 0])
        lab_ch = T("M_Ch ≈ 1.4 M☉", size=20, color=KEY).next_to(meter_ax.n2p(1.4), UP, buff=0.2)
        tick = Line(meter_ax.n2p(1.4) + DOWN * 0.15, meter_ax.n2p(1.4) + UP * 0.15, color=KEY, stroke_width=4)
        mfe = ValueTracker(0.3)
        bar = always_redraw(lambda: Line(meter_ax.n2p(0), meter_ax.n2p(mfe.get_value()), color=EL["Fe"], stroke_width=10))
        mlab = T("iron core mass", size=18, color=SOFT).next_to(meter_ax, LEFT, buff=0.2)
        self.play(FadeIn(meter_ax), FadeIn(lab_ch), FadeIn(tick), FadeIn(mlab))
        self.add(bar)
        self.say("Silicon keeps burning in a shell and dumping iron ash onto the core. The iron core grows... "
                 "towards ~1.4 M☉, the Chandrasekhar mass (Section 3). Then it collapses (Section 4).", wait=0)
        self.play(onion[5].animate.scale(1.9), mfe.animate.set_value(1.45), run_time=5, rate_func=linear)
        self.catch_up()
        self.play(onion[5].animate.scale(0.15), onion[:5].animate.scale(0.97), Flash(onion[5], color=KEY, flash_radius=0.8),
                  run_time=0.6)
        self.clear_stage()

        # ---------------- 2.3 overview of a star's life -------------------
        h = T("2.3  Overview of a star's life", size=30, weight=BOLD).to_edge(UP, buff=0.75)
        data = [("Stage", "Physical process", "Duration"),
                ("Birth", "gravitational collapse, protostar (Part 4)", "few Myr"),
                ("Main sequence", "core H → He", "10⁶ – 10¹⁰ yr"),
                ("Post-MS", "shell burning, core contraction, heavy elements", "~10% of MS life"),
                ("Remnant (WD, NS, BH)", "cooling", "“forever”")]
        tab = VGroup()
        for i, row in enumerate(data):
            cells = VGroup(*[T(c, size=21 if i else 19, color=(SOFT if i == 0 else WHITE),
                               weight=(BOLD if j == 0 and i else NORMAL)) for j, c in enumerate(row)])
            for j, (c, x) in enumerate(zip(cells, [-6.3, -2.9, 3.9])):
                c.move_to([x, 1.6 - 0.75 * i, 0], aligned_edge=LEFT)
            tab.add(cells)
        rule = VGroup(Line([-6.4, 1.25, 0], [6.4, 1.25, 0], color=GREY_B, stroke_width=1.5))
        self.play(FadeIn(h), FadeIn(tab[0]), Create(rule))
        for r in tab[1:]:
            self.play(FadeIn(r, shift=0.2 * UP), run_time=0.6)
        self.say("The big picture: a few Myr to be born, 10⁶–10¹⁰ yr on the main sequence (set by mass), only "
                 "~10% of that as a giant, and then the remnant cools essentially forever.")
        self.end_scene()
