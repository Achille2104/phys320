from common import *


def age_str(a):
    return f"{a/1e6:,.0f} Myr".replace(",", " ") if a < 1e9 else f"{a/1e9:.1f} Gyr"


def circle_overlap(d, r1, r2):
    if d >= r1 + r2:
        return 0.0
    if d <= abs(r1 - r2):
        return np.pi * min(r1, r2) ** 2
    a = r1 ** 2 * np.arccos(np.clip((d * d + r1 * r1 - r2 * r2) / (2 * d * r1), -1, 1))
    b = r2 ** 2 * np.arccos(np.clip((d * d + r2 * r2 - r1 * r1) / (2 * d * r2), -1, 1))
    c = 0.5 * np.sqrt(max((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2), 0))
    return a + b - c


class S02_Clusters(LessonScene):
    def construct(self):
        self.section("1.1", "Star clusters and ages", "lectures Oct. 15, 20 · Maoz §4.1")

        # ---------------- the Milky Way, edge-on --------------------------
        disk = VGroup(*[Ellipse(width=10 * (1 - 0.12 * i), height=0.5 * (1 - 0.12 * i), stroke_width=0,
                                fill_color="#9fb7ff", fill_opacity=0.10 + 0.05 * i) for i in range(6)])
        bulge = VGroup(*[Ellipse(width=2.2 - 0.3 * i, height=1.3 - 0.18 * i, stroke_width=0,
                                 fill_color="#ffe0a3", fill_opacity=0.18 + 0.1 * i) for i in range(5)])
        mw = VGroup(disk, bulge).shift(UP * 0.3)
        rng = np.random.default_rng(7)
        gcs = VGroup()
        for _ in range(70):
            v = rng.normal(size=3)
            v /= np.linalg.norm(v)
            rad = 3.0 * rng.uniform(0.25, 1.0) ** 0.7
            p = np.array([v[0] * rad * 1.45, v[1] * rad * 0.95, 0]) + UP * 0.3
            gcs.add(Dot(p, radius=0.045, color="#ffe6a6"))
        self.play(FadeIn(mw, scale=0.9), run_time=1.2)
        dl = T("disk", size=22, color="#9fb7ff").move_to([4.4, 0.8, 0])
        self.play(FadeIn(dl))
        self.play(LaggedStart(*[FadeIn(g, scale=3) for g in gcs], lag_ratio=0.02), run_time=2)
        hl = T("halo: ~150 globular clusters", size=22, color="#ffe6a6").move_to([4.0, 2.7, 0])
        self.play(FadeIn(hl))
        self.say("Our Galaxy (edge-on) has about 150 globular clusters. They are NOT in the disk: they "
                 "swarm in a roughly spherical halo around the Galaxy.")

        # zoom into one cluster
        target = gcs[5]
        ring = Circle(radius=0.2, color=ACCENT).move_to(target)
        self.play(Create(ring))
        self.play(FadeOut(VGroup(mw, gcs, dl, hl, ring)), run_time=0.8)
        cl = VGroup()
        for _ in range(900):
            # Plummer-like profile
            u = rng.uniform(0.01, 0.98)
            r = 0.55 / np.sqrt(u ** (-2 / 3) - 1)
            th = rng.uniform(0, 2 * np.pi)
            if r > 3.0:
                continue
            Teff = 10 ** rng.choice([3.58, 3.65, 3.72, 3.76, 3.8, 3.9], p=[0.06, 0.1, 0.3, 0.34, 0.15, 0.05])
            cl.add(Dot([r * np.cos(th) - 2.0, r * np.sin(th) * 0.95 + 0.2, 0], radius=rng.uniform(0.012, 0.04),
                       color=temp_color(Teff)).set_opacity(rng.uniform(0.5, 1)))
        self.play(FadeIn(cl, lag_ratio=0.002), run_time=2)
        facts = bullet_list(["10⁵ – 10⁶ stars, bound by gravity", "~10 pc across",
                             "~150 in the Milky Way, in the halo"], size=22)
        facts.move_to([3.6, 1.6, 0])
        self.play(FadeIn(facts, lag_ratio=0.3))
        key3 = VGroup(T("All stars in a cluster have:", size=24, weight=BOLD),
                      T("✓  the same distance", size=24, color=GREEN_B),
                      T("✓  the same age", size=24, color=GREEN_B),
                      T("✗  different masses", size=24, color=ACCENT)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        key3.move_to([3.6, -0.8, 0])
        self.play(FadeIn(key3, lag_ratio=0.4), run_time=1.5)
        self.say("This is why clusters are so precious: a cluster is a snapshot of stars of ALL masses "
                 "taken at ONE age, all at the same distance. Mass is the only variable.")
        self.clear_stage()

        # ---------------- HR diagram of an ageing cluster -----------------
        hr = HRDiagram(logT_range=(3.45, 4.6), logL_range=(-3, 5), width=6.6, height=4.9,
                       T_ticks=(30000, 10000, 5000, 3000), L_ticks=[-2, 0, 2, 4]).shift(LEFT * 2.2 + UP * 0.45)
        self.play(FadeIn(hr))
        n = 260
        u = rng.uniform(0, 1, n)
        masses = 10 ** (-0.45 + 1.8 * u ** 1.6)     # 0.35 .. 22 Msun, more low-mass stars
        jitL = rng.normal(0, 0.06, n)
        jitT = rng.normal(0, 0.008, n)
        wdj = rng.normal(0, 1, (n, 2))
        log_age = ValueTracker(6.3)

        def state(m, i, age):
            tau = tau_ms(m)
            f = age / tau
            lT0, lL0 = ms_logT(m) + jitT[i], ms_logL(m) + jitL[i]
            if f < 1:
                return lT0 - 0.02 * f, lL0 + 0.25 * f, 1.0, 0.055
            if f < 1.15:
                s = (f - 1) / 0.15
                lLend = max(lL0 + 0.9, 3.1)
                if s < 0.3:   # subgiant: cool at ~constant L
                    a = s / 0.3
                    return (1 - a) * (lT0 - 0.02) + a * 3.68, lL0 + 0.25 + 0.15 * a, 1.0, 0.055
                a = (s - 0.3) / 0.7  # climb the giant branch
                return 3.68 + (3.56 - 3.68) * a, lL0 + 0.4 + (lLend - lL0 - 0.4) * a, 1.0, 0.06
            return 4.15 + 0.07 * wdj[i, 0], -2.3 + 0.2 * wdj[i, 1], 0.55, 0.035

        dots = VGroup(*[Dot(radius=0.055) for _ in range(n)])

        def upd(g):
            age = 10 ** log_age.get_value()
            for i, (d, m) in enumerate(zip(g, masses)):
                lT, lL, op, rad = state(m, i, age)
                d.move_to(hr.p(lT, lL))
                d.set_fill(temp_color(10 ** lT), opacity=op)
                d.scale_to_fit_width(2 * rad)
            return g

        upd(dots)
        dots.add_updater(upd)
        self.play(FadeIn(dots), run_time=1)
        info_age = always_redraw(lambda: T("cluster age: " + age_str(10 ** log_age.get_value()), size=26,
                                           color=ACCENT).move_to([4.2, 2.2, 0]))
        mto = lambda: float((10 ** log_age.get_value() / 1e10) ** (-1 / 2.5))
        info_m = always_redraw(lambda: T(f"turn-off mass ≈ {mto():.2f} M☉", size=26).move_to([4.2, 1.6, 0]))

        def to_arrow():
            m = mto()
            p = hr.p(ms_logT(m), ms_logL(m))
            return Arrow(p + RIGHT * 1.3 + UP * 0.4, p + RIGHT * 0.12 + UP * 0.04, buff=0, color=ACCENT,
                         stroke_width=4, max_tip_length_to_length_ratio=0.25)

        arrow = always_redraw(to_arrow)
        ms_lab = T("main sequence", size=20, color=SOFT).move_to(hr.p(4.05, 1.0)).rotate(-0.55)
        self.play(FadeIn(ms_lab))
        self.say("Now let's age a cluster. Start very young: every star, whatever its mass, sits on the "
                 "main sequence — a band running from hot and bright to cool and faint.")
        self.add(info_age, info_m, arrow)
        self.say("As time passes, the most massive stars exhaust their core hydrogen first, peel off the MS "
                 "and become giants (then remnants). The MS is eaten from the top down.", wait=0)
        self.play(log_age.animate.set_value(10.08), run_time=16, rate_func=lambda t: smooth(t) * 0.7 + 0.3 * t)
        self.catch_up()
        to_lbl = T("turn-off", size=22, color=ACCENT).next_to(arrow, UP, buff=0.05).shift(RIGHT * 0.3)
        rg_lbl = T("giant branch", size=20, color=SOFT).move_to(hr.p(3.58, 3.8))
        wd_lbl = T("white dwarfs", size=20, color=SOFT).move_to(hr.p(4.15, -1.6))
        self.play(FadeIn(to_lbl), FadeIn(rg_lbl), FadeIn(wd_lbl))
        self.say("After ~12 Gyr only stars below ~0.9 M☉ remain on the MS. The upper MS is missing — just like "
                 "the observed colour–magnitude diagram of the globular cluster M55 in the lectures.")
        eq = M(r"\tau_{\rm MS}(M_{\rm TO})=\text{cluster age}", size=40, color=KEY).move_to([4.0, 0.2, 0])
        kb = key_box(eq, label="DATING A CLUSTER")
        self.play(Write(eq), Create(kb))
        gc = T("globular clusters: ~10–13 Gyr\n— among the oldest objects known", size=22,
               line_spacing=0.8).next_to(kb, DOWN, buff=0.35)
        self.play(FadeIn(gc))
        self.say("So: read off the turn-off mass, set the MS lifetime of that mass equal to the cluster age. "
                 "Globular clusters come out at 10–13 Gyr. (A colour–magnitude diagram is just the observer's "
                 "HR diagram: colour ↔ temperature, magnitude ↔ luminosity.)", extra=1)
        dots.clear_updaters()
        self.remove(info_age, info_m, arrow)
        self.clear_stage()

        # ---------------- radii --------------------------------------------
        self.say("A side remark from the notes: stars are unresolved points of light, so we almost never "
                 "measure their radius directly. Two indirect ways:", wait=0)
        e = M(r"L = 4\pi R^2\sigma T^4", r"\;\;\Rightarrow\;\;", r"R=\sqrt{\frac{L}{4\pi\sigma T^4}}", size=46)
        e.move_to(UP * 2.45)
        self.play(Write(e))
        self.catch_up()
        hr2 = HRDiagram(logT_range=(3.4, 4.7), logL_range=(-4, 6), width=5.0,
                        T_ticks=(30000, 10000, 3000), L_ticks=[-4, 0, 4], label_size=18, height=3.3).move_to([-3.4, -0.75, 0])
        self.play(FadeIn(hr2))
        lines = VGroup()
        for lr, name in [(-2, "0.01 R☉"), (0, "1 R☉"), (2, "100 R☉")]:
            f = lambda lT, lr=lr: 2 * lr + 4 * (lT - np.log10(5772))
            lo = max(3.4, np.log10(5772) + (-4 - 2 * lr) / 4)
            hi = min(4.7, np.log10(5772) + (6 - 2 * lr) / 4)
            p1, p2 = hr2.p(hi, f(hi)), hr2.p(lo, f(lo))
            ln = DashedLine(p1, p2, color=TEAL_B, stroke_width=2)
            lab = T(name, size=16, color=TEAL_B).move_to(hr2.p((lo + hi) / 2, f((lo + hi) / 2)) + UP * 0.25 + RIGHT * 0.25)
            lines.add(VGroup(ln, lab))
        lines_c = VGroup(*[l[0] for l in lines])
        self.play(Create(lines_c), FadeIn(VGroup(*[l[1] for l in lines])))
        m1 = T("① from L and T: lines of\nconstant radius on the HR diagram", size=19, line_spacing=0.8)
        m1.next_to(hr2, UP, buff=0.12).shift(RIGHT * 0.3)
        self.play(FadeIn(m1))

        # eclipsing binary
        R1, R2, a = 0.55, 0.25, 1.45
        cen = np.array([2.8, 0.35, 0])
        big = glow_star(R1, temp_color(4800), glow=1.3).move_to(cen)
        small = glow_star(R2, temp_color(15000), glow=1.3).move_to(cen + RIGHT * a)
        sb1, sb2 = 1.0, 2.2
        F0 = sb1 * np.pi * R1 ** 2 + sb2 * np.pi * R2 ** 2
        th = ValueTracker(0.0)

        def flux(t):
            x, z = a * np.cos(t), -a * np.sin(t)  # z>0 : small star in front
            ov = circle_overlap(abs(x), R1, R2)
            blocked = ov * (sb1 if z > 0 else sb2)
            return (F0 - blocked) / F0

        def small_upd(m):
            t = th.get_value()
            m.move_to(cen + RIGHT * a * np.cos(t))
            m.set_z_index(2 if -np.sin(t) > 0 else -1)

        small.add_updater(small_upd)
        big.set_z_index(0)
        lc = Axes(x_range=[0, 4 * np.pi, np.pi], y_range=[0.55, 1.05, 0.25], x_length=5.0, y_length=1.7, tips=False,
                  axis_config={"stroke_color": GREY_B, "include_ticks": False}).move_to([3.3, -1.55, 0])
        lcl = T("brightness vs time", size=16, color=SOFT).next_to(lc, UP, buff=0.02).align_to(lc, LEFT)
        curve = always_redraw(lambda: lc.plot(flux, x_range=[0, max(th.get_value(), 0.02), 0.01], color=ACCENT,
                                              stroke_width=3, use_smoothing=False))
        m2 = T("② eclipsing binaries", size=19).move_to(cen + UP * 1.15)
        self.play(FadeIn(big), FadeIn(small), FadeIn(lc), FadeIn(lcl), FadeIn(m2))
        self.add(curve)
        self.say("② In an eclipsing binary seen edge-on, the stars pass in front of each other. The durations "
                 "of the dips, combined with the orbital speed from Doppler shifts, give both radii.", wait=0)
        self.play(th.animate.set_value(4 * np.pi), run_time=9, rate_func=linear)
        self.catch_up()
        small.clear_updaters()
        self.end_scene()
