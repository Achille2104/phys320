from common import *

MP = 1.6726e-24
GASX = "#ff8fab"   # hot X-ray gas
KB = 1.3807e-16


def plummer_cluster(N=150, seed=11, rmax=4.0, tmax=30.0, dt=0.02):
    """Test galaxies orbiting in a fixed Plummer potential (G M = 1, a = 1), integrated with leapfrog.
    Positions sampled from the Plummer density, velocities from the exact isotropic Plummer dispersion
    sigma^2(r) = GM / (6 sqrt(r^2 + a^2)), capped below the local escape speed."""
    rng = np.random.default_rng(seed)
    r = []
    while len(r) < N:
        u = rng.random()
        rr = 1 / np.sqrt(u ** (-2 / 3) - 1)
        if rr < rmax:
            r.append(rr)
    r = np.array(r)
    cth = rng.uniform(-1, 1, N)
    ph = rng.uniform(0, TAU, N)
    sth = np.sqrt(1 - cth ** 2)
    pos = np.c_[r * sth * np.cos(ph), r * sth * np.sin(ph), r * cth]
    sig = np.sqrt(1 / (6 * np.sqrt(r ** 2 + 1)))
    vel = rng.normal(0, 1, (N, 3)) * sig[:, None]
    vesc = np.sqrt(2 / np.sqrt(r ** 2 + 1))
    sp = np.linalg.norm(vel, axis=1)
    over = sp > 0.85 * vesc
    vel[over] *= (0.85 * vesc[over] / sp[over])[:, None]

    def acc(p):
        d = (np.sum(p ** 2, axis=1) + 1) ** 1.5
        return -p / d[:, None]

    n = int(tmax / dt) + 1
    P = np.zeros((n, N, 3))
    V = np.zeros((n, N, 3))
    p, v = pos.copy(), vel.copy()
    a = acc(p)
    for i in range(n):
        P[i], V[i] = p, v
        v = v + 0.5 * dt * a
        p = p + dt * v
        a = acc(p)
        v = v + 0.5 * dt * a
    return P, V, dt


def vcol(vz, vmax):
    x = np.clip(vz / vmax, -1, 1)
    if x < 0:
        return interpolate_color(ManimColor("#f2f2f2"), ManimColor("#4ea8ff"), -x)
    return interpolate_color(ManimColor("#f2f2f2"), ManimColor("#ff6b6b"), x)


class S07_Clusters(LessonScene):
    def construct(self):
        self.section(7, "Groups and clusters of galaxies", "Maoz §7.4 · Problem 8.2")
        self.P, self.V, self.dt = plummer_cluster()
        self.groups()
        self.velocities()
        self.virial()
        self.tracers()
        self.budget()
        self.end_scene()

    # ------------------------------------------------------------------
    def groups(self):
        rng = np.random.default_rng(4)

        def blob(n, R, conc, seed):
            r = np.random.default_rng(seed)
            g = VGroup()
            for _ in range(n):
                rr = R * r.random() ** conc
                th = r.uniform(0, TAU)
                rad = r.uniform(0.025, 0.06)
                col = r.choice(["#ffcf99", "#ffe2b8", "#bcd7ff"])
                g.add(Dot([rr * np.cos(th), rr * np.sin(th), 0], radius=rad, color=col).set_opacity(0.9))
            return g

        G1 = blob(28, 1.4, 0.8, 1).move_to([-3.6, 0.6, 0])
        G1.add(spiral_galaxy(R=0.28, pitch=14, n_knots=20, seed=2).move_to([-3.85, 0.75, 0]),
               spiral_galaxy(R=0.22, pitch=16, n_knots=16, seed=3).move_to([-3.2, 0.35, 0]).rotate(0.8))
        G2 = blob(320, 1.75, 1.5, 2).move_to([3.0, 0.45, 0])
        G2.add(elliptical_galaxy(0.22, 0.8).move_to([3.0, 0.45, 0]))
        l1 = VGroup(T("GROUP", size=26, weight=BOLD, color=ACCENT),
                    T("tens of galaxies", size=20)).arrange(DOWN, buff=0.1).move_to([-3.6, -1.35, 0])
        l2 = VGroup(T("CLUSTER", size=26, weight=BOLD, color=ACCENT),
                    T("hundreds to thousands of galaxies", size=20),
                    T("~10¹⁴–10¹⁵ M☉,  a few Mpc across", size=20)).arrange(DOWN, buff=0.1).move_to([3.0, -1.75, 0])
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in G1], lag_ratio=0.03), run_time=2)
        self.play(FadeIn(l1))
        self.say("Galaxies are not scattered at random: they gather in groups of tens of galaxies...")
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in G2], lag_ratio=0.004), run_time=3)
        self.play(FadeIn(l2))
        self.say("... and in clusters of hundreds to thousands, with total masses of 10¹⁴ to 10¹⁵ solar masses, "
                 "spread over a few megaparsecs.")
        ex = VGroup(extra_tag(14),
                    T("Our Milky Way and Andromeda lead the Local Group (~80 mostly dwarf galaxies).\n"
                      "The nearest big cluster, Virgo, is ~17 Mpc away with >1000 galaxies.",
                      size=17, color=SOFT, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        ex.move_to([0, 2.95, 0])
        self.play(FadeIn(ex))
        self.say("Clusters are the largest gravitationally bound objects in the Universe. Question of the section: "
                 "how do we weigh one?", extra=1.0)
        self.clear_stage()

    # ------------------------------------------------------------------
    def cluster_mobs(self, C, S, t, colorize, nshow=None):
        P, V, dt = self.P, self.V, self.dt
        N = P.shape[1]
        rng = np.random.default_rng(5)
        radii = rng.uniform(0.03, 0.06, N)

        def frame():
            i = min(int(t.get_value() / dt), P.shape[0] - 1)
            g = VGroup()
            cz = colorize.get_value()
            ns = N if nshow is None else int(nshow.get_value())
            for k in range(N):
                x, y, _ = P[i, k]
                if x * x + y * y > 4.3 ** 2:
                    continue
                base = ManimColor("#ffe2b8")
                col = interpolate_color(base, vcol(V[i, k, 2], 0.6), cz if k < ns else 0)
                g.add(Dot(C + S * np.array([x, y, 0]), radius=radii[k], color=col))
            return g
        return always_redraw(frame)

    def velocities(self):
        h = T("Weighing a cluster with its galaxies' speeds", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-3.5, 0.15, 0])
        S = 0.5
        t = ValueTracker(0)
        cz = ValueTracker(0)
        nshow = ValueTracker(0)
        cl = self.cluster_mobs(C, S, t, cz, nshow)
        cd = elliptical_galaxy(0.25, 0.8).move_to(C)
        self.add(cl, cd)
        self.say("Here is a model cluster: 150 galaxies orbiting in a common gravitational well, integrated numerically "
                 "with Newton's laws. Each galaxy has its own orbit; together they form a swarm in balance.", wait=0)
        self.play(t.animate.set_value(9), run_time=9, rate_func=linear)
        self.catch_up()
        # line of sight
        eye = VGroup(T("to Earth: we see only the velocity along the line of sight",
                       size=17, color=SOFT)).next_to(C, DOWN, buff=2.3).shift(RIGHT * 0.2)
        kms = 700 / np.std(self.V[0, :, 2])
        self.kms = kms
        plot = Plot(x_range=(-2400, 2400), y_range=(0, 30), width=5.4, height=3.0,
                    xticks=(-2000, -1000, 0, 1000, 2000), yticks=(10, 20, 30),
                    xlabel="line-of-sight velocity (km/s)", ylabel="galaxies", tick_size=18, label_size=20)
        plot.move_to([3.3, 0.0, 0])
        edges = np.linspace(-2400, 2400, 25)
        bw = edges[1] - edges[0]

        def hist():
            i = min(int(t.get_value() / self.dt), self.P.shape[0] - 1)
            n = int(nshow.get_value())
            vz = self.V[i, :n, 2] * kms
            c, _ = np.histogram(vz, edges)
            g = VGroup()
            for k in range(len(c)):
                if c[k] == 0:
                    continue
                x0, x1 = edges[k], edges[k + 1]
                mid = 0.5 * (x0 + x1)
                g.add(Polygon(plot.c2p(x0, 0), plot.c2p(x1, 0), plot.c2p(x1, min(c[k], 30)), plot.c2p(x0, min(c[k], 30)),
                              stroke_width=1, stroke_color=BG, fill_color=vcol(mid / kms, 0.6), fill_opacity=0.85))
            return g

        def sig_txt():
            i = min(int(t.get_value() / self.dt), self.P.shape[0] - 1)
            n = int(nshow.get_value())
            s = np.std(self.V[i, :n, 2] * kms) if n > 2 else 0
            return T(f"measured σ_v ≈ {s:4.0f} km/s   ({n} galaxies)", size=22, color=ACCENT).next_to(plot, UP, buff=0.25)
        hg = always_redraw(hist)
        st = always_redraw(sig_txt)
        self.play(FadeIn(plot), FadeIn(eye))
        self.add(hg, st)
        self.play(cz.animate.set_value(1), run_time=1)
        self.say("A spectrograph measures each galaxy's redshift relative to the cluster mean: blue = coming towards us, "
                 "red = moving away. Collect them one by one in a histogram...", wait=0)
        self.play(nshow.animate.set_value(150), t.animate.set_value(17), run_time=10, rate_func=linear)
        self.catch_up()
        sig = 700
        gx = np.linspace(-2400, 2400, 200)
        gauss = plot.curve(gx, 150 * bw * np.exp(-gx ** 2 / (2 * sig ** 2)) / (np.sqrt(TAU) * sig), color=WHITE, stroke_width=3)
        self.play(Create(gauss))
        self.say("... and they pile up in a bell curve. Its width, the velocity dispersion σ_v, is the cluster's "
                 "thermometer of motion: here about 700 km/s, a typical value for a rich cluster.")
        self.say("The orbits keep changing, but the histogram does not: the swarm is in a steady state, so its kinetic "
                 "energy must be balanced by its gravity. That balance is the virial theorem.", wait=0)
        self.play(t.animate.set_value(26), run_time=7, rate_func=linear)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def virial(self):
        h = T("The virial mass", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        steps = VGroup(
            M(r"2K + W = 0", size=38),
            M(r"K=\tfrac12 M\langle v^2\rangle,\qquad W\approx-\frac{GM^2}{R}", size=36),
            M(r"\Rightarrow\quad \langle v^2\rangle \sim \frac{GM}{R}", size=38),
        ).arrange(DOWN, buff=0.35).move_to([-3.4, 1.15, 0])
        notes = VGroup(
            T("steady swarm: kinetic + gravitational balance", size=17, color=SOFT),
            T("total kinetic energy; binding energy of mass M, size R", size=17, color=SOFT),
            T("the same v² ∼ GM/R as for stars and galaxies", size=17, color=SOFT),
        )
        for s, n in zip(steps, notes):
            n.next_to(s, DOWN, buff=0.08)
        steps[1].shift(DOWN * 0.1)
        notes[1].shift(DOWN * 0.1)
        steps[2].shift(DOWN * 0.2)
        notes[2].shift(DOWN * 0.2)
        for s, n in zip(steps, notes):
            self.play(Write(s), FadeIn(n), run_time=1.2)
        self.say("The virial theorem (the same one used for stars): for a self-gravitating system in equilibrium, twice the "
                 "kinetic energy plus the potential energy is zero.")
        self.say("With kinetic energy ½M⟨v²⟩ and potential energy ≈ −GM²/R, the mass M cancels once: the typical speed "
                 "squared is GM/R. Speeds measure mass.")
        eq = M(r"M_{\rm vir}\sim\frac{\sigma_v^2\,R}{G}", size=52, color=KEY).move_to([3.4, 1.9, 0])
        self.play(Write(eq), Create(key_box(eq, "KEY RESULT  (8)")))
        ex = VGroup(extra_tag(13), T("'∼' hides factors of a few: isotropic orbits give ⟨v²⟩ = 3σ_v², and\n"
                                     "W = −(3/5)GM²/R for a uniform sphere, so M = 5σ_v²R/G.",
                                     size=15, color=SOFT, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        ex.move_to([3.4, 0.35, 0])
        self.play(FadeIn(ex))
        self.say("Replace the typical speed by the measured dispersion σ_v and you get key result (8), the virial mass. "
                 "It is an order-of-magnitude estimate: the '∼' hides factors of a few.")
        self.clear_stage(keep=(h,))
        # example + slider
        eq2 = M(r"M_{\rm vir}\sim\frac{\sigma_v^2\,R}{G}", size=40, color=KEY).move_to([-4.6, 2.35, 0])
        self.play(FadeIn(eq2), Create(key_box(eq2, "(8)")))
        calc = M(r"\frac{(7\times10^{7}\,{\rm cm/s})^2\,(3.08\times10^{24}\,{\rm cm})}{6.67\times10^{-8}}"
                 r"=2.3\times10^{47}\,{\rm g}\approx1.1\times10^{14}\,M_\odot", size=30).move_to([1.6, 2.35, 0])
        self.play(Write(calc), run_time=2)
        self.say("The notes' example: σ_v ≈ 700 km/s and R ≈ 1 Mpc give about 10¹⁴ solar masses.")
        plot = Plot(x_range=(0, 1500), y_range=(0, 6), width=4.6, height=2.6, xticks=(500, 1000, 1500),
                    yticks=(2, 4, 6), xlabel="velocity dispersion σ_v (km/s)", ylabel="M_vir (10¹⁴ M☉)",
                    tick_size=18, label_size=20)
        plot.move_to([-3.5, -0.3, 0])

        def Mv(s, R=1.0):
            return (s * KMS) ** 2 * R * MPC / G_N / MSUN_CGS / 1e14
        c1 = plot.plot(lambda s: Mv(s), color=KEY, stroke_width=3)
        c2 = plot.plot(lambda s: Mv(s, 2.0), x_range=(0, 1150), color=KEY, stroke_width=2).set_stroke(opacity=0.45)
        l1 = T("R = 1 Mpc", size=17, color=KEY).move_to(plot.c2p(1390, 3.2))
        l2 = T("R = 2 Mpc", size=17, color=KEY).set_opacity(0.6).move_to(plot.c2p(820, 5.1))
        sv = ValueTracker(700)
        dot = always_redraw(lambda: Dot(plot.c2p(sv.get_value(), Mv(sv.get_value())), radius=0.08, color=WHITE))
        rd = always_redraw(lambda: VGroup(
            T(f"σ_v = {sv.get_value():4.0f} km/s", size=24),
            T(f"M_vir ≈ {Mv(sv.get_value()):.1f} × 10¹⁴ M☉", size=24, color=ACCENT),
            T(f"stars in it (a few %): ≈ {0.03 * Mv(sv.get_value()) * 100:.0f} × 10¹² M☉", size=18, color=STAR_COL)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([3.7, 0.0, 0]))
        self.play(FadeIn(plot), Create(c1), FadeIn(l1), FadeIn(c2), FadeIn(l2))
        self.add(dot, rd)
        self.say("Mass grows as σ_v squared: double the speeds and the cluster must be four times heavier to hold on to "
                 "its galaxies. A bigger cluster (larger R) needs more mass for the same speeds.", wait=0)
        self.play(sv.animate.set_value(1200), run_time=4)
        self.play(sv.animate.set_value(350), run_time=4)
        self.play(sv.animate.set_value(1000), run_time=3)
        self.catch_up()
        zw = VGroup(extra_tag(13), T("1933: Fritz Zwicky applied exactly this argument to the Coma cluster\n"
                                     "(σ_v ≈ 1000 km/s) and found far more mass than the light suggests:\n"
                                     "the first evidence for 'dunkle Materie', dark matter.",
                                     size=15, color=SOFT, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        zw.to_edge(RIGHT, buff=0.3).set_y(-1.6)
        self.play(FadeIn(zw))
        self.say("The stars in the galaxies account for only a few percent of that mass. Clusters, like galaxies, are "
                 "dominated by something we cannot see.", extra=1.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def tracers(self):
        h = T("Three independent mass tracers", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-3.6, 0.2, 0])
        S = 0.42
        t = ValueTracker(5)
        cz = ValueTracker(1)
        cl = self.cluster_mobs(C, S, t, cz)
        cd = elliptical_galaxy(0.25, 0.8).move_to(C)
        self.add(cl, cd)
        lst = VGroup(T("1. galaxy velocities", size=24, color=ACCENT),
                     T("2. hot X-ray gas", size=24, color=SOFT),
                     T("3. gravitational lensing", size=24, color=SOFT)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        lst.move_to([3.3, 2.1, 0])
        self.play(FadeIn(lst))
        self.say("Tracer 1 is what we just did: the speeds of the galaxies.", wait=0)
        self.play(t.animate.set_value(10), run_time=4, rate_func=linear)
        self.catch_up()
        # X-ray gas: beta model surface brightness S ∝ (1 + (R/rc)^2)^(-3β + 1/2), β = 2/3
        rc = 0.55
        gas = VGroup()
        for k in range(28, 0, -1):
            r = 2.3 * k / 28
            sb = (1 + (r / rc) ** 2) ** (-1.5)
            gas.add(Circle(radius=r, stroke_width=0, fill_color=GASX, fill_opacity=min(0.5 * sb, 0.12) + 0.012).move_to(C))
        gas.set_z_index(-1)
        self.play(FadeIn(gas), lst[0].animate.set_color(SOFT), lst[1].animate.set_color(ACCENT),
                  t.animate.set_value(12), run_time=2, rate_func=linear)
        gl = T("X-ray image: gas at T ∼ 10⁷–10⁸ K", size=18, color=GASX).next_to(C, DOWN, buff=1.95)
        self.play(FadeIn(gl))
        self.say("Tracer 2: the space between the galaxies is filled with hot gas, 10⁷ to 10⁸ K, so hot that it glows in "
                 "X-rays. It sits in hydrostatic equilibrium in the cluster's potential.", wait=0)
        self.play(t.animate.set_value(17), run_time=6, rate_func=linear)
        self.catch_up()
        # hydrostatic parcel
        Pc = np.array([3.3, -0.1, 0])
        box = Square(0.7, color=GASX, fill_opacity=0.35, stroke_width=2).move_to(Pc)
        up = Arrow(Pc + DOWN * 1.2, Pc + DOWN * 0.38, buff=0, color=GASX, stroke_width=5)
        dn = Arrow(Pc + UP * 1.0, Pc + UP * 0.38, buff=0, color=GASX, stroke_width=3)
        gr = Arrow(Pc + RIGHT * 0.0, Pc + DOWN * 0.95, buff=0, color=DM_COL, stroke_width=4).shift(RIGHT * 0.65)
        lbls = VGroup(T("P(r)", size=17, color=GASX).next_to(up, LEFT, buff=0.1),
                      T("P(r+dr)", size=17, color=GASX).next_to(dn, LEFT, buff=0.1),
                      T("gravity", size=17, color=DM_COL).next_to(gr, RIGHT, buff=0.1),
                      T("outward ↑", size=15, color=SOFT).move_to(Pc + UP * 1.3 + RIGHT * 1.3))
        hs = M(r"\frac{dP}{dr}=-\rho\,\frac{GM(<r)}{r^2}", size=32).move_to([3.3, -1.75, 0])
        self.play(FadeIn(box), GrowArrow(up), GrowArrow(dn), GrowArrow(gr), FadeIn(lbls))
        self.play(Write(hs))
        self.say("Each parcel of gas is held up by the pressure difference below and above it, against gravity, just like "
                 "the gas inside a star. Measure the temperature and density profile, and this equation gives M(<r).")
        self.play(FadeOut(VGroup(box, up, dn, gr, lbls)), hs.animate.move_to([3.3, 0.55, 0]))
        est = VGroup(extra_tag(13),
                     M(r"kT\sim\mu m_p\sigma_v^2", size=32),
                     T(f"μ ≈ 0.6, σ_v = 700 km/s  →  T ≈ {0.6 * MP * (700 * KMS) ** 2 / KB / 1e7:.1f} × 10⁷ K",
                       size=18, color=SOFT)).arrange(DOWN, buff=0.12).move_to([3.3, -1.2, 0])
        self.play(FadeIn(est))
        self.say("Rough check: a gas particle in the same well moves about as fast as the galaxies, so kT ≈ μ m_p σ_v², "
                 "giving T ≈ 4 × 10⁷ K: exactly the observed X-ray temperatures.")
        self.play(FadeOut(est), FadeOut(hs), lst[1].animate.set_color(SOFT), lst[2].animate.set_color(ACCENT))
        # lensing arcs
        arcs = VGroup()
        rng = np.random.default_rng(8)
        for k in range(7):
            r = rng.uniform(1.05, 1.9)
            a0 = rng.uniform(0, TAU)
            arcs.add(Arc(radius=r, start_angle=a0, angle=rng.uniform(0.35, 0.7), color="#9fd3ff",
                         stroke_width=rng.uniform(3, 5.5)).move_arc_center_to(C))
        self.play(LaggedStart(*[Create(a) for a in arcs], lag_ratio=0.2), t.animate.set_value(20), run_time=3, rate_func=linear)
        ll = T("arcs: background galaxies, bent by\nthe cluster's mass (Section 8)", size=17, color="#9fd3ff", line_spacing=0.85).move_to([3.3, 1.0, 0])
        self.play(FadeIn(ll))
        self.say("Tracer 3: the cluster's gravity bends light from galaxies far behind it into arcs. Lensing weighs ALL "
                 "the mass, dark or not, without assuming equilibrium. We work it out in Section 8.")
        # agreement bars
        bars = VGroup()
        vals = [("velocities", 1.0), ("X-ray gas", 0.92), ("lensing", 1.07)]
        for k, (name, v) in enumerate(vals):
            y = -0.15 - 0.55 * k
            b = Rectangle(width=3.0 * v, height=0.32, stroke_width=0, fill_color=ACCENT, fill_opacity=0.8)
            b.move_to([1.6 + 1.5 * v, y, 0])
            n = T(name, size=18).next_to([1.5, y, 0], LEFT, buff=0.1)
            bars.add(VGroup(n, b))
        light = Rectangle(width=0.1, height=0.32, stroke_width=0, fill_color=STAR_COL, fill_opacity=0.9).move_to([1.65, -1.8, 0])
        lightn = T("starlight", size=18, color=STAR_COL).next_to([1.5, -1.8, 0], LEFT, buff=0.1)
        cap = T("mass estimates (schematic)", size=15, color=SOFT).move_to([3.1, 0.35, 0])
        self.play(FadeIn(cap), *[GrowFromEdge(b[1], LEFT) for b in bars], *[FadeIn(b[0]) for b in bars], run_time=1.5)
        self.play(FadeIn(lightn), GrowFromEdge(light, LEFT))
        self.say("Three completely different physical methods agree on the cluster mass, and all three give far more than "
                 "the starlight can account for.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def budget(self):
        h = T("What is a cluster made of?", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        fr = [("stars", 3, STAR_COL), ("hot gas", 15, GASX), ("dark matter", 82, DM_COL)]
        sq = VGroup(*[Square(0.27, stroke_width=1, stroke_color=BG) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.04)
        sq.move_to([-3.4, 0.25, 0])
        for s in sq:
            s.set_fill(GREY_D, 0.4)
        self.play(FadeIn(sq))
        bar = VGroup()
        x0 = 0.7
        W = 5.8
        k0 = 0
        texts = VGroup()
        for name, pct, col in fr:
            seg = Rectangle(width=W * pct / 100, height=0.55, stroke_width=0, fill_color=col, fill_opacity=0.9)
            seg.move_to([x0 + W * (k0 + pct / 2) / 100, 1.5, 0])
            bar.add(seg)
            k0 += pct
        labs = [T("stars: a few %", size=20, color=STAR_COL),
                T("hot gas: ≈ 15%", size=20, color=GASX),
                T("dark matter: the rest (≈ 80%)", size=20, color=DM_COL)]
        labs[0].move_to([1.6, 0.75, 0]).align_to([x0, 0, 0], LEFT)
        labs[1].next_to(labs[0], DOWN, aligned_edge=LEFT, buff=0.2)
        labs[2].next_to(labs[1], DOWN, aligned_edge=LEFT, buff=0.2)
        k = 0
        caps = ["Stars, all the galaxies we can see, make up only a few percent of a cluster's mass...",
                "... the hot X-ray gas about 15%: there is about five times more normal matter BETWEEN the galaxies "
                "than IN them...",
                "... and the rest, about 80%, is dark matter."]
        for (name, pct, col), seg, lab, c in zip(fr, bar, labs, caps):
            anims = [s.animate.set_fill(col, 0.9) for s in sq[k:k + pct]]
            k += pct
            self.play(LaggedStart(*anims, lag_ratio=0.02), GrowFromEdge(seg, LEFT), FadeIn(lab), run_time=1.5)
            self.say(c)
        ex = VGroup(extra_tag(13), T("Gas/(gas + stars + DM) ≈ 0.15–0.18 is close to the cosmic baryon fraction\n"
                                     "measured from the microwave background (≈ 0.16): clusters are fair\n"
                                     "samples of the Universe.", size=16, color=SOFT, line_spacing=0.85)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        ex.to_edge(RIGHT, buff=0.3).set_y(-1.25)
        self.play(FadeIn(ex))
        self.say("Same story as in rotation curves (Section 3), now on scales a thousand times larger: most of the mass "
                 "does not shine.", extra=1.0)
        self.clear_stage()
