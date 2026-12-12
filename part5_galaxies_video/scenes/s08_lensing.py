from common import *

RAD2AS = 206265.0
GPC = 1e3 * MPC


def lens_image(beta_x, beta_y, thE, half, n=360, r0=0.055, q=0.75, pa=0.5):
    """Ray-trace a singular isothermal sphere (lens equation beta = theta - thE * theta/|theta|).
    Every image-plane pixel theta is mapped back to the source plane and given the source's surface brightness
    there, so surface brightness is conserved and the arcs come out with the right shapes.
    Angles in units where thE is the Einstein radius; returns an RGBA uint8 array."""
    x = np.linspace(-half, half, n)
    X, Y = np.meshgrid(x, -x)
    r = np.sqrt(X ** 2 + Y ** 2) + 1e-9
    BX = X - thE * X / r
    BY = Y - thE * Y / r
    return source_rgba(BX - beta_x, BY - beta_y, r0 * thE, q, pa)


def source_rgba(dx, dy, r0, q=0.75, pa=0.5):
    c, s = np.cos(pa), np.sin(pa)
    u = c * dx + s * dy
    v = (-s * dx + c * dy) / q
    rr = np.sqrt(u ** 2 + v ** 2)
    I = np.exp(-rr / r0)
    # a small off-centre knot shows which way round each image is (parity)
    I += 0.8 * np.exp(-((u - 1.6 * r0) ** 2 + (v - 0.6 * r0) ** 2) / (0.35 * r0) ** 2)
    I = np.clip(I, 0, 1)
    a = np.zeros(dx.shape + (4,), dtype=np.uint8)
    a[..., 0] = np.clip(140 + 115 * I, 0, 255) * (I > 0.01)
    a[..., 1] = np.clip(185 + 70 * I, 0, 255) * (I > 0.01)
    a[..., 2] = 255 * (I > 0.01)
    a[..., 3] = np.clip(I * 1.6, 0, 1) * 255
    return a


def DashedCircle(radius, color=WHITE, stroke_width=2, num_dashes=30):
    return DashedVMobject(Circle(radius=radius, color=color, stroke_width=stroke_width), num_dashes=num_dashes)


class S08_Lensing(LessonScene):
    def construct(self):
        self.section(8, "Gravitational lensing by galaxies", "Maoz §7.1–7.4 · Problem 7.5 · lecture Nov. 24 (light bending)")
        self.bending()
        self.einstein()
        self.images()
        self.weak()
        self.wrap()
        self.end_scene()

    # ------------------------------------------------------------------
    def bending(self):
        h = T("Light bending: point mass vs galaxy", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        XL, X0, X1 = -1.8, -6.6, 2.0
        Y0 = 0.45
        mix = ValueTracker(0.0)
        bs = [0.35, 0.7, 1.05, 1.4, 1.75]
        K = 0.17         # exaggerated point-mass deflection: alpha_vis = K / b
        A0 = 0.17 / 1.05

        def alpha_vis(b):
            m = mix.get_value()
            return (1 - m) * K / abs(b) + m * A0

        def rays():
            g = VGroup()
            for b in bs:
                for sgn in (1, -1):
                    y = Y0 + sgn * b
                    a = alpha_vis(b)
                    end = np.array([X1, y - sgn * np.tan(a) * (X1 - XL), 0])
                    g.add(VMobject(stroke_color=PHOTON, stroke_width=2.5).set_points_as_corners(
                        [np.array([X0, y, 0]), np.array([XL, y, 0]), end]))
            return g
        lens_pt = glow_star(0.12, "#fff6e6", layers=6).move_to([XL, Y0, 0])
        lens_gal = elliptical_galaxy(0.55, 0.9).move_to([XL, Y0, 0])
        rr = always_redraw(rays)
        axis = DashedLine([X0, Y0, 0], [X1, Y0, 0], color=GREY_D, stroke_width=1.5)
        self.play(Create(axis), FadeIn(lens_pt))
        self.play(Create(rr), run_time=1.5)
        eq1 = M(r"\alpha=\frac{4GM}{c^2\,b}", size=40).move_to([4.6, 2.2, 0])
        self.play(Write(eq1))
        bl = T("b = impact parameter", size=17, color=SOFT).next_to(eq1, DOWN, buff=0.12)
        self.play(FadeIn(bl))
        self.say("General relativity: light passing a mass M at impact parameter b is deflected by α = 4GM/c²b (lecture "
                 "Nov. 24). Rays passing close are bent most: a point mass is a strange lens with no single focus.")
        pl = Plot(x_range=(0, 2), y_range=(0, 0.6), width=2.6, height=1.7, xlabel="b", ylabel="α",
                  label_size=18).move_to([4.7, -0.55, 0])
        cpt = pl.plot(lambda b: K / max(b, 0.05), x_range=(0.28, 2), color="#fff6e6", stroke_width=3)
        cgal = always_redraw(lambda: pl.plot(lambda b: alpha_vis(max(b, 0.05)), x_range=(0.28, 2), color=ACCENT,
                                             stroke_width=3).set_stroke(opacity=mix.get_value()))
        ptl = T("point mass ∝ 1/b", size=15, color="#fff6e6").move_to(pl.c2p(0.95, 0.52))
        self.play(FadeIn(pl), Create(cpt), FadeIn(ptl))
        sun = VGroup(extra_tag(13), T("Grazing the Sun: α = 4GM☉/c²R☉ = 1.75″, twice the\n'Newtonian' value; "
                                      "measured by Eddington in 1919.", size=15, color=SOFT, line_spacing=0.85)
                     ).arrange(DOWN, aligned_edge=LEFT, buff=0.06).move_to([-3.7, -1.95, 0])
        self.play(FadeIn(sun))
        self.say("For a galaxy, only the mass inside the light ray's path counts. With a flat rotation curve, M(<r) = v_c² r/G "
                 "grows exactly like r...")
        self.play(FadeOut(sun))
        eq2 = M(r"M(<b)=\frac{v_c^2\,b}{G}\ \Rightarrow\ \alpha=\frac{4v_c^2}{c^2}", size=32, color=ACCENT).move_to([4.5, 1.15, 0])
        self.add(cgal)
        self.play(mix.animate.set_value(1), Write(eq2), FadeOut(lens_pt), FadeIn(lens_gal), run_time=3)
        gl = T("galaxy: same α\nfor every b", size=15, color=ACCENT, line_spacing=0.8).move_to(pl.c2p(1.55, 0.3))
        self.play(FadeIn(gl))
        self.say("... so b cancels: every ray is bent by the SAME angle, α = 4v_c²/c², whatever its impact parameter.")
        val = M(r"v_c=300\ {\rm km/s}:\ \ \alpha=4\times10^{-6}\ {\rm rad}=0.8''", size=30).move_to([-3.4, -1.65, 0])
        self.play(Write(val))
        self.say("For v_c = 300 km/s: v_c/c = 10⁻³, so α = 4 × 10⁻⁶ rad, under one arcsecond. Tiny, but routinely "
                 "measured with the Hubble Space Telescope.")
        ex = VGroup(extra_tag(13), T("Using the projected mass of an isothermal sphere instead gives\n"
                                     "α = 2π v_c²/c² (π/2 larger): same order of magnitude.", size=15,
                                     color=SOFT, line_spacing=0.85)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        ex.move_to([-3.4, -2.2, 0])
        self.play(FadeIn(ex))
        self.wait(3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def einstein(self):
        h = T("The Einstein ring", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        XO, XS, YA = -5.6, 5.6, 1.15
        f = ValueTracker(0.5)

        def geom():
            fv = f.get_value()
            xl = XO + (XS - XO) * fv
            hh = 2.4 * fv * (1 - fv)
            return xl, hh

        def diagram():
            xl, hh = geom()
            g = VGroup()
            for s in (1, -1):
                P = np.array([xl, YA + s * hh, 0])
                g.add(Line([XS, YA, 0], P, color=PHOTON, stroke_width=3),
                      Line(P, [XO, YA, 0], color=PHOTON, stroke_width=3),
                      DashedLine(P, [XS, YA + s * hh * (XS - XO) / (xl - XO), 0], color=PHOTON,
                                 stroke_width=1.5, dash_length=0.08).set_opacity(0.6))
            g.add(elliptical_galaxy(0.3, 0.9).move_to([xl, YA, 0]))
            g.add(T("lens", size=16, color=STAR_COL).move_to([xl, YA - 0.42, 0]))
            ytop = YA + hh * (XS - XO) / (xl - XO)
            g.add(T("apparent\nimages", size=14, color=SOFT, line_spacing=0.8).move_to([XS - 0.15, min(ytop, 2.5) + 0.3, 0]))
            # distance arrows
            ya = YA - 1.35
            for (a, b, lab) in ((XO, xl, r"D_L"), (xl, XS, r"D_{LS}")):
                arr = DoubleArrow([a, ya, 0], [b, ya, 0], buff=0, stroke_width=2, color=GREY_B, tip_length=0.15)
                g.add(arr, M(lab, size=26, color=SOFT).next_to(arr, UP, buff=0.05))
            arr = DoubleArrow([XO, ya - 0.55, 0], [XS, ya - 0.55, 0], buff=0, stroke_width=2, color=GREY_B, tip_length=0.15)
            g.add(arr, M(r"D_S", size=26, color=SOFT).next_to(arr, UP, buff=0.05))
            # angle labels
            g.add(M(r"\theta_E", size=24, color=ACCENT).move_to([XO + 0.75, YA + 0.17, 0]))
            g.add(M(r"\alpha", size=24, color=KEY).move_to([xl + 0.3, YA + hh + 0.25, 0]))
            return g
        obs = VGroup(Dot([XO, YA, 0], color=WHITE), T("observer", size=16, color=SOFT).move_to([XO, YA - 0.3, 0]))
        src = VGroup(Dot([XS, YA, 0], color="#9fd3ff", radius=0.09), T("source", size=16, color="#9fd3ff").move_to([XS, YA - 0.3, 0]))
        dg = always_redraw(diagram)
        self.play(FadeIn(obs), FadeIn(src))
        self.add(dg)
        self.say("Now put a source exactly behind the lens. By symmetry, rays leaving the source at the right angle are "
                 "bent towards us on EVERY side of the lens: we see a ring of angular radius θ_E (vertical scale exaggerated).")
        d1 = M(r"\theta_E\,D_S=\alpha\,D_{LS}\quad\Rightarrow\quad\theta_E=\alpha\,\frac{D_{LS}}{D_S}", size=36).move_to([0, -1.55, 0])
        self.play(Write(d1))
        self.say("Extend the apparent ray back to the source plane: it lands θ_E D_S above the source. The bend α, acting over "
                 "the distance D_LS, must close exactly that gap: θ_E D_S = α D_LS.")
        self.play(FadeOut(d1))
        d2 = M(r"\theta_E=\alpha\frac{D_{LS}}{D_S}=\frac{4v_c^2}{c^2}\cdot\frac12=2\Big(\frac{v_c}{c}\Big)^2", size=40, color=KEY)
        d2.move_to([0, -1.75, 0])
        self.play(Write(d2), Create(key_box(d2, "KEY RESULT  (9)")))
        self.say("For a galaxy halfway to the source, D_LS/D_S = ½, and with α = 4v_c²/c² the Einstein radius is "
                 "θ_E = 2(v_c/c)²: key result (9).")
        self.clear_stage(keep=(h,))
        # numbers + slider on lens position
        eq = M(r"\theta_E=2\Big(\frac{v_c}{c}\Big)^2", size=36, color=KEY).move_to([-4.6, 2.35, 0])
        kb = key_box(eq, "(9)")
        self.play(FadeIn(eq), Create(kb))
        nums = VGroup(M(r"v_c=300\ {\rm km/s}:\ \ \theta_E=2\times(10^{-3})^2=2\times10^{-6}\ {\rm rad}=0.4''", size=30),
                      M(r"R_E=\theta_E\,D_L=2\times10^{-6}\times0.5\ {\rm Gpc}\approx1\ {\rm kpc}", size=30)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([1.4, 2.2, 0])
        self.play(Write(nums[0]))
        self.play(Write(nums[1]))
        self.say("Numbers: v_c = 300 km/s gives θ_E = 2 × 10⁻⁶ rad = 0.4 arcseconds. For a lens at 0.5 Gpc, the ring "
                 "has a physical radius of about 1 kpc: it probes the mass inside the inner kiloparsec.")
        f2 = ValueTracker(0.5)
        vc = 300 * KMS
        DS = 1.0 * GPC
        pl = Plot(x_range=(0, 1), y_range=(0, 1.2), width=4.6, height=2.4, xticks=(0.25, 0.5, 0.75, 1),
                  yticks=(0.4, 0.8, 1.2), xlabel="lens position D_L / D_S  (source at 1 Gpc)", ylabel="",
                  tick_size=18, label_size=18).move_to([-3.3, -0.55, 0])
        th = pl.plot(lambda x: 4 * (vc / C_CGS) ** 2 * (1 - x) * RAD2AS, x_range=(0.02, 0.98), color=ACCENT)
        re = pl.plot(lambda x: 4 * (vc / C_CGS) ** 2 * (1 - x) * x * DS / KPC, x_range=(0.02, 0.98), color="#7fd1b9")
        lt = T("θ_E (arcsec)", size=17, color=ACCENT).move_to(pl.c2p(0.86, 0.33))
        lr = T("R_E (kpc)", size=17, color="#7fd1b9").move_to(pl.c2p(0.5, 1.15))
        d1 = always_redraw(lambda: Dot(pl.c2p(f2.get_value(), 4 * (vc / C_CGS) ** 2 * (1 - f2.get_value()) * RAD2AS),
                                       radius=0.07, color=ACCENT))
        d2_ = always_redraw(lambda: Dot(pl.c2p(f2.get_value(), 4 * (vc / C_CGS) ** 2 * (1 - f2.get_value()) * f2.get_value() * DS / KPC),
                                        radius=0.07, color="#7fd1b9"))
        rd = always_redraw(lambda: VGroup(
            T(f"D_L = {f2.get_value():.2f} Gpc", size=22),
            T(f"θ_E = {4 * (vc / C_CGS) ** 2 * (1 - f2.get_value()) * RAD2AS:.2f}″", size=22, color=ACCENT),
            T(f"R_E = {4 * (vc / C_CGS) ** 2 * (1 - f2.get_value()) * f2.get_value() * DS / KPC:.2f} kpc", size=22, color="#7fd1b9"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([1.2, -0.5, 0]))
        ring = always_redraw(lambda: VGroup(
            Circle(radius=1.25 * (1 - f2.get_value()), color="#9fd3ff", stroke_width=6).set_stroke(opacity=0.85),
            elliptical_galaxy(0.2, 0.9)).move_to([4.6, -0.5, 0]))
        ringl = T("angular size on the sky", size=16, color=SOFT).move_to([4.6, -2.05, 0])
        ex = extra_tag(13).move_to([-3.3, 1.2, 0])
        self.play(FadeIn(pl), FadeIn(ex), Create(th), Create(re), FadeIn(ringl))
        self.add(d1, d2_, rd, ring)
        self.say("Slide the lens between us and a source at 1 Gpc. The angle θ_E ∝ D_LS/D_S is largest for nearby lenses, "
                 "but the physical ring R_E = θ_E D_L is largest halfway.", wait=0)
        self.play(f2.animate.set_value(0.12), run_time=3.5)
        self.play(f2.animate.set_value(0.88), run_time=5)
        self.play(f2.animate.set_value(0.5), run_time=2.5)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def images(self):
        h = T("What the telescope sees: arcs and rings", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        thE = 1.15
        HALF = 2.25
        Ci = np.array([2.6, 0.2, 0])
        Cs = np.array([-4.3, 0.55, 0])
        SS = 0.6            # source-plane inset: screen units per image-plane unit
        bx = ValueTracker(2.3)
        by = ValueTracker(0.0)

        def img():
            a = lens_image(bx.get_value() * thE, by.get_value() * thE, thE, HALF)
            im = ImageMobject(a)
            im.height = 2 * HALF
            return im.move_to(Ci)
        frame_i = Square(2 * HALF, stroke_color=GREY_D, stroke_width=1.5).move_to(Ci)
        im = always_redraw(img)
        lensg = elliptical_galaxy(0.42, 0.88).move_to(Ci).set_z_index(5)
        ering = DashedCircle(radius=thE, color=KEY, stroke_width=1.5, num_dashes=40).move_to(Ci).set_z_index(6)
        ering_l = T("θ_E", size=18, color=KEY).move_to(Ci + np.array([thE * 0.78, thE * 0.78, 0]) + 0.18 * UR)
        lab_i = T("image plane: what we observe", size=18, color=SOFT).next_to(frame_i, UP, buff=0.08)
        # source plane inset
        frame_s = Square(2 * HALF * SS, stroke_color=GREY_D, stroke_width=1.5).move_to(Cs)
        caus = DashedCircle(radius=thE * SS, color=KEY, stroke_width=1.5, num_dashes=30).move_to(Cs)
        lpos = Cross(scale_factor=0.07, stroke_color=STAR_COL, stroke_width=3).move_to(Cs)

        def src():
            n = 220
            x = np.linspace(-HALF, HALF, n)
            X, Y = np.meshgrid(x, -x)
            a = source_rgba(X - bx.get_value() * thE, Y - by.get_value() * thE, 0.055 * thE)
            m = ImageMobject(a)
            m.height = 2 * HALF * SS
            return m.move_to(Cs)
        sm = always_redraw(src)
        lab_s = T("source plane: what is really there\n(lens removed; dashed: inside it, 2 images)", size=16,
                  color=SOFT, line_spacing=0.85).next_to(frame_s, DOWN, buff=0.1)
        rd = always_redraw(lambda: VGroup(
            T(f"source offset β = {np.hypot(bx.get_value(), by.get_value()):.2f} θ_E", size=20),
            T("images: 2  (θ = β ± θ_E)" if np.hypot(bx.get_value(), by.get_value()) < 1 else "images: 1  (θ = β + θ_E)",
              size=20, color=ACCENT)).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([-4.3, -2.0, 0]))
        self.play(FadeIn(frame_i), FadeIn(frame_s), FadeIn(lab_i), FadeIn(lab_s), FadeIn(lensg), FadeIn(lpos))
        self.add(im, sm)
        self.bring_to_front(lensg)
        self.play(Create(ering), FadeIn(ering_l), Create(caus))
        ex = extra_tag(13).next_to(frame_s, UP, buff=0.08)
        self.play(FadeIn(ex))
        self.add(rd)
        self.say("Computed by ray-tracing: each pixel's light ray is traced back through the lens (an isothermal galaxy, "
                 "constant α = θ_E for D_LS/D_S folded in) to see which part of the source it lands on.")
        self.say("Far from alignment, one image, a little pushed out and stretched. Now slide the source behind the lens...", wait=0)
        self.play(bx.animate.set_value(0.85), run_time=5, rate_func=linear)
        self.catch_up()
        self.say("Inside θ_E a second image appears on the far side: two images, both stretched along the ring into arcs.", wait=0)
        self.play(bx.animate.set_value(0.25), run_time=5, rate_func=linear)
        self.catch_up()
        self.say("Perfect alignment: the arcs join into a full Einstein ring of radius θ_E.", wait=0)
        self.play(bx.animate.set_value(0.0), run_time=3)
        self.catch_up()
        self.wait(1)
        self.say("Real lenses are never perfectly aligned or perfectly round: we see arcs, broken rings, and multiple "
                 "images. The ring's radius measures the mass inside it, dark matter included.", wait=0)
        self.play(by.animate.set_value(0.15), run_time=2)
        self.play(bx.animate.set_value(-0.2), by.animate.set_value(-0.08), run_time=3)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------
    def weak(self):
        h = T("Weak lensing: statistical shape distortions", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-2.2, 0.15, 0])
        rng = np.random.default_rng(21)
        pos = []
        for _ in range(20000):            # random sequential placement with a minimum spacing
            p = rng.uniform([-3.6, -1.75], [3.6, 2.0])
            if np.hypot(*p) > 0.95 and all(np.hypot(*(p - q)) > 0.3 for q in pos):
                pos.append(p)
            if len(pos) == 170:
                break
        pos = np.array(pos)
        N = len(pos)
        e_int = np.clip(rng.normal(0, 0.28, N), -0.5, 0.5)
        ang = rng.uniform(0, PI, N)
        s = ValueTracker(0)
        TH = 0.55       # Einstein radius of the cluster in screen units (shear exaggerated for visibility)

        def field():
            g = VGroup()
            te = TH * s.get_value()
            for k in range(N):
                p = pos[k]
                r = np.hypot(*p)
                phi = np.arctan2(p[1], p[0])
                el = Ellipse(width=0.17 * (1 + abs(e_int[k])), height=0.17 * (1 - abs(e_int[k])), stroke_width=0,
                             fill_color="#9fd3ff", fill_opacity=0.85).rotate(ang[k])
                stretch = r / (r - te)      # SIS: tangential magnification, radial unchanged
                Rm = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]])
                A = Rm @ np.diag([1, stretch]) @ Rm.T
                el.apply_matrix(np.block([[A, np.zeros((2, 1))], [np.zeros((1, 2)), np.ones((1, 1))]]), about_point=ORIGIN)
                newp = p * (r + te) / r
                g.add(el.move_to(C + np.array([newp[0], newp[1], 0])))
            return g
        fl = always_redraw(field)
        self.play(FadeIn(fl))
        self.say("Behind a cluster lie thousands of faint background galaxies. On their own their shapes are random: no single "
                 "galaxy tells you anything.")
        cl = VGroup(*[Dot(C + rng.normal(0, 0.28, 3) * np.array([1, 1, 0]), radius=0.045, color="#ffcf99") for _ in range(25)])
        cl.add(elliptical_galaxy(0.25, 0.85).move_to(C))
        self.play(FadeIn(cl))
        self.say("Switch on the cluster's gravity: every image is stretched TANGENTIALLY, around the mass. Far from the "
                 "centre the effect is only a few percent (here exaggerated).", wait=0)
        self.play(s.animate.set_value(1), run_time=4)
        self.catch_up()
        circs = VGroup(*[DashedCircle(radius=r, color=KEY, stroke_width=1.2, num_dashes=int(22 * r)).move_to(C).set_opacity(0.5)
                         for r in (1.2, 1.85, 2.45)])
        self.play(Create(circs))
        # shear profile plot from a Monte Carlo of 20 000 galaxies
        pl = Plot(x_range=(0, 6), y_range=(-0.02, 0.3), width=3.0, height=2.4, xticks=(2, 4, 6),
                  yticks=((0, "0"), (0.1, "0.1"), (0.2, "0.2"), (0.3, "0.3")), xlabel="θ / θ_E", ylabel="mean tangential stretch",
                  tick_size=16, label_size=16).move_to([4.75, 0.35, 0])
        rr = np.random.default_rng(3)
        th = rr.uniform(2.0, 6, 20000)
        et = 0.5 / th + rr.normal(0, 0.28, th.size)
        bins = np.linspace(2.0, 6, 9)
        mids, means, errs = [], [], []
        for a, b in zip(bins[:-1], bins[1:]):
            m = (th >= a) & (th < b)
            mids.append(0.5 * (a + b))
            means.append(et[m].mean())
            errs.append(et[m].std() / np.sqrt(m.sum()))
        pts = VGroup(*[VGroup(Line(pl.c2p(x, y - e), pl.c2p(x, y + e), color=WHITE, stroke_width=2),
                              Dot(pl.c2p(x, y), radius=0.05, color=WHITE)) for x, y, e in zip(mids, means, errs)])
        model = pl.plot(lambda x: 0.5 / x, x_range=(1.75, 6), color=KEY)
        ml = M(r"\gamma=\frac{\theta_E}{2\theta}", size=26, color=KEY).move_to(pl.c2p(4.0, 0.22))
        ex = VGroup(extra_tag(12), T("20 000 simulated galaxies,\nintrinsic scatter 0.28 each", size=14, color=SOFT,
                                     line_spacing=0.8)).arrange(DOWN, aligned_edge=LEFT, buff=0.05).next_to(pl, DOWN, buff=0.1)
        ex.shift(RIGHT * 0.2)
        self.play(FadeIn(pl), FadeIn(ex))
        self.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.15), run_time=2)
        self.play(Create(model), FadeIn(ml))
        self.say("Average many galaxies in rings around the cluster and the random shapes cancel, leaving the coherent "
                 "stretch. Its profile maps the projected mass: here γ = θ_E/2θ for an isothermal halo.")
        self.say("Strong lensing (multiple images, arcs, rings) weighs the inner core; weak lensing weighs the outskirts, "
                 "statistically. Both see the TOTAL mass, dark matter included.")
        self.clear_stage()

    # ------------------------------------------------------------------
    def wrap(self):
        h = T("Why lensing matters", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        cols = VGroup(
            VGroup(T("Strong lensing", size=26, weight=BOLD, color=ACCENT),
                   bullet_list(["multiple images, arcs, rings", "near θ_E: inner kpc of galaxies,", "cores of clusters",
                                "θ_E gives M(<R_E) directly"], size=20)).arrange(DOWN, aligned_edge=LEFT, buff=0.25),
            VGroup(T("Weak lensing", size=26, weight=BOLD, color=ACCENT),
                   bullet_list(["percent-level shape distortions", "needs thousands of galaxies", "maps mass far out, ~Mpc",
                                "no equilibrium assumed"], size=20)).arrange(DOWN, aligned_edge=LEFT, buff=0.25),
        ).arrange(RIGHT, buff=1.2, aligned_edge=UP).move_to([0, 1.25, 0])
        self.play(FadeIn(cols[0], shift=0.2 * UP))
        self.play(FadeIn(cols[1], shift=0.2 * UP))
        self.say("Lensing is the cleanest scale in astronomy: it responds to all mass, luminous or dark, and does not "
                 "care whether the matter is in equilibrium.")
        micro = T("Microlensing by stars and compact objects within our own Galaxy: Part 4.", size=20, color=SOFT).move_to([0, -0.85, 0])
        self.play(FadeIn(micro))
        bc = VGroup(extra_tag(13), T("The 'Bullet Cluster' (2006): two colliding clusters. The X-ray gas collided and lagged "
                                     "behind,\nbut the lensing mass sailed through with the galaxies: the mass is NOT where "
                                     "the normal matter is.", size=16, color=SOFT, line_spacing=0.85)
                    ).arrange(DOWN, aligned_edge=LEFT, buff=0.06).move_to([0, -1.75, 0])
        self.play(FadeIn(bc))
        self.say("Rotation curves, cluster velocities, hot gas and lensing: four independent methods, one conclusion. Most of "
                 "the mass in the Universe is dark.", extra=1.5)
        self.clear_stage()
