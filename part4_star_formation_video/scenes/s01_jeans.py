from common import *


def jeans_mass(n, Tk, mu=2.0):
    """Eq. (2) of the notes, in solar masses (n in cm^-3, mean particle mass mu m_p)."""
    m = mu * M_P
    rho = n * m
    return (3 * K_B * Tk / (G_CGS * m)) ** 1.5 * (3 / (4 * np.pi * rho)) ** 0.5 / MSUN_CGS


def nbody(sigma, seed=7, Lx=5.6, Ly=4.0, nx=16, ny=11, Tend=1.8, dt=0.005, every=4):
    """2-D periodic N-body run (3-D 1/r^2 force law, softened, nearest image).
    sigma = random 'thermal' velocity dispersion.  Returns a list of position arrays."""
    rng = np.random.default_rng(seed)
    a = Lx / nx
    X, Y = np.meshgrid((np.arange(nx) + 0.5) * a, (np.arange(ny) + 0.5) * Ly / ny)
    pos = np.c_[X.ravel(), Y.ravel()]
    disp = np.zeros_like(pos)
    for _ in range(8):   # a smooth, small, long-wavelength perturbation
        kx = 2 * np.pi * rng.integers(1, 3) / Lx
        ky = 2 * np.pi * rng.integers(1, 3) / Ly
        ph = rng.uniform(0, 2 * np.pi)
        s = np.sin(kx * pos[:, 0] + ky * pos[:, 1] + ph)
        disp += 0.05 * np.c_[kx * s, ky * s] / np.hypot(kx, ky)
    pos = pos + disp
    vel = rng.normal(0, sigma, pos.shape)
    eps = 0.15

    def acc(p):
        d = p[None, :, :] - p[:, None, :]
        d[..., 0] -= Lx * np.round(d[..., 0] / Lx)
        d[..., 1] -= Ly * np.round(d[..., 1] / Ly)
        r2 = (d ** 2).sum(-1) + eps ** 2
        np.fill_diagonal(r2, np.inf)
        return 0.5 * (d / r2[..., None] ** 1.5).sum(1)

    frames = [pos.copy()]
    A = acc(pos)
    for i in range(int(Tend / dt)):
        vel += 0.5 * dt * A
        pos += dt * vel
        pos[:, 0] %= Lx
        pos[:, 1] %= Ly
        A = acc(pos)
        vel += 0.5 * dt * A
        if i % every == every - 1:
            frames.append(pos.copy())
    return frames


class S01_Jeans(LessonScene):
    def construct(self):
        self.section(1, "Gravitational instability and the Jeans criterion", "lecture Oct. 27 · Maoz §5.1")
        self.lattice()
        self.cold_vs_hot()
        self.derivation()
        self.energy_plot()
        self.numbers()
        self.end_scene()

    # ------------------------------------------------------------------ 1.1
    def lattice(self):
        h = T("1.1  Why uniform matter is unstable", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        a = 0.62
        # source lattice (much bigger than the screen) and displayed particles
        I, J = np.meshgrid(np.arange(-30, 31), np.arange(-22, 23))
        src0 = np.c_[I.ravel(), J.ravel()].astype(float) * a
        shown = (np.abs(I.ravel()) <= 7) & (np.abs(J.ravel()) <= 3)
        lam = 8 * a
        eps = ValueTracker(0.0)
        origin = np.array([0, -0.15, 0])

        def positions(e):
            p = src0.copy()
            p[:, 0] += e * np.sin(2 * np.pi * src0[:, 0] / lam)   # a compressional (sound-like) wave
            return p

        def forces(p):
            q = p[shown]
            d = p[None, :, :] - q[:, None, :]
            r2 = (d ** 2).sum(-1)
            r2[r2 < 1e-9] = np.inf
            return (d / r2[..., None] ** 1.5).sum(1)

        F0 = forces(positions(0.0))      # finite-lattice edge pull; subtracted so the uniform grid feels 0
        Fmax = np.abs(forces(positions(0.13)) - F0).max()
        scale = 0.45 / Fmax              # longest arrow = 0.45 units at the first perturbation shown

        def draw():
            p = positions(eps.get_value())
            F = forces(p) - F0
            dots, arrows = VGroup(), VGroup()
            for (x, y), (fx, fy) in zip(p[shown], F):
                c = origin + np.array([x, y, 0])
                dots.add(Dot(c, radius=0.06, color="#cfd6e4"))
                L = float(np.clip(scale * fx, -0.6, 0.6))
                if abs(L) > 0.04:
                    arrows.add(Arrow(c, c + np.array([L, 0, 0]), buff=0, stroke_width=4, color=KEY,
                                     max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=20))
            return VGroup(dots, arrows)

        grid = always_redraw(draw)
        self.play(FadeIn(grid))
        self.say("Picture a perfectly uniform grid of equal masses m, spacing a. Each mass is pulled equally in "
                 "every direction, so the net force on it is exactly zero. A perfect, but fragile, balance.")
        self.play(eps.animate.set_value(0.13), run_time=3)
        dens = T("denser", size=20, color=ACCENT)
        dens2 = dens.copy()
        thin = T("thinner", size=20, color=SOFT)
        # compressions where d(disp)/dx < 0, i.e. at x = lam/2 (mod lam)
        dens.move_to(origin + np.array([-lam / 2, 2.35, 0]))
        dens2.move_to(origin + np.array([lam / 2, 2.35, 0]))
        thin.move_to(origin + np.array([0, 2.35, 0]))
        self.play(FadeIn(dens), FadeIn(dens2), FadeIn(thin))
        self.say("Now perturb it slightly, like a sound wave. Where the masses come closer (a′ < a), the attraction "
                 "Gm²/a′² grows; where they separate, it weakens. The red arrows are the net forces, computed by "
                 "summing Gm²/r² over a lattice far larger than the screen.", extra=1)
        self.say("Every arrow points TOWARDS the dense regions. The overdensities pull in more matter, become denser, "
                 "and pull even harder: a runaway. Gravity amplifies any non-uniformity — the rich get richer.")
        self.play(eps.animate.set_value(0.26), run_time=2.5)
        self.say("Thermal pressure resists: compressed gas is pushed back out. The Jeans criterion says who wins.")
        self.play(FadeOut(grid), FadeOut(VGroup(dens, dens2, thin)), FadeOut(h))
        self.remove(grid)

    def cold_vs_hot(self):
        h = T("Gravity vs pressure — a numerical experiment", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        Lx, Ly = 5.6, 4.0
        runs = [nbody(0.0), nbody(3.5)]
        centres = [np.array([-3.25, 0.15, 0]), np.array([3.25, 0.15, 0])]
        titles = ["cold gas  (no random motions)", "hot gas  (fast random motions)"]
        cols = ["#ffb36b", "#9fbfff"]
        # shift each box (it is periodic) so that its densest clump sits away from the edges
        shifts = []
        for fr in runs:
            last = fr[-1]
            H, xe, ye = np.histogram2d(last[:, 0], last[:, 1], bins=(8, 6), range=[[0, Lx], [0, Ly]])
            ix, iy = np.unravel_index(np.argmax(H), H.shape)
            shifts.append(np.array([Lx / 2 - (xe[ix] + xe[ix + 1]) / 2, Ly / 2 - (ye[iy] + ye[iy + 1]) / 2]))
        k = ValueTracker(0)
        boxes = VGroup()
        for c, t, col in zip(centres, titles, cols):
            r = Rectangle(width=Lx, height=Ly, stroke_color=GREY_B, stroke_width=1.5).move_to(c)
            boxes.add(r, T(t, size=20, color=col).next_to(r, UP, buff=0.12))

        def make(i):
            def f():
                p = runs[i][int(round(k.get_value()))]
                p = (p + shifts[i]) % np.array([Lx, Ly])
                g = VGroup(*[Dot(centres[i] + np.array([x - Lx / 2, y - Ly / 2, 0]), radius=0.045, color=cols[i])
                             for x, y in p])
                return g
            return f

        dots = [always_redraw(make(0)), always_redraw(make(1))]
        clock = always_redraw(lambda: T(f"time = {k.get_value() / (len(runs[0]) - 1) * 1.8:.2f}  (free-fall units)",
                                        size=18, color=SOFT).move_to([-3.25, -2.2, 0]))
        self.play(FadeIn(boxes), FadeIn(dots[0]), FadeIn(dots[1]), FadeIn(clock))
        self.say("Same particles, same tiny initial ripple, gravity only. On the left they start at rest; on the right "
                 "each has a random velocity, which is what temperature means. Both boxes are periodic.", extra=1)
        self.play(k.animate.set_value(len(runs[0]) - 1), run_time=10, rate_func=linear)
        self.say("Cold gas collapses into dense clumps. Hot gas stays spread out: the random motions carry particles "
                 "out of the overdensities faster than gravity can pull them in. That is pressure.")
        tag = extra_tag(text="EXTRA CONTEXT: a 2-D N-body simulation, not in the notes").move_to([3.25, -2.2, 0])
        self.play(FadeIn(tag))
        self.wait(1.5)
        self.clear_stage()

    # ------------------------------------------------------------------ 1.2
    def derivation(self):
        h = T("1.2  Derivation (energy method)", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        C = np.array([-4.6, 0.2, 0])
        R = 1.5
        cloud = Circle(radius=R, fill_color=MOLEC, fill_opacity=0.45, stroke_color="#b9a8ff").move_to(C)
        rng = np.random.default_rng(1)
        gas = VGroup(*[Dot(C + np.array([r * np.cos(t), r * np.sin(t), 0]), radius=0.03, color="#d9d0ff")
                       for r, t in zip(R * np.sqrt(rng.uniform(0, 0.95, 70)), rng.uniform(0, 2 * PI, 70))])
        rad = Line(C, C + R * RIGHT, color=ACCENT)
        rl = M("r", size=32, color=ACCENT).next_to(rad, UP, buff=0.05)
        props = T("mass M, density ρ, temperature T\nideal gas, mean particle mass m̄", size=18, color=SOFT,
                  line_spacing=0.8).next_to(cloud, DOWN, buff=0.3)
        shell = Annulus(inner_radius=R, outer_radius=R + 0.22, fill_color=ACCENT, fill_opacity=0.35,
                        stroke_width=0).move_to(C)
        dr = T("contract by dr", size=18, color=ACCENT).next_to(shell, UP, buff=0.08)
        self.play(FadeIn(cloud), FadeIn(gas), Create(rad), FadeIn(rl), FadeIn(props))
        self.say("Take a uniform spherical cloud of radius r, density ρ and temperature T, made of ideal gas with mean "
                 "particle mass m̄. Let it contract a little, by dr. Two energies change.")
        self.play(FadeIn(shell), FadeIn(dr))
        self.play(cloud.animate.scale(0.87), gas.animate.scale(0.87, about_point=C), run_time=1.2)
        X = 1.55
        e1 = M(r"|E_{\rm gr}|\sim\frac{GM^2}{r}\;\Rightarrow\;|dE_{\rm gr}|=\frac{GM^2}{r^2}\,dr", size=34)
        e1.move_to([X, 2.3, 0])
        self.play(Write(e1))
        self.say("Gravity: the binding energy of the cloud is about GM²/r. Shrinking by dr releases |dE_gr| = (GM²/r²) dr. "
                 "This energy goes into heating the gas.")
        e2 = M(r"|dE_{\rm th}|=P\,dV=nkT\,4\pi r^2dr,\qquad n=\frac{M}{\bar m\,\frac43\pi r^3}", size=32)
        e3 = M(r"|dE_{\rm th}|=\frac{M}{\bar m\,\frac43\pi r^3}\,kT\,4\pi r^2dr=\frac{3MkT}{\bar m}\,\frac{dr}{r}", size=32)
        VGroup(e2, e3).arrange(DOWN, buff=0.22).next_to(e1, DOWN, buff=0.25)
        self.play(Write(e2))
        self.say("Pressure: compressing the gas costs work P dV, with dV = 4πr² dr and P = nkT. The number density is "
                 "the number of particles, M/m̄, divided by the volume.")
        self.play(Write(e3))
        self.say("The r² cancels against the r³ and leaves |dE_th| = (3MkT/m̄) dr/r. This is the heat the gas must get rid of, or "
                 "absorb, to keep contracting.")
        e4 = M(r"|dE_{\rm gr}|>|dE_{\rm th}|\;\Longleftrightarrow\;\frac{GM^2}{r^2}>\frac{3MkT}{\bar m\,r}", size=34)
        e4.next_to(e3, DOWN, buff=0.25)
        self.play(Write(e4))
        self.say("Collapse proceeds if gravity releases more energy than pressure can absorb.")
        intu = M(r"\Longleftrightarrow\;\frac{GM\bar m}{r}>3kT", size=34, color=ACCENT).next_to(e4, DOWN, buff=0.2)
        intu.shift(LEFT * 1.0)
        intu_l = T("gravitational energy per particle\n> thermal energy per particle", size=18, color=ACCENT,
                   line_spacing=0.8).next_to(intu, RIGHT, buff=0.3)
        self.play(Write(intu), FadeIn(intu_l))
        self.say("Multiply both sides by r/M: the condition reads GMm̄/r > 3kT. Each particle must be more tightly bound by "
                 "gravity than its thermal kinetic energy (~kT). Same logic as an escape speed: cold, slow particles stay.",
                 extra=1)
        self.play(FadeOut(VGroup(e1, e2, e3)), VGroup(e4, intu, intu_l).animate.move_to([X, 1.7, 0]))
        res = M(r"M_J=\frac{3kT}{G\bar m}\,r,\qquad r_J=\frac{GM\bar m}{3kT}", size=44, color=KEY)
        res.move_to([X, -0.05, 0])
        kb = key_box(res, "KEY RESULT  (1)")
        self.play(Write(res), Create(kb))
        expl = T("collapse if  M > M_J  at given r,\nor if  r < r_J  at given M", size=21, line_spacing=0.85)
        expl.next_to(kb, DOWN, buff=0.3)
        self.play(FadeIn(expl))
        self.say("Solving for M gives the Jeans mass: at a given radius, a cloud heavier than M_J collapses. Solving for r "
                 "gives the Jeans length: a cloud of given mass collapses once it is smaller than r_J. Equation (1).",
                 extra=1)
        self.clear_stage()

        # ---- eliminate r --------------------------------------------------
        h = T("1.2  The commonly used form", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        s1 = M(r"M=\tfrac43\pi r^3\rho\;\Rightarrow\;r=\left(\frac{3M}{4\pi\rho}\right)^{1/3}", size=34)
        s2 = M(r"M>\frac{3kT}{G\bar m}\left(\frac{3M}{4\pi\rho}\right)^{1/3}\;\Rightarrow\;"
               r"M^{2/3}>\frac{3kT}{G\bar m}\left(\frac{3}{4\pi\rho}\right)^{1/3}", size=34)
        s3 = M(r"\rho_J=\frac{3}{4\pi M^2}\left(\frac{3kT}{G\bar m}\right)^3,\qquad "
               r"M_J=\left(\frac{3kT}{G\bar m}\right)^{3/2}\left(\frac{3}{4\pi\rho}\right)^{1/2}"
               r"\propto T^{3/2}\rho^{-1/2}", size=38, color=KEY)
        VGroup(s1, s2, s3).arrange(DOWN, buff=0.5).move_to(UP * 0.6)
        self.play(Write(s1))
        self.say("Radius is not something we measure easily for a clump; density is. Eliminate r using M = (4/3)πr³ρ.")
        self.play(Write(s2))
        self.say("Substitute and collect the powers of M: M^(1 − 1/3) = M^(2/3) on the left.")
        self.play(Write(s3), run_time=2)
        kb = key_box(s3, "KEY RESULT  (2)")
        self.play(Create(kb))
        self.say("Raise to the power 3/2: M_J ∝ T^(3/2) ρ^(−1/2). Read for ρ instead, it is the critical density ρ_J above which "
                 "a cloud of mass M collapses. Equation (2).")
        why = bullet_list(["hotter gas → more pressure → bigger M_J (harder to collapse)",
                           "denser gas → stronger gravity → smaller M_J (easier to collapse)"], size=22)
        why.next_to(kb, DOWN, buff=0.45)
        self.play(FadeIn(why, lag_ratio=0.4))
        self.say("Both trends make sense: heat fights collapse, density helps it. Star formation needs gas that is COLD and DENSE.")
        self.clear_stage()

    def energy_plot(self):
        h = T("Who wins? Both energies as the cloud shrinks", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((0.1, 10), (0.01, 100), width=6.2, height=4.0, x_label="cloud radius  r / r_J   (M, T fixed)",
                     y_label="energy per dr  (units of value at r_J)", x_ticks=[0.1, 1, 10], y_ticks=[0.01, 1, 100],
                     tick_fmt_x=lambda v: T(f"{v:g}", size=18, color=SOFT))
        lp.move_to([2.4, 0.05, 0])
        g = lp.plot(lambda x: x ** -2, (0.1, 10), color=KEY, stroke_width=4)
        th = lp.plot(lambda x: x ** -1, (0.1, 10), color="#9fbfff", stroke_width=4)
        gl = M(r"|dE_{\rm gr}|\propto r^{-2}", size=28, color=KEY).move_to(lp.c2p(0.75, 30))
        tl = M(r"|dE_{\rm th}|\propto r^{-1}", size=28, color="#9fbfff").move_to(lp.c2p(3.6, 1.4))
        self.play(Create(lp), run_time=1)
        self.play(Create(g), Create(th), FadeIn(gl), FadeIn(tl))
        self.say("At fixed mass and temperature, gravity's energy release grows as 1/r², pressure's as only 1/r. "
                 "The two curves must cross — exactly at r = r_J.")
        rj = DashedLine(lp.c2p(1, 0.01), lp.c2p(1, 100), color=ACCENT)
        rjl = T("r_J", size=20, color=ACCENT).next_to(lp.c2p(1, 100), UP, buff=0.05)
        self.play(Create(rj), FadeIn(rjl))
        lr = ValueTracker(np.log10(5.0))
        C = np.array([-4.3, 0.3, 0])

        def cloud():
            r = 10 ** lr.get_value()
            rad = 0.35 + 0.55 * (np.log10(r) + 1)
            col = KEY if r < 1 else "#9fbfff"
            c = Circle(radius=rad, fill_color=MOLEC, fill_opacity=0.5, stroke_color=col, stroke_width=3).move_to(C)
            ratio = 1 / r
            verdict = "COLLAPSES" if r < 1 else "pressure holds it up"
            t1 = T(f"r = {r:.2f} r_J", size=22).move_to(C + DOWN * 1.95)
            t2 = T(f"|dE_gr| / |dE_th| = r_J / r = {ratio:.2f}", size=20, color=SOFT).next_to(t1, DOWN, buff=0.12)
            t3 = T(verdict, size=24, weight=BOLD, color=col).move_to(C + UP * 1.9)
            p1 = Dot(lp.c2p(r, r ** -2), color=KEY, radius=0.08)
            p2 = Dot(lp.c2p(r, r ** -1), color="#9fbfff", radius=0.08)
            v = Line(lp.c2p(r, 0.01), lp.c2p(r, 100), color=WHITE, stroke_width=1.5, stroke_opacity=0.6)
            return VGroup(c, t1, t2, t3, v, p1, p2)

        cl = always_redraw(cloud)
        self.play(FadeIn(cl))
        self.say("Slide the radius. A big, diffuse cloud: pressure absorbs everything gravity releases. Squeeze it below r_J "
                 "and the balance flips.", wait=0)
        self.play(lr.animate.set_value(np.log10(0.3)), run_time=6, rate_func=there_and_back_with_pause)
        self.play(lr.animate.set_value(np.log10(0.25)), run_time=3)
        self.catch_up()
        self.say("Once r < r_J, every further contraction releases MORE surplus energy than the last — the collapse "
                 "runs away, provided the gas can radiate that heat away (more on that in 1.3).")
        self.clear_stage()

    def numbers(self):
        h = T("Molecular clouds: the numbers", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        lp = LogPlot((10, 1e6), (0.3, 3e4), width=6.4, height=4.0, x_label="number density n  (cm⁻³)",
                     y_label="Jeans mass  M_J  (M☉)", x_ticks=[10, 100, 1e3, 1e4, 1e5, 1e6],
                     y_ticks=[1, 10, 100, 1e3, 1e4])
        lp.move_to([2.1, 0.1, 0])
        self.play(Create(lp))
        lines = VGroup()
        for Tk, col in ((10, "#9fbfff"), (20, ACCENT), (100, "#ff9f43")):
            c = lp.plot(lambda n, Tk=Tk: jeans_mass(n, Tk), (10, 1e6), color=col, stroke_width=3)
            lab = T(f"T = {Tk} K", size=17, color=col).next_to(c.get_end(), RIGHT, buff=0.1)
            lines.add(VGroup(c, lab))
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.3), run_time=2)
        self.say("Here is equation (2) evaluated for molecular hydrogen, m̄ = 2m_p, at three temperatures. On log–log axes "
                 "M_J ∝ n^(−1/2) is a straight line of slope −1/2; heating the gas raises the whole line as T^(3/2).",
                 extra=1)
        # worked numbers
        w = VGroup(M(r"T=20\,{\rm K},\;\bar m=2m_p", size=28),
                   M(r"n=10^4\,{\rm cm^{-3}}\Rightarrow\rho=3.3\times10^{-20}\,{\rm g\,cm^{-3}}", size=28),
                   M(r"M_J\approx10\,M_\odot", size=34, color=KEY),
                   M(r"n=10^2\,{\rm cm^{-3}}\Rightarrow M_J\approx100\,M_\odot", size=28, color=KEY)
                   ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).scale(0.9).move_to([-4.6, 1.3, 0])
        self.play(FadeIn(w, lag_ratio=0.3))
        for n in (1e4, 1e2):
            d = Dot(lp.c2p(n, jeans_mass(n, 20)), color=KEY, radius=0.09)
            self.play(Flash(d, color=KEY), FadeIn(d))
        self.say("The notes' numbers: at 20 K and n = 10⁴ cm⁻³, M_J ≈ 10 M☉; at n = 10² cm⁻³, ≈ 100 M☉. A giant molecular "
                 "cloud has 10⁴–10⁶ M☉, far above M_J. Cold, dense clouds are unstable.")
        # live calculator
        lT = ValueTracker(20.0)
        ln = ValueTracker(4.0)
        s1, k1 = slider("T", (5, 120), lT, width=2.0, fmt=lambda v: f"{v:.0f} K")
        s2, k2 = slider("n", (1, 6), ln, width=2.0, fmt=lambda v: sci(v) + " cm⁻³", log=True)
        VGroup(s1, s2).arrange(DOWN, aligned_edge=RIGHT, buff=0.45).move_to([-5.3, -1.1, 0])
        k1.update()
        k2.update()

        def live():
            n, Tk = 10 ** ln.get_value(), lT.get_value()
            mj = jeans_mass(n, Tk)
            d = Dot(lp.c2p(n, min(max(mj, 0.3), 3e4)), color=WHITE, radius=0.1)
            ring = Circle(radius=0.17, color=WHITE).move_to(d)
            rho = n * 2 * M_P
            rj = (3 * mj * MSUN_CGS / (4 * np.pi * rho)) ** (1 / 3) / PC_CGS
            ms = f"{mj:.3g}" if mj < 1000 else f"{mj:,.0f}".replace(",", " ")
            t = T(f"M_J = {ms} M☉    r_J ≈ {rj:.2g} pc", size=22, color=WHITE)
            t.move_to([-4.4, -2.2, 0])
            return VGroup(d, ring, t)

        lv = always_redraw(live)
        self.play(FadeIn(s1), FadeIn(s2), FadeIn(k1), FadeIn(k2), FadeIn(lv))
        self.say("Try it. Make the gas denser: M_J falls. Warm it up: M_J climbs steeply.", wait=0)
        self.play(ln.animate.set_value(5.5), run_time=3)
        self.play(lT.animate.set_value(100), run_time=3)
        self.play(ln.animate.set_value(1.5), run_time=3)
        self.catch_up()
        tag = extra_tag(text="EXTRA CONTEXT").move_to([-5.6, -0.3, 0])
        self.play(FadeIn(tag))
        self.say("Warmer, thinner gas (T ~ 100 K, n ~ 30 cm⁻³, like the atomic ISM of §4) would need thousands of solar masses in one "
                 "clump to collapse. That is why stars form in the cold molecular phase, not in the diffuse ISM.", extra=1)
        self.play(ln.animate.set_value(4.0), lT.animate.set_value(20), run_time=2.5)
