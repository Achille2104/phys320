from common import *
from s01_jeans import jeans_mass


def infall(N=420, Om=0.12, seed=2, Tend=9.0, dt=0.002, every=25):
    """Ballistic infall of a uniformly rotating cloud onto a point mass (G M = 1).
    Each parcel keeps its specific angular momentum j = Omega R0^2; it sticks to the
    mid-plane where it meets the parcels from the other side, then orbits there."""
    rng = np.random.default_rng(seed)
    r0 = 3.0 * rng.uniform(0.15, 1, N) ** (1 / 3)
    mu = rng.uniform(-1, 1, N)
    mu = np.where(np.abs(mu) < 0.08, np.sign(mu + 1e-9) * 0.08, mu)
    ph = rng.uniform(0, 2 * np.pi, N)
    s = np.sqrt(1 - mu ** 2)
    p = np.c_[r0 * s * np.cos(ph), r0 * s * np.sin(ph), r0 * mu]
    v = np.c_[-Om * p[:, 1], Om * p[:, 0], np.zeros(N)]
    landed = np.zeros(N, bool)
    Rl, phl, tl = np.zeros(N), np.zeros(N), np.zeros(N)
    out = []
    t = 0.0
    for i in range(int(Tend / dt)):
        act = ~landed
        r = np.linalg.norm(p[act], axis=1)
        a = -p[act] / np.maximum(r, 0.03)[:, None] ** 3
        zold = p[act, 2].copy()
        v[act] += a * dt
        p[act] += v[act] * dt
        idx = np.where(act)[0]
        hit = (np.sign(p[idx, 2]) != np.sign(zold)) | (np.linalg.norm(p[idx], axis=1) < 0.06)
        for k in idx[hit]:
            landed[k] = True
            Rl[k] = np.hypot(p[k, 0], p[k, 1])
            phl[k] = np.arctan2(p[k, 1], p[k, 0])
            tl[k] = t
        t += dt
        L = landed
        w = 1 / np.maximum(Rl[L], 0.05) ** 1.5
        ang = phl[L] + w * (t - tl[L])
        p[L] = np.c_[Rl[L] * np.cos(ang), Rl[L] * np.sin(ang), np.zeros(L.sum())]
        if i % every == 0:
            out.append((p.copy(), landed.copy(), Rl.copy()))
    return out


def freefall_curve(n=200):
    """Exact pressureless collapse of a uniform sphere: r = r0 cos^2(eta),
    t = tau_ff (2/pi) (eta + sin(eta) cos(eta)).  Returns (t/tau_ff, r/r0)."""
    eta = np.linspace(0, np.pi / 2, n)
    return (2 / np.pi) * (eta + np.sin(eta) * np.cos(eta)), np.cos(eta) ** 2


class S02_CollapseBirth(LessonScene):
    def construct(self):
        self.section("1.3", "Collapse and fragmentation", "lecture Oct. 27 · Maoz §5.1")
        self.freefall()
        self.fragmentation()
        self.opacity_limit()
        self.section("1.4", "Stellar birth", "lecture Oct. 22")
        self.birth()
        self.end_scene()

    # ------------------------------------------------------------------
    def freefall(self):
        h = T("How fast? The free-fall time", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        eq = M(r"\tau_{\rm ff}=\left(\frac{3\pi}{32\,G\rho}\right)^{1/2}", size=44).move_to([-3.6, 1.9, 0])
        part2 = T("(derived in Part 2)", size=18, color=SOFT).next_to(eq, DOWN, buff=0.15)
        rho = 1e4 * 2 * M_P
        tff = np.sqrt(3 * np.pi / (32 * G_CGS * rho))
        num = M(r"n=10^4\,{\rm cm^{-3}}:\;\tau_{\rm ff}\approx" + f"{tff / YR_S / 1e5:.1f}" + r"\times10^{5}\,{\rm yr}",
                size=32).next_to(part2, DOWN, buff=0.35)
        num2 = T("(the notes round this to ~5 × 10⁵ yr)", size=17, color=SOFT).next_to(num, DOWN, buff=0.12)
        self.play(Write(eq), FadeIn(part2))
        self.say("An unstable cloud collapses on the free-fall time, the time a pressureless sphere takes to fall to a point "
                 "under its own gravity. It depends ONLY on the density.")
        self.play(FadeIn(num), FadeIn(num2))
        self.say("For a molecular cloud core at n = 10⁴ cm⁻³ that is a few hundred thousand years — an eye-blink compared "
                 "with the 10¹⁰ yr the Sun will spend on the main sequence.")
        # exact collapse curve
        ax = Axes(x_range=[0, 1.05, 0.25], y_range=[0, 1.05, 0.25], x_length=4.6, y_length=3.4, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": True, "tick_size": 0.05}).move_to([3.0, 0.2, 0])
        xl = T("t / τ_ff", size=18, color=SOFT).next_to(ax, DOWN, buff=0.4)
        yl = T("r / r₀", size=18, color=SOFT).next_to(ax, LEFT, buff=0.45)
        nums = VGroup(*[T(f"{v:g}", size=15, color=SOFT).next_to(ax.c2p(v, 0), DOWN, buff=0.1) for v in (0.5, 1)],
                      *[T(f"{v:g}", size=15, color=SOFT).next_to(ax.c2p(0, v), LEFT, buff=0.1) for v in (0.5, 1)])
        tt, rr = freefall_curve()
        curve = VMobject(color=ACCENT, stroke_width=4).set_points_smoothly([ax.c2p(a, b) for a, b in zip(tt, rr)])
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), FadeIn(nums))
        prog = ValueTracker(0.0)
        Cc = np.array([-3.6, -1.15, 0])

        def sphere():
            e = prog.get_value() * np.pi / 2
            t = (2 / np.pi) * (e + np.sin(e) * np.cos(e))
            r = np.cos(e) ** 2
            g = VGroup()
            for k, f in enumerate((1.0, 0.66, 0.33)):     # three shells: all arrive together
                g.add(Circle(radius=max(0.9 * f * r, 0.01), stroke_color=[WHITE, "#b9a8ff", "#8c7ae6"][k],
                             stroke_width=2, fill_color=MOLEC, fill_opacity=0.25 if k == 0 else 0).move_to(Cc))
            g.add(Dot(ax.c2p(t, r), color=WHITE, radius=0.07))
            return g

        sp = always_redraw(sphere)
        self.add(sp)
        self.play(Create(curve), prog.animate.set_value(0.97), run_time=5, rate_func=linear)
        self.say("This is the exact solution r(t) of that collapse, computed from Newton's law: slow at first, then a "
                 "runaway plunge. For a uniform sphere every shell arrives at the centre at the same instant.", extra=1)
        self.clear_stage()

    def fragmentation(self):
        h = T("Isothermal collapse → fragmentation", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        steps = VGroup(
            T("while the cloud is transparent, it radiates its compressional heat →  T ≈ const (≈ 20 K)", size=21),
            M(r"\rho\uparrow\quad\Rightarrow\quad M_J\propto T^{3/2}\rho^{-1/2}\;\downarrow", size=34),
            T("sub-regions become Jeans-unstable on their own: the cloud FRAGMENTS", size=21, color=ACCENT),
        ).arrange(DOWN, buff=0.18).move_to([0, 2.0, 0])
        self.play(FadeIn(steps[0]))
        self.say("Here is the key. While the cloud is transparent, the heat released by compression simply escapes as "
                 "infrared radiation. The gas stays at about the same temperature: the collapse is isothermal.")
        self.play(Write(steps[1]))
        self.play(FadeIn(steps[2]))
        self.say("But the density keeps rising, so the Jeans mass keeps FALLING. Pieces of the cloud that were stable "
                 "a moment ago are now unstable on their own, and collapse separately.")
        # hierarchical fragmentation tree: each fragment splits into 10 Jeans masses
        rng = np.random.default_rng(5)
        C = np.array([-1.6, -0.6, 0])

        def children(center, R, n=10):
            pts = []
            while len(pts) < n:
                p = rng.uniform(-1, 1, 2) * R * 0.72
                if np.hypot(*p) < R * 0.72 and all(np.hypot(*(p - q)) > R * 0.42 for q in pts):
                    pts.append(p)
                elif rng.uniform() < 0.002:
                    pts.append(p)
            return [center + np.array([x, y, 0]) for x, y in pts]

        levels = [[(C, 1.6)]]
        for k in range(3):
            nxt = []
            for c, R in levels[-1]:
                for cc in children(c, R):
                    nxt.append((cc, R * 0.24))
            levels.append(nxt)
        colors = [MOLEC, "#8c7ae6", "#c8a2ff", "#ffcf8b"]

        def draw(level):
            g = VGroup()
            for c, R in levels[level]:
                if level < 3:
                    g.add(Circle(radius=R, fill_color=colors[level], fill_opacity=0.35, stroke_color=colors[level],
                                 stroke_width=1.5).move_to(c))
                else:
                    g.add(Dot(c, radius=0.03, color=colors[3]))
            return g

        ln = ValueTracker(0.0)
        info = [("1 cloud of 1000 M☉", 0.0), ("10 clumps of ~100 M☉", 2.0), ("100 cores of ~10 M☉", 4.0),
                ("1000 stars of ~1 M☉", 6.0)]
        panel_x = 4.3

        def readout():
            n = 10 ** ln.get_value()
            mj = jeans_mass(n, 20)
            g = VGroup(T(f"n = {sci(n, 0)} cm⁻³", size=22),
                       T("T = 20 K (isothermal)", size=20, color=SOFT),
                       T(f"M_J = {mj:.2g} M☉", size=26, color=KEY, weight=BOLD)).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            return g.move_to([panel_x, 0.6, 0])

        ro = always_redraw(readout)
        cur = draw(0)
        lab = T(info[0][0], size=22, color=ACCENT).move_to([panel_x, -0.9, 0])
        self.play(FadeIn(cur), FadeIn(ro), FadeIn(lab))
        self.say("Follow a 1000 M☉ cloud at 20 K. At n ≈ 1 cm⁻³ it is barely unstable as a whole. By n ≈ 10² cm⁻³, "
                 "M_J ≈ 100 M☉: now every 100 M☉ piece of it is unstable on its own.", wait=0)
        for lev in (1, 2, 3):
            self.play(ln.animate.set_value(info[lev][1]), run_time=2.0)
            new = draw(lev)
            nl = T(info[lev][0], size=22, color=ACCENT).move_to(lab)
            self.play(ReplacementTransform(cur, new), Transform(lab, nl), run_time=1.6)
            cur = new
            if lev == 1:
                self.catch_up()
                self.say("Each factor of 100 in density lowers M_J by a factor of 10 (M_J ∝ ρ^(−1/2)), so each "
                         "piece breaks into about ten smaller pieces...", wait=0)
        self.catch_up()
        self.say("... until we reach stellar-mass objects. One cloud makes hundreds or thousands of stars at once: "
                 "this is why stars form in CLUSTERS.")
        note = T("(an idealized picture: real clouds are turbulent and clumpy,\n"
                 "but the counting argument is the one in the notes)", size=16, color=SOFT, line_spacing=0.8)
        note.move_to([panel_x, -1.75, 0])
        self.play(FadeIn(note))
        self.wait(2)
        self.clear_stage()

    def opacity_limit(self):
        h = T("When does fragmentation stop?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        n_op = 3e10       # density at which a core becomes opaque to its own cooling radiation (rho ~ 1e-13 g/cc)

        def T_of_n(n):
            return 20.0 * np.maximum(1.0, (n / n_op) ** (2 / 3))    # isothermal, then adiabatic (gamma = 5/3)

        lp = LogPlot((1e2, 1e14), (1e-3, 1e3), width=7.4, height=4.0, x_label="density n  (cm⁻³)",
                     y_label="Jeans mass (M☉)", x_ticks=[1e2, 1e6, 1e10, 1e14], y_ticks=[1e-3, 1e-1, 10, 1e3])
        lp.move_to([1.2, 0.1, 0])
        self.play(Create(lp))
        iso = lp.plot(lambda n: jeans_mass(n, 20), (1e2, n_op), color="#9fbfff", stroke_width=4)
        adi = lp.plot(lambda n: jeans_mass(n, T_of_n(n)), (n_op, 1e14), color="#ff9f43", stroke_width=4)
        l1 = T("transparent: T const\nM_J ∝ ρ^(−1/2)", size=18, color="#9fbfff", line_spacing=0.8).move_to(lp.c2p(1e6, 3e-2))
        l2 = T("opaque: heat trapped,\nT ∝ ρ^(2/3) → M_J ∝ ρ^(+1/2)", size=18, color="#ff9f43",
               line_spacing=0.8).move_to(lp.c2p(3e12, 1.5))
        self.play(Create(iso), FadeIn(l1), run_time=2)
        self.say("As long as the gas cools freely, M_J keeps sliding down this line. But the clumps get ever denser, and "
                 "eventually opaque: the heat can no longer get out.")
        self.play(Create(adi), FadeIn(l2), run_time=2)
        mn = jeans_mass(n_op, 20)
        d = Dot(lp.c2p(n_op, mn), color=KEY, radius=0.09)
        dl = T(f"minimum ≈ {mn:.2g} M☉", size=20, color=KEY).next_to(d, DOWN, buff=0.15)
        self.play(FadeIn(d, scale=2), FadeIn(dl))
        self.say("Then the gas heats up as it is squeezed. Since M_J ∝ T^(3/2) ρ^(−1/2), the rising temperature wins and M_J "
                 "climbs again. Fragmentation stops near the minimum: the smallest independent fragments are ~0.01 M☉.",
                 extra=1)
        tag = extra_tag(text="EXTRA CONTEXT: the opaque branch and the ~0.01 M☉ minimum are a standard "
                             "estimate, not in the notes", size=14).move_to([0.6, 2.75, 0])
        self.play(FadeIn(tag))
        self.wait(2.5)
        self.clear_stage()

    # ------------------------------------------------------------------ 1.4
    def birth(self):
        steps = ["1  clumps collapse under gravity",
                 "2  angular momentum → disk around a\n    protostar (Kelvin–Helmholtz, ~few Myr)",
                 "3  core reaches ~10⁷ K: H fusion starts;\n    bipolar jets/outflows clear the gas",
                 "4  the star shines in all directions;\n    a protoplanetary disk remains"]
        lst = VGroup(*[T(s, size=18, line_spacing=0.8) for s in steps]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        lst.move_to([4.3, 0.3, 0])
        for r in lst:
            r[0].set_color(ACCENT)
        for r in lst:
            r.set_opacity(0.3)
        self.play(FadeIn(lst))

        def highlight(i):
            return AnimationGroup(*[r.animate.set_opacity(1.0 if j == i else 0.3) for j, r in enumerate(lst)])

        out = infall()
        k = ValueTracker(0)
        S = 0.8
        C = np.array([-2.4, 0.2, 0])

        def frame():
            p, L, Rl = out[int(round(k.get_value()))]
            g = VGroup()
            mass_in = L.mean()
            for (x, y, z), l in zip(p, L):
                if l:
                    g.add(Dot(C + S * np.array([x, z, 0]), radius=0.025, color="#ffb36b"))
                else:
                    g.add(Dot(C + S * np.array([x, z, 0]), radius=0.022, color="#b9a8ff").set_opacity(0.8))
            g.add(glow_star(0.04 + 0.12 * mass_in, temp_color(3500 + 1500 * mass_in), glow=2.2).move_to(C))
            return g

        fr = always_redraw(frame)
        axis = DashedLine(C + DOWN * 2.5, C + UP * 2.6, color=GREY_B, stroke_width=1.5)
        rot = T("rotation axis", size=16, color=SOFT).next_to(axis.get_bottom(), RIGHT, buff=0.1).shift(UP * 0.2)
        spin = CurvedArrow(C + UP * 2.45 + LEFT * 0.5, C + UP * 2.45 + RIGHT * 0.5, angle=-1.6, color=SOFT,
                           stroke_width=2)
        self.add(fr)
        self.play(highlight(0), FadeIn(axis), FadeIn(rot), Create(spin))
        self.say("Watch a slowly rotating clump collapse, seen edge-on. Every gas parcel falls under gravity, computed "
                 "orbit by orbit, but each one keeps its own angular momentum about the rotation axis.", extra=1)
        self.play(highlight(1), k.animate.set_value(len(out) - 1), run_time=12, rate_func=linear)
        self.say("Gas near the poles carries almost no angular momentum and falls straight onto the protostar. Gas near "
                 "the equator spins up as it falls in — like a skater pulling in their arms — and cannot reach the centre.",
                 extra=1)
        cb = VGroup(M(r"\frac{j^2}{R^3}=\frac{GM}{R^2}", size=32), M(r"\Rightarrow\;R_{\rm disk}=\frac{j^2}{GM}", size=32)
                    ).arrange(RIGHT, buff=0.3).move_to([-2.4, -1.8, 0])
        cbl = T("centrifugal barrier: where spin balances gravity", size=17, color=SOFT).next_to(cb, UP, buff=0.12)
        self.play(FadeIn(cb), FadeIn(cbl))
        self.say("It stops where the centrifugal acceleration j²/R³ balances gravity GM/R²: at R = j²/GM. Material from both "
                 "sides meets there and settles into a flat, rotating DISK around the protostar.")
        tag = extra_tag(text="EXTRA CONTEXT: ballistic infall model + centrifugal radius", size=14).move_to([-2.4, 2.75, 0])
        self.play(FadeIn(tag))
        self.wait(1.5)
        fr.clear_updaters()
        p, L, Rl = out[-1]
        disk_R = S * np.percentile(Rl[L], 95)

        # protostar + disk + envelope + jets (schematic, drawn from the simulated disk size)
        disk = Ellipse(width=2 * disk_R, height=0.2, stroke_width=0, fill_color="#ffb36b", fill_opacity=0.7).move_to(C)
        env = VGroup(*[Circle(radius=r, stroke_width=0, fill_color=MOLEC, fill_opacity=0.12).move_to(C)
                       for r in (1.4, 1.9, 2.4)])
        star = glow_star(0.16, temp_color(4000), glow=2.2).move_to(C)
        self.play(FadeOut(VGroup(cb, cbl, tag, rot, spin)), FadeOut(fr), FadeIn(env), FadeIn(disk), FadeIn(star))
        kh = T("protostar: shines by contracting\n(gravitational energy → heat)", size=17, color=SOFT,
               line_spacing=0.8).move_to([4.3, -1.9, 0])
        self.play(FadeIn(kh))
        self.say("The protostar is not yet fusing anything. It shines because it contracts: gravitational energy turns into "
                 "heat (the Kelvin–Helmholtz mechanism, Part 2). This phase lasts a few million years.")
        self.play(highlight(2))
        rng = np.random.default_rng(3)
        jets = VGroup()
        for sgn in (1, -1):
            for _ in range(28):
                y = rng.uniform(0.25, 2.5)
                x = rng.normal(0, 0.04 + 0.06 * y)
                jets.add(Dot(C + np.array([x, sgn * y, 0]), radius=0.03, color="#9fd3ff").set_opacity(0.9))
        cone = VGroup(*[Polygon(C, C + np.array([0.35, 2.6 * s, 0]), C + np.array([-0.35, 2.6 * s, 0]), stroke_width=0,
                                fill_color="#9fd3ff", fill_opacity=0.18) for s in (1, -1)])
        t107 = T("core ≈ 10⁷ K → H fusion", size=18, color=ACCENT).move_to(C + RIGHT * 2.0 + UP * 0.35)
        self.play(star.animate.scale(1.3).set_color(temp_color(6000)), FadeIn(t107))
        self.play(FadeIn(cone), LaggedStart(*[FadeIn(j, shift=0.4 * np.sign(j.get_y() - C[1]) * UP) for j in jets],
                                            lag_ratio=0.02), run_time=2)
        io = VGroup(Arrow(C + LEFT * 2.2, C + LEFT * 1.3, buff=0, color="#ffb36b", stroke_width=3),
                    Arrow(C + RIGHT * 2.2, C + RIGHT * 1.3, buff=0, color="#ffb36b", stroke_width=3),
                    T("inflow in the disk plane", size=16, color="#ffb36b").move_to(C + LEFT * 1.7 + DOWN * 0.45),
                    T("outflow along the poles", size=16, color="#9fd3ff").move_to(C + UP * 2.3 + RIGHT * 1.5))
        self.play(FadeIn(io))
        self.say("When the core reaches about 10⁷ K, hydrogen fusion begins. Radiation and winds drive bipolar jets along "
                 "the rotation axis — the one direction where there is little gas in the way. Gas still flows in through "
                 "the disk while the outflow escapes along the poles.", extra=1)
        self.play(highlight(3), FadeOut(env, scale=1.6), FadeOut(jets, shift=UP * 0.3), FadeOut(cone), FadeOut(io),
                  FadeOut(kh), FadeOut(t107), run_time=2)
        gaps = VGroup(*[Ellipse(width=2 * f * disk_R, height=0.2 * f, stroke_color=BG, stroke_width=3).move_to(C)
                        for f in (0.45, 0.75)])
        pls = VGroup(*[Dot(C + RIGHT * f * disk_R, radius=0.05, color=PLANET) for f in (0.45, 0.75)])
        rays = VGroup(*[Line(C + 0.3 * np.array([np.cos(a), np.sin(a), 0]), C + 0.75 * np.array([np.cos(a), np.sin(a), 0]),
                             color=PHOTON, stroke_width=2) for a in np.linspace(0, 2 * PI, 12, endpoint=False)])
        self.play(FadeIn(gaps), FadeIn(pls), FadeIn(rays))
        ppd = T("protoplanetary disk: planets form here", size=17, color=PLANET).move_to(C + DOWN * 0.7)
        self.play(FadeIn(ppd))
        self.say("Once most of the envelope is cleared, the young star shines in all directions. What is left is a "
                 "protoplanetary disk of gas and dust — the birthplace of planets, and the start of the second half of Part 4.")
        self.clear_stage(keep=[lst])
        self.play(FadeOut(lst))

        # brown dwarfs
        h = T("Not every clump becomes a star", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        nl = NumberLine(x_range=[-3.3, 1, 1], length=11, include_numbers=False, color=GREY_B).move_to([0, -0.2, 0])
        for v, t in [(0.001, "0.001"), (0.01, "0.01"), (0.08, "0.08"), (1, "1"), (10, "10")]:
            self.add(T(t, size=18, color=SOFT).next_to(nl.n2p(np.log10(v)), DOWN, buff=0.15))
        xl = T("mass (M☉)", size=18, color=SOFT).next_to(nl, DOWN, buff=0.6)
        cut = DashedLine(nl.n2p(np.log10(0.08)) + DOWN * 0.3, nl.n2p(np.log10(0.08)) + UP * 2.2, color=KEY)
        bd = Rectangle(width=nl.n2p(np.log10(0.08))[0] - nl.n2p(-3.3)[0], height=0.25, stroke_width=0,
                       fill_color="#6d4c41", fill_opacity=0.8).move_to(nl.n2p(-3.3), aligned_edge=LEFT)
        st = Rectangle(width=nl.n2p(1)[0] - nl.n2p(np.log10(0.08))[0], height=0.25, stroke_width=0,
                       fill_color=ACCENT, fill_opacity=0.6).move_to(nl.n2p(np.log10(0.08)), aligned_edge=LEFT)
        l1 = T("brown dwarfs (and planets):\ncore never reaches 10⁷ K", size=20, color="#d7a98c",
               line_spacing=0.8).move_to([-2.9, 1.1, 0])
        l2 = T("stars: hydrogen fusion", size=20, color=ACCENT).move_to([3.0, 1.1, 0])
        jup = VGroup(Dot(nl.n2p(np.log10(0.00095)), radius=0.08, color="#e0b070"),
                     T("Jupiter", size=16, color="#e0b070").next_to(nl.n2p(np.log10(0.00095)), UP, buff=0.2))
        sun = VGroup(glow_star(0.1, temp_color(5800)).move_to(nl.n2p(0)),
                     T("Sun", size=16, color=ACCENT).next_to(nl.n2p(0), UP, buff=0.25))
        self.play(Create(nl), FadeIn(xl))
        self.play(FadeIn(bd), FadeIn(st), Create(cut), FadeIn(l1), FadeIn(l2), FadeIn(jup), FadeIn(sun))
        self.say("Below about 0.08 M☉ the contracting core never gets hot enough to fuse hydrogen. These failed stars are "
                 "brown dwarfs: they glow faintly from contraction and then slowly cool forever. 0.08 M☉ is the lower "
                 "end of the main sequence.", extra=1)
