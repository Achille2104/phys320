from common import *

EQS = [
    ("1", r"E\propto r_{\max}\to\infty\ \text{ as }\ r_{\max}\to\infty", "Olbers: an infinite, static, eternal Universe\nwould have a blazing night sky (§1)"),
    ("2", r"v=H_0\,d,\qquad H_0\approx70\text{–}71\ \mathrm{km\,s^{-1}\,Mpc^{-1}}", "Hubble's law: recession speed ∝ distance (§3)"),
    ("3", r"t_H=\frac{1}{H_0}\approx1.4\times10^{10}\ \mathrm{yr}", "Hubble time: the age if the expansion\nhad been at constant speed (§3)"),
    ("4", r"ds^2=c^2dt^2-R^2(t)\Big[\frac{dr^2}{1-kr^2}+r^2d\Omega^2\Big]", "FLRW metric: homogeneous, isotropic\nspacetime with scale factor R(t) (§4.4)"),
    ("5", r"v=H(t)\,D,\qquad H\equiv\frac{\dot R}{R}=\frac{\dot a}{a}", "Hubble's law follows from D = R(t) r (§4.4)"),
    ("6", r"\Big(\frac{\dot R}{R}\Big)^2=H^2=\frac{8\pi G}{3}\rho-\frac{kc^2}{R^2}", "first Friedmann equation: energy\nconservation for the expansion (§5.1)"),
    ("7", r"\rho_c=\frac{3H^2}{8\pi G},\qquad \rho_{c,0}\approx9\times10^{-30}\ \mathrm{g\,cm^{-3}}", "critical density: the density of a\nflat Universe, ~5 protons per m³ (§5.2)"),
    ("8", r"1-\Omega(t)=-\frac{kc^2}{R^2H^2}", "Ω = 1 flat, Ω < 1 open, Ω > 1 closed:\nweighing the Universe gives its shape (§5.2)"),
    ("9", r"\dot\rho=-3\frac{\dot R}{R}\Big(\rho+\frac{P}{c^2}\Big)", "fluid equation: adiabatic expansion,\ndE + P dV = 0 (§5.3)"),
    ("10", r"\text{matter: }\rho\propto R^{-3};\ \ \text{radiation: }\rho\propto R^{-4};\ \ \Lambda:\ \rho=\text{const}", "dilution laws from P = wρc² (§5.3)"),
    ("11", r"\frac{\ddot R}{R}=-\frac{4\pi G}{3}\Big(\rho+\frac{3P}{c^2}\Big)", "acceleration equation: only P < −ρc²/3\n(dark energy) accelerates (§5.4)"),
    ("12", r"R\propto t^{2/3}\ \big(t_0=\tfrac{2}{3H_0}\approx9\ \mathrm{Gyr}\big);\ \ R\propto t^{1/2};\ \ R\propto e^{Ht}",
     "flat single-component solutions:\nmatter; radiation; Λ (§5.5)"),
    ("13", r"1+z\equiv\frac{\lambda_{\rm obs}}{\lambda_{\rm em}}=\frac{R(t_0)}{R(t_{\rm em})}=\frac{1}{a(t_{\rm em})}", "cosmological redshift: how much the\nUniverse grew since the light left (§6)"),
    ("14", r"T\propto\frac{1}{R}\propto(1+z)", "the CMB cools as it expands:\n3000 K at z ≈ 1100 → 2.725 K today (§7)"),
]


class S08_Summary(LessonScene):
    """Summary: the 14 key results of Part 6, numbered as in the notes, and the §5.6 table."""

    def construct(self):
        self.section("★", "Summary of Part 6", "key results numbered as in the notes")
        self.equations(EQS[:7], "Key results (1)–(7): distances, expansion, geometry, dynamics",
                       ["Part 6 in fourteen equations. The first seven: a dark night sky means the Universe is not "
                        "infinite, static and eternal; galaxies recede with v = H₀d; and 1/H₀ ≈ 14 Gyr sets the age scale.",
                        "Then the geometry: the FLRW metric, from which Hubble's law follows, and gravity's answer, the "
                        "Friedmann equation, with the critical density that makes space flat."])
        self.equations(EQS[7:], "Key results (8)–(14): Ω, fluids, acceleration, redshift, CMB",
                       ["Ω compares the density with the critical value and fixes the curvature; the fluid equation gives "
                        "each ingredient its dilution law; the acceleration equation says only dark energy can speed things up.",
                        "Flat single-component solutions give the ages; redshift measures how much the Universe has "
                        "grown; and the CMB temperature rises as (1 + z) looking back."])
        self.table()
        self.end_card()
        self.end_scene()

    def equations(self, rows, title, caps):
        h = T(title, size=26, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        grp = VGroup()
        for n, tex, desc in rows:
            num = T(f"({n})", size=24, color=ACCENT, weight=BOLD)
            eq = M(tex, size=30, color=KEY)
            if eq.width > 6.6:
                eq.scale_to_fit_width(6.6)
            d = T(desc, size=16, color=SOFT, line_spacing=0.85)
            grp.add(VGroup(num, eq, d))
        ys = np.linspace(2.35, -1.85, len(rows))
        for (num, eq, d), y in zip(grp, ys):
            num.move_to([-6.25, y, 0])
            eq.move_to([-5.65, y, 0], aligned_edge=LEFT)
            d.move_to([1.55, y, 0], aligned_edge=LEFT)
        half = (len(grp) + 1) // 2
        self.play(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in grp[:half]], lag_ratio=0.3), run_time=2.5)
        self.say(caps[0], extra=0.6)
        self.play(LaggedStart(*[FadeIn(r, shift=0.15 * RIGHT) for r in grp[half:]], lag_ratio=0.3), run_time=2.5)
        self.say(caps[1], extra=0.8)
        self.unsay()
        self.wait(5)
        self.clear_stage()

    def table(self):
        h = T("What the Universe is made of (table of §5.6)", size=26, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        heads = ["", "Ω_baryon", "Ω_dark matter", "Ω_dark energy", "Ω_total"]
        vals = ["Value", "0.046", "0.24", "0.71", "1.00 ± 0.02"]
        cols = [WHITE, COL_BAR, COL_DM, COL_DE, ACCENT]
        cw = [1.6, 2.2, 2.6, 2.7, 2.4]
        xs = np.cumsum([0] + cw[:-1]) + np.array(cw) / 2 - sum(cw) / 2
        tab = VGroup()
        for x, a, b, c in zip(xs, heads, vals, cols):
            top = T(a or "Ω", size=22, color=c)
            if not a:
                top.set_opacity(0)
            tab.add(top.move_to([x, 1.9, 0]), T(b, size=26, color=c).move_to([x, 1.25, 0]))
        lines = VGroup(Line([-sum(cw) / 2, 2.25, 0], [sum(cw) / 2, 2.25, 0], color=GREY_B),
                       Line([-sum(cw) / 2, 1.57, 0], [sum(cw) / 2, 1.57, 0], color=GREY_B, stroke_width=1.5),
                       Line([-sum(cw) / 2, 0.9, 0], [sum(cw) / 2, 0.9, 0], color=GREY_B))
        self.play(Create(lines), LaggedStart(*[FadeIn(m) for m in tab], lag_ratio=0.08), run_time=2)
        # stacked bar
        W = 10.0
        x0 = -W / 2
        fr = [(OM_B, COL_BAR, "baryons 4.6%"), (OM_DM, COL_DM, "dark matter 24%"), (0.71, COL_DE, "dark energy 71%")]
        segs = VGroup()
        labs = VGroup()
        x = x0
        for f, c, t in fr:
            w = W * f
            r = Rectangle(width=w, height=0.6, stroke_width=0, fill_color=c, fill_opacity=0.85).move_to([x + w / 2, -0.25, 0])
            segs.add(r)
            labs.add(T(t, size=17, color=c).next_to(r, DOWN, buff=0.15))
            x += w
        labs[0].next_to(segs[0], UP, buff=0.15).align_to(segs[0], LEFT)
        for r in segs:
            self.play(GrowFromEdge(r, LEFT), run_time=0.8)
        self.play(FadeIn(labs))
        self.say("The cosmic inventory: atoms 4.6%, dark matter 24%, dark energy 71%, adding up to a flat Universe, "
                 "Ω_total = 1.00 ± 0.02. Everything we have studied in this course lives in that thin teal sliver.", extra=0.8)
        nb = T("Age with these values: ≈ 13.4 Gyr (H₀ = 71).   CMB: z ≈ 1100, T₀ = 2.725 K.   Primordial He: Y ≈ 0.25.",
               size=18, color=SOFT).move_to([0, -1.65, 0])
        nb.scale_to_fit_width(min(nb.width, 12.5))
        self.play(FadeIn(nb))
        self.wait(5)
        self.clear_stage()

    def end_card(self):
        t = T("End of Part 6: Cosmology", size=44, weight=BOLD).move_to(UP * 0.6)
        s = T("PHYS 320 · a visual walkthrough of the course notes", size=22, color=SOFT).next_to(t, DOWN, buff=0.35)
        self.play(FadeIn(t, shift=0.2 * UP), FadeIn(s))
        self.say("From a dark night sky to the first three minutes. Thanks for watching, and pause anywhere to redo a "
                 "derivation yourself.", extra=0.8)
