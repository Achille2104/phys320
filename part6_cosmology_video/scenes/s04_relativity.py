from common import *


class S04_Relativity(LessonScene):
    def construct(self):
        self.section(4, "Relativity and spacetime geometry", "lectures Nov. 24, 26 · Maoz §4.5, §9.1")
        self.sub("4.1", "Special relativity (1905)")
        self.michelson()
        self.light_clock()
        self.sub("4.2", "Metrics")
        self.metrics()
        self.sub("4.3", "General relativity (1915)")
        self.gr()
        self.sub("4.4", "The FLRW metric")
        self.geometries()
        self.flrw()
        self.end_scene()

    # ------------------------------------------------------------------
    def michelson(self):
        h = T("Motivation: the Michelson–Morley experiment (1887)", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        O = np.array([-3.2, 0.0, 0])
        src = np.array([-6.0, 0.0, 0])
        m1 = O + RIGHT * 2.4
        m2 = O + UP * 2.2
        det = O + DOWN * 1.9
        parts = VGroup(
            Dot(src, radius=0.12, color=PHOTON), T("light", size=15, color=SOFT).next_to(src, DOWN, buff=0.12),
            Line(O + 0.3 * (LEFT + DOWN), O + 0.3 * (RIGHT + UP), color="#9fd3ff", stroke_width=5),
            Line(m1 + UP * 0.35, m1 + DOWN * 0.35, color=WHITE, stroke_width=6),
            Line(m2 + LEFT * 0.35, m2 + RIGHT * 0.35, color=WHITE, stroke_width=6),
            Rectangle(width=0.5, height=0.25, color=GREY_B, fill_opacity=0.3).move_to(det),
            T("detector", size=15, color=SOFT).next_to(det, RIGHT, buff=0.12),
            T("arm 1", size=15, color=SOFT).next_to((O + m1) / 2, DOWN, buff=0.12),
            T("arm 2", size=15, color=SOFT).next_to((O + m2) / 2, LEFT, buff=0.12))
        self.play(FadeIn(parts))
        tt = ValueTracker(0)

        def beam_pos(path, s):
            # piecewise-linear path, s in [0, 1]
            L = [np.linalg.norm(b - a) for a, b in zip(path[:-1], path[1:])]
            tot = sum(L)
            d = s * tot
            for (a, b), l in zip(zip(path[:-1], path[1:]), L):
                if d <= l:
                    return a + (b - a) * d / l
                d -= l
            return path[-1]
        p1 = [src, O, m1, O, det]
        p2 = [src, O, m2, O, det]
        ph = always_redraw(lambda: VGroup(
            *[Dot(beam_pos(p1, (tt.get_value() - k * 0.25) % 1), radius=0.07, color=PHOTON) for k in range(4)],
            *[Dot(beam_pos(p2, (tt.get_value() - k * 0.25) % 1), radius=0.07, color="#ff9f43") for k in range(4)]))
        self.add(ph)
        wind = VGroup(*[Arrow([0.8, y, 0], [-0.3, y, 0], buff=0, color=SOFT, stroke_width=2) for y in (1.6, 1.1, 0.6)])
        wl = T("'ether wind'?\n(Earth moves at 30 km/s)", size=17, color=SOFT, line_spacing=0.85).next_to(wind, RIGHT, buff=0.3)
        self.play(FadeIn(wind), FadeIn(wl))
        self.say("Light was thought to be a wave in a medium, the 'ether'. As the Earth moves through it, light should "
                 "travel at different speeds along and across the motion, and the two beams should arrive out of step.", wait=0)
        self.play(tt.animate.set_value(4), run_time=7, rate_func=linear)
        self.catch_up()
        res = VGroup(T("Result: no difference, whatever the orientation or season.", size=21, color=ACCENT),
                     T("The speed of light is the same for every observer.", size=21)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        res.scale_to_fit_width(min(res.width, 6.2)).move_to([3.6, -1.0, 0])
        self.play(FadeIn(res), tt.animate.set_value(6), run_time=2, rate_func=linear)
        self.say("Michelson and Morley found no difference at all. Einstein took the null result as a principle: all "
                 "unaccelerated (inertial) frames are equivalent, with the same physics and the same speed of light c.")
        self.clear_stage()
        post = VGroup(T("Postulate: all inertial frames are equivalent", size=30, weight=BOLD, color=ACCENT),
                      T("(same laws of physics, same c)", size=24, color=SOFT)).arrange(DOWN, buff=0.15).move_to(UP * 2.0)
        self.play(FadeIn(post))
        res = bullet_list(["c is the maximum speed", "moving clocks run slow (time dilation)",
                           "moving rulers are short (length contraction)", "mass–energy equivalence  E = mc²",
                           "space and time combine into spacetime"], size=24).move_to([-2.3, -0.4, 0])
        self.play(LaggedStart(*[FadeIn(r, shift=0.2 * RIGHT) for r in res], lag_ratio=0.25), run_time=2.5)
        ex = note_box("E = mc²: 1 gram of mass = 9 × 10²⁰ erg = 9 × 10¹³ J,\nabout a 20-kiloton bomb. The Sun converts\n"
                      "4 × 10⁶ tonnes of mass into light every second.", size=17, extra=True).move_to([4.2, -0.4, 0])
        self.play(FadeIn(ex))
        self.say("From that single postulate come all the famous results: c is the speed limit, time dilation, length "
                 "contraction, E = mc², and the merging of space and time into spacetime. Let us see time dilation happen.",
                 extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def light_clock(self):
        h = T("Time dilation from a light clock", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        L = 1.4
        beta = ValueTracker(0.0)
        tau = ValueTracker(0.0)            # proper time of the rest clock, in units of L/c (one way)
        y0 = -0.5
        # rest clock
        def rest():
            ph = tau.get_value() % 2
            yy = y0 + (ph if ph < 1 else 2 - ph) * L
            x = -5.0
            return VGroup(Line([x - 0.4, y0, 0], [x + 0.4, y0, 0], color=WHITE, stroke_width=4),
                          Line([x - 0.4, y0 + L, 0], [x + 0.4, y0 + L, 0], color=WHITE, stroke_width=4),
                          Dot([x, yy, 0], radius=0.08, color=PHOTON))
        rc = always_redraw(rest)
        rl = T("clock at rest", size=17, color=SOFT).move_to([-5.0, y0 - 0.35, 0])

        # moving clock: in the lab its tick takes gamma times longer; it moves at beta (in units where c = L per unit)
        def moving():
            b = beta.get_value()
            g = 1 / np.sqrt(1 - b * b)
            tl = tau.get_value()                      # lab time
            ph = (tl / g) % 2                         # its own (slower) phase
            x0 = -2.6 + (b * tl * 0.55) % 5.4
            yy = y0 + (ph if ph < 1 else 2 - ph) * L
            grp = VGroup(Line([x0 - 0.4, y0, 0], [x0 + 0.4, y0, 0], color=WHITE, stroke_width=4),
                         Line([x0 - 0.4, y0 + L, 0], [x0 + 0.4, y0 + L, 0], color=WHITE, stroke_width=4),
                         Dot([x0, yy, 0], radius=0.08, color="#ff9f43"))
            return grp
        mc = always_redraw(moving)
        self.add(rc, mc)
        self.play(FadeIn(rl))
        bl = always_redraw(lambda: T(f"moving clock: v = {beta.get_value():.2f} c", size=17, color="#ff9f43").move_to([0.1, y0 - 0.35, 0]))
        self.add(bl)
        self.say("A light clock: a photon bouncing between two mirrors a distance L apart. Each round trip is one tick.", wait=0)
        self.play(tau.animate.set_value(6), run_time=4, rate_func=linear)
        self.catch_up()
        # zig-zag geometry
        geo = VGroup(
            Line([3.0, -0.6, 0], [4.4, 1.1, 0], color="#ff9f43", stroke_width=4),
            Line([3.0, -0.6, 0], [4.4, -0.6, 0], color=SOFT, stroke_width=2),
            Line([4.4, -0.6, 0], [4.4, 1.1, 0], color=PHOTON, stroke_width=4),
            M(r"\tfrac{c\Delta t}{2}", size=26, color="#ff9f43").move_to([3.35, 0.45, 0]),
            M(r"\tfrac{v\Delta t}{2}", size=26, color=SOFT).move_to([3.7, -0.95, 0]),
            M(r"L", size=26, color=PHOTON).move_to([4.65, 0.25, 0]))
        geo.shift(UP * 0.9)
        eqs = VGroup(M(r"\Big(\frac{c\Delta t}{2}\Big)^2=\Big(\frac{v\Delta t}{2}\Big)^2+L^2", size=28),
                     M(r"\Delta t=\frac{2L/c}{\sqrt{1-v^2/c^2}}=\gamma\,\Delta t_0", size=30, color=ACCENT)
                     ).arrange(DOWN, buff=0.2).move_to([3.7, -1.25, 0])
        self.play(beta.animate.set_value(0.6), tau.animate.set_value(10), run_time=3, rate_func=linear)
        self.play(FadeIn(geo))
        self.say("Seen from the lab, the moving clock's photon travels a diagonal, which is longer. Since light has the same "
                 "speed c in every frame, each tick must take longer: the moving clock runs slow.", wait=0)
        self.play(tau.animate.set_value(18), run_time=6, rate_func=linear)
        self.catch_up()
        self.play(Write(eqs[0]))
        self.play(Write(eqs[1]))
        gl = always_redraw(lambda: T(f"γ = {1 / np.sqrt(1 - beta.get_value() ** 2):.2f}", size=26, color=ACCENT).move_to([3.7, 2.75, 0]))
        self.add(gl)
        self.say("Pythagoras on that triangle gives the time-dilation factor γ = 1/√(1 − v²/c²). Push v towards c and γ "
                 "blows up: nothing with mass can reach c.", wait=0)
        self.play(beta.animate.set_value(0.95), tau.animate.set_value(30), run_time=6, rate_func=linear)
        self.play(beta.animate.set_value(0.3), tau.animate.set_value(36), run_time=3, rate_func=linear)
        self.catch_up()
        ex = note_box("Muons made in the upper atmosphere live 2.2 μs, enough to travel only 660 m,\n"
                      "yet they reach the ground: at v = 0.995c, γ ≈ 10.", size=15, extra=True).move_to([-2.4, -2.0, 0])
        self.play(FadeIn(ex))
        self.say("This is tested every day: cosmic-ray muons reach the ground only because their clocks run slow, and "
                 "GPS satellites must correct for it.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def metrics(self):
        h = T("The line element: how to measure distances in spacetime", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        le = M(r"ds^2=\sum_{a,b}g_{ab}\,dx^a dx^b,\qquad a,b=0,1,2,3\ \ (0:\ \text{time},\ 1\text{--}3:\ \text{space})", size=34)
        le.move_to(UP * 2.3)
        self.play(Write(le))
        self.say("A metric is a rule for the distance between two nearby points. The metric tensor g_ab tells you how "
                 "to combine coordinate differences dx^a (one time, three space) into the squared interval ds².")
        # Euclidean: rotation leaves ds^2 invariant
        Pc = np.array([-3.5, -0.25, 0])
        S = 0.85
        th = ValueTracker(0)
        ev = np.array([1.6, 1.1])
        def euc():
            t = th.get_value()
            ex_ = np.array([np.cos(t), np.sin(t)])
            ey_ = np.array([-np.sin(t), np.cos(t)])
            g = VGroup(Arrow(Pc - 2.0 * S * np.r_[ex_, 0], Pc + 2.1 * S * np.r_[ex_, 0], buff=0, color=GREY_B, stroke_width=2),
                       Arrow(Pc - 1.6 * S * np.r_[ey_, 0], Pc + 1.75 * S * np.r_[ey_, 0], buff=0, color=GREY_B, stroke_width=2))
            x, y = ev @ ex_, ev @ ey_
            P = Pc + S * np.r_[ev, 0]
            g.add(DashedLine(P, Pc + S * x * np.r_[ex_, 0], color=GAS_COL, stroke_width=2),
                  DashedLine(P, Pc + S * y * np.r_[ey_, 0], color=GAS_COL, stroke_width=2),
                  VGroup(T(f"dx = {x:.2f}  dy = {y:.2f}", size=18, color=GAS_COL),
                         T(f"dx² + dy² = {x * x + y * y:.2f}", size=19, color=ACCENT)).arrange(RIGHT, buff=0.35).move_to(Pc + DOWN * 1.62))
            return g
        circ = Circle(radius=S * np.linalg.norm(ev), color=GAS_COL, stroke_width=1.5, stroke_opacity=0.5).move_to(Pc)
        pt = Dot(Pc + S * np.r_[ev, 0], radius=0.08, color=WHITE)
        E = always_redraw(euc)
        et = M(r"\text{Euclidean: }ds^2=dx^2+dy^2+dz^2", size=28).move_to([-3.5, 1.68, 0])
        self.play(FadeIn(et), Create(circ), FadeIn(pt))
        self.add(E)
        self.say("Euclidean space: ds² = dx² + dy² + dz², Pythagoras. Rotate the axes: dx and dy change, but the sum stays "
                 "the same. Points at a fixed distance lie on a circle.", wait=0)
        self.play(th.animate.set_value(0.9), run_time=4)
        self.play(th.animate.set_value(-0.4), run_time=3)
        self.catch_up()
        # Minkowski: boost leaves ds^2 invariant, events slide along hyperbolae
        Mc = np.array([3.3, -0.45, 0])
        b = ValueTracker(0)
        ev2 = np.array([0.6, 1.5])          # (x, ct)
        s2 = ev2[1] ** 2 - ev2[0] ** 2
        def mink():
            bb = b.get_value()
            g = 1 / np.sqrt(1 - bb * bb)
            # boosted axes: ct' axis along (bb, 1), x' axis along (1, bb)
            grp = VGroup(Line(Mc + S * np.array([-1.2, -1.2, 0]), Mc + S * np.array([1.85, 1.85, 0]), color=PHOTON, stroke_width=2, stroke_opacity=0.7),
                         Line(Mc + S * np.array([1.2, -1.2, 0]), Mc + S * np.array([-1.85, 1.85, 0]), color=PHOTON, stroke_width=2, stroke_opacity=0.7),
                         Arrow(Mc + S * np.array([-2.0, 0, 0]), Mc + S * np.array([2.2, 0, 0]), buff=0, color=GREY_B, stroke_width=2),
                         Arrow(Mc + S * np.array([0, -1.0, 0]), Mc + S * np.array([0, 2.15, 0]), buff=0, color=GREY_B, stroke_width=2))
            x, ct = ev2
            xp, ctp = g * (x - bb * ct), g * (ct - bb * x)
            # the event itself, drawn in the boosted frame's coordinates on the same diagram
            P = Mc + S * np.array([xp, ctp, 0])
            grp.add(Dot(P, radius=0.08, color=WHITE),
                    VGroup(T(f"x' = {xp:+.2f}  ct' = {ctp:.2f}", size=18, color=GAS_COL),
                           T(f"(ct')² − x'² = {ctp ** 2 - xp ** 2:.2f}", size=19, color=ACCENT)).arrange(RIGHT, buff=0.35).move_to(Mc + DOWN * 1.42))
            return grp
        hyp = ParametricFunction(lambda u: Mc + S * np.sqrt(s2) * np.array([np.sinh(u), np.cosh(u), 0]), t_range=[-1.05, 1.05],
                                 color=GAS_COL, stroke_width=1.5, stroke_opacity=0.6)
        mt = M(r"\text{SR (Minkowski): }ds^2=c^2dt^2-(dx^2+dy^2+dz^2)", size=28).move_to([3.3, 1.68, 0])
        mt.scale_to_fit_width(min(mt.width, 6.4))
        Mk = always_redraw(mink)
        lc = T("light: ds = 0", size=16, color=PHOTON).move_to(Mc + S * np.array([2.35, 1.5, 0]))
        self.play(FadeIn(mt), Create(hyp), FadeIn(lc))
        self.add(Mk)
        self.say("Special relativity: ds² = c²dt² − dx² − dy² − dz², with a minus sign. Change to a moving observer "
                 "(a Lorentz boost): the event's x and t both change, but c²t² − x² does not.", wait=0)
        self.play(b.animate.set_value(0.55), run_time=4)
        self.play(b.animate.set_value(-0.35), run_time=4)
        self.play(b.animate.set_value(0.0), run_time=2)
        self.catch_up()
        self.say("So events slide along hyperbolae instead of circles. The minus sign is the whole difference between "
                 "space and time. And the 45° lines, where ds = 0, are the same for everyone: light travels on null paths, ds = 0.")
        gm = VGroup(M(r"g_{ab}^{\rm Eucl}=\mathrm{diag}(1,1,1)", size=22, color=SOFT),
                    M(r"g_{ab}^{\rm Mink}=\mathrm{diag}(1,-1,-1,-1)", size=22, color=SOFT)).arrange(DOWN, buff=0.45).move_to([-0.1, 0.2, 0])
        gm.scale_to_fit_width(min(gm.width, 2.9))
        self.play(FadeIn(gm))
        self.wait(2.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def gr(self):
        h = T("Mass–energy curves spacetime", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        nv = VGroup(M(r"\text{Newton: }F=\frac{GMm}{r^2}", size=30), T("a force, acting instantaneously", size=18, color=SOFT)
                    ).arrange(DOWN, buff=0.1).move_to([-3.6, 2.2, 0])
        ev = VGroup(T("Einstein:", size=24, weight=BOLD, color=ACCENT),
                    T("mass–energy curves spacetime;\nfree particles and light follow the\nstraightest paths (geodesics)",
                      size=19, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to([3.4, 2.15, 0])
        self.play(FadeIn(nv))
        self.say("Newton: gravity is a force between masses, F = GMm/r², and it acts instantly across any distance.")
        self.play(FadeIn(ev))
        # embedding diagram: a well z = -A / sqrt(r^2 + eps^2), drawn as a projected wireframe
        depth = ValueTracker(0)
        C = np.array([-0.2, -0.6, 0])
        def well():
            A = depth.get_value()
            g = VGroup()
            el, az, sc = 0.42, 0.0, 1.0
            f = lambda x, y: -A / np.sqrt(x * x + y * y + 0.35)
            for k in np.linspace(-3, 3, 13):
                xs = np.linspace(-3, 3, 60)
                for line in ([(x, k) for x in xs], [(k, x) for x in xs]):
                    pts = [C + proj3d((x, y, f(x, y)), el, az, sc) for x, y in line]
                    g.add(VMobject(stroke_color="#4ea8ff", stroke_width=1.6, stroke_opacity=0.55).set_points_smoothly(pts))
            g.add(glow_star(0.18 + 0.12 * min(A, 1), temp_color(5800)).move_to(C + proj3d((0, 0, f(0, 0) + 0.15), el, az, sc)))
            return g
        W = always_redraw(well)
        self.add(W)
        self.play(depth.animate.set_value(1.0), run_time=3)
        self.say("Einstein: mass and energy curve spacetime, and free particles and light simply follow the straightest "
                 "possible paths, geodesics, in that curved geometry. 'Matter tells spacetime how to curve; spacetime tells "
                 "matter how to move.'")
        self.play(FadeOut(W), FadeOut(nv), FadeOut(ev))
        # light bending: numerically integrate rays in the weak-field deflection (exaggerated)
        S = np.array([-0.5, -0.1, 0])
        sun = glow_star(0.35, temp_color(5800)).move_to(S)
        k = ValueTracker(0)
        def rays():
            g = VGroup()
            kk = k.get_value()
            for b in (0.55, 0.9, 1.4, -0.55, -0.9, -1.4):
                pts = []
                y, vy = b, 0.0
                x = -6.0
                dx = 0.05
                while x < 3.0 and abs(y) < 2.0:
                    pts.append(S + np.array([x, y, 0]))
                    r3 = (x * x + y * y + 0.05) ** 1.5
                    vy += -kk * y / r3 * dx * 2         # transverse 'acceleration' ∝ 2GM/(c² r²): total α = 4GM/(c² b)
                    y += vy * dx
                    x += dx
                g.add(VMobject(stroke_color=PHOTON, stroke_width=2.5).set_points_smoothly(pts[::2]))
            return g
        R = always_redraw(rays)
        self.play(FadeIn(sun))
        self.add(R)
        self.play(k.animate.set_value(0.12), run_time=3)
        al = M(r"\alpha=\frac{4GM}{c^2b}", size=40, color=ACCENT).move_to([4.6, 1.9, 0])
        alt = T("(twice the Newtonian value)", size=18, color=SOFT).next_to(al, DOWN, buff=0.1)
        self.play(Write(al), FadeIn(alt))
        self.say("Light passing a mass at impact parameter b is deflected by α = 4GM/c²b, twice what Newtonian "
                 "gravity would give for a particle moving at c. (Exaggerated here: real angles are tiny.)")
        sunv = note_box(f"Grazing the Sun:\nα = 4GM☉/(c²R☉) = {4 * G_CGS * MSUN_CGS / (C_CGS ** 2 * 6.96e10) * 206265:.2f}″\n"
                        "(Newton: 0.87″). Measured by\nEddington's eclipse expedition\nin 1919: GR made Einstein famous.",
                        size=16, extra=True)
        sunv.scale_to_fit_width(min(sunv.width, 3.5)).to_edge(RIGHT, buff=0.2).set_y(-0.9)
        self.play(FadeIn(sunv))
        self.say("For a ray grazing the Sun this is 1.75 arcseconds. You met this in Part 5 as gravitational lensing.")
        self.play(FadeOut(R), FadeOut(sunv), FadeOut(al), FadeOut(alt), sun.animate.move_to([-4.6, 0.2, 0]).scale(0.6))
        # changes in curvature propagate at c
        earth = Dot([-2.6, 0.2, 0], radius=0.09, color=GAS_COL)
        el = T("Earth", size=16, color=GAS_COL).next_to(earth, DOWN, buff=0.1)
        front = ValueTracker(0.0)
        wave = always_redraw(lambda: VGroup(*[Circle(radius=max(0.01, front.get_value() - 0.18 * j), stroke_color="#4ea8ff",
                                                     stroke_width=3 - j, stroke_opacity=0.8 - 0.25 * j).move_to([-4.6, 0.2, 0])
                                              for j in range(3) if front.get_value() - 0.18 * j > 0]))
        tl = always_redraw(lambda: T(f"t = {front.get_value() / 2.0 * 8.3:.1f} min", size=20, color=ACCENT).move_to([-4.6, 2.55, 0]))
        self.play(FadeIn(earth), FadeIn(el))
        self.add(wave, tl)
        self.play(front.animate.set_value(2.0), run_time=4, rate_func=linear)
        tests = VGroup(T("Tests of GR", size=24, weight=BOLD, color=ACCENT),
                       bullet_list(["light bending  α = 4GM/c²b", "gravitational redshift", "black holes",
                                    "gravitational waves"], size=21)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([3.6, 0.6, 0])
        self.play(FadeIn(tests))
        self.say("And changes in curvature do not act instantly: they propagate at c, as gravitational waves. If the Sun "
                 "vanished, the Earth would keep orbiting for 8.3 minutes, the time the news takes to arrive.")
        gw = note_box("Gravitational waves from merging black holes were first detected by LIGO in 2015.\n"
                      "A 2017 neutron-star merger showed they travel at c to 1 part in 10¹⁵.", size=15, extra=True).move_to([0.6, -1.75, 0])
        self.play(FadeIn(gw))
        self.say("GR passes every test so far. For cosmology, it gives us the tool we need: a way to describe the "
                 "geometry of the entire Universe.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def geometries(self):
        h = T("Homogeneous + isotropic  ⇒  constant curvature", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        el, az = 0.38, 0.5
        xs = [-4.5, 0, 4.5]
        y0 = 0.8
        sc = 1.15
        # sphere k = +1
        sph = VGroup()
        for lat in np.linspace(-75, 75, 7):
            th = np.radians(lat)
            pts = [proj3d((np.cos(th) * np.cos(p), np.cos(th) * np.sin(p), np.sin(th)), el, az, sc) for p in np.linspace(0, TAU, 80)]
            sph.add(VMobject(stroke_color="#ff9f43", stroke_width=1.2, stroke_opacity=0.45).set_points_smoothly(pts))
        for lon in np.linspace(0, PI, 7)[:-1]:
            pts = [proj3d((np.cos(t) * np.cos(lon), np.cos(t) * np.sin(lon), np.sin(t)), el, az, sc) for t in np.linspace(0, TAU, 80)]
            sph.add(VMobject(stroke_color="#ff9f43", stroke_width=1.2, stroke_opacity=0.45).set_points_smoothly(pts))
        # geodesic triangle: north pole and two equator points 90° apart (three right angles)
        tri = VGroup()
        for a, b in [((0, 0, 1), (1, 0, 0)), ((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (0, 0, 1))]:
            a, b = np.array(a, float), np.array(b, float)
            pts = []
            for t in np.linspace(0, 1, 40):
                v = (1 - t) * a + t * b
                pts.append(proj3d(v / np.linalg.norm(v), el, az, sc))
            tri.add(VMobject(stroke_color=WHITE, stroke_width=4).set_points_smoothly(pts))
        S1 = VGroup(sph, tri).move_to([xs[0], y0, 0])
        # plane k = 0
        pl = VGroup()
        for k in np.linspace(-1.2, 1.2, 7):
            pl.add(Line(proj3d((-1.2, k, 0), el, az, sc), proj3d((1.2, k, 0), el, az, sc), color="#7fd1b9", stroke_width=1.2, stroke_opacity=0.5),
                   Line(proj3d((k, -1.2, 0), el, az, sc), proj3d((k, 1.2, 0), el, az, sc), color="#7fd1b9", stroke_width=1.2, stroke_opacity=0.5))
        tri2 = Polygon(proj3d((-0.8, -0.7, 0), el, az, sc), proj3d((0.9, -0.5, 0), el, az, sc), proj3d((0.0, 0.9, 0), el, az, sc),
                       color=WHITE, stroke_width=4)
        S2 = VGroup(pl, tri2).move_to([xs[1], y0, 0])
        # saddle k = -1 : z = (x^2 - y^2)/2
        sd = VGroup()
        f = lambda x, y: 0.45 * (x * x - y * y)
        for k in np.linspace(-1.1, 1.1, 7):
            pts1 = [proj3d((x, k, f(x, k)), el, az, sc) for x in np.linspace(-1.1, 1.1, 40)]
            pts2 = [proj3d((k, y, f(k, y)), el, az, sc) for y in np.linspace(-1.1, 1.1, 40)]
            sd.add(VMobject(stroke_color="#c77dff", stroke_width=1.2, stroke_opacity=0.5).set_points_smoothly(pts1),
                   VMobject(stroke_color="#c77dff", stroke_width=1.2, stroke_opacity=0.5).set_points_smoothly(pts2))
        V = [(-0.8, -0.7), (0.9, -0.5), (0.0, 0.9)]
        tri3 = VGroup()
        for (x0, y0_), (x1, y1) in [(V[0], V[1]), (V[1], V[2]), (V[2], V[0])]:
            # draw sides bowed towards the centroid (schematic geodesic triangle with angle sum < 180°)
            cx, cy = 0.03, -0.1
            pts = []
            for t in np.linspace(0, 1, 40):
                x = (1 - t) * x0 + t * x1
                y = (1 - t) * y0_ + t * y1
                w = 4 * t * (1 - t) * 0.35
                x, y = x + w * (cx - x), y + w * (cy - y)
                pts.append(proj3d((x, y, f(x, y)), el, az, sc))
            tri3.add(VMobject(stroke_color=WHITE, stroke_width=4).set_points_smoothly(pts))
        S3 = VGroup(sd, tri3).move_to([xs[2], y0, 0])
        labs = VGroup(
            VGroup(T("k = +1: closed, positively curved", size=18, color="#ff9f43", weight=BOLD), T("3-sphere: finite volume, no edge", size=15, color=SOFT),
                   M(r"\text{angles}>180^\circ,\ \ C<2\pi r", size=24)),
            VGroup(T("k = 0: flat", size=18, color="#7fd1b9", weight=BOLD), T("Euclidean geometry", size=15, color=SOFT),
                   M(r"\text{angles}=180^\circ,\ \ C=2\pi r", size=24)),
            VGroup(T("k = −1: open, negatively curved", size=18, color="#c77dff", weight=BOLD), T("saddle-like, infinite", size=15, color=SOFT),
                   M(r"\text{angles}<180^\circ,\ \ C>2\pi r", size=24)))
        for l, x in zip(labs, xs):
            l.arrange(DOWN, buff=0.1).move_to([x, -1.05, 0])
        sch = T("(the sphere's triangle has three 90° angles: 270°; the saddle triangle is schematic)", size=14, color=SOFT).move_to([0, -1.95, 0])
        for Sx, l in zip([S1, S2, S3], labs):
            self.play(Create(Sx[0]), run_time=1.2)
            self.play(Create(Sx[1]), FadeIn(l), run_time=1.0)
        self.play(FadeIn(sch))
        self.say("If space looks the same everywhere and in every direction, its curvature must be the same everywhere. "
                 "Only three options exist: flat (k = 0), positively curved and closed like a sphere (k = +1), or negatively "
                 "curved and open like a saddle (k = −1).")
        self.say("You can tell them apart from inside, without leaving the space: draw a big triangle and add its angles, "
                 "or measure the circumference C of a circle of radius r.")
        self.clear_stage()
        # circumference ratio vs r/R_curv (exact): sin(x)/x, 1, sinh(x)/x
        h2 = T("Measuring curvature from inside: circles", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h2))
        plot = Plot(x_range=(0, 3.0), y_range=(0, 3.2), width=5.4, height=3.6, xticks=((1, "1"), (2, "2"), (3, "3")),
                    yticks=((1, "1"), (2, "2"), (3, "3")), xlabel="r / (curvature radius)", ylabel="C / 2πr",
                    tick_size=17, label_size=18).move_to([2.9, 0.2, 0])
        c1 = plot.plot(lambda x: np.sin(x) / x if x > 1e-3 else 1, color="#ff9f43", stroke_width=4)
        c0 = plot.plot(lambda x: 1.0, color="#7fd1b9", stroke_width=4)
        c2 = plot.plot(lambda x: np.sinh(x) / x if x > 1e-3 else 1, color="#c77dff", stroke_width=4)
        l1 = T("closed: sin x / x", size=16, color="#ff9f43").move_to(plot.c2p(2.3, 0.55))
        l0 = T("flat", size=16, color="#7fd1b9").move_to(plot.c2p(2.6, 1.2))
        l2 = T("open: sinh x / x", size=16, color="#c77dff").move_to(plot.c2p(1.75, 2.6))
        self.play(FadeIn(plot), Create(c0), Create(c1), Create(c2), FadeIn(l0), FadeIn(l1), FadeIn(l2), run_time=2)
        # sphere picture with growing circle
        r = ValueTracker(0.3)
        C = np.array([-3.6, 0.1, 0])
        Rs = 1.6
        def sph_circle():
            x = r.get_value()
            g = VGroup(Circle(radius=Rs, color="#ff9f43", stroke_width=1.5, stroke_opacity=0.5).move_to(C))
            # side view of a sphere: circle of geodesic radius x*Rs drawn from the north pole
            th = x
            yy = Rs * np.cos(th)
            rr = Rs * np.sin(th)
            g.add(Ellipse(width=2 * rr, height=0.35 * rr + 0.01, color=WHITE, stroke_width=3).move_to(C + UP * yy))
            g.add(Arc(radius=Rs, start_angle=PI / 2, angle=-th, arc_center=C, color=ACCENT, stroke_width=4))
            g.add(T(f"r = {x * Rs / Rs:.2f} R,  C/2πr = {np.sin(x) / x:.2f}", size=18, color=ACCENT).move_to(C + DOWN * (Rs + 0.4)))
            return g
        SC = always_redraw(sph_circle)
        mk = always_redraw(lambda: Dot(plot.c2p(r.get_value(), np.sin(r.get_value()) / r.get_value()), radius=0.08, color=WHITE))
        self.add(SC, mk)
        self.say("On a sphere of radius R, a circle at distance r from the pole has circumference 2πR sin(r/R) < 2πr; "
                 "on a saddle, 2πR sinh(r/R) > 2πr. Small circles cannot tell: curvature shows on scales ~R.", wait=0)
        self.play(r.animate.set_value(2.6), run_time=7, rate_func=linear)
        self.play(r.animate.set_value(1.2), run_time=3)
        self.catch_up()
        tag = extra_tag(13).next_to(plot, UP, buff=0.1)
        self.play(FadeIn(tag))
        self.say("This is exactly what the CMB does for the whole Universe (Section 7): it compares a known size with "
                 "its angle on the sky, and finds the Universe flat.", extra=0.5)
        self.clear_stage()

    # ------------------------------------------------------------------
    def flrw(self):
        h = T("The FLRW metric", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        eq = M(r"ds^2", r"=", r"c^2dt^2", r"-", r"R^2(t)", r"\Big[", r"\frac{dr^2}{1-kr^2}", r"+", r"r^2(d\theta^2+\sin^2\theta\,d\phi^2)", r"\Big]",
               size=44, color=KEY).move_to(UP * 1.9)
        self.play(Write(eq), run_time=2)
        self.play(Create(key_box(eq, "KEY RESULT  (4)")))
        self.say("Putting it together, the most general homogeneous and isotropic spacetime is the "
                 "Friedmann–Lemaître–Robertson–Walker metric, key result (4).")
        notes = [(2, "time, as in Minkowski", WHITE), (4, "one overall scale R(t):\nthe size of the Universe", ACCENT),
                 (6, "curvature k = 0, ±1", "#c77dff"), (8, "angles: ordinary spherical\ncoordinates", SOFT)]
        arrows = VGroup()
        for n_, (idx, txt, col) in enumerate(notes):
            part = eq[idx]
            lab = T(txt, size=17, color=col, line_spacing=0.85)
            lab.next_to(part, DOWN, buff=0.72 if n_ % 2 == 0 else 1.45)
            arrows.add(VGroup(Arrow(lab.get_top(), part.get_bottom(), buff=0.08, color=col, stroke_width=2.5), lab))
        for a in arrows:
            self.play(FadeIn(a), run_time=0.7)
        self.say("Read it term by term: time; a single scale factor R(t) that stretches all of space; the curvature k, "
                 "which bends the radial distances; and ordinary angles. The coordinates (r, θ, φ) are comoving and dimensionless.")
        nb = note_box("Note (as flagged in your notes): the lecture wrote R(t) instead of R²(t) in front of the bracket, and swapped\n"
                      "'proper' and 'comoving'. Correct: r is comoving (fixed for each galaxy); R(t) r is the proper distance.",
                      size=15, color="#ffb4a2").move_to([0, -1.55, 0])
        self.play(FadeIn(nb))
        self.wait(4)
        self.clear_stage(keep=(h,))
        # comoving grid with proper distance growing
        R = ValueTracker(1.0)
        C = np.array([-3.4, -0.2, 0])
        s0 = 0.55
        def grid():
            g = VGroup()
            Rv = R.get_value()
            for i in range(-4, 5):
                for j in range(-3, 4):
                    p = C + Rv * s0 * np.array([i, j, 0])
                    if abs(p[0] - C[0]) < 3.1 and abs(p[1] - C[1]) < 2.1:
                        g.add(Dot(p, radius=0.06, color=ACCENT if (i, j) in ((0, 0), (3, 0)) else "#cfd6e4"))
            # labels: comoving r = 3 (fixed), proper D = R r (grows)
            if 3 * Rv * s0 < 3.1:
                g.add(Line(C + DOWN * 0.25, C + DOWN * 0.25 + Rv * s0 * 3 * RIGHT, color=KEY, stroke_width=4),
                      T(f"comoving r = 3 (fixed)", size=17, color=GAS_COL).move_to(C + UP * 0.32 + Rv * s0 * 1.5 * RIGHT).add_background_rectangle(color=BG, opacity=0.85, buff=0.04),
                      T(f"proper D = R r = {3 * Rv:.1f}", size=17, color=KEY).move_to(C + DOWN * 0.55 + Rv * s0 * 1.5 * RIGHT).add_background_rectangle(color=BG, opacity=0.85, buff=0.04))
            return g
        G = always_redraw(grid)
        self.add(G)
        Rl = always_redraw(lambda: T(f"R(t) = {R.get_value():.2f}", size=22, color=ACCENT).move_to([-3.4, 2.3, 0]))
        self.add(Rl)
        self.say("Each galaxy keeps fixed comoving coordinates. The proper distance between two galaxies, what a ruler "
                 "would measure right now, is D = R(t) r, and it grows as R grows.", wait=0)
        self.play(R.animate.set_value(1.75), run_time=6, rate_func=linear)
        self.catch_up()
        steps = VGroup(M(r"a(t)=\frac{R(t)}{R_0}\qquad(a=1\ \text{today})", size=30),
                       M(r"D=R(t)\,r", size=32),
                       M(r"\dot D=\dot R\,r=\frac{\dot R}{R}\,D", size=32)).arrange(DOWN, buff=0.3).move_to([3.4, 1.2, 0])
        for s_ in steps:
            self.play(Write(s_), run_time=1.1)
        self.say("Define the normalized scale factor a = R/R₀, equal to 1 today. Differentiate D = R r with r fixed: "
                 "the rate of change of the proper distance is Ṙ r, which is (Ṙ/R) times D.")
        res = M(r"v=H(t)\,D,\qquad H(t)\equiv\frac{\dot R}{R}=\frac{\dot a}{a}", size=38, color=KEY).move_to([3.4, -1.15, 0])
        self.play(Write(res), Create(key_box(res, "KEY RESULT  (5)")))
        self.play(R.animate.set_value(1.0), run_time=2)
        self.say("That is key result (5): Hubble's law is not an extra assumption, it follows from homogeneous expansion. "
                 "The Hubble parameter H = ȧ/a changes with time; H₀ is just today's value.", extra=0.5)
        self.say("The geometry is set. What decides R(t), how fast the Universe expands and whether it slows down? "
                 "Gravity, through the Friedmann equations.", extra=0.5)
        self.clear_stage()
