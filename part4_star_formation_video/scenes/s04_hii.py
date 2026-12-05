from common import *

ALPHA_B = 2.6e-13      # case-B recombination coefficient at 1e4 K (cm^3/s)
SIGMA0 = 6.3e-18       # H photoionization cross-section at threshold (cm^2)
SIGMA_T = 6.65e-25


def r_strom(Q, n, x=1.0):
    """Eq. (5): Stromgren radius in cm."""
    return (3 * Q / (4 * np.pi * x ** 2 * n ** 2 * ALPHA_B)) ** (1 / 3)


def ion_profile(Q, n, N=200000):
    """Ionization fraction x(r) from local balance n(1-x) sigma0 Q e^-tau/(4 pi r^2) = x^2 n^2 alpha,
    integrating the optical depth tau outwards (grey, on-the-spot approximation)."""
    rS = r_strom(Q, n)
    r = np.concatenate([np.linspace(1e-3, 0.995, 6000), np.linspace(0.995, 1.005, N), np.linspace(1.005, 1.4, 2000)]) * rS
    tau = 0.0
    xs = np.empty_like(r)
    for i in range(len(r)):
        A = SIGMA0 * Q * np.exp(-tau) / (4 * np.pi * r[i] ** 2 * n * ALPHA_B)
        x = (-A + np.sqrt(A * A + 4 * A)) / 2 if A < 1e8 else 1 - 1 / A
        xs[i] = x
        if i + 1 < len(r):
            tau += n * (1 - x) * SIGMA0 * (r[i + 1] - r[i])
    return r / rS, xs


class S04_HII(LessonScene):
    def construct(self):
        self.section(3, "H II regions and the Strömgren sphere", "lecture (Strömgren pages) · Maoz §5.2, Problem 5.3")
        self.photons()
        self.balance()
        self.growth()
        self.front()
        self.numbers()
        self.end_scene()

    # -------------------------------------------------------------------
    def photons(self):
        h = T("Who can ionize hydrogen?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.1, 100), (1e-10, 10), width=6.0, height=3.7, x_label="photon energy hν  (eV)",
                     y_label="photons per unit energy (rel.)", x_ticks=[0.1, 1, 10, 100], y_ticks=[1e-10, 1e-5, 1],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=17, color=SOFT))
        lp.move_to([2.4, 0.1, 0])
        self.play(Create(lp))
        # photon-number spectrum of a black body of radius R: N_E ∝ E^2/(e^{E/kT}-1); same R for both, normalized
        kev = lambda Tk: K_B * Tk / EV_ERG
        norm = None
        curves = VGroup()
        for Tk, col, lab in ((5800, temp_color(5800), "Sun-like, 5 800 K"), (30000, temp_color(30000), "O/B star, 30 000 K")):
            f = lambda E, Tk=Tk: E ** 2 / np.expm1(min(E / kev(Tk), 700))
            if norm is None:
                Es = np.logspace(-1, 2, 500)
                norm = max(E ** 2 / np.expm1(E / kev(30000)) for E in Es)
            c = lp.plot(lambda E, f=f: f(E) / norm, (0.1, 100), color=col, stroke_width=4)
            curves.add(VGroup(c, T(lab, size=17, color=col)))
        curves[0][1].move_to(lp.c2p(0.45, 1e-4))
        curves[1][1].move_to(lp.c2p(0.4, 4.0))
        thr = DashedLine(lp.c2p(13.6, 1e-10), lp.c2p(13.6, 10), color=IONIZED)
        thl = T("13.6 eV", size=18, color=IONIZED).next_to(lp.c2p(13.6, 10), UP, buff=0.05)
        Es = np.logspace(np.log10(13.6), 2, 120)
        f30 = lambda E: E ** 2 / np.expm1(min(E / kev(30000), 700)) / norm
        area = Polygon(*[lp.c2p(E, max(f30(E), 1e-10)) for E in Es], lp.c2p(100, 1e-10), lp.c2p(13.6, 1e-10),
                       stroke_width=0, fill_color=IONIZED, fill_opacity=0.35)
        self.play(Create(curves[0][0]), FadeIn(curves[0][1]), Create(curves[1][0]), FadeIn(curves[1][1]),
                  Create(thr), FadeIn(thl))
        self.say("Photons need hν > 13.6 eV to ionize hydrogen from the ground state. Here are the black-body photon spectra "
                 "of two stars of the same size, computed from Planck's law, on log axes.")
        self.play(FadeIn(area))
        f_hot, f_sun = ionizing_fraction(30000), ionizing_fraction(5800)
        txt = VGroup(T(f"30 000 K: {100 * f_hot:.0f}% of the photons ionize", size=20, color=IONIZED),
                     T(f"5 800 K: only {sci(f_sun, 0)} of them", size=20, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        txt.move_to([-4.2, 1.6, 0])
        self.play(FadeIn(txt))
        self.say(f"For a 30 000 K star about {100 * f_hot:.0f}% of all photons lie above the threshold. For the Sun, a few in a "
                 "billion: the exponential Wien tail kills them. Only hot stars (T ≳ 3 × 10⁴ K: O/B stars, or the hot "
                 "white dwarfs inside planetary nebulae) make H II regions.", extra=1)
        q = M(r"Q_*\equiv N_*=\int_{13.6\,{\rm eV}/h}^{\infty}\frac{L_\nu}{h\nu}\,d\nu\quad({\rm photons/s})", size=32)
        q.scale(0.9).move_to([-4.1, 0.2, 0])
        ql = T("= the shaded area, for the whole star", size=18, color=IONIZED).next_to(q, DOWN, buff=0.15)
        self.play(Write(q), FadeIn(ql))
        self.say("The ionizing photon rate Q* counts them: divide the luminosity per unit frequency by the energy of one "
                 "photon, hν, and integrate above the threshold.")
        self.clear_stage()

    def balance(self):
        h = T("3.1  Ionization balanced by recombination", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        # micro-cartoon: photoionization and recombination
        P = np.array([-4.4, 1.2, 0])
        prot = Dot(P, radius=0.12, color=PROTON)
        el = Dot(P + RIGHT * 0.45, radius=0.06, color=ELECTRON)
        orbit = Circle(radius=0.45, stroke_color=GREY_B, stroke_width=1).move_to(P)
        atom_l = T("H I (neutral)", size=18, color=SOFT).next_to(orbit, DOWN, buff=0.15)
        ph = photon_wave(P + LEFT * 2.3 + UP * 0.6, P + LEFT * 0.5 + UP * 0.15, color=PHOTON)
        phl = T("hν > 13.6 eV", size=16, color=PHOTON).next_to(ph, UP, buff=0.05)
        self.play(FadeIn(prot), FadeIn(orbit), FadeIn(el), FadeIn(atom_l))
        self.play(Create(ph), FadeIn(phl), Rotate(el, angle=PI, about_point=P), run_time=1.2)
        il = T("p + e⁻  (H II, ionized)", size=18, color=IONIZED).move_to(atom_l)
        self.play(FadeOut(ph), FadeOut(orbit), el.animate.shift(RIGHT * 1.1 + UP * 0.4), Transform(atom_l, il))
        self.say("A photon above 13.6 eV knocks the electron off: neutral hydrogen (H I) becomes ionized hydrogen (H II), "
                 "a free proton and a free electron.")
        P2 = np.array([0.6, 1.2, 0])
        p2 = Dot(P2, radius=0.12, color=PROTON)
        e2 = Dot(P2 + LEFT * 1.4 + DOWN * 0.3, radius=0.06, color=ELECTRON)
        self.play(FadeIn(p2), FadeIn(e2))
        orb2 = Circle(radius=0.45, stroke_color=GREY_B, stroke_width=1).move_to(P2)
        self.play(e2.animate.move_to(P2 + LEFT * 0.45), Create(orb2), run_time=1.2)
        out = photon_wave(P2 + RIGHT * 0.5, P2 + RIGHT * 2.3 + UP * 0.5, color="#ff9fc8")
        outl = T("recombination photon\n(e.g. Hα, the pink glow)", size=16, color="#ff9fc8", line_spacing=0.8)
        outl.next_to(out, DOWN, buff=0.1)
        self.play(Create(out), FadeIn(outl))
        self.say("Occasionally a free electron meets a proton and recombines, cascading down and emitting lower-energy "
                 "photons — the recombination lines such as Hα that make these nebulae glow red-pink.")
        rr = VGroup(M(r"\mathcal R=n_pn_e\,\alpha(T)=x^2n_{\rm H}^2\,\alpha", size=34),
                    M(r"\alpha(10^4\,{\rm K})=2.6\times10^{-13}\ {\rm cm^3\,s^{-1}}\quad(\text{case B})", size=28, color=SOFT),
                    M(r"x\equiv n_e/n_{\rm H}=n_p/n_{\rm H}", size=28, color=SOFT)).arrange(DOWN, buff=0.18).move_to([-2.9, -0.75, 0])
        self.play(Write(rr[0]))
        self.say("Recombinations per unit volume per second: R = n_p n_e α. It goes as density SQUARED, because it takes two "
                 "particles meeting. α is the recombination coefficient; photoionized gas settles at T ≈ 10⁴ K.")
        self.play(FadeIn(rr[1]), FadeIn(rr[2]))
        caseb = T("case B: recombinations straight to the\nground state re-emit an ionizing photon\n"
                  "that is absorbed nearby, so they don't count", size=17, color=SOFT, line_spacing=0.8).move_to([3.7, -0.9, 0])
        self.play(FadeIn(caseb))
        self.say("'Case B' leaves out recombinations directly to the ground state: they emit a photon above 13.6 eV which "
                 "is immediately re-absorbed nearby, so they achieve nothing on balance.", extra=1)
        self.clear_stage()

        # ------- equilibrium -> eq (5)
        h = T("3.1  The Strömgren radius", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C = np.array([-4.2, 0.2, 0])
        neutral = Square(side_length=4.0, fill_color=NEUTRAL, fill_opacity=0.35, stroke_width=0).move_to(C)
        sph = Circle(radius=1.4, fill_color=IONIZED, fill_opacity=0.55, stroke_color=IONIZED).move_to(C)
        star = glow_star(0.13, temp_color(35000)).move_to(C)
        rs = Line(C, C + 1.4 * RIGHT, color=WHITE)
        rsl = M("r_S", size=28).next_to(rs, UP, buff=0.05)
        l1 = T("H II", size=20, weight=BOLD).move_to(C + DOWN * 0.7)
        l2 = T("H I", size=20, color="#9fc7ff", weight=BOLD).move_to(C + DOWN * 1.75 + RIGHT * 1.6)
        self.play(FadeIn(neutral), FadeIn(sph), FadeIn(star), Create(rs), FadeIn(rsl), FadeIn(l1), FadeIn(l2))
        e1 = M(r"Q_*=\int\mathcal R\,dV=x^2n_{\rm H}^2\alpha\,\frac{4\pi}{3}r_S^3", size=38).move_to([2.0, 2.0, 0])
        e2 = M(r"r_S=\left(\frac{3Q_*}{4\pi x^2n_{\rm H}^2\alpha}\right)^{1/3}\quad(x\simeq1\ \text{inside})", size=40,
               color=KEY).move_to([2.0, 0.4, 0])
        self.play(Write(e1))
        self.say("In equilibrium, every ionizing photon the star emits is used up by one recombination somewhere in the "
                 "sphere. Photons per second in = recombinations per second in the whole volume.")
        self.say("Think of a budget: the star's income is Q* photons per second; each cubic centimetre of ionized gas costs "
                 "x²n²α per second to keep ionized. The sphere grows until the bill, ∝ r³, equals the income.")
        self.play(Write(e2))
        kb = key_box(e2, "KEY RESULT  (5)")
        self.play(Create(kb))
        sc = M(r"r_S\propto Q_*^{1/3}\,n^{-2/3}", size=34, color=ACCENT).next_to(kb, DOWN, buff=0.4)
        self.play(FadeIn(sc))
        self.say("Solve for r: the Strömgren radius, equation (5). Note the scaling: 8× more photons only doubles the radius "
                 "(r³ ∝ Q), while doubling the density shrinks it by 2^(2/3) ≈ 1.6 (more gas AND faster recombination).",
                 extra=1)
        self.clear_stage()

    def growth(self):
        h = T("How the H II region grows: the ionization front", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        e = VGroup(M(r"Q_*\,dt=n\,4\pi r^2dr\;\;(\text{close to the star, no recombinations yet})", size=28),
                   M(r"v_{\rm if}=\frac{dr}{dt}=\frac{Q_*}{4\pi r^2n}", size=40, color=KEY)).arrange(DOWN, buff=0.75)
        e.move_to([0, 1.65, 0])
        self.play(Write(e[0]))
        self.say("Switch the star on. Close to the star almost no recombinations have happened yet, so each photon reaching "
                 "the front ionizes one NEW atom. In time dt the front sweeps a shell 4πr²dr holding n·4πr²dr atoms.")
        self.play(Write(e[1]))
        kb = key_box(e[1], "KEY RESULT  (6)  — Maoz Problem 5.3, HW5")
        self.play(Create(kb))
        self.say("Equate the two: the ionization-front speed v = Q*/(4πr²n), equation (6).")
        # full solution with recombinations: dR/dt = (Q - 4/3 pi R^3 n^2 alpha)/(4 pi R^2 n)  ->  R = rS (1-e^{-t/trec})^{1/3}
        ax = Axes(x_range=[0, 4, 1], y_range=[0, 1.15, 0.5], x_length=5.0, y_length=2.7, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": True, "tick_size": 0.05}).move_to([3.2, -0.75, 0])
        xl = T("t / t_rec ,   t_rec = 1/(nα)", size=17, color=SOFT).next_to(ax, DOWN, buff=0.35)
        yl = T("R / r_S", size=17, color=SOFT).next_to(ax, LEFT, buff=0.12)
        nums = VGroup(*[T(str(v), size=15, color=SOFT).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in (1, 2, 3, 4)],
                      T("1", size=15, color=SOFT).next_to(ax.c2p(0, 1), LEFT, buff=0.08))
        one = DashedLine(ax.c2p(0, 1), ax.c2p(4, 1), color=GREY_B, stroke_width=1.5)
        full = ax.plot(lambda t: (1 - np.exp(-t)) ** (1 / 3), x_range=[0.0005, 4, 0.005], color=IONIZED, stroke_width=4)
        early = ax.plot(lambda t: t ** (1 / 3), x_range=[0.0005, 1.52, 0.005], color=ACCENT, stroke_width=2.5)
        early.set_stroke(opacity=0.9)
        el = T("no recombination:\nR = (3Q*t/4πn)^(1/3)", size=15, color=ACCENT, line_spacing=0.8).move_to(ax.c2p(2.7, 1.12) + UP * 0.05)
        C = np.array([-3.6, -0.75, 0])
        nb = Square(side_length=3.0, fill_color=NEUTRAL, fill_opacity=0.35, stroke_width=0).move_to(C)
        star = glow_star(0.12, temp_color(35000)).move_to(C)
        tt = ValueTracker(0.0005)

        def grow():
            t = tt.get_value()
            R = (1 - np.exp(-t)) ** (1 / 3)
            return VGroup(Circle(radius=max(1.3 * R, 0.01), fill_color=IONIZED, fill_opacity=0.55,
                                 stroke_color=WHITE, stroke_width=2).move_to(C),
                          Dot(ax.c2p(t, R), color=WHITE, radius=0.07))

        g = always_redraw(grow)
        self.play(FadeIn(nb), FadeIn(star), Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(nums), Create(one))
        self.add(g, star)
        self.play(Create(early), FadeIn(el))
        self.play(Create(full), tt.animate.set_value(4), run_time=6, rate_func=linear)
        self.say("Including recombinations, dR/dt = (Q* − (4π/3)R³n²α)/(4πR²n), solved exactly by R = r_S(1 − e^(−t/t_rec))^(1/3). "
                 "It starts on the no-recombination curve, then stalls at r_S after a few recombination times.", extra=1)
        trec4 = 1 / (1e4 * ALPHA_B) / YR_S
        tag = extra_tag(text="EXTRA CONTEXT: exact R(t)\nwith recombinations", size=14).move_to([4.6, 1.75, 0])
        self.play(FadeIn(tag))
        self.say(f"How long? t_rec = 1/(nα) ≈ {trec4:.0f} yr at n = 10⁴ cm⁻³ — instantaneous compared with the star's "
                 "few-Myr life. Real H II regions are essentially always in Strömgren equilibrium.")
        rc = np.sqrt(5.5e48 / (4 * np.pi * 1e4 * C_CGS))
        fast = T(f"Formally v_if > c for r < {sci(rc)} cm ≈ {rc / PC_CGS:.3f} pc (O/B star, n = 10⁴):\n"
                 "nothing moves that fast; the front is a pattern, like a spotlight sweeping a wall.",
                 size=20, color=SOFT, line_spacing=0.85).move_to([0, -0.6, 0])
        g.clear_updaters()
        self.play(FadeOut(VGroup(ax, xl, yl, nums, one, full, early, el, nb, star, g, tag, e[0])), FadeIn(fast))
        self.say("Very close to the star, equation (6) even exceeds the speed of light. No physical object moves: the front "
                 "is just the place where independent photons happen to arrive, like a spotlight sweeping a distant wall.",
                 extra=1)
        self.clear_stage()

    def front(self):
        h = T("Why the edge is sharp", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        Q, n = 5.5e48, 1e4
        rr, x = ion_profile(Q, n)
        lp = LogPlot((0.0, 1.35), (1e-6, 2), width=5.4, height=3.2, xlog=False, x_label="r / r_S",
                     y_label="neutral fraction 1 − x", x_ticks=[0, 0.5, 1.0], y_ticks=[1e-6, 1e-4, 1e-2, 1])
        lp.move_to([-2.6, 0.0, 0])
        sel = np.unique(np.r_[np.arange(0, 6000, 40), np.arange(6000, len(rr) - 2000, 400), np.arange(len(rr) - 2000, len(rr), 40)])
        prof = VMobject(color="#9fc7ff", stroke_width=4).set_points_as_corners(
            [lp.c2p(a, max(1 - b, 1e-6)) for a, b in zip(rr[sel], x[sel])])
        self.play(Create(lp))
        self.play(Create(prof), run_time=2.5)
        self.say("Here is the ionization profile for an O/B star in a molecular cloud, solved numerically: at each radius, "
                 "photoionization balances recombination, and the photons are used up on the way out.")
        inside = 1 - x[np.argmin(abs(rr - 0.5))]
        t1 = T(f"inside: only {sci(inside)} of the H is neutral", size=16, color="#9fc7ff").move_to(lp.c2p(0.45, 3e-2))
        self.play(FadeIn(t1))
        # zoom on the edge
        lo, hi = 0.996, 1.004
        ax = Axes(x_range=[lo, hi, 0.002], y_range=[0, 1, 0.5], x_length=4.2, y_length=2.6, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": True, "tick_size": 0.05}).move_to([3.9, 0.35, 0])
        m = (rr > lo) & (rr < hi)
        zz = VMobject(color=IONIZED, stroke_width=4).set_points_as_corners(
            [ax.c2p(a, 1 - b) for a, b in zip(rr[m][::200], x[m][::200])])
        zl = VGroup(*[T(f"{v:.3f}", size=14, color=SOFT).next_to(ax.c2p(v, 0), DOWN, buff=0.08) for v in (0.998, 1.0, 1.002)])
        zt = T("zoom ×300 on the edge  (1 − x, linear)", size=17, color=IONIZED).next_to(ax, UP, buff=0.15)
        box = Rectangle(width=0.15, height=3.2, stroke_color=IONIZED).move_to(lp.c2p(1.0, 1e-3))
        self.play(Create(box), Create(ax), FadeIn(zl), FadeIn(zt), Create(zz))
        mfp = 1 / (n * SIGMA0)
        self.say(f"Zoom in ×300: the whole transition from ionized to neutral happens within ~0.1% of r_S. The reason: "
                 f"σ₀ = 6.3 × 10⁻¹⁸ cm² is about 10⁷ σ_T, so a neutral atom absorbs a photon within 1/(nσ₀) ≈ {sci(mfp)} cm — "
                 f"tiny compared with r_S ≈ {sci(r_strom(Q, n))} cm.", extra=2)
        self.say("So an H II region is a well-defined bubble with a crisp edge. That is why they look like sharp-edged "
                 "glowing clouds on images.", extra=0)
        self.clear_stage()

    def numbers(self):
        h = T("3.2  Numbers", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        crude = M(r"\text{crude: all of }L\text{ in 13.6 eV photons}\;\Rightarrow\;Q_*\approx\frac{L}{13.6\,{\rm eV}}", size=30)
        crude.move_to([0, 2.55, 0])
        self.play(FadeIn(crude))
        rows = VGroup(
            M(r"\text{O/B star }(20M_\odot,\,3\times10^4L_\odot):\;Q_*=\frac{3\times10^4\times4\times10^{33}}{13.6\times1.6\times10^{-12}}"
              r"=5.5\times10^{48}\,{\rm s^{-1}}", size=27),
            M(r"\text{WD in a PN }(1L_\odot,\,n=10^2):\;Q_*\approx2\times10^{44}\,{\rm s^{-1}}\;\Rightarrow\;"
              r"r_S=\left(\frac{3\times2\times10^{44}}{4\pi(10^2)^2(2.6\times10^{-13})}\right)^{1/3}=2.6\times10^{17}\,{\rm cm}\approx0.1\,{\rm pc}",
              size=25),
            M(r"\text{O/B star, }n=10^4:\;r_S=0.1\,{\rm pc}\times\frac{(3\times10^4)^{1/3}}{(10^4/10^2)^{2/3}}\approx0.14\,{\rm pc}",
              size=27, color=ACCENT),
            M(r"\text{Maoz, O5V: }Q_*=3\times10^{49}\,{\rm s^{-1}},\;n=10^4\;\Rightarrow\;r_S=0.2\,{\rm pc}", size=27, color=SOFT),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([0, 0.55, 0])
        for r in rows:
            if r.width > 13:
                r.scale_to_fit_width(13)
        self.play(FadeIn(rows[0]))
        self.say("The lecture's crude estimate pretends all the luminosity comes out as 13.6 eV photons. An O/B star of "
                 "3 × 10⁴ L☉ then emits Q* ≈ 5.5 × 10⁴⁸ ionizing photons per second.")
        self.play(FadeIn(rows[1]))
        self.say("A hot white dwarf at the centre of a planetary nebula is 3 × 10⁴ times fainter. With n = 10² cm⁻³: "
                 "r_S ≈ 2.6 × 10¹⁷ cm ≈ 0.1 pc.")
        self.play(FadeIn(rows[2]))
        self.say("Scale to the O/B star in a molecular cloud: Q* up by 3 × 10⁴ (×31 in radius), density up by 100 "
                 "(÷21.5 in radius): r_S ≈ 0.14 pc. Maoz's O5V star (Q* = 3 × 10⁴⁹ s⁻¹) gives 0.2 pc.", extra=1)
        self.play(FadeIn(rows[3]))
        nt = note_tag("the lecture wrote 1.4 pc for the O/B case;\nthe arithmetic gives 0.14 pc").move_to([3.6, -1.75, 0])
        self.play(FadeIn(nt))
        self.say("Careful: the lecture notes write 1.4 pc for this case — an arithmetic slip. Redo it yourself: "
                 "31 / 21.5 × 0.1 pc = 0.14 pc.")
        self.clear_stage()

        # sliders
        h = T("Explore: r_S ∝ Q*^(1/3) n^(−2/3)", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lQ = ValueTracker(np.log10(5.5e48))
        ln = ValueTracker(4.0)
        s1, k1 = slider("Q*", (44, 50), lQ, width=3.2, fmt=lambda v: sci(v) + " s⁻¹", log=True)
        s2, k2 = slider("n", (0, 5), ln, width=3.2, fmt=lambda v: sci(v, 0) + " cm⁻³", log=True)
        VGroup(s1, s2).arrange(DOWN, aligned_edge=RIGHT, buff=0.5).move_to([2.9, 0.9, 0])
        k1.update()
        k2.update()
        C = np.array([-3.4, 0.1, 0])

        def bubble():
            r = r_strom(10 ** lQ.get_value(), 10 ** ln.get_value()) / PC_CGS
            # display radius: log mapping so 1e-3..1e2 pc fits
            R = 0.25 + 0.42 * (np.log10(r) + 3)
            R = float(np.clip(R, 0.1, 2.2))
            g = VGroup(Circle(radius=R, fill_color=IONIZED, fill_opacity=0.5, stroke_color=WHITE, stroke_width=2).move_to(C),
                       glow_star(0.1, temp_color(35000)).move_to(C))
            t = T(f"r_S = {r:.3g} pc  ({sci(r * PC_CGS)} cm)", size=24, color=KEY, weight=BOLD).move_to([2.6, -0.7, 0])
            t2 = T("(bubble drawn on a log scale)", size=15, color=SOFT).next_to(t, DOWN, buff=0.12)
            return VGroup(g, t, t2)

        b = always_redraw(bubble)
        self.play(FadeIn(s1), FadeIn(s2), FadeIn(k1), FadeIn(k2), FadeIn(b))
        self.say("Turn the knobs. Lowering the density lets the same star ionize a far bigger volume: in diffuse gas at "
                 "n ~ 1 cm⁻³, an O star's H II region spans tens of parsecs.", wait=0)
        self.play(ln.animate.set_value(0.0), run_time=4)
        self.play(lQ.animate.set_value(np.log10(2e44)), ln.animate.set_value(2.0), run_time=4)
        self.catch_up()
        self.say("And the planetary-nebula white dwarf, Q* = 2 × 10⁴⁴ s⁻¹ in gas at 10² cm⁻³: about 0.1 pc. Planetary "
                 "nebulae are exactly this — Strömgren spheres around newborn white dwarfs (§4).")
