from common import *


def radial_traj(v0, R=0.8, GM=1.0, tmax=7.0, dt=0.002):
    """1-D radial motion r(t) launched from the surface with speed v0 (lands back on the surface if bound)."""
    ts, rs = [0.0], [R]
    r, v, t = R, v0, 0.0
    while t < tmax:
        a = -GM / r ** 2
        v += a * dt
        r += v * dt
        t += dt
        if r < R:
            r = R
            v = 0
        ts.append(t)
        rs.append(r)
    return np.array(ts), np.array(rs)


class S09_BlackHoles(LessonScene):
    def construct(self):
        self.section(6, "Black holes", "lectures Oct. 29 / Nov. 3 · HW3 Q3 · Midterm 2 Q5 · Maoz §4.5")

        # ---------------- 6.1 escape velocity -----------------------------
        h = T("6.1  Newtonian derivation of the Schwarzschild radius", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        Rp = 0.8
        C = np.array([-5.3, 0.0, 0])
        planet = Circle(radius=Rp, fill_color="#2e5c8a", fill_opacity=1, stroke_color="#9fd3ff").move_to(C)
        self.play(FadeIn(planet))
        v_esc = np.sqrt(2 / Rp)
        cases = [(0.78 * v_esc, 0.38, "#4ea8ff", "E < 0: bound, falls back"),
                 (1.0 * v_esc, 0.0, ACCENT, "E = 0: marginal, v → 0 at ∞"),
                 (1.3 * v_esc, -0.38, KEY, "E > 0: unbound, escapes")]
        tt = ValueTracker(0)
        objs = VGroup()
        trajs = []
        for v0, ang, col, txt in cases:
            ts, rs = radial_traj(v0, Rp)
            u = np.array([np.cos(ang), np.sin(ang), 0])
            trajs.append((ts, rs, u))
            path = DashedLine(C + Rp * u, C + 9.5 * u, color=col, stroke_width=1.5, stroke_opacity=0.5)
            objs.add(path)
        balls = VGroup()
        for (ts, rs, u), (_, _, col, _) in zip(trajs, cases):
            b = Dot(radius=0.09, color=col)
            b.add_updater(lambda m, ts=ts, rs=rs, u=u: m.move_to(C + np.interp(tt.get_value(), ts, rs) * u))
            balls.add(b)
        en = M(r"E=\tfrac12mv^2-\frac{GMm}{r}", size=40).move_to([3.6, 2.3, 0])
        self.play(Create(objs), Write(en))
        self.add(balls)
        labs = VGroup()
        for (ts, rs, u), (_, ang, col, txt) in zip(trajs, cases):
            rr = {0.38: 2.6, 0.0: 5.5, -0.38: 5.5}[round(ang, 2)]
            off = np.array([0, 0.35, 0]) if ang >= 0 else np.array([0, -0.4, 0])
            labs.add(T(txt, size=19, color=col).move_to(C + rr * u + off))
        self.say("Throw a particle straight up from a body of mass M. Its total energy E = ½mv² − GMm/r is conserved. "
                 "Three cases:", wait=0)
        self.play(tt.animate.set_value(7.0), run_time=7, rate_func=linear)
        self.play(FadeIn(labs))
        self.catch_up()
        self.say("Bound (E < 0): it falls back. Unbound (E > 0): it escapes with speed to spare. The dividing line is "
                 "E = 0 — the escape velocity.")
        for b in balls:
            b.clear_updaters()
        self.play(FadeOut(VGroup(objs, balls, labs, planet)))
        steps = VGroup(M(r"E=0:\quad\tfrac12v_{\rm esc}^2=\frac{GM}{r}", size=40),
                       M(r"\text{light can't escape when } v_{\rm esc}=c", size=34, color=SOFT),
                       M(r"r_s=\frac{2GM}{c^2}\approx3\ {\rm km}\Big(\frac{M}{M_\odot}\Big)", size=46, color=KEY)
                       ).arrange(DOWN, buff=0.45).move_to([0, 0.0, 0])
        self.play(en.animate.move_to([0, 2.1, 0]))
        self.play(Write(steps[0]))
        self.play(FadeIn(steps[1]))
        self.play(Write(steps[2]), Create(key_box(steps[2])))
        self.say("Set v_esc = c: nothing, not even light, gets out from inside r_s = 2GM/c² ≈ 3 km × (M/M☉), eq. (10). "
                 "By luck, this Newtonian argument gives exactly the GR event-horizon radius.")
        self.clear_stage()

        # ---------------- shrinking the Sun -------------------------------
        rs_km = 2.95
        logR = ValueTracker(np.log10(7e5))
        lo, hi = np.log10(rs_km), np.log10(7e5)
        C2 = np.array([-3.2, -0.2, 0])

        def star():
            lr = logR.get_value()
            f = (lr - lo) / (hi - lo)
            r = 0.45 + 1.9 * f
            vratio = np.sqrt(rs_km / 10 ** lr)
            if vratio >= 0.999:
                return icon_bh(0.45).move_to(C2)
            col = interpolate_color(ManimColor(temp_color(6000)), ManimColor("#9fd3ff"), min(1, 1.3 * (1 - f)))
            return glow_star(r, col, glow=1.3).move_to(C2)

        st = always_redraw(star)
        bar_bg = Rectangle(width=5.0, height=0.35, stroke_color=GREY_B).move_to([3.4, 0.6, 0])
        bar = always_redraw(lambda: Rectangle(width=max(5.0 * min(np.sqrt(rs_km / 10 ** logR.get_value()), 1), 0.01),
                                              height=0.35, stroke_width=0, fill_color=KEY, fill_opacity=0.9)
                            .align_to(bar_bg, LEFT).set_y(0.6))
        bl = T("escape velocity / c", size=20, color=SOFT).next_to(bar_bg, UP, buff=0.1)
        rd = always_redraw(lambda: T(f"R = {10 ** logR.get_value():,.0f} km".replace(",", " "), size=28).move_to([3.4, 1.8, 0]))
        vd = always_redraw(lambda: T(f"v_esc = {min(np.sqrt(rs_km / 10 ** logR.get_value()), 1):.3f} c", size=26,
                                     color=KEY).next_to(bar_bg, DOWN, buff=0.2))
        mtxt = T("M = 1 M☉ (fixed)", size=22, color=SOFT).move_to([3.4, 2.4, 0])
        self.add(st)
        self.play(FadeIn(bar_bg), FadeIn(bl), FadeIn(rd), FadeIn(vd), FadeIn(mtxt))
        self.add(bar)
        self.say("Take the Sun (escape speed 618 km/s ≈ 0.002 c) and squeeze it, keeping its mass. The escape velocity "
                 "grows as 1/√R...", wait=0)
        marks = [(6000, "white-dwarf size"), (12, "neutron-star size"), (rs_km, "R = r_s: BLACK HOLE")]
        for Rk, name in marks:
            self.play(logR.animate.set_value(np.log10(Rk)), run_time=3)
            tag = T(name, size=22, color=ACCENT if Rk > 3 else KEY).move_to([3.4, -1.5, 0])
            self.play(FadeIn(tag, shift=0.2 * UP))
            self.wait(0.8)
            self.play(FadeOut(tag))
        self.catch_up()
        self.say("A white dwarf: v_esc ≈ 0.02 c. A neutron star: already ~half the speed of light! At R = r_s ≈ 3 km it "
                 "reaches c: a black hole.")
        self.clear_stage()

        # ---------------- examples ---------------------------------------
        h = T("How big is r_s?", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        p1 = VGroup(Circle(radius=0.12, fill_color="#80cbc4", fill_opacity=1, stroke_width=0),
                    T("Earth (6 × 10²⁷ g)\nr_s = 0.9 cm\n— a marble", size=20, line_spacing=0.85)).arrange(DOWN, buff=0.4).move_to([-4.6, 0.4, 0])
        ns = Circle(radius=1.2, fill_color="#3a4f7a", fill_opacity=0.9, stroke_color="#9fd3ff")
        hz = Circle(radius=1.2 * 4.1 / 12, fill_color=BLACK, fill_opacity=1, stroke_color=KEY, stroke_width=2)
        p2 = VGroup(VGroup(ns, hz), T("1.4 M☉ neutron star\nR = 12 km,  r_s = 4.1 km\nonly ~3× smaller:\nGR effects are strong",
                                     size=20, line_spacing=0.85)).arrange(DOWN, buff=0.3).move_to([-0.3, 0.2, 0])
        orb = Circle(radius=0.6, stroke_color="#4ea8ff", stroke_width=2)
        hz2 = Circle(radius=1.2, stroke_color=KEY, stroke_width=3, fill_color=BLACK, fill_opacity=0.6)
        sun = Dot(radius=0.05, color=ACCENT)
        ed = Dot(orb.point_at_angle(0.6), radius=0.05, color="#4ea8ff")
        p3 = VGroup(VGroup(hz2, orb, sun, ed), T("10⁸ M☉ black hole\nr_s = 3 × 10⁸ km = 2 AU\n(Earth's orbit fits inside)",
                                                 size=20, line_spacing=0.85)).arrange(DOWN, buff=0.3).move_to([4.4, 0.2, 0])
        for p in (p1, p2, p3):
            self.play(FadeIn(p, shift=0.2 * UP))
        self.say("Examples: Earth would have to be crushed to a marble 1.8 cm across. A 1.4 M☉ neutron star has r_s = 4.1 km, "
                 "only ~3× below its radius — so GR matters for neutron stars. A 10⁸ M☉ black hole is 2 AU in radius.")
        self.clear_stage()

        # ---------------- 6.2 properties ---------------------------------
        h = T("6.2  Properties", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        props = VGroup(
            T("Form when a collapsing core exceeds the neutron-star maximum mass  (M_ZAMS ≳ 20 M☉)", size=22),
            T("Described by only three numbers: mass, spin, charge  (“no hair”)", size=22),
            T("Found by their gravity (X-ray binaries via the mass function, Part 1; Sgr A* via stellar orbits, Part 6)", size=20),
            T("... and by their accretion luminosity (Section 7)", size=20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(UP * 1.3)
        for p in props:
            p.scale_to_fit_width(min(p.width, 12.5))
        self.play(FadeIn(props[0]))
        self.play(FadeIn(props[1]))
        self.say("Black holes form when the collapsing core is too heavy even for neutron degeneracy. Remarkably, a black "
                 "hole is fully described by just its mass, spin and charge.")
        self.play(FadeIn(props[2:], lag_ratio=0.5))
        self.say("We can't see them directly, so we find them through their gravity on nearby stars, and through the "
                 "light emitted by matter falling in.")
        self.play(FadeOut(props))
        # frozen star
        bh = icon_bh(0.6).move_to([3.8, -0.4, 0])
        rsx = 3.8 - 0.6
        x0 = -5.0
        xt = ValueTracker(x0)
        hand = ValueTracker(PI / 2)

        def clock():
            x = xt.get_value()
            r = (3.8 - x)
            f = np.sqrt(max(1 - 0.6 / r, 0))
            col = interpolate_color(ManimColor(WHITE), ManimColor("#ff3b3b"), 1 - f)
            face = Circle(radius=0.35, stroke_color=col, stroke_width=3).move_to([x, -0.4, 0])
            hnd = Line([x, -0.4, 0], [x + 0.28 * np.cos(hand.get_value()), -0.4 + 0.28 * np.sin(hand.get_value()), 0],
                       color=col, stroke_width=3)
            return VGroup(face, hnd).set_opacity(0.15 + 0.85 * f)

        drv = Mobject()

        def drive(m, dt):
            x = xt.get_value()
            r = 3.8 - x
            # approach r_s asymptotically, as seen from far away
            xt.set_value(x + dt * 1.1 * (r - 0.6))
            f = np.sqrt(max(1 - 0.6 / (3.8 - xt.get_value()), 0))
            hand.increment_value(-dt * 4 * f)

        ck = always_redraw(clock)
        self.play(FadeIn(bh))
        self.add(ck)
        fl = T("a clock falling in, seen from far away:\nticks slower and slower, light redder and fainter", size=20,
               line_spacing=0.85).move_to([-2.0, 1.5, 0])
        self.play(FadeIn(fl))
        drv.add_updater(drive)
        self.add(drv)
        self.say("Seen from afar, a clock falling in ticks ever more slowly, and its light is redshifted more and more — "
                 "infinitely at r_s. The outside observer never quite sees it cross: a 'frozen star'.", wait=0)
        self.wait(9)
        self.catch_up()
        drv.clear_updaters()
        self.remove(drv)
        self.clear_stage()

        # ---------------- light bending ----------------------------------
        h = T("Gravity bends light", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        Mpos = np.array([0, -0.4, 0])
        mass = Dot(Mpos, radius=0.16, color=WHITE)
        self.play(FadeIn(mass))
        rays = VGroup()
        for b in (0.55, 0.9, 1.4, 2.0):
            for s in (1, -1):
                a_vis = 0.33 / b
                p0 = Mpos + np.array([-6.5, s * b, 0])
                p1 = Mpos + np.array([0, s * b, 0])
                d = np.array([np.cos(a_vis), -s * np.sin(a_vis), 0])
                p2 = p1 + 6.5 * d
                rays.add(VMobject(stroke_color=PHOTON, stroke_width=2).set_points_smoothly(
                    [p0, p0 + (p1 - p0) * 0.75, p1 + d * 0.01 + (np.array([0.5, 0, 0])) * 0.0, p1 + d * 1.0, p2]))
        self.play(LaggedStart(*[Create(r) for r in rays], lag_ratio=0.1), run_time=3)
        bb = DoubleArrow(Mpos, Mpos + UP * 0.9, buff=0, color=ACCENT, stroke_width=2, tip_length=0.12)
        bl = M("b", size=30, color=ACCENT).next_to(bb, LEFT, buff=0.05)
        self.play(GrowFromCenter(bb), FadeIn(bl))
        eq = M(r"\alpha=\frac{4GM}{c^2b}=\frac{2r_s}{b}", size=44, color=KEY).move_to([4.3, 2.0, 0])
        bgp = BackgroundRectangle(eq, color=BG, fill_opacity=0.9, buff=0.15)
        self.play(FadeIn(bgp), Write(eq), Create(key_box(eq)))
        ex = T("grazing the Sun: α = 2(2.95 km)/(696 000 km)\n= 8.5 × 10⁻⁶ rad = 1.75″  — confirmed\nduring the 1919 solar eclipse",
               size=18, line_spacing=0.85).move_to([-4.2, 2.2, 0])
        exb = BackgroundRectangle(ex, color=BG, fill_opacity=0.9, buff=0.1)
        self.play(FadeIn(exb), FadeIn(ex))
        self.say("Light passing a mass at impact parameter b is deflected by α = 4GM/(c²b) = 2r_s/b, eq. (11) — the closer "
                 "it passes, the more it bends (angles exaggerated here). For the Sun it's 1.75 arcsec.", extra=1)
        self.end_scene()
