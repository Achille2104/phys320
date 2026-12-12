from common import *
from scipy.special import i0, i1, k0, k1

G_KPC = 4.30091e-6          # G in kpc (km/s)^2 / M_sun
MD, RD = 6e10, 2.8          # exponential disk (M_sun, kpc)
MB, AB = 1.5e10, 0.6        # Hernquist bulge
VINF, RC = 215.0, 7.0       # pseudo-isothermal dark halo
A0 = 1.2e-8                 # MoND acceleration scale, cm/s^2 (extra context)


def v_disk(R):
    """Exact circular speed of a razor-thin exponential disk (Freeman 1970)."""
    R = np.maximum(R, 1e-4)
    y = R / (2 * RD)
    S0 = MD / (2 * np.pi * RD ** 2)
    return np.sqrt(np.maximum(4 * np.pi * G_KPC * S0 * RD * y ** 2 * (i0(y) * k0(y) - i1(y) * k1(y)), 0))


def v_bulge(r):
    return np.sqrt(G_KPC * MB * r / (r + AB) ** 2)


def v_bary(r):
    return np.sqrt(v_disk(r) ** 2 + v_bulge(r) ** 2)


def v_halo(r, f=1.0):
    r = np.maximum(r, 1e-4)
    return f * VINF * np.sqrt(1 - (RC / r) * np.arctan(r / RC))


def v_tot(r, f=1.0):
    return np.sqrt(v_bary(r) ** 2 + v_halo(r, f) ** 2)


def v_mond(r):
    """MoND with the 'simple' interpolating function: a = aN/2 + sqrt(aN^2/4 + aN a0)."""
    rc = np.maximum(r, 1e-4) * 3.086e21
    aN = (v_bary(r) * 1e5) ** 2 / rc
    a = aN / 2 + np.sqrt(aN ** 2 / 4 + aN * A0)
    return np.sqrt(a * rc) / 1e5


def v_arctan(R, vc=200.0, rt=0.25):
    return vc * 2 / np.pi * np.arctan(R / rt)


class S03_Rotation(LessonScene):
    def construct(self):
        self.section(3, "Rotation curves and the mass of a galaxy", "lecture Nov. 19 · Maoz §7.1")
        self.measuring()
        self.weighing()
        self.flat_curves()
        self.proposals()
        self.escape()
        self.end_scene()

    # ------------------------------------------------------------------ 3.1
    def measuring(self):
        self.sub("3.1", "Measuring rotation")
        C = np.array([-3.7, 0.55, 0])
        Rg = 2.2
        inc = ValueTracker(60 * DEGREES)
        tt = ValueTracker(0)
        rng = np.random.default_rng(4)
        N = 260
        rr = 0.12 + Rg * np.sqrt(rng.random(N))
        th0 = rng.uniform(0, TAU, N)
        blue, red = ManimColor("#4ea8ff"), ManimColor("#ff5c5c")

        def galaxy():
            i = inc.get_value()
            g = VGroup()
            glow = VGroup(*[Ellipse(width=2 * r, height=2 * r * max(np.cos(i), 0.02), stroke_width=0, fill_color="#cdd6f0",
                                    fill_opacity=0.05).move_to(C) for r in np.linspace(Rg, 0.2, 8)])
            g.add(glow)
            for r, t0 in zip(rr, th0):
                v = v_arctan(r / Rg * 10, 200, 1.2)            # km/s, radius mapped to 0–10 kpc
                th = t0 + tt.get_value() * v / (r / Rg * 10 + 0.3) * 0.02
                x, y = r * np.cos(th), r * np.sin(th)
                vlos = v * np.cos(th) * np.sin(i)              # approaching (−) / receding (+)
                a = np.clip(vlos / 200, -1, 1)
                col = interpolate_color(WHITE, red, a) if a > 0 else interpolate_color(WHITE, blue, -a)
                g.add(Dot(C + np.array([x, y * np.cos(i), 0]), radius=0.03, color=col))
            g.add(glow_star(0.12, "#ffe2a8", glow=2.2).move_to(C))
            return g

        gal = always_redraw(galaxy)
        slit = Rectangle(width=2 * Rg + 0.5, height=0.16, stroke_color=ACCENT, stroke_width=2).move_to(C)
        self.add(gal)
        self.play(FadeIn(gal), run_time=1)
        self.play(tt.animate.set_value(40), run_time=4, rate_func=linear)
        self.say("Look at a disk galaxy tilted to our line of sight. The side turning towards us is blueshifted, the side "
                 "turning away is redshifted. Colours here show the Doppler shift of each bit of gas.", wait=0)
        self.play(tt.animate.set_value(110), run_time=6, rate_func=linear)
        self.catch_up()
        self.play(Create(slit), tt.animate.set_value(130), run_time=1.5, rate_func=linear)
        sl = T("spectrograph slit", size=18, color=ACCENT).next_to(slit, UP, buff=0.75)
        sla = Arrow(sl.get_bottom(), slit.get_top() + RIGHT * 0.9, buff=0.05, stroke_width=2, color=ACCENT)
        self.play(FadeIn(sl), GrowArrow(sla))
        # spectrum panel: x = wavelength, y = position along the slit
        lam0, vsys = 656.28, 1500.0
        lsys = lam0 * (1 + vsys / 3e5)
        box = Plot((lsys - 0.75, lsys + 0.75), (-Rg, Rg), width=4.6, height=3.6,
                   xticks=[(lsys - 0.5, f"{lsys - 0.5:.1f}"), (lsys, f"{lsys:.1f}"), (lsys + 0.5, f"{lsys + 0.5:.1f}")],
                   yticks=[], xlabel="wavelength (nm), near Hα", label_size=18).move_to([3.4, 0.65, 0])
        posl = T("position along slit", size=16, color=SOFT).rotate(PI / 2).next_to(box, LEFT, buff=0.15)
        cont = VGroup(*[Rectangle(width=4.6, height=0.08, stroke_width=0, fill_color=WHITE,
                                  fill_opacity=0.18 * np.exp(-abs(y) / 0.7)).move_to(box.c2p(lsys, y))
                        for y in np.linspace(-Rg + 0.04, Rg - 0.04, 55)])

        def line():
            i = inc.get_value()
            ys = np.linspace(-Rg, Rg, 121)
            lam = lsys * (1 + np.sign(ys) * v_arctan(np.abs(ys) / Rg * 10, 200, 1.2) * np.sin(i) / 3e5)
            return box.curve(lam, ys, color="#ff9db0", stroke_width=5)

        ln = always_redraw(line)
        self.play(Create(box), FadeIn(posl), FadeIn(cont))
        self.add(ln)
        self.play(tt.animate.set_value(150), run_time=1.5, rate_func=linear)
        self.say("Take a spectrum at every position along the slit. The Hα emission line from the gas is shifted by a "
                 "different amount at each position: the line traces out the rotation curve directly.", wait=0)
        self.play(tt.animate.set_value(220), run_time=6, rate_func=linear)
        self.catch_up()
        eq = M(r"\frac{\Delta\lambda}{\lambda_{\rm rest}}=\frac{\lambda_{\rm obs}-\lambda_{\rm rest}}{\lambda_{\rm rest}}=\frac{v}{c}",
               size=36).move_to([3.4, 3.05, 0])
        self.play(Write(eq), tt.animate.set_value(250), run_time=2, rate_func=linear)
        self.say("Doppler: Δλ/λ = v/c. For v = 200 km/s that is 6.7 × 10⁻⁴, a shift of only 0.44 nm at Hα: small, but "
                 "easily measured. The lines used are Hα, H I 21 cm (radio) and CO.", wait=0)
        self.play(tt.animate.set_value(330), run_time=7, rate_func=linear)
        self.catch_up()
        sysl = DashedLine(box.c2p(lsys, -Rg), box.c2p(lsys, Rg), color=SOFT, stroke_width=2)
        sysn = T("systemic velocity\n(whole galaxy recedes)", size=16, color=SOFT, line_spacing=0.8).next_to(box.c2p(lsys, -Rg), DOWN, buff=0.75)
        self.play(Create(sysl), FadeIn(sysn), tt.animate.set_value(350), run_time=1.5, rate_func=linear)
        self.say("Two corrections. First, subtract the systemic velocity: the whole galaxy moves away from us (here 1500 "
                 "km/s), so the line's centre is already shifted from 656.3 nm.", wait=0)
        self.play(tt.animate.set_value(420), run_time=6, rate_func=linear)
        self.catch_up()
        ic = M(r"v_{\rm rot}=\frac{v_{\rm los}}{\sin i}", size=40, color=ACCENT).move_to([-3.7, 3.0, 0])
        ir = always_redraw(lambda: T(f"i = {inc.get_value() / DEGREES:.0f}°    v_los,max = {200 * np.sin(inc.get_value()):.0f} km/s"
                                     f"  →  v_rot = 200 km/s", size=19, color=WHITE).move_to([-3.4, -2.05, 0]))
        self.play(Write(ic), FadeIn(ir))
        self.say("Second, we only measure the component along the line of sight. Tilt the disk and watch: the shift "
                 "shrinks as sin i. Face-on (i = 0) there is no signal at all.", wait=0)
        self.play(inc.animate.set_value(8 * DEGREES), tt.animate.set_value(500), run_time=5, rate_func=linear)
        self.play(inc.animate.set_value(80 * DEGREES), tt.animate.set_value(600), run_time=5, rate_func=linear)
        self.play(inc.animate.set_value(60 * DEGREES), tt.animate.set_value(640), run_time=2, rate_func=linear)
        self.catch_up()
        self.say("The inclination i comes from the disk's shape: a circular disk tilted by i looks like an ellipse with "
                 "axis ratio cos i. Divide by sin i and you recover the true rotation speed.")
        self.clear_stage()

    # ------------------------------------------------------------------ 3.2
    def weighing(self):
        self.sub("3.2", "Weighing a galaxy")
        C = np.array([-3.8, 0.3, 0])
        rad = 1.7
        shells = VGroup(*[Circle(radius=r, stroke_width=0, fill_color=DM_COL, fill_opacity=0.07).move_to(C)
                          for r in np.linspace(2.6, 0.3, 10)])
        inner = Circle(radius=rad, stroke_color=ACCENT, stroke_width=2, fill_color=ACCENT, fill_opacity=0.12).move_to(C)
        ang = ValueTracker(0)
        star = always_redraw(lambda: Dot(C + rad * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                         radius=0.08, color=WHITE))
        gl = always_redraw(lambda: Arrow(C + rad * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                         C + (rad - 0.8) * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                         buff=0, color=KEY, stroke_width=4, max_tip_length_to_length_ratio=0.3))
        ml = M(r"M(<r)", size=32, color=ACCENT).move_to(C + DOWN * 0.5)
        rl = always_redraw(lambda: Line(C, C + rad * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                                        color=GREY_B, stroke_width=2))
        self.play(FadeIn(shells), FadeIn(inner), FadeIn(ml))
        self.add(rl, star, gl)
        self.play(ang.animate.set_value(PI / 2), run_time=2, rate_func=linear)
        steps = VGroup(M(r"\frac{v^2}{r}=\frac{GM(<r)}{r^2}", size=44),
                       M(r"M(<r)=\frac{r\,v_{\rm rot}^2}{G}", size=52, color=KEY)).arrange(DOWN, buff=0.6).move_to([3.0, 1.4, 0])
        self.play(Write(steps[0]), ang.animate.set_value(PI), run_time=2, rate_func=linear)
        self.say("A star on a circular orbit of radius r: the centripetal acceleration v²/r is supplied by gravity. For a "
                 "spherical mass distribution only the mass INSIDE r pulls (Newton's shell theorem).", wait=0)
        self.play(ang.animate.set_value(3 * PI), run_time=7, rate_func=linear)
        self.catch_up()
        self.play(Write(steps[1]), ang.animate.set_value(3.5 * PI), run_time=1.5, rate_func=linear)
        kb = key_box(steps[1], "KEY RESULT  (2)")
        self.play(Create(kb), ang.animate.set_value(4 * PI), run_time=1, rate_func=linear)
        self.say("Solve for the mass: M(<r) = r v²/G, equation (2). Measure a speed and a radius and you have weighed "
                 "everything inside, luminous or not.", wait=0)
        self.play(ang.animate.set_value(6 * PI), run_time=6, rate_func=linear)
        self.catch_up()
        num = VGroup(T("Milky Way inside the solar circle:", size=22, weight=BOLD),
                     M(r"M(<R_0)=\frac{(8.3\times3.08\times10^{21}\,{\rm cm})(2.4\times10^{7}\,{\rm cm/s})^2}{6.67\times10^{-8}}", size=30),
                     M(r"=2.2\times10^{44}\ {\rm g}=1.1\times10^{11}\,M_\odot", size=36, color=ACCENT)
                     ).arrange(DOWN, buff=0.25).move_to([3.0, -1.15, 0])
        self.play(FadeIn(num[0]), Write(num[1]), ang.animate.set_value(6.5 * PI), run_time=2, rate_func=linear)
        self.play(Write(num[2]), ang.animate.set_value(7 * PI), run_time=1.5, rate_func=linear)
        self.say("For the Sun: r = 8.3 kpc, v = 240 km/s gives 1.1 × 10¹¹ solar masses inside our orbit. Note how cheap this "
                 "measurement is: one radius and one speed.", wait=0)
        self.play(ang.animate.set_value(9 * PI), run_time=6, rate_func=linear)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------ 3.3
    def flat_curves(self):
        self.sub("3.3", "Flat rotation curves and dark matter")
        # Solar system first (real planetary data)
        au = [0.387, 0.723, 1.0, 1.524, 5.203, 9.537, 19.19, 30.07]
        vk = [47.4, 35.0, 29.8, 24.1, 13.1, 9.7, 6.8, 5.4]
        names = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
        sp = Plot((0, 32), (0, 52), width=5.0, height=3.4,
                  xticks=[(0, "0"), (10, "10"), (20, "20"), (30, "30")], yticks=[(0, "0"), (25, "25"), (50, "50")],
                  xlabel="distance from the Sun (AU)", ylabel="orbital speed (km/s)", label_size=18).move_to([-3.3, 0.7, 0])
        kep = sp.plot(lambda x: 29.78 / np.sqrt(max(x, 0.3)), x_range=(0.33, 32), color=ACCENT, stroke_width=3)
        dots = VGroup(*[Dot(sp.c2p(a, v), radius=0.06, color=WHITE) for a, v in zip(au, vk)])
        nml = VGroup(*[T(n, size=13, color=SOFT).next_to(d, UR, buff=0.04) for n, d in zip(names, dots) if n in ("Mercury", "Earth", "Jupiter", "Neptune")])
        self.play(Create(sp))
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), FadeIn(nml))
        self.play(Create(kep))
        kl = M(r"v=\sqrt{GM_\odot/r}\ \propto r^{-1/2}", size=30, color=ACCENT).move_to(sp.c2p(20, 40))
        self.play(FadeIn(kl))
        self.say("First a system where all the mass sits in the centre: the Solar System. The planets (real data) follow "
                 "v = (GM☉/r)^½ ∝ r^−½ exactly. This is a Keplerian fall-off.")
        txt = VGroup(T("If a galaxy's mass were where its light is…", size=22, weight=BOLD),
                     M(r"r\gg r_{\rm light}:\ M(<r)\approx{\rm const}\ \Rightarrow\ v\propto r^{-1/2}", size=30),
                     T("…its rotation curve should also fall like this.", size=20, color=SOFT)).arrange(DOWN, buff=0.3).move_to([3.55, 0.9, 0])
        self.play(FadeIn(txt, lag_ratio=0.3), run_time=2)
        self.say("The light of a galaxy is concentrated towards its centre. If the mass followed the light, far outside "
                 "M(<r) would be constant and the rotation speed would drop like the planets'.")
        self.clear_stage()

        # galaxy rotation curve with an adjustable dark halo
        pl = Plot((0, 30), (0, 280), width=7.4, height=4.0,
                  xticks=[(0, "0"), (5, "5"), (10, "10"), (15, "15"), (20, "20"), (25, "25"), (30, "30")],
                  yticks=[(0, "0"), (100, "100"), (200, "200")],
                  xlabel="radius r (kpc)", ylabel="v_rot (km/s)", label_size=19).move_to([-1.6, 0.55, 0])
        rs = np.linspace(0.05, 30, 300)
        vd = pl.curve(rs, v_disk(rs), color="#9fc4ff", stroke_width=2.5).set_stroke(opacity=0.7)
        vbl = pl.curve(rs, v_bulge(rs), color="#ff9f43", stroke_width=2.5).set_stroke(opacity=0.8)
        vb = pl.curve(rs, v_bary(rs), color=STAR_COL, stroke_width=4.5)
        self.play(Create(pl))
        self.play(Create(vbl), Create(vd), run_time=1.5)
        leg = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.4, color="#ff9f43"), T("bulge", size=16)).arrange(RIGHT, buff=0.1),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color="#9fc4ff"), T("exponential disk (exact)", size=16)).arrange(RIGHT, buff=0.1),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color=STAR_COL, stroke_width=5), T("all the visible matter", size=16)).arrange(RIGHT, buff=0.1),
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([4.75, 2.3, 0])
        self.play(Create(vb), FadeIn(leg))
        self.say("Now a model galaxy: a bulge of 1.5 × 10¹⁰ M☉ and an exponential stellar disk of 6 × 10¹⁰ M☉ (its "
                 "rotation curve computed exactly). Yellow: the rotation curve the visible matter alone would produce.")
        self.say("It rises, peaks at a few kpc, then falls off, Kepler-like, beyond the stars.")
        flat = DashedLine(pl.c2p(8, 222), pl.c2p(30, 222), color=WHITE, stroke_width=3)
        obs = T("observed: v_rot stays constant\nout to the largest radii", size=19, color=WHITE, line_spacing=0.8).next_to(pl.c2p(19, 222), UP, buff=0.2)
        self.play(Create(flat), FadeIn(obs))
        self.say("But in the Milky Way and in every galaxy measured, the rotation curve stays FLAT out to the largest radii "
                 "observed (often with 21 cm gas, far beyond the stars).")
        # adjustable halo
        f = ValueTracker(0.0)
        vt = always_redraw(lambda: pl.curve(rs, v_tot(rs, f.get_value()), color=WHITE, stroke_width=5))
        vh = always_redraw(lambda: pl.curve(rs, v_halo(rs, f.get_value()), color=DM_COL, stroke_width=3))
        fl = always_redraw(lambda: T(f"dark halo: {f.get_value() * 100:.0f}%", size=20, color=DM_COL).move_to([4.75, 1.25, 0]))
        self.add(vh, vt, fl)
        self.play(FadeOut(flat), FadeOut(obs))
        self.say("Add an invisible, roughly spherical halo, with density ρ = ρ₀ / (1 + r²/r_c²). The curves add in "
                 "quadrature: v² = v²(stars) + v²(halo).", wait=0)
        self.play(f.animate.set_value(1.0), run_time=6)
        self.catch_up()
        mh = T("halo mass inside\n30 kpc ≈ 2.2 × 10¹¹ M☉\n≈ 3× all the stars", size=17, color=DM_COL, line_spacing=0.8).move_to([4.9, 0.35, 0])
        self.play(FadeIn(mh))
        self.say("Now the total is flat. Turn the halo off and on again: the visible matter dominates the inner few kpc, "
                 "and the dark halo dominates everything outside.", wait=0)
        self.play(f.animate.set_value(0.0), run_time=2.5)
        self.play(f.animate.set_value(1.0), run_time=2.5)
        self.catch_up()
        self.clear_stage()

        # what a flat curve implies
        d = VGroup(M(r"v_{\rm rot}=v_c={\rm const}\ \Rightarrow\ M(<r)=\frac{v_c^2}{G}\,r\ \propto r", size=40),
                   M(r"\frac{dM}{dr}=4\pi r^2\rho=\frac{v_c^2}{G}", size=40),
                   M(r"\rho(r)=\frac{v_c^2}{4\pi G r^2}\ \propto r^{-2}", size=50, color=KEY)).arrange(DOWN, buff=0.4).move_to([-2.6, 0.95, 0])
        d[2].shift(DOWN * 0.3)
        self.play(Write(d[0]))
        self.say("What does a flat curve mean? Plug v = v_c into (2): the enclosed mass grows linearly with radius, with no "
                 "end in sight.")
        self.play(Write(d[1]))
        self.say("A thin shell of radius r and thickness dr holds dM = 4πr²ρ dr. Set that equal to the slope v_c²/G...")
        self.play(Write(d[2]))
        kb = key_box(d[2], "KEY RESULT  (3)")
        self.play(Create(kb))
        self.say("... and the density falls as r^−2: equation (3). This is the profile of a 'singular isothermal sphere'.")
        # M(<r) vs L(<r)
        pm = Plot((0, 30), (0, 1.05), width=4.3, height=2.6, xticks=[(0, "0"), (10, "10"), (20, "20"), (30, "30")],
                  yticks=[(0, "0"), (1, "1")], xlabel="r (kpc)", ylabel="enclosed (normalised at 30 kpc)", label_size=15).move_to([4.2, 0.9, 0])
        Lr = lambda r: 1 - (1 + r / RD) * np.exp(-r / RD)
        Mr = lambda r: r * v_tot(r) ** 2
        lc = pm.curve(rs, Lr(rs) / Lr(30), color=STAR_COL, stroke_width=4)
        mc = pm.curve(rs, Mr(rs) / Mr(30), color=WHITE, stroke_width=4)
        ll = T("light L(<r)", size=16, color=STAR_COL).move_to(pm.c2p(19, 1.16))
        mlab = T("mass M(<r)", size=16, color=WHITE).move_to(pm.c2p(22, 0.55))
        self.play(Create(pm), Create(lc), FadeIn(ll))
        self.play(Create(mc), FadeIn(mlab))
        self.say("Compare the enclosed light (stellar disk) with the enclosed mass from the rotation curve. The light "
                 "has converged by 10–15 kpc; the mass is still climbing. There must be a lot of unseen mass.")
        self.clear_stage()

    # ------------------------------------------------------------------ two proposals
    def proposals(self):
        h = T("Two proposals", size=32, weight=BOLD).to_edge(UP, buff=0.75)
        c1 = VGroup(T("1. Dark matter", size=28, weight=BOLD, color=DM_COL),
                    bullet_list(["mass does not trace the stars:", "a big, roughly spherical halo, ρ ∝ r⁻²",
                                 "the standard interpretation", "also: cluster dynamics, lensing, CMB (Part 6)",
                                 "candidates: non-baryonic particles", "MACHOs (compact objects) ruled out",
                                 "  as the main part by microlensing"], size=19, buff=0.14)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        c2 = VGroup(T("2. Modified gravity (MoND)", size=28, weight=BOLD, color="#7fd1b9"),
                    bullet_list(["we don't understand gravity", "at low accelerations a ≪ a₀:", "F = m a² / a₀"],
                                size=19, buff=0.14)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        VGroup(c1, c2).arrange(RIGHT, buff=1.2, aligned_edge=UP).next_to(h, DOWN, buff=0.4)
        self.play(FadeIn(h))
        self.play(FadeIn(c1, lag_ratio=0.1), run_time=2)
        self.say("Proposal 1, dark matter: the mass simply does not trace the light. Galaxies sit in large halos of matter "
                 "that neither emits nor absorbs light. This is the standard interpretation.")
        self.say("What is it? Not faint stars, black holes or planets (MACHOs): microlensing surveys (Part 4) find far too "
                 "few of them. The favoured candidates are new, non-baryonic particles.")
        self.play(FadeIn(c2, lag_ratio=0.1), run_time=1.5)
        self.say("Proposal 2, MoND (Modified Newtonian Dynamics): perhaps there is no extra mass, and Newton's law F = ma "
                 "fails at the tiny accelerations in galaxy outskirts.")
        der = VGroup(M(r"\frac{GMm}{r^2}=m\frac{(v^2/r)^2}{a_0}", size=36),
                     M(r"\Rightarrow\ v^4=GMa_0", size=40, color="#7fd1b9"),
                     T("independent of r: a flat rotation curve!", size=20, color="#7fd1b9")).arrange(DOWN, buff=0.22)
        der.next_to(c2, DOWN, buff=0.35)
        self.play(Write(der[0]))
        self.say("With a = v²/r in the modified law, the r's cancel...", wait=0)
        self.play(Write(der[1]), FadeIn(der[2]))
        self.catch_up()
        self.say("... v⁴ = GMa₀, the same speed at every radius. MoND gets a flat curve without any dark matter.")
        self.clear_stage()
        # MoND curve vs dark matter curve (same baryons)
        pl = Plot((0, 30), (0, 280), width=7.0, height=3.8,
                  xticks=[(0, "0"), (10, "10"), (20, "20"), (30, "30")], yticks=[(0, "0"), (100, "100"), (200, "200")],
                  xlabel="radius r (kpc)", ylabel="v_rot (km/s)", label_size=19).move_to([-1.8, 0.5, 0])
        rs = np.linspace(0.05, 30, 300)
        vb = pl.curve(rs, v_bary(rs), color=STAR_COL, stroke_width=4)
        vdm = pl.curve(rs, v_tot(rs), color=DM_COL, stroke_width=4)
        vm = pl.curve(rs, v_mond(rs), color="#7fd1b9", stroke_width=4)
        self.play(Create(pl), Create(vb))
        leg = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.4, color=STAR_COL, stroke_width=5), T("Newton, visible matter only", size=17)).arrange(RIGHT, buff=0.1),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color=DM_COL, stroke_width=5), T("Newton + dark halo", size=17)).arrange(RIGHT, buff=0.1),
                     VGroup(Line(ORIGIN, RIGHT * 0.4, color="#7fd1b9", stroke_width=5), T("MoND, visible matter only", size=17)).arrange(RIGHT, buff=0.1),
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.6, 2.0, 0])
        self.play(Create(vdm), Create(vm), FadeIn(leg), run_time=2)
        ext = VGroup(extra_tag(14), T("a₀ ≈ 1.2 × 10⁻⁸ cm/s² and the smooth\n'simple' interpolation between the\n"
                                      "Newtonian and MoND regimes", size=16, color=SOFT, line_spacing=0.8),
                     T("MoND struggles with clusters, lensing\nand the CMB; dark matter fits all of them.", size=16,
                       color=SOFT, line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([4.6, -0.3, 0])
        self.play(FadeIn(ext))
        self.say("Same stars, two explanations: both flatten the curve. Rotation curves alone cannot decide between them. "
                 "Clusters, lensing and the CMB (Sections 7–8, Part 6) favour dark matter.", extra=1)
        self.clear_stage()

    # ------------------------------------------------------------------ escape velocity
    def escape(self):
        h = T("Escape velocity with a flat rotation curve  (Maoz Problem 7.3)", size=26, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        d = VGroup(M(r"r<R:\ \ M(<r)=\frac{v_c^2r}{G},\qquad r>R:\ \ M=\frac{v_c^2R}{G}\ \text{(all of it)}", size=32),
                   M(r"\Phi(r)=-\frac{GM}{R}-\int_r^R\frac{GM(<r')}{r'^2}dr'=-v_c^2-v_c^2\ln\frac{R}{r}", size=32),
                   M(r"v_{\rm esc}^2=-2\Phi=2v_c^2\Big(1+\ln\frac{R}{r}\Big)", size=44, color=KEY)).arrange(DOWN, buff=0.35).move_to(UP * 1.25)
        self.play(Write(d[0]))
        self.say("Suppose the flat rotation curve (the halo) stops at some radius R. Inside, M grows as r; outside, the "
                 "whole mass v_c²R/G acts like a point.")
        self.play(Write(d[1]), run_time=2)
        self.say("The potential at r: the point-mass part −GM/R, plus the work against the inner mass from r out to R. "
                 "Since GM(<r')/r'² = v_c²/r', the integral is v_c² ln(R/r).")
        self.play(Write(d[2]))
        kb = key_box(d[2], "KEY RESULT  (4)")
        self.play(Create(kb))
        self.say("Escape means ½v² + Φ ≥ 0, so v_esc² = 2v_c²(1 + ln R/r): equation (4). The bigger the halo, the higher "
                 "the escape speed, but only logarithmically.")
        self.play(FadeOut(d[0]), FadeOut(d[1]), VGroup(d[2], kb).animate.scale(0.7).move_to([-3.9, 2.25, 0]))
        Rt = ValueTracker(10.0)
        pl = Plot((8.3, 60), (300, 640), width=6.0, height=3.05,
                  xticks=[(10, "10"), (20, "20"), (30, "30"), (40, "40"), (50, "50"), (60, "60")],
                  yticks=[(300, "300"), (400, "400"), (500, "500"), (600, "600")],
                  xlabel="halo edge R (kpc)", ylabel="v_esc at the Sun (km/s)", label_size=18).move_to([-2.0, -0.3, 0])
        ve = lambda R: VC_ * np.sqrt(2 * (1 + np.log(R / 8.3)))
        curve = pl.plot(ve, x_range=(8.3, 60), color=WHITE, stroke_width=4)
        star = DashedLine(pl.c2p(8.3, 440), pl.c2p(60, 440), color=ACCENT, stroke_width=3)
        sl = T("fastest star seen near the Sun: 440 km/s", size=17, color=ACCENT).next_to(pl.c2p(34, 440), UP, buff=0.08)
        self.play(Create(pl), Create(curve))
        self.play(Create(star), FadeIn(sl))
        Rmin = 8.3 * np.exp(440 ** 2 / (2 * VC_ ** 2) - 1)
        knob = always_redraw(lambda: Dot(pl.c2p(Rt.get_value(), ve(Rt.get_value())), radius=0.09,
                                         color=GREEN_B if ve(Rt.get_value()) > 440 else KEY))
        rd = always_redraw(lambda: VGroup(
            T(f"R = {Rt.get_value():.1f} kpc", size=22),
            T(f"v_esc = {ve(Rt.get_value()):.0f} km/s", size=22),
            T("the 440 km/s star is bound ✓" if ve(Rt.get_value()) > 440 else "the 440 km/s star would escape ✗", size=20,
              color=GREEN_B if ve(Rt.get_value()) > 440 else KEY),
            T(f"M = v_c²R/G = {sci(VC_ ** 2 * 1e10 * Rt.get_value() * KPC / G_N / MSUN_CGS)} M☉", size=20),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).move_to([4.4, 0.3, 0]))
        self.add(knob, rd)
        self.say("The fastest star seen near the Sun moves at 440 km/s and is bound (v_c = 240 km/s, r = R₀ = 8.3 kpc). "
                 "Slide the halo edge R and see which halos can hold it.", wait=0)
        self.play(Rt.animate.set_value(Rmin), run_time=4)
        self.play(Rt.animate.set_value(30), run_time=3)
        self.play(Rt.animate.set_value(Rmin * 1.004), run_time=2)
        self.catch_up()
        vline = DashedLine(pl.c2p(Rmin, 300), pl.c2p(Rmin, 440), color=GREEN_B)
        self.play(Create(vline))
        res = VGroup(M(r"R>16\ {\rm kpc}", size=30, color=GREEN_B), M(r"M>2.2\times10^{11}\,M_\odot", size=30, color=GREEN_B)
                     ).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([4.3, -1.45, 0])
        self.play(Write(res))
        self.say("The halo must extend beyond ~16 kpc, about twice the Sun's orbit, and contain more than 2 × 10¹¹ M☉: "
                 "more than the 1.1 × 10¹¹ M☉ inside the solar circle.")
        note = VGroup(T("Note:", size=17, color=KEY, weight=BOLD),
                      T("the notes quote R > 18 kpc and M > 2.5 × 10¹¹ M☉. With exactly\nv_c = 240 km/s the numbers come out "
                        "at 16 kpc and 2.2 × 10¹¹ M☉.\nThe result is very sensitive to v_c (230 km/s gives 19 kpc).",
                        size=16, line_spacing=0.8)).arrange(RIGHT, buff=0.12, aligned_edge=UP).to_edge(RIGHT, buff=0.25).set_y(1.95)
        self.play(FadeIn(note))
        self.say("(The notes' 18 kpc corresponds to a slightly lower v_c. Same conclusion: the Galaxy's mass extends well "
                 "beyond the Sun's orbit.)", extra=1)


VC_ = 240.0
