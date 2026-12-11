from common import *

RU_COL = "#F78FB3"   # tangent vector r_u
RV_COL = "#9AD1D4"   # tangent vector r_v


def surf_f(u, v):
    return np.array([u, v, 0.38 * np.sin(1.4 * u) * np.cos(1.2 * v) + 0.12 * u])


def partial(f, u, v, which, h=1e-4):
    if which == 0:
        return (f(u + h, v) - f(u - h, v)) / (2 * h)
    return (f(u, v + h) - f(u, v - h)) / (2 * h)


class S01_TinyPiece(LessonScene):
    CHAPTER = (1, "The tiny piece")

    def construct(self):
        self.chapter(1, "The tiny piece", "the building block of every integral in chapter 16")

        # ---------------- parameter plane -> surface ----------------------------------------
        ax = Axes(x_range=[-1.5, 1.5, 0.5], y_range=[-1.5, 1.5, 0.5], x_length=3.6, y_length=3.6,
                  tips=False, axis_config={"stroke_color": GREY_B, "stroke_width": 2, "include_ticks": False})
        ax.move_to([-4.4, 0.3, 0])
        grid = VGroup(*[ax.get_vertical_line(ax.c2p(x, 1.5), line_config={"stroke_color": GREY_D, "stroke_width": 1})
                        for x in np.arange(-1.5, 1.51, 0.25)],
                      *[ax.get_horizontal_line(ax.c2p(1.5, y), line_config={"stroke_color": GREY_D, "stroke_width": 1})
                        for y in np.arange(-1.5, 1.51, 0.25)])
        grid = VGroup(*[Line(ax.c2p(x, -1.5), ax.c2p(x, 1.5), stroke_color=GREY_D, stroke_width=1)
                        for x in np.arange(-1.5, 1.51, 0.25)],
                      *[Line(ax.c2p(-1.5, y), ax.c2p(1.5, y), stroke_color=GREY_D, stroke_width=1)
                        for y in np.arange(-1.5, 1.51, 0.25)])
        ul = M("u", size=30).next_to(ax.c2p(1.5, -1.5), DOWN, buff=0.1)
        vl = M("v", size=30).next_to(ax.c2p(-1.5, 1.5), LEFT, buff=0.1)
        ptitle = T("parameter plane", size=22, color=SOFT).next_to(ax, UP, buff=0.25)

        V = View(azim=32, elev=52, scale=1.75, origin=[3.4, 0.1, 0])
        surf = V.surface(surf_f, (-1.5, 1.5), (-1.5, 1.5), res=(12, 12), color=SURF, opacity=0.8, sw=1.0)
        stitle = T("surface  r(u, v)", size=22, color=SOFT).move_to([3.2, 2.75, 0])
        mapar = CurvedArrow(ax.get_right() + UP * 1.6 + RIGHT * 0.2, V.p(surf_f(-1.2, 0.2)) + UP * 1.4 + LEFT * 0.2,
                            angle=-PI / 4, color=SOFT, stroke_width=3)
        maplab = M(r"\rr", size=34).next_to(mapar, UP, buff=0.05)

        self.say("Every integral in this chapter is a sum of tiny pieces, so we build the tiny piece once.", wait=0)
        self.play(Create(ax), FadeIn(grid), FadeIn(ul), FadeIn(vl), FadeIn(ptitle), run_time=1.2)
        self.catch_up()
        self.say("A surface is a map r(u, v) from a flat parameter plane into space.", wait=0)
        self.play(FadeIn(surf, lag_ratio=0.01), FadeIn(stitle), Create(mapar), FadeIn(maplab), run_time=2.0)
        self.catch_up()

        u0, v0, du, dv = 0.0, -0.6, 0.6, 0.6
        rect = Polygon(ax.c2p(u0, v0), ax.c2p(u0 + du, v0), ax.c2p(u0 + du, v0 + dv), ax.c2p(u0, v0 + dv),
                       stroke_color=ANSWER, stroke_width=3, fill_color=ANSWER, fill_opacity=0.45)
        dul = M("du", size=26, color=ANSWER).next_to(rect, DOWN, buff=0.08)
        dvl = M("dv", size=26, color=ANSWER).next_to(rect, RIGHT, buff=0.08)
        self.say("Take a tiny rectangle of sides du and dv in the parameter plane.", wait=0)
        self.play(DrawBorderThenFill(rect), FadeIn(dul), FadeIn(dvl))
        self.catch_up()

        # the image of the rectangle: a curved patch
        n = 16
        edge = ([surf_f(u0 + du * s, v0) for s in np.linspace(0, 1, n)] +
                [surf_f(u0 + du, v0 + dv * s) for s in np.linspace(0, 1, n)] +
                [surf_f(u0 + du * (1 - s), v0 + dv) for s in np.linspace(0, 1, n)] +
                [surf_f(u0, v0 + dv * (1 - s)) for s in np.linspace(0, 1, n)])
        patch = Polygon(*[V.p(q) for q in edge], stroke_color=ANSWER, stroke_width=3, fill_color=ANSWER,
                        fill_opacity=0.55)
        self.say("The map bends it into a tiny curved patch on the surface.", wait=0)
        self.play(TransformFromCopy(rect, patch), run_time=1.8)
        self.catch_up()

        p0 = surf_f(u0, v0)
        ru = partial(surf_f, u0, v0, 0) * du
        rv = partial(surf_f, u0, v0, 1) * dv
        aru = V.arrow(p0, ru, color=RU_COL, sw=5, tip=0.18)
        arv = V.arrow(p0, rv, color=RV_COL, sw=5, tip=0.18)
        lru = M(r"\rr_u\,du", size=30, color=RU_COL).next_to(aru.get_end(), DOWN, buff=0.1)
        lrv = M(r"\rr_v\,dv", size=30, color=RV_COL).next_to(arv.get_end(), RIGHT, buff=0.1)
        for lab in (lru, lrv):
            lab.add_background_rectangle(color=BG, opacity=0.75, buff=0.04)
        self.say("Moving by du changes the point by r_u du, and moving by dv changes it by r_v dv.", wait=0)
        self.play(GrowArrow(aru), FadeIn(lru))
        self.play(GrowArrow(arv), FadeIn(lrv))
        self.catch_up()
        para = Polygon(V.p(p0), V.p(p0 + ru), V.p(p0 + ru + rv), V.p(p0 + rv), stroke_color=WHITE,
                       stroke_width=2.5, fill_opacity=0).set_stroke(opacity=0.95)
        para = DashedVMobject(para, num_dashes=28)
        self.say("Zoomed in, the curved patch is the parallelogram spanned by these two vectors.", wait=0)
        self.play(Create(para), patch.animate.set_fill(opacity=0.25), run_time=1.5)
        self.catch_up()

        # formulas, on the left, replacing the parameter plane
        self.play(FadeOut(VGroup(ax, grid, ul, vl, ptitle, rect, dul, dvl, mapar, maplab)), run_time=0.7)
        f1 = M(r"\text{area} = \big|\rr_u\,du\times\rr_v\,dv\big|", size=36)
        f2 = M(r"dS = |\rr_u\times\rr_v|\;du\,dv", size=40)
        f3 = M(r"\dS = (\rr_u\times\rr_v)\;du\,dv", size=40)
        f4 = M(r"= \nhat\, dS", size=40)
        col = VGroup(f1, f2, f3, f4).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to([-3.9, 0.5, 0])
        f4.shift(RIGHT * 0.65)
        self.say("Its area is the length of the cross product: dS equals the norm of r_u cross r_v, times du dv.", wait=0)
        self.play(Write(f1), run_time=1.2)
        self.play(Write(f2), run_time=1.2)
        self.catch_up()
        nv = np.cross(partial(surf_f, u0, v0, 0), partial(surf_f, u0, v0, 1))
        nv = nv / np.linalg.norm(nv)
        c0 = p0 + 0.5 * ru + 0.5 * rv
        nar = V.arrow(c0, 0.9 * nv, color=NORMC, sw=5, tip=0.2)
        nlab = M(r"\nhat", size=34).next_to(nar.get_end(), UP, buff=0.05)
        self.say("The cross product also points perpendicular to the surface: that is the normal direction.", wait=0)
        self.play(GrowArrow(nar), FadeIn(nlab))
        self.catch_up()
        self.say("For flux we keep the vector: dS in bold is the area dS times the unit normal.", wait=0)
        self.play(Write(f3), run_time=1.2)
        self.play(Write(f4), run_time=1.0)
        self.catch_up()
        b2 = answer_box(f2, label="scalar: area")
        b3 = answer_box(VGroup(f3, f4), label="vector: area with direction")
        self.play(Create(b2), Create(b3))
        self.wait(1.5)
        self.clear_stage()

        # ---------------- one dimension lower: curves -----------------------------------------
        def cf(t):
            return np.array([-5.5 + 3.2 * t, -1.2 + 1.8 * np.sin(2.2 * t) + 0.6 * t, 0])
        curve = ParametricFunction(cf, t_range=[0, 1.6], color=WHITE, stroke_width=4)
        t0, dt = 0.45, 0.3
        P0, P1 = cf(t0), cf(t0 + dt)
        tang = (cf(t0 + 1e-4) - cf(t0 - 1e-4)) / 2e-4 * dt
        dot0 = Dot(P0, color=WHITE)
        dot1 = Dot(P1, color=WHITE)
        step = Arrow(P0, P0 + tang, buff=0, color=RU_COL, stroke_width=5, max_tip_length_to_length_ratio=0.25)
        steplab = M(r"\rr'(t)\,dt", size=32, color=RU_COL).next_to(step.get_center(), UP + LEFT * 0.6, buff=0.25)
        l0 = M(r"\rr(t)", size=28).next_to(dot0, DOWN + RIGHT * 0.2, buff=0.1)
        l1 = M(r"\rr(t+dt)", size=28).next_to(dot1, DOWN + RIGHT * 0.5, buff=0.12)
        self.say("One dimension lower, same idea: a tiny step dt along a curve moves the point by r prime of t, dt.", wait=0)
        self.play(Create(curve), run_time=1.2)
        self.play(FadeIn(dot0), FadeIn(l0), FadeIn(dot1), FadeIn(l1))
        self.play(GrowArrow(step), FadeIn(steplab))
        self.catch_up()
        g1 = M(r"ds = |\rr'(t)|\,dt", size=40)
        g2 = M(r"\dr = \rr'(t)\,dt", size=40)
        gg = VGroup(g1, g2).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([3.6, 1.2, 0])
        self.say("Its length is ds = |r'(t)| dt, and keeping the direction gives dr = r'(t) dt.", wait=0)
        self.play(Write(g1))
        self.play(Write(g2))
        self.catch_up()
        self.clear_stage()

        # ---------------- summary table ---------------------------------------------------------
        hdr = VGroup(T("", size=24), T("scalar (size only)", size=24, color=SOFT),
                     T("vector (keeps direction)", size=24, color=SOFT))
        r1 = VGroup(T("curve", size=26, weight=BOLD), M(r"ds=|\rr'(t)|\,dt", size=34),
                    M(r"\dr=\rr'(t)\,dt", size=34))
        r2 = VGroup(T("surface", size=26, weight=BOLD), M(r"dS=|\rr_u\times\rr_v|\,du\,dv", size=34),
                    M(r"\dS=(\rr_u\times\rr_v)\,du\,dv", size=34))
        r3 = VGroup(T("used for", size=24, color=SOFT), T("length, area, mass", size=24),
                    VGroup(T("work", size=24), M(r"\int\F\cdot\dr", size=32), T(", flux", size=24),
                           M(r"\iint\F\cdot\dS", size=32)).arrange(RIGHT, buff=0.12))
        xs = [-5.2, -1.6, 3.4]
        for i, row in enumerate([hdr, r1, r2, r3]):
            for j, cell in enumerate(row):
                cell.move_to([xs[j], 2.2 - 1.25 * i, 0])
        lines = VGroup(Line([-6.4, 1.65, 0], [6.4, 1.65, 0], color=GREY_D),
                       Line([-4.0, 2.6, 0], [-4.0, -2.0, 0], color=GREY_D),
                       Line([1.0, 2.6, 0], [1.0, -2.0, 0], color=GREY_D))
        self.say("So there are four tiny pieces: two scalar ones that measure size, two vector ones that keep direction.", wait=0)
        self.play(FadeIn(hdr), Create(lines))
        self.play(FadeIn(r1, lag_ratio=0.2))
        self.play(FadeIn(r2, lag_ratio=0.2))
        self.catch_up()
        self.say("Work along a path uses F dot dr; flux through a surface uses F dot dS. Those are the integrals of this chapter.", wait=0)
        self.play(FadeIn(r3, lag_ratio=0.2))
        self.catch_up()
        self.clear_stage()

        # ---------------- the three parametrizations ------------------------------------------------
        title = T("Sphere: two angles.   Can: angle plus height.   Graph: use the shadow.", size=27, weight=BOLD)
        title.move_to(UP * 2.95)
        self.say("Exams use three surfaces again and again, so memorise three parametrizations.", wait=0)
        self.play(FadeIn(title, shift=0.2 * DOWN))
        self.catch_up()

        Vs = View(azim=28, elev=20, scale=0.72, origin=[-5.4, 1.55, 0])
        sph = Vs.surface(lambda u, v: (np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)), (0, TAU), (0, PI),
                         res=(20, 10), color=SURF, opacity=0.85, sw=0.4)
        dd = 0.75 * Vs.rgt + 0.55 * Vs.up + 0.35 * Vs.d
        pp = dd / np.linalg.norm(dd)
        zax = Vs.line((0, 0, 1.0), (0, 0, 1.5), color=GREY_B, sw=2)
        zl = M("z", size=20, color=GREY_B).move_to(Vs.p((0, 0, 1.68)))
        sphn = Vs.arrow(pp, 0.6 * pp, color=NORMC, sw=4, tip=0.15)
        sph_g = VGroup(sph, zax, zl, sphn)
        s_txt = VGroup(
            M(r"\rr(\phi,\theta)=(a\sin\phi\cos\theta,\ a\sin\phi\sin\theta,\ a\cos\phi)", size=30),
            M(r"0\le\phi\le\pi\ \ (\text{from } +z),\quad 0\le\theta\le 2\pi", size=28, color=SOFT),
            M(r"\dS = a\sin\phi\,(x,y,z)\,d\phi\,d\theta\ \ \text{(outward)},\qquad |\dS| = a^2\sin\phi\,d\phi\,d\theta",
              size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        s_txt.move_to([0.95, 1.6, 0])
        s_txt.set_x(-3.9, direction=LEFT)

        Vc = View(azim=28, elev=20, scale=0.6, origin=[-5.4, -0.3, 0])
        cyl = Vc.surface(lambda u, v: (np.cos(u), np.sin(u), v), (0, TAU), (-0.8, 0.8), res=(20, 4), color=SURF2,
                         opacity=0.85, sw=0.4)
        ca = np.radians(28 + 65)
        cyln = Vc.arrow((np.cos(ca), np.sin(ca), 0.1), (0.8 * np.cos(ca), 0.8 * np.sin(ca), 0), color=NORMC, sw=4,
                        tip=0.15)
        cyl_g = VGroup(cyl, cyln)
        c_txt = VGroup(
            M(r"\rr(\theta,z)=(a\cos\theta,\ a\sin\theta,\ z)", size=30),
            M(r"\dS = (x,\,y,\,0)\,d\theta\,dz\ \ \text{(outward)},\qquad |\dS| = a\,d\theta\,dz", size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        c_txt.move_to([0, -0.28, 0]).set_x(-3.9, direction=LEFT)

        Vg = View(azim=28, elev=22, scale=0.62, origin=[-5.4, -1.9, 0])
        gr = Vg.surface(lambda u, v: (u, v, 0.55 + 0.25 * np.sin(2 * u) * np.cos(2 * v)), (-0.9, 0.9), (-0.9, 0.9),
                        res=(8, 8), color=SURF, opacity=0.85, sw=0.4)
        shadow = Vg.surface(lambda u, v: (u, v, -0.35), (-0.9, 0.9), (-0.9, 0.9), res=(1, 1), color=GREY_D,
                            opacity=0.7, sw=0, shade=False)
        rays = VGroup(*[DashedLine(Vg.p((x, y, -0.35)), Vg.p((x, y, 0.55 + 0.25 * np.sin(2 * x) * np.cos(2 * y))),
                                   color=GREY_B, stroke_width=1.5, dash_length=0.05)
                        for x, y in ((-0.9, -0.9), (0.9, -0.9), (0.9, 0.9), (-0.9, 0.9))])
        gn = Vg.arrow((0.1, 0.1, 0.55 + 0.25 * np.sin(0.2) * np.cos(0.2)), (0, 0, 0.6), color=NORMC, sw=4, tip=0.15)
        gr_g = VGroup(shadow, rays, gr, gn)
        g_txt = VGroup(
            M(r"\rr(x,y)=(x,\ y,\ f(x,y)),\quad (x,y)\text{ in the shadow } D", size=30),
            M(r"\dS = \Big(-\pd{f}{x},\ -\pd{f}{y},\ 1\Big)\,dA\ \ \text{(upward)}", size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        g_txt.move_to([0, -1.92, 0]).set_x(-3.9, direction=LEFT)

        lab_s = T("Sphere", size=22, weight=BOLD).next_to(sph_g, LEFT, buff=0.2)
        lab_c = T("Can", size=22, weight=BOLD).next_to(cyl_g, LEFT, buff=0.2)
        lab_g = T("Graph", size=22, weight=BOLD).next_to(gr_g, LEFT, buff=0.2)
        for lab in (lab_s, lab_c, lab_g):
            lab.set_x(-6.55, direction=LEFT)
        lab_s.set_y(Vs.origin[1]); lab_c.set_y(Vc.origin[1]); lab_g.set_y(Vg.origin[1])
        for grp in (sph_g, cyl_g, gr_g):
            grp.shift(RIGHT * 0.35)

        self.say("Sphere: two angles. Phi is measured down from the positive z axis, theta goes around.", wait=0)
        self.play(FadeIn(sph_g), FadeIn(lab_s), FadeIn(s_txt[0]), FadeIn(s_txt[1]), run_time=1.2)
        self.catch_up()
        self.say("Its outward dS is a sin phi times the position vector (x, y, z), times d phi d theta.", wait=0)
        self.play(Write(s_txt[2]), run_time=1.5)
        self.catch_up()
        self.say("Can: angle plus height. The cylinder's outward dS is (x, y, 0) d theta dz: horizontal and radial.", wait=0)
        self.play(FadeIn(cyl_g), FadeIn(lab_c), FadeIn(c_txt[0]), run_time=1.0)
        self.play(Write(c_txt[1]), run_time=1.5)
        self.catch_up()
        self.say("Graph: use the shadow. For z = f(x, y) you integrate over the shadow D in the xy-plane.", wait=0)
        self.play(FadeIn(gr_g), FadeIn(lab_g), FadeIn(g_txt[0]), run_time=1.0)
        self.catch_up()
        self.say("The upward dS is (minus ∂f/∂x, minus ∂f/∂y, 1) dA. Its z-component is +1, so it points up.", wait=0)
        self.play(Write(g_txt[1]), run_time=1.5)
        self.catch_up()
        self.say("Need the downward normal instead? Flip all three signs.")
        self.clear_stage()

        # ---------------- orientation -----------------------------------------------------------
        title = T("Region on your left,  head along n,  potatoes push outward.", size=30, weight=BOLD).move_to(UP * 2.95)
        self.say("Orientation decides the sign of the answer, and there is one rule in three versions.", wait=0)
        self.play(FadeIn(title, shift=0.2 * DOWN))
        self.catch_up()

        # (1) plane region, counterclockwise
        pts = [np.array([np.cos(a) * (1.25 + 0.25 * np.sin(3 * a)), np.sin(a) * (1.0 + 0.2 * np.cos(2 * a)), 0])
               for a in np.linspace(0, TAU, 60)]
        reg = VMobject().set_points_smoothly(pts).set_fill(SURF, 0.8).set_stroke(ORIENT, 4).scale(1.25).move_to([-4.6, 0.5, 0])
        arrs = VGroup(*[arrow_on_curve(reg, a) for a in (0.05, 0.3, 0.55, 0.8)])
        walker = VGroup(Circle(radius=0.08, color=WHITE, stroke_width=2),
                        Line(DOWN * 0.08, DOWN * 0.38, color=WHITE, stroke_width=2))
        walker.move_to(reg.point_from_proportion(0.25) + DOWN * 0.0 + RIGHT * 0.0)
        cap1 = T("plane: walk so the region\nis on your left (counterclockwise)", size=20, color=SOFT, line_spacing=0.8)
        cap1.move_to([-4.6, -1.65, 0])
        self.say("Region on your left: walk along a plane boundary so the region stays on your left. That is counterclockwise.", wait=0)
        self.play(FadeIn(reg), FadeIn(arrs), FadeIn(cap1))
        self.catch_up()

        # (2) surface with normal: head along n
        Vo = View(azim=28, elev=24, scale=1.35, origin=[0.0, 0.0, 0])
        capf = lambda u, v: (v * np.cos(u), v * np.sin(u), 0.9 * (1 - v ** 2))
        capm = Vo.surface(capf, (0, TAU), (0, 1), res=(20, 6), color=SURF2, opacity=0.85, sw=0.4)
        rim = Vo.curve(lambda t: (np.cos(t), np.sin(t), 0), 0, TAU, color=ORIENT, sw=4)
        rarrs = VGroup(*[arrow_on_curve(rim, a) for a in (0.05, 0.3, 0.55, 0.8)])
        topn = Vo.arrow((0, 0, 0.9), (0, 0, 0.7), color=NORMC, sw=5, tip=0.18)
        # little person standing on the rim, head along n (n near the rim of this cap tilts outward)
        pr = np.array([np.cos(-0.9), np.sin(-0.9), 0.0])
        nn = np.array([2 * 0.9 * pr[0], 2 * 0.9 * pr[1], 1.0])
        nn = nn / np.linalg.norm(nn)
        body = Line(Vo.p(pr), Vo.p(pr + 0.42 * nn), color=NORMC, stroke_width=4)
        head = Circle(radius=0.09, color=NORMC, stroke_width=3).move_to(Vo.p(pr + 0.52 * nn))
        cap2 = T("surface: head along n,\nwalk with the surface on your left", size=20, color=SOFT, line_spacing=0.8)
        cap2.move_to([0, cap1.get_y(), 0])
        self.say("Head along n: on a surface, walk its edge with your head along the normal and the surface on your left.", wait=0)
        self.play(FadeIn(capm), Create(rim), FadeIn(rarrs), GrowArrow(topn), FadeIn(cap2))
        self.catch_up()
        self.say("This is the right-hand rule: curl your fingers along the red arrows and your thumb gives n.", wait=0)
        self.play(Indicate(topn, color=NORMC), Indicate(rarrs, color=ORIENT), run_time=1.5)
        self.catch_up()

        # (3) potato, outward
        pot = icon_potato(2.0).move_to([4.6, 0.5, 0])
        cap3 = T("closed surface: normal\nalways points outward", size=20, color=SOFT, line_spacing=0.8)
        cap3.move_to([4.6, cap1.get_y(), 0])
        self.say("Potatoes push outward: a closed surface is always oriented with the normal pointing out.", wait=0)
        self.play(FadeIn(pot, scale=0.8), FadeIn(cap3))
        self.catch_up()
        self.say("With the tiny pieces and the orientation rule in hand, we climb the first arrow: the gradient theorem.")
        self.end_scene()
