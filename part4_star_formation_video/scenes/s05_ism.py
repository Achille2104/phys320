from common import *

PHASES = [  # name, (n_lo, n_hi), (T_lo, T_hi), colour, tracer
    ("Molecular clouds (H₂)", (1e2, 1e6), (10, 20), MOLEC, "CO lines; sites of star formation"),
    ("Cold neutral medium (H I)", (10, 100), (60, 150), NEUTRAL, "21-cm hyperfine line"),
    ("Warm neutral/ionized medium", (0.1, 1.0), (6e3, 1.2e4), "#7fdbca", "21 cm, Hα"),
    ("H II regions", (1e2, 1e4), (8e3, 1.2e4), IONIZED, "recombination lines (Hα)"),
    ("Hot ionized medium", (3e-4, 3e-3), (5e5, 2e6), "#ff9f43", "X-rays (heated by supernova shocks)"),
]


def extinction_tau(lam_um, AV):
    """Optical depth for a simple A_lambda ∝ 1/lambda law normalized to A_V at 0.55 um."""
    return AV * (0.55 / lam_um) / 1.086


class S05_ISM(LessonScene):
    def construct(self):
        self.section(4, "Components of the interstellar medium", "Maoz §5.3 (overview; not detailed in lecture)")
        self.phase_plane()
        self.table()
        self.hi21()
        self.dust()
        self.pne()
        self.end_scene()

    def phase_plane(self):
        h = T("The ISM is not one gas but several phases", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((1e-4, 1e7), (3, 1e7), width=7.6, height=4.3, x_label="number density n  (cm⁻³)",
                     y_label="temperature T  (K)", x_ticks=[1e-4, 1e-2, 1, 1e2, 1e4, 1e6], y_ticks=[10, 1e3, 1e5, 1e7])
        lp.move_to([0.9, 0.15, 0])
        self.play(Create(lp))
        boxes = VGroup()
        for name, (n0, n1), (t0, t1), col, _ in PHASES:
            a, b = lp.c2p(n0, t0), lp.c2p(n1, t1)
            r = Rectangle(width=max(b[0] - a[0], 0.25), height=max(b[1] - a[1], 0.18), stroke_color=col,
                          fill_color=col, fill_opacity=0.45).move_to((a + b) / 2)
            lab = T(name, size=16, color=col)
            boxes.add(VGroup(r, lab))
        offs = [UP * 0.32, UP * 0.32, UP * 0.32, UP * 0.32, UP * 0.32]
        for bx, o in zip(boxes, offs):
            bx[1].move_to(bx[0].get_center() + o)
        boxes[0][1].next_to(boxes[0][0], LEFT, buff=0.12)
        boxes[4][1].next_to(boxes[4][0], RIGHT, buff=0.12)
        boxes[3][1].next_to(boxes[3][0], RIGHT, buff=0.1)
        for bx in boxes:
            self.play(FadeIn(bx, scale=0.8), run_time=0.6)
        self.say("Between the stars is the interstellar medium (ISM). It spans a factor of 10⁵ in temperature and 10¹⁰ in "
                 "density: cold dense molecular clouds, cold atomic gas, warm gas, H II regions around hot stars, and a "
                 "very hot, very thin phase heated by supernova shocks.", extra=1)
        lines = VGroup()
        for P in (1e3, 1e4):
            ln = lp.plot(lambda n, P=P: P / n, (1e-4, 1e7), color=GREY_B, stroke_width=1.5)
            lines.add(DashedVMobject(ln, num_dashes=60))
        pl = T("constant pressure  P/k = nT", size=16, color=GREY_B).rotate(-0.8).move_to(lp.c2p(0.03, 1.2e5))
        tag = extra_tag(text="EXTRA CONTEXT", size=14).move_to(lp.c2p(1e5, 3e6))
        self.play(Create(lines), FadeIn(pl), FadeIn(tag))
        self.say("Grey dashed lines: constant pressure, P/k = nT ~ 10³–10⁴ K cm⁻³. The cold atomic, warm and hot phases sit "
                 "near the same pressure: they coexist side by side, like oil and water. Molecular clouds lie above "
                 "(held by their own gravity) and H II regions far above (over-pressured, so they expand).", extra=1.5)
        self.clear_stage()

    def table(self):
        h = T("4  Components of the ISM (the table in your notes)", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        head = ["Phase", "T (K)", "n (cm⁻³)", "Traced by"]
        rows = [["Molecular clouds (H₂)", "10–20", "10²–10⁶", "CO lines; sites of star formation"],
                ["Cold neutral medium (H I)", "~100", "~30", "21-cm hyperfine line"],
                ["Warm neutral/ionized medium", "~10⁴", "~0.3", "21 cm, Hα"],
                ["H II regions", "10⁴", "10²–10⁴", "recombination lines (Hα)"],
                ["Hot ionized medium", "10⁶", "~10⁻³", "X-rays (heated by supernova shocks)"]]
        xs = [-6.6, -2.0, -0.6, 1.1]
        tab = VGroup()
        for i, r in enumerate([head] + rows):
            col = SOFT if i == 0 else PHASES[i - 1][3]
            cells = VGroup(*[T(c, size=19 if i == 0 else 20, color=SOFT if i == 0 else (col if j == 0 else WHITE),
                               weight=BOLD if (j == 0 and i) else NORMAL) for j, c in enumerate(r)])
            for c, x in zip(cells, xs):
                c.move_to([x, 2.15 - 0.68 * i, 0], aligned_edge=LEFT)
            tab.add(cells)
        rule = Line([-6.6, 1.82, 0], [6.8, 1.82, 0], color=GREY_B, stroke_width=1.5)
        self.play(FadeIn(tab[0]), Create(rule))
        for r in tab[1:]:
            self.play(FadeIn(r, shift=0.15 * UP), run_time=0.5)
        self.say("The same phases as in the notes' table. Each is seen in a different way: molecular hydrogen is nearly "
                 "invisible, so we trace it with carbon monoxide (CO) lines; cold atomic hydrogen with the 21-cm line; "
                 "ionized gas with Hα; the million-degree gas in X-rays.", extra=1.5)
        self.clear_stage()

    def hi21(self):
        h = T("The 21-cm line: a spin flip", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))

        def atom(C, up_e):
            p = VGroup(Dot(C, radius=0.25, color=PROTON), Arrow(C + DOWN * 0.35, C + UP * 0.45, buff=0, color=WHITE,
                                                                 stroke_width=4))
            ec = C + RIGHT * 1.2
            e = VGroup(Dot(ec, radius=0.14, color=ELECTRON),
                       Arrow(ec + (DOWN if up_e else UP) * 0.3, ec + (UP if up_e else DOWN) * 0.35, buff=0, color=WHITE,
                             stroke_width=4))
            orb = Circle(radius=1.2, stroke_color=GREY_B, stroke_width=1).move_to(C)
            return VGroup(orb, p, e)

        a1 = atom(np.array([-4.2, 0.5, 0]), True)
        a2 = atom(np.array([0.6, 0.5, 0]), False)
        l1 = T("spins parallel\n(slightly higher energy)", size=18, color=SOFT, line_spacing=0.8).next_to(a1, DOWN, buff=0.2)
        l2 = T("spins antiparallel\n(ground state)", size=18, color=SOFT, line_spacing=0.8).next_to(a2, DOWN, buff=0.2)
        arr = Arrow(a1.get_right() + RIGHT * 0.1, a2.get_left() + LEFT * 0.1, color=ACCENT, buff=0)
        self.play(FadeIn(a1), FadeIn(l1))
        self.play(GrowArrow(arr), FadeIn(a2), FadeIn(l2))
        ph = photon_wave(a2.get_right() + RIGHT * 0.2, a2.get_right() + RIGHT * 2.6, color="#ff9f43", waves=3, amp=0.15)
        info = VGroup(M(r"\Delta E=5.9\times10^{-6}\,{\rm eV}", size=28), M(r"\lambda=21\,{\rm cm},\ \nu=1420\,{\rm MHz}", size=28))
        info.arrange(DOWN, buff=0.15).next_to(ph, DOWN, buff=0.3)
        self.play(Create(ph), FadeIn(info))
        self.say("Neutral hydrogen in its ground state has two hyperfine levels: electron and proton spins parallel, or "
                 "antiparallel. The flip releases a tiny photon at λ = 21 cm, in the radio.")
        tag = extra_tag(text="EXTRA CONTEXT: numbers for the 21-cm transition", size=14).move_to([3.6, 2.6, 0])
        self.play(FadeIn(tag))
        self.say("A given atom flips only once every ~10⁷ years, but there is so much hydrogen that the line is bright. "
                 "Radio waves pass through dust, so the 21-cm line maps cold gas across the whole Galaxy.")
        self.clear_stage()

    def dust(self):
        h = T("Dust: dimming, reddening, and infrared glow", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        facts = bullet_list(["about 1% of the ISM mass", "absorbs & scatters starlight → dims it (extinction)",
                             "blue light is scattered more → reddens it", "re-emits the absorbed energy in the IR"],
                            size=18).move_to([-3.95, 2.0, 0])
        self.play(FadeIn(facts, lag_ratio=0.3))
        # spectrum: lambda F_lambda of a 5800 K star through a dust screen + dust emission at 20 K
        lp = LogPlot((0.1, 1000), (1e-4, 2), width=6.0, height=3.4, x_label="wavelength (μm)",
                     y_label="λF_λ  (relative)", x_ticks=[0.1, 1, 10, 100, 1000], y_ticks=[1e-4, 1e-2, 1],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=16, color=SOFT))
        lp.move_to([3.4, 0.4, 0])
        AV = ValueTracker(0.0)
        lam = np.logspace(-1, 3, 600)
        lamcm = lam * 1e-4
        star0 = lamcm * planck_lam(lamcm, 5800)
        norm = star0.max()
        star0 = star0 / norm
        Td = 20.0
        dust_shape = lamcm * planck_lam(lamcm, Td)
        dlnl = np.log(lam[1] / lam[0])

        def curves():
            av = AV.get_value()
            tau = extinction_tau(lam, av)
            obs = star0 * np.exp(-tau)
            absorbed = np.sum((star0 - obs)) * dlnl              # ∫ λF_λ dlnλ
            dust = dust_shape / (np.sum(dust_shape) * dlnl) * absorbed if absorbed > 0 else 0 * dust_shape
            mk = lambda y, col, w: VMobject(stroke_color=col, stroke_width=w).set_points_as_corners(
                [lp.c2p(a, min(max(b, 1e-4), 2)) for a, b in zip(lam[::3], y[::3])])
            g = VGroup(mk(star0, GREY_B, 1.5).set_stroke(opacity=0.5), mk(obs, ACCENT, 4))
            if absorbed > 1e-4:
                g.add(mk(dust, DUST, 4))
            # apparent colour: match the blue/visual flux ratio to a black-body temperature
            r_obs = np.interp(0.44, lam, obs / lam) / np.interp(0.55, lam, obs / lam)
            Ts = np.logspace(3.2, 4.5, 200)
            rbb = np.array([(planck_lam(0.44e-4, t) / planck_lam(0.55e-4, t)) for t in Ts])
            Tapp = Ts[np.argmin(abs(rbb - r_obs))]
            bright = float(np.exp(-extinction_tau(0.55, av)))
            st = glow_star(0.3, temp_color(Tapp)).move_to([-5.4, -1.2, 0]).set_opacity(max(bright, 0.04))
            t = T(f"A_V = {av:.1f} mag\n{100 * bright:.0f}% of the visual light gets through\nlooks like a {Tapp:,.0f} K star"
                  .replace(",", " "), size=17, line_spacing=0.85).move_to([-2.9, -1.2, 0])
            return VGroup(g, st, t)

        cv = always_redraw(curves)
        lab = VGroup(T("star (5 800 K) seen through dust", size=16, color=ACCENT),
                     T("dust re-emission (20 K)", size=16, color=DUST)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        lab.move_to([-4.6, 0.55, 0])
        self.play(Create(lp), FadeIn(cv), FadeIn(lab))
        self.say("Let's put a Sun-like star behind a growing column of dust. Dust grains extinguish short wavelengths more, "
                 "roughly as 1/λ.", wait=0)
        self.play(AV.animate.set_value(4.0), run_time=6, rate_func=linear)
        self.catch_up()
        self.say("The visible light is dimmed AND reddened: the star looks cooler than it is. The energy is not lost: the "
                 "grains warm up to ~20 K and re-radiate it in the far infrared, around 150 μm (Wien's law).", extra=1)
        tag = extra_tag(text="EXTRA CONTEXT: A_λ ∝ 1/λ law,\nenergy-conserving 20 K re-emission", size=13).move_to([-4.3, -0.15, 0])
        self.play(FadeIn(tag))
        self.say("The orange bump has exactly the area (energy) removed from the starlight. This is why star-forming "
                 "regions, hidden in visible light, shine brightly in the infrared.")
        self.clear_stage()

    def pne(self):
        h = T("Planetary nebulae: Strömgren spheres around newborn white dwarfs", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C = np.array([-3.4, 0.0, 0])
        rng = np.random.default_rng(3)
        shell = VGroup()
        for i in range(60):
            a = rng.uniform(0, 2 * PI)
            rr = rng.normal(1.6, 0.12)
            shell.add(Dot(C + rr * np.array([np.cos(a), 0.85 * np.sin(a), 0]), radius=rng.uniform(0.05, 0.12),
                          color=rng.choice(["#ff6fb5", "#3ddbd9", "#ff8fa3"])).set_opacity(0.55))
        inner = Ellipse(width=3.0, height=2.5, fill_color="#3ddbd9", fill_opacity=0.18, stroke_width=0).move_to(C)
        outer = Ellipse(width=3.6, height=3.0, stroke_color="#ff6fb5", stroke_width=6, stroke_opacity=0.6).move_to(C)
        wd = glow_star(0.06, "#e8f0ff", glow=2.5).move_to(C)
        self.play(FadeIn(inner), FadeIn(outer), FadeIn(shell), FadeIn(wd))
        txt = bullet_list(["the dying star's ejected envelope (Part 3)", "ionized by the hot newborn white dwarf",
                           "quasi-spherical shell, rich in C, N, O, Ne", "glows in emission lines"], size=20)
        txt.move_to([3.1, 1.5, 0])
        self.play(FadeIn(txt, lag_ratio=0.3))
        self.say("Planetary nebulae (lecture Oct. 20) are the same physics as §3: the ejected envelope of a dying star, "
                 "ionized by the hot white dwarf left behind. Q* ≈ 2 × 10⁴⁴ s⁻¹ and n ≈ 10² cm⁻³ gave r_S ≈ 0.1 pc.")
        # emission-line spectrum
        ax = NumberLine(x_range=[450, 680, 50], length=5.4, include_numbers=False, color=GREY_B).move_to([3.1, -0.95, 0])
        lines = [(486.1, 0.35, "Hβ", "#3ddbd9"), (500.7, 1.0, "[O III]", "#3ddbd9"), (656.3, 0.9, "Hα", "#ff4060"),
                 (658.4, 0.45, "[N II]", "#ff4060")]
        sp = VGroup()
        for lam, hgt, name, col in lines:
            p = ax.n2p(lam)
            sp.add(Line(p, p + UP * 1.0 * hgt, color=col, stroke_width=4))
            lab = T(name, size=14, color=col).next_to(p + UP * hgt, UP, buff=0.05)
            if name == "[N II]":
                lab.shift(RIGHT * 0.4)
            if name == "Hα":
                lab.shift(LEFT * 0.3)
            sp.add(lab)
        nl = VGroup(*[T(str(v), size=14, color=SOFT).next_to(ax.n2p(v), DOWN, buff=0.08) for v in (500, 550, 600, 650)])
        al = T("wavelength (nm)", size=14, color=SOFT).next_to(ax, DOWN, buff=0.3)
        tag = extra_tag(text="EXTRA CONTEXT: typical bright lines", size=13).move_to([3.1, -1.85, 0])
        self.play(Create(ax), FadeIn(nl), FadeIn(al), FadeIn(sp), FadeIn(tag))
        self.say("Instead of a continuous spectrum, a nebula shines in a few bright emission lines from recombining hydrogen "
                 "and from heavy-element ions such as O²⁺ and N⁺ — the green-blue and red colours of nebula photographs.",
                 extra=1)
