from common import *

K2 = 1.4 ** (2 / 3)   # units in which M_Ch = 1.4 exactly (see derivation in comments below)
RKM = 7716.0          # converts the dimensionless radius to km (Sirius B, 1 M_sun -> ~5800 km)


def r_eq_full(m):
    """Equilibrium radius with the relativistic interpolation P = K2 n^{5/3}/sqrt(1+n^{2/3}), n=M/R^3,
    balanced against P_grav = M^2/R^4.  Solving gives R = M^{-1/3} sqrt(K2^2 - M^{4/3})."""
    v = K2 ** 2 - m ** (4 / 3)
    return m ** (-1 / 3) * np.sqrt(v) if v > 0 else 0.0


class S05_WhiteDwarfs(LessonScene):
    def construct(self):
        self.section(3, "White dwarfs", "Maoz §4.2  (lecture reconstructed from Maoz)")

        # ---------------- Sirius B ------------------------------------------
        sa = glow_star(0.9, temp_color(9900), glow=2.0).move_to([-3.2, 0.6, 0])
        sb = glow_star(0.07, "#eef3ff", glow=3).move_to([-0.6, 1.3, 0])
        la = T("Sirius A", size=22).next_to(sa, DOWN, buff=0.9)
        lb = T("Sirius B", size=22, color=ACCENT).next_to(sb, UR, buff=0.1)
        self.play(FadeIn(sa), FadeIn(la))
        self.play(FadeIn(sb, scale=3), FadeIn(lb))
        self.say("The archetype is Sirius B, the faint companion of the brightest star in the sky. "
                 "From its orbit we know its mass: about 1 M☉. But it is tiny.")
        earth = Circle(radius=1.27, stroke_color="#4ea8ff", stroke_width=3, fill_color="#1d4e89",
                       fill_opacity=0.8).move_to([2.6, 0.4, 0])
        wd = Circle(radius=1.2, stroke_width=0, fill_color="#eef3ff", fill_opacity=1).move_to([5.3, 0.4, 0])
        el = T("Earth\nR = 6371 km", size=20, line_spacing=0.8).next_to(earth, DOWN, buff=0.2)
        wl = T("Sirius B\nR ≈ 6000 km", size=20, line_spacing=0.8).next_to(wd, DOWN, buff=0.2)
        self.play(TransformFromCopy(sb[1], wd), FadeIn(earth), FadeIn(el), FadeIn(wl))
        dens = VGroup(M(r"\bar\rho\sim10^{6}\ {\rm g\,cm^{-3}}", size=36),
                      T("one sugar cube of it weighs about a tonne", size=20, color=ACCENT)).arrange(DOWN, buff=0.15)
        dens.move_to([4.0, 2.55, 0])
        self.play(FadeIn(dens))
        self.say("A solar mass squeezed into an Earth-sized ball: mean density ~10⁶ g cm⁻³, a ton per cm³. "
                 "What could possibly hold that up against gravity? Not ordinary gas pressure.")
        self.clear_stage()

        # ---------------- 3.1 when does a gas become degenerate? -----------
        h = T("3.1  When does a gas become degenerate?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        box = Square(side_length=3.2, color=GREY_B).move_to([-3.6, 0.35, 0])
        rng = np.random.default_rng(4)
        pts = rng.uniform(-1.3, 1.3, (14, 2))
        parts = VGroup()
        for x, y in pts:
            halo = Circle(radius=0.38, stroke_width=0, fill_color=ELECTRON, fill_opacity=0.25)
            core = Dot(radius=0.04, color=ELECTRON)
            parts.add(VGroup(halo, core).move_to(box.get_center() + np.array([x, y, 0])))
        ions = VGroup(*[Dot(box.get_center() + np.array([x, y, 0]) * 0.97 + np.array([0.2, -0.17, 0]),
                            radius=0.04, color=PROTON) for x, y in pts])
        self.play(Create(box), FadeIn(parts), FadeIn(ions))
        leg = VGroup(VGroup(Dot(color=ELECTRON), T("electron + its de Broglie wavelength λ", size=18)).arrange(RIGHT),
                     VGroup(Dot(color=PROTON, radius=0.05), T("ion (much heavier → much smaller λ)", size=18)).arrange(RIGHT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(box, DOWN, buff=0.2)
        self.play(FadeIn(leg))
        e1 = M(r"\lambda=\frac{h}{p}\approx\frac{h}{(3mkT)^{1/2}}", size=40).move_to([2.8, 1.6, 0])
        self.play(Write(e1))
        self.say("Each particle is really a wave of size ~ the de Broglie wavelength λ = h/p, with thermal momentum "
                 "p ≈ (3mkT)^½. While particles are far apart compared with λ, they behave classically.")
        self.play(VGroup(box, parts, ions).animate.scale(0.55), run_time=2.5)
        ov = T("spacing < λ : waves overlap → quantum effects!", size=22, color=KEY).move_to([2.8, 0.35, 0])
        self.play(FadeIn(ov))
        self.say("Compress the gas: once the spacing between particles is smaller than λ, the waves overlap and "
                 "quantum mechanics takes over. Electrons, having the smallest mass, have the LONGEST λ "
                 "(λ_e/λ_p = √(m_p/m_e) ≈ 43), so they become degenerate first.", extra=1)
        e2 = M(r"\rho_q\approx\frac{m_p}{(\lambda/2)^3}=\frac{8m_p(3m_ekT)^{3/2}}{h^3}", size=38).move_to([2.8, -0.75, 0])
        self.play(Write(e2))
        self.say("Setting one electron per cube of side λ/2 (with one proton mass per electron) gives the density "
                 "above which the electron gas is degenerate.")
        self.play(FadeOut(VGroup(box, parts, ions, leg, ov, e1)), e2.animate.move_to([0, 1.7, 0]))
        nl = NumberLine(x_range=[0, 7, 1], length=11, color=GREY_B, include_numbers=False).move_to([0, -0.4, 0])
        nll = VGroup(*[M(r"10^{" + str(k) + "}", size=24, color=SOFT).next_to(nl.n2p(k), DOWN, buff=0.15)
                       for k in range(0, 8)])
        unit = T("density  (g cm⁻³)", size=18, color=SOFT).next_to(nl, RIGHT, buff=0.1).shift(DOWN * 0.45 + LEFT * 1.0)
        self.play(Create(nl), FadeIn(nll), FadeIn(unit))

        def mark(val, txt, col, up=True):
            p = nl.n2p(np.log10(val))
            d = Dot(p, color=col, radius=0.09)
            t = T(txt, size=19, color=col, line_spacing=0.8)
            t.next_to(p, UP if up else DOWN, buff=0.3 if up else 0.75)
            return VGroup(d, t)

        m1 = mark(150, "Sun's core\nρ_c = 150", WHITE)
        m2 = mark(640, "ρ_q (Sun's core T)\n≈ 640", KEY, up=False)
        m2[1].shift(RIGHT * 0.6)
        m3 = mark(1e6, "white dwarf\n~10⁶", "#cfe0ff")
        self.play(FadeIn(m1))
        self.play(FadeIn(m2))
        cl = T("classical", size=20, color=GREEN_B).move_to(nl.n2p(1.2) + UP * 1.05)
        dg = T("degenerate", size=20, color=KEY).move_to(nl.n2p(4.6) + UP * 1.05)
        self.play(FadeIn(cl), FadeIn(dg))
        self.play(FadeIn(m3))
        self.say("The Sun's core (150 g cm⁻³) is below its ρ_q ≈ 640 g cm⁻³: still classical, barely. A white dwarf's "
                 "interior, at ~10⁶ g cm⁻³, is deep in the degenerate regime.")
        self.clear_stage()

        # ---------------- 3.2 degenerate pressure: the Fermi sea -----------
        h = T("3.2  Degenerate electron pressure", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        cen = np.array([-3.6, -0.3, 0])
        s = 0.34
        cells = []
        for i in range(-7, 8):
            for j in range(-7, 8):
                c = np.array([i * s, j * s, 0])
                cells.append((np.linalg.norm(c), c))
        cells.sort(key=lambda t: t[0])
        grid = VGroup(*[Square(side_length=s, stroke_color=GREY_D, stroke_width=1).move_to(cen + c)
                        for _, c in cells if abs(c[0]) <= 2.4 and abs(c[1]) <= 2.4])
        axp = VGroup(Arrow(cen + LEFT * 2.6, cen + RIGHT * 2.7, buff=0, stroke_width=2, color=GREY_B),
                     Arrow(cen + DOWN * 2.6, cen + UP * 2.7, buff=0, stroke_width=2, color=GREY_B))
        pxl = M("p_x", size=28, color=SOFT).next_to(axp[0], RIGHT, buff=0.05)
        pyl = M("p_y", size=28, color=SOFT).next_to(axp[1], UP, buff=0.05)
        self.play(FadeIn(grid), Create(axp), FadeIn(pxl), FadeIn(pyl))
        self.say("Picture momentum space, divided into cells of volume h³ (Heisenberg). Pauli exclusion allows at most "
                 "TWO electrons per cell: one spin-up, one spin-down.")

        def fill(c):
            g = VGroup(Square(side_length=s * 0.92, stroke_width=0, fill_color=ELECTRON, fill_opacity=0.35),
                       Arrow(DOWN * 0.12, UP * 0.12, buff=0, stroke_width=2.5, color=WHITE,
                             max_tip_length_to_length_ratio=0.4).shift(LEFT * 0.06),
                       Arrow(UP * 0.12, DOWN * 0.12, buff=0, stroke_width=2.5, color=ACCENT,
                             max_tip_length_to_length_ratio=0.4).shift(RIGHT * 0.06))
            return g.move_to(cen + c)

        n1 = 69
        fills = VGroup(*[fill(c) for _, c in cells[:n1]])
        self.play(LaggedStart(*[FadeIn(f, scale=0.5) for f in fills], lag_ratio=0.04), run_time=3.5)
        pf = cells[n1 - 1][0] + s * 0.45
        circ = Circle(radius=pf, color=KEY, stroke_width=3).move_to(cen)
        pfl = M("p_F", size=32, color=KEY).move_to(cen + pf * np.array([0.75, 0.75, 0]) + np.array([0.25, 0.25, 0]))
        self.play(Create(circ), FadeIn(pfl))
        self.say("At T → 0, electrons fill the lowest cells first, so all states up to the Fermi momentum p_F are "
                 "occupied: the 'Fermi sea'. Even at zero temperature, most electrons are forced to move FAST.")
        ne = M(r"n_e=\int_0^{p_F}\frac{8\pi p^2}{h^3}\,dp=\frac{8\pi}{3h^3}\,p_F^3", size=38).move_to([3.3, 1.9, 0])
        self.play(Write(ne))
        self.say("Counting states in a sphere (2 spins × 4πp²dp / h³) gives n_e ∝ p_F³. Squeeze in more electrons, "
                 "and they must climb to higher momentum.", wait=0)
        extra = VGroup(*[fill(c) for _, c in cells[n1:n1 + 44]])
        pf2 = cells[n1 + 43][0] + s * 0.45
        self.play(LaggedStart(*[FadeIn(f, scale=0.5) for f in extra], lag_ratio=0.04),
                  circ.animate.scale(pf2 / pf), pfl.animate.shift((pf2 - pf) * np.array([0.71, 0.71, 0])), run_time=3)
        self.catch_up()
        pe = M(r"P=\tfrac13\int n(p)\,p\,v\,dp,\qquad v=\frac{p}{m_e}", size=34).next_to(ne, DOWN, buff=0.45)
        self.play(Write(pe))
        self.say("Pressure is momentum flux: P = ⅓∫ n(p) p v dp. For non-relativistic electrons, v = p/m_e. Do the integral:")
        res = M(r"P_e=\frac{8\pi}{15h^3m_e}p_F^5=\Big(\frac{3}{8\pi}\Big)^{2/3}\frac{h^2}{5m_e}n_e^{5/3}"
                r"=\frac{(3\pi^2)^{2/3}\hbar^2}{5m_e}\,n_e^{5/3}", size=30, color=KEY)
        ne2 = M(r"n_e=\frac{Z}{A}\frac{\rho}{m_p}", size=30, color=KEY)
        grp = VGroup(res, ne2).arrange(DOWN, buff=0.25)
        grp.scale_to_fit_width(min(grp.width, 6.0)).next_to(pe, DOWN, buff=0.45).set_x(3.65)
        kb = key_box(grp)
        self.play(Write(res), FadeIn(ne2), run_time=2)
        self.play(Create(kb))
        self.say("Equation (3): P_e ∝ n_e^(5/3). Look at what is MISSING: temperature. The pressure comes from quantum "
                 "confinement (Pauli + Heisenberg), not from thermal motion.")
        self.clear_stage()

        # cooling comparison
        Tt = ValueTracker(1.0)
        left = np.array([-3.3, 0.3, 0])
        right = np.array([3.3, 0.3, 0])
        ord_star = always_redraw(lambda: glow_star(0.4 + 1.3 * Tt.get_value(), temp_color(4000 + 8000 * Tt.get_value()),
                                                   glow=1.3).move_to(left))
        wd_star = always_redraw(lambda: glow_star(1.0, temp_color(4000 + 20000 * Tt.get_value()), glow=1.3).move_to(right))
        t1 = VGroup(T("ordinary gas star", size=24, weight=BOLD), M(r"P=nkT", size=34)).arrange(DOWN).move_to(left + UP * 2.45)
        t2 = VGroup(T("white dwarf", size=24, weight=BOLD), M(r"P\propto n^{5/3}\ \ (\text{no }T)", size=34)).arrange(DOWN).move_to(right + UP * 2.45)
        th = always_redraw(lambda: T(f"temperature: {100 * Tt.get_value():.0f}%", size=24, color=ACCENT).move_to([0, -2.1, 0]))
        self.play(FadeIn(t1), FadeIn(t2))
        self.add(ord_star, wd_star, th)
        self.say("Let both cool down. The ordinary star loses pressure as it cools and must contract. The white dwarf's "
                 "pressure doesn't care about T: it can cool forever WITHOUT contracting.", wait=0)
        self.play(Tt.animate.set_value(0.02), run_time=6)
        self.catch_up()
        self.remove(ord_star, wd_star, th)
        self.clear_stage()

        # ---------------- 3.3 mass-radius & Chandrasekhar ----------------
        h = T("3.3  Mass–radius relation and the Chandrasekhar limit", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        l1 = M(r"\frac{dP}{dr}=-\frac{GM\rho}{r^2}\;\Rightarrow\;\frac{P_c}{R}\sim\frac{GM}{R^2}\frac{M}{R^3}"
               r"\;\Rightarrow\;P_c\sim\frac{GM^2}{R^4}", size=34)
        l2 = M(r"P\sim\rho^{5/3}\sim\Big(\frac{M}{R^3}\Big)^{5/3}", size=34)
        l3 = M(r"\frac{M^{5/3}}{R^5}\sim\frac{M^2}{R^4}\;\Longrightarrow\;R\propto M^{-1/3}", size=40, color=KEY)
        VGroup(l1, l2, l3).arrange(DOWN, buff=0.45).move_to(UP * 0.5)
        self.play(Write(l1), run_time=2)
        self.say("Hydrostatic equilibrium in scaling form: the central pressure needed to hold up a star of mass M and "
                 "radius R is P_c ~ GM²/R⁴.")
        self.play(Write(l2))
        self.say("Degeneracy supplies P ~ ρ^(5/3) ~ (M/R³)^(5/3).")
        self.play(Write(l3))
        kb = key_box(l3)
        self.play(Create(kb))
        self.say("Equate them: R ∝ M^(−1/3). Surprise: MORE massive white dwarfs are SMALLER. Adding mass squeezes "
                 "the electrons harder, and the star shrinks.")
        self.clear_stage()

        # pressure-balance plot
        ax = Axes(x_range=[0, 2.1, 0.5], y_range=[0, 2.8, 1], x_length=6.3, y_length=4.3, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([-2.6, 0.55, 0])
        P = lambda lr, lp: ax.c2p(lr + 1.5, lp + 1.15)
        xl = T("radius R  (log scale)", size=19, color=SOFT).next_to(ax, DOWN, buff=0.15)
        yl = T("pressure × R⁴  (log scale)", size=19, color=SOFT).rotate(PI / 2).next_to(ax, LEFT, buff=0.15)
        Mt = ValueTracker(0.6)
        rel = ValueTracker(0.0)   # 0 = non-relativistic law, 1 = full (relativistic) law

        # both pressures multiplied by R^4 so that gravity's requirement is a flat line
        def lp_need(lr):
            m = Mt.get_value()
            return 2 * np.log10(m)

        def lp_deg(lr):
            m = Mt.get_value()
            base = np.log10(K2) + 5 / 3 * np.log10(m) - lr
            corr = -0.5 * np.log10(1 + m ** (2 / 3) / 10 ** (2 * lr))
            return base + rel.get_value() * corr

        def curve(f, col):
            pts = [P(lr, f(lr)) for lr in np.linspace(-1.5, 0.6, 120) if -1.15 <= f(lr) <= 1.65]
            return VMobject(stroke_color=col, stroke_width=4).set_points_smoothly(pts) if len(pts) > 2 else VMobject()

        c_need = always_redraw(lambda: curve(lp_need, "#4ea8ff"))
        c_deg = always_redraw(lambda: curve(lp_deg, ORANGE))

        def req():
            m = Mt.get_value()
            r = 1 - rel.get_value()
            r_nr = K2 * m ** (-1 / 3)
            r_f = r_eq_full(m)
            return r * r_nr + (1 - r) * r_f

        def eq_dot():
            r = req()
            if r <= 10 ** -1.5:
                return VGroup()
            lr = np.log10(r)
            return Dot(P(lr, lp_need(lr)), color=WHITE, radius=0.09)

        edot = always_redraw(eq_dot)
        leg = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.5, color="#4ea8ff", stroke_width=5),
                            T("needed against gravity: P·R⁴ ∝ M²", size=19)).arrange(RIGHT),
                     VGroup(Line(ORIGIN, RIGHT * 0.5, color=ORANGE, stroke_width=5),
                            T("degenerate electrons: P·R⁴ ∝ M^(5/3)/R", size=19)).arrange(RIGHT)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.7, 2.4, 0])
        mread = always_redraw(lambda: T(f"M = {Mt.get_value():.2f} M☉", size=28, color=ACCENT).move_to([3.7, 1.35, 0]))
        rread = always_redraw(lambda: T("equilibrium R: " + (f"{req() * RKM:,.0f} km".replace(",", " ") if req() > 0.03
                                                             else "none → COLLAPSE"),
                                        size=24, color=WHITE if req() > 0.03 else KEY).move_to([3.7, 0.75, 0]))
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(leg))
        self.add(c_need, c_deg)
        self.play(FadeIn(edot), FadeIn(mread), FadeIn(rread))
        self.say("Let's see it as a balance. Trick: multiply both pressures by R⁴. Blue (needed against gravity, "
                 "∝ M²/R⁴) becomes FLAT. Orange (degeneracy, ∝ M^(5/3)/R⁵) falls as 1/R. They cross at the "
                 "equilibrium radius.", extra=1)
        self.say("It's stable: squeeze the star (smaller R) and orange wins, pushing it back out; puff it up and blue "
                 "wins, pulling it back in.")
        self.say("Increase the mass: blue rises as M², orange only as M^(5/3), so the crossing slides to SMALLER R — "
                 "that's R ∝ M^(−1/3).",
                 wait=0)
        self.play(Mt.animate.set_value(1.3), run_time=4)
        self.play(Mt.animate.set_value(0.6), run_time=2)
        self.catch_up()
        rel_t = VGroup(T("but as M grows, p_F grows → electrons become relativistic, v → c:", size=21),
                       M(r"P=\tfrac13\!\int n\,p\,c\,dp\;\propto\;n_e^{4/3}\sim\Big(\frac{M}{R^3}\Big)^{4/3}", size=32)
                       ).arrange(DOWN, buff=0.15).move_to([3.4, -0.6, 0])
        rel_t.scale_to_fit_width(min(rel_t.width, 6.8))
        self.play(FadeIn(rel_t))
        self.play(rel.animate.set_value(1.0), run_time=2.5)
        self.say("At high density (small R) the electrons approach the speed of light: v → c instead of p/m_e. Then "
                 "P ∝ n^(4/3) ∝ M^(4/3)/R⁴ — the same R⁻⁴ as gravity — so orange FLATTENS at small R, at height ∝ M^(4/3).",
                 extra=1)
        self.say("Blue rises as M², orange's flat floor only as M^(4/3). Watch what happens as the mass approaches 1.4 M☉...",
                 wait=0)
        self.play(Mt.animate.set_value(1.38), run_time=5, rate_func=linear)
        self.play(Mt.animate.set_value(1.45), run_time=2, rate_func=linear)
        self.catch_up()
        ch = VGroup(M(r"\frac{M^{4/3}}{R^4}\sim\frac{M^2}{R^4}\;:\;R\text{ cancels!}", size=32),
                    M(r"M_{\rm Ch}\approx1.4\,M_\odot\quad(Z/A=1/2)", size=38, color=KEY)).arrange(DOWN, buff=0.5)
        ch.move_to([3.4, -1.0, 0])
        self.play(FadeOut(rel_t), FadeIn(ch[0]))
        self.play(Write(ch[1]), Create(key_box(ch[1])))
        self.say("When both sides scale as R⁻⁴, R cancels: the balance fixes the MASS, not the radius. Only one mass "
                 "works; above it, nothing can stop gravity. This is the Chandrasekhar limit, equation (5).", extra=1)
        self.clear_stage()

        # M-R curve with shrinking white dwarf
        ax2 = Axes(x_range=[0, 1.6, 0.2], y_range=[0, 20000, 5000], x_length=6.4, y_length=4.4, tips=False,
                   axis_config={"stroke_color": GREY_B}).move_to([-2.6, 0.2, 0])
        xl = T("white-dwarf mass  (M☉)", size=19, color=SOFT).next_to(ax2, DOWN, buff=0.45)
        yl = T("radius (km)", size=19, color=SOFT).rotate(PI / 2).next_to(ax2, LEFT, buff=0.75)
        xn = VGroup(*[T(f"{v:g}", size=16, color=SOFT).next_to(ax2.c2p(v, 0), DOWN, buff=0.1) for v in (0.4, 0.8, 1.2, 1.4)])
        yn = VGroup(*[T(f"{v:,}".replace(",", " "), size=16, color=SOFT).next_to(ax2.c2p(0, v), LEFT, buff=0.1)
                      for v in (5000, 10000, 15000, 20000)])
        nr = ax2.plot(lambda m: RKM * K2 * m ** (-1 / 3), x_range=[0.17, 1.6], color=GREY_B, stroke_width=2)
        nr = DashedVMobject(nr, num_dashes=40)
        full = ax2.plot(lambda m: RKM * r_eq_full(m), x_range=[0.12, 1.3999, 0.002], color=KEY, stroke_width=4)
        chl = DashedLine(ax2.c2p(1.4, 0), ax2.c2p(1.4, 19000), color=KEY)
        chlab = T("M_Ch", size=20, color=KEY).next_to(chl, UP, buff=0.05)
        self.play(Create(ax2), FadeIn(xl), FadeIn(yl), FadeIn(xn), FadeIn(yn))
        self.play(Create(nr))
        nrl = M(r"R\propto M^{-1/3}", size=28, color=GREY_B).move_to(ax2.c2p(1.25, 11500))
        self.play(FadeIn(nrl))
        self.play(Create(full), Create(chl), FadeIn(chlab), run_time=2)
        sir = Dot(ax2.c2p(1.0, RKM * r_eq_full(1.0)), color=ACCENT)
        sirl = T("Sirius B", size=18, color=ACCENT).next_to(sir, UR, buff=0.05)
        self.play(FadeIn(sir), FadeIn(sirl))
        mt = ValueTracker(0.3)
        mover = always_redraw(lambda: Dot(ax2.c2p(mt.get_value(), RKM * r_eq_full(mt.get_value())), color=WHITE, radius=0.08))
        scale = 1.6 / 12000
        earth = Circle(radius=6371 * scale, stroke_color="#4ea8ff", stroke_width=2).move_to([4.2, 0.3, 0])
        el = T("Earth (outline)", size=17, color="#4ea8ff").next_to(earth, DOWN, buff=0.08)
        wdc = always_redraw(lambda: Circle(radius=max(RKM * r_eq_full(mt.get_value()) * scale, 0.01), stroke_width=0,
                                           fill_color="#eef3ff", fill_opacity=0.9).move_to([4.2, 0.3, 0]))
        lbl = always_redraw(lambda: T(f"M = {mt.get_value():.2f} M☉", size=24, color=ACCENT).move_to([4.2, 2.6, 0]))
        self.add(earth, el)
        self.play(FadeIn(wdc), FadeIn(mover), FadeIn(lbl))
        self.say("The full mass–radius relation (red): R ∝ M^(−1/3) at low mass (dashed), then the radius plunges to zero "
                 "at the Chandrasekhar mass. On the right, a white dwarf of the current mass, to scale with Earth.", wait=0)
        self.play(mt.animate.set_value(1.398), run_time=8, rate_func=lambda t: t ** 0.8)
        self.catch_up()
        self.clear_stage()

        # progenitors
        bar0 = Rectangle(width=0.9, height=3.6, stroke_width=0, fill_color=temp_color(15000), fill_opacity=0.9)
        bar0.move_to([-3.5, -0.2, 0], aligned_edge=DOWN).shift(DOWN * 1.8)
        l0 = T("progenitor\n≲ 8 M☉", size=22, line_spacing=0.8).next_to(bar0, UP, buff=0.15)
        bar1 = Rectangle(width=0.9, height=0.6, stroke_width=0, fill_color="#eef3ff", fill_opacity=0.9)
        bar1.move_to([2.5, -2.0, 0], aligned_edge=DOWN)
        l1_ = T("white dwarf\n≲ 1.4 M☉\n(typically ~0.6)", size=22, line_spacing=0.8).next_to(bar1, UP, buff=0.15)
        arr = Arrow([-2.6, -0.5, 0], [1.6, -0.5, 0], color=GREY_B)
        al = T("winds + planetary nebula\ncarry away most of the mass", size=20, color=SOFT, line_spacing=0.8).next_to(arr, UP)
        self.play(GrowFromEdge(bar0, DOWN), FadeIn(l0))
        self.play(GrowArrow(arr), FadeIn(al))
        self.play(TransformFromCopy(bar0, bar1), FadeIn(l1_))
        self.say("White dwarfs come from stars born with up to ~8 M☉: they shed most of their mass in winds and the "
                 "planetary nebula, so the remnant core stays below 1.4 M☉.")
        self.end_scene()
