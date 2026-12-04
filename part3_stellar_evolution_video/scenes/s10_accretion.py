from common import *

Q = 0.5   # mass ratio  M_accretor / M_donor


def roche_setup(q=Q):
    M1, M2 = 1 / (1 + q), q / (1 + q)          # total mass 1, separation 1, omega 1
    x1, x2 = -M2, M1

    def phi(x, y):
        r1 = np.hypot(x - x1, y)
        r2 = np.hypot(x - x2, y)
        return -M1 / r1 - M2 / r2 - 0.5 * (x * x + y * y)

    # L1: dPhi/dx = 0 between the stars (bisection on the derivative)
    def dphi(x):
        return M1 * np.sign(x - x1) / (x - x1) ** 2 + M2 * np.sign(x - x2) / (x - x2) ** 2 - x

    a, b = x1 + 1e-3, x2 - 1e-3
    for _ in range(80):
        m = 0.5 * (a + b)
        if dphi(a) * dphi(m) <= 0:
            b = m
        else:
            a = m
    xL1 = 0.5 * (a + b)
    pL1 = phi(xL1, 0)

    def lobe(xc, toward):
        pts = []
        dmax = abs(xL1 - xc)
        for th in np.linspace(0, 2 * np.pi, 240):
            u = np.array([np.cos(th) * toward, np.sin(th)])
            lo_, hi_ = 1e-3, dmax
            if phi(xc + u[0] * hi_, u[1] * hi_) < pL1:
                r = hi_
            else:
                for _ in range(50):
                    mid = 0.5 * (lo_ + hi_)
                    if phi(xc + u[0] * mid, u[1] * mid) < pL1:
                        lo_ = mid
                    else:
                        hi_ = mid
                r = 0.5 * (lo_ + hi_)
            pts.append((xc + u[0] * r, u[1] * r))
        return pts

    return x1, x2, xL1, lobe(x1, 1), lobe(x2, -1)


class S10_Accretion(LessonScene):
    def construct(self):
        self.section(7, "Accreting compact objects", "Maoz §4.6 (briefly)")
        x1, x2, xL1, lob1, lob2 = roche_setup()
        S = 6.2
        O = np.array([-0.6, 0.35, 0])
        P = lambda x, y: O + S * np.array([x, y, 0])
        donor = Polygon(*[P(x, y) for x, y in lob1], stroke_width=0, fill_color=temp_color(4200), fill_opacity=0.95)
        donor_glow = donor.copy().set_fill(opacity=0.15).scale(1.06)
        lobe2 = DashedVMobject(Polygon(*[P(x, y) for x, y in lob2], color=GREY_B, stroke_width=2), num_dashes=50)
        lobe1_out = DashedVMobject(Polygon(*[P(x, y) for x, y in lob1], color=GREY_B, stroke_width=2), num_dashes=60)
        co = P(x2, 0)
        compact = glow_star(0.07, WHITE, glow=3).move_to(co)
        L1 = Dot(P(xL1, 0), radius=0.05, color=WHITE)
        L1l = T("L₁", size=18).next_to(L1, DOWN, buff=0.08)
        self.play(Create(lobe1_out), Create(lobe2), FadeIn(compact))
        lb = T("Roche lobes (computed from the Roche potential)", size=18, color=SOFT).move_to([3.6, 3.3, 0])
        self.play(FadeIn(lb), FadeIn(L1), FadeIn(L1l))
        self.say("In a close binary each star sits inside a teardrop-shaped 'Roche lobe' — the region where its own gravity "
                 "dominates (in the rotating frame). The two lobes touch at the inner Lagrange point L₁.")
        self.play(FadeIn(donor_glow), FadeIn(donor), run_time=1.5)
        dl = T("companion fills\nits Roche lobe", size=19, line_spacing=0.8).move_to(P(x1, 0) + DOWN * 2.0)
        self.play(FadeIn(dl))
        # accretion disc
        disk = VGroup(*[Ellipse(width=2.2 * (1 - 0.17 * i), height=0.75 * (1 - 0.17 * i), stroke_width=0,
                                fill_color=interpolate_color(ManimColor("#ff5a1f"), ManimColor("#e8f0ff"), i / 5),
                                fill_opacity=0.35 + 0.08 * i).move_to(co) for i in range(6)])
        stream_pts = [P(xL1, 0), P(xL1 + 0.05, -0.01), P(xL1 + 0.12, -0.05), co + np.array([0.15, -0.3, 0]),
                      co + np.array([0.9, -0.05, 0])]
        stream = VMobject(stroke_color=ORANGE, stroke_width=5).set_points_smoothly(stream_pts)
        self.play(Create(stream), FadeIn(disk), run_time=2)
        # orbiting blobs in the disc (Keplerian: faster inside)
        tt = ValueTracker(0)
        rng = np.random.default_rng(5)
        blobs = VGroup()
        for k in range(26):
            r0 = rng.uniform(0.25, 1.05)
            th0 = rng.uniform(0, 2 * PI)
            b = Dot(radius=0.03, color=WHITE).set_opacity(0.8)
            b.add_updater(lambda m, r0=r0, th0=th0: m.move_to(
                co + np.array([r0 * np.cos(th0 + 2.0 * tt.get_value() * r0 ** -1.5),
                               0.34 * r0 * np.sin(th0 + 2.0 * tt.get_value() * r0 ** -1.5), 0])))
            blobs.add(b)
        self.add(blobs)
        dk = T("accretion disk around a\nwhite dwarf, neutron star\nor black hole", size=19, line_spacing=0.8).move_to(co + DOWN * 1.5 + RIGHT * 0.6)
        self.play(FadeIn(dk))
        self.say("If the companion swells (e.g. becomes a giant) and overflows its lobe, gas pours through L₁. It carries "
                 "angular momentum, so it can't fall straight in: it forms an accretion disk around the compact object.",
                 wait=0)
        self.play(tt.animate.set_value(8), run_time=8, rate_func=linear)
        self.catch_up()
        self.say("Friction in the disk lets gas spiral slowly inward, heating it to millions of degrees: it glows in X-rays.",
                 wait=0)
        self.play(tt.animate.set_value(14), run_time=5, rate_func=linear)
        self.catch_up()
        for b in blobs:
            b.clear_updaters()
        self.clear_stage()

        # ---------------- luminosity & efficiency ------------------------
        e = M(r"L_{\rm acc}\approx\frac{GM\dot M}{R}=\eta\,\dot Mc^2,\qquad \eta=\frac{GM}{Rc^2}=\frac{r_s}{2R}", size=42, color=KEY)
        e.move_to(UP * 2.3)
        self.play(Write(e), Create(key_box(e)))
        self.say("Matter falling from infinity to radius R releases its potential energy GM/R per gram. With an accretion "
                 "rate Ṁ, that's L = GMṀ/R = η Ṁc², with efficiency η = GM/(Rc²) = r_s/(2R): eq. (12).")
        rows = [("fusion H → He", 0.007, ACCENT), ("accretion onto a white dwarf", 2.95 / (2 * 6000), "#e8f0ff"),
                ("accretion onto a neutron star", 4.1 / 24, "#9fd3ff"), ("accretion onto a black hole", 0.1, KEY)]
        x0, sc = -1.0, 1.55   # bar from 10^-4 to 1 (4 decades)
        bars = VGroup()
        for k, (name, eta, col) in enumerate(rows):
            y = 1.15 - 0.66 * k
            L = (np.log10(eta) + 4) * sc
            bar = Rectangle(width=L, height=0.42, stroke_width=0, fill_color=col, fill_opacity=0.85).move_to([x0, y, 0], aligned_edge=LEFT)
            nm = T(name, size=21).next_to([x0, y, 0], LEFT, buff=0.25)
            v = T(f"η ≈ {eta:.2g}", size=21).next_to(bar, RIGHT, buff=0.15)
            bars.add(VGroup(nm, bar, v))
        axl = NumberLine(x_range=[-4, 0, 1], length=4 * sc, include_numbers=False, color=GREY_B).move_to([x0 + 2 * sc, -1.55, 0])
        axn = VGroup(*[M(r"10^{" + str(k) + "}", size=22, color=SOFT).next_to(axl.n2p(k), DOWN, buff=0.08) for k in range(-4, 1)])
        self.play(FadeIn(axl), FadeIn(axn))
        for b in bars:
            self.play(FadeIn(b[0]), GrowFromEdge(b[1], LEFT), FadeIn(b[2]), run_time=0.8)
        self.say("Compare efficiencies (log scale). Fusion converts 0.7% of the rest mass. Accretion onto a neutron star or "
                 "black hole: ~10% — more than ten times better than nuclear fusion! (Onto a white dwarf it's only ~10⁻⁴.)",
                 extra=1)
        self.clear_stage()
        apps = VGroup(
            T("Accretion luminosity is capped by the Eddington luminosity L_Edd (Part 2)", size=24, color=ACCENT),
            T("It powers:", size=24),
            bullet_list(["X-ray binaries  (neutron stars & stellar-mass black holes)",
                         "novae  (on white dwarfs — accreted H ignites on the surface)",
                         "quasars and AGN  (supermassive black holes, Part 6)"], size=24),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).move_to(UP * 0.6)
        self.play(FadeIn(apps, lag_ratio=0.3), run_time=2.5)
        self.say("Accretion can't exceed the Eddington luminosity, where radiation pressure would blow the infalling gas "
                 "away. Within that limit, it powers X-ray binaries, novae and the most luminous objects in the "
                 "Universe: quasars.")
        self.end_scene()
