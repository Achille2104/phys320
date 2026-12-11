from common import *

NT = 4          # tiles per side
HALF = 1.2      # half-width of the square domain


def dome(x, y, h):
    return h * 1.1 * np.cos(PI * x / (2 * HALF)) * np.cos(PI * y / (2 * HALF))


def build_tiles(V, h, split=False):
    """Tiles of the bent square with small red circulation arrows on each tile."""
    xs = np.linspace(-HALF, HALF, NT + 1)
    items, shared, bound = [], [], []
    for i in range(NT):
        for j in range(NT):
            q = [np.array([xs[i], xs[j], 0.0]), np.array([xs[i + 1], xs[j], 0.0]),
                 np.array([xs[i + 1], xs[j + 1], 0.0]), np.array([xs[i], xs[j + 1], 0.0])]
            for p in q:
                p[2] = dome(p[0], p[1], h)
            c = sum(q) / 4
            n = np.cross(q[1] - q[0], q[3] - q[0])
            n /= np.linalg.norm(n)
            k = 0.55 + 0.45 * abs(n @ V.light)
            poly = Polygon(*[V.p(p) for p in q], fill_color=interpolate_color(ManimColor(BLACK), ManimColor(SURF), k),
                           fill_opacity=0.9, stroke_color=GREY_B, stroke_width=1)
            items.append((V.depth(c), poly))
            ins = [p + 0.2 * (c - p) for p in q]
            # which of the 4 edges are on the outer boundary?
            onb = [j == 0, i == NT - 1, j == NT - 1, i == 0]
            for e in range(4):
                a, b = ins[e], ins[(e + 1) % 4]
                s, t = a + 0.15 * (b - a), b - 0.15 * (b - a)
                ar = Arrow(V.p(s), V.p(t), buff=0, color=ORIENT, stroke_width=2.5, tip_length=0.09,
                           max_tip_length_to_length_ratio=0.4)
                (bound if onb[e] else shared).append(ar)
    items.sort(key=lambda it: it[0])
    tiles = VGroup(*[m for _, m in items])
    if split:
        return tiles, VGroup(*shared), VGroup(*bound)
    return VGroup(tiles, VGroup(*shared), VGroup(*bound))


class S05_Stokes(LessonScene):
    CHAPTER = (5, "Stokes' theorem")

    def construct(self):
        self.chapter(5, "Stokes' theorem", "Paths  <-  Patches, in space", highlight=1)
        self.bend()
        self.independence()
        self.example()
        self.end_scene()

    # ------------------------------------------------------------------------------------------
    def bend(self):
        V = View(azim=30, elev=32, scale=1.45, origin=[-3.0, -0.6, 0])
        h = ValueTracker(0.0)
        grp = always_redraw(lambda: build_tiles(V, h.get_value()))
        self.say("Start from Green's picture: a flat region tiled with tiny squares, each with its circulation.", wait=0)
        self.play(FadeIn(grp), run_time=1.5)
        self.catch_up()
        self.say("Now bend the sheet into space, keeping its edge where it is. Every tiny tile is still a tiny flat square.", wait=0)
        self.play(h.animate.set_value(1.0), run_time=3.5)
        self.catch_up()
        grp.clear_updaters()
        self.remove(grp)
        tiles, shared, bound = build_tiles(V, 1.0, split=True)
        self.add(tiles, shared, bound)
        eq1 = M(r"\oint_{\square}\F\cdot\dr\approx(\curl\F)\cdot\nhat\;dS", size=34).move_to([3.4, 2.2, 0])
        self.say("On each tilted tile, the circulation is the curl component along that tile's normal, times its area.", wait=0)
        self.play(Write(eq1))
        self.catch_up()
        self.say("Interior edges are still walked twice in opposite directions, so they still cancel.", wait=0)
        self.play(FadeOut(shared), run_time=2.0)
        self.catch_up()
        top = np.array([0, 0, dome(0, 0, 1.0)])
        nar = V.arrow(top, (0, 0, 1.0), color=NORMC, sw=5, tip=0.2)
        nl = M(r"\nhat", size=34).next_to(nar.get_end(), RIGHT, buff=0.1)
        ring = V.curve(lambda t: top + np.array([0.35 * np.cos(t), 0.35 * np.sin(t), 0.45]), 0.3, TAU - 0.3, color=WHITE, sw=3)
        ring_tip = arrow_on_curve(ring, 0.97, color=WHITE, size=0.16)
        fl = T("fingers", size=18, color=SOFT).next_to(ring, LEFT, buff=0.1)
        th = T("thumb", size=18, color=NORMC).next_to(nl, RIGHT, buff=0.1)
        self.say("Orientation is the right-hand rule: fingers curl along the red boundary, the thumb gives the normal.", wait=0)
        self.play(GrowArrow(nar), FadeIn(nl))
        self.play(Create(ring), FadeIn(ring_tip), FadeIn(fl), FadeIn(th))
        self.catch_up()
        st = M(r"\oint_{\partial S}\F\cdot\dr", r"=", r"\iint_S(\curl\F)\cdot\dS", size=40)
        st2 = M(r"=\iint_S(\curl\F)\cdot\nhat\,dS", size=34, color=SOFT)
        sg = VGroup(st, st2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.3, 0.35, 0])
        st2.shift(RIGHT * (st[1].get_x() - st2[0][0].get_x()))
        self.say("Adding up all tiles gives Stokes' theorem: circulation around the edge equals the flux of the curl through the surface.", wait=0)
        self.play(Write(st), run_time=1.8)
        self.play(FadeIn(st2))
        b = answer_box(sg, label="STOKES")
        self.play(Create(b))
        self.catch_up()
        self.say("If the surface lies flat in the xy-plane, n is k and this is exactly Green's theorem.")
        self.say("Remember: head along n, surface on your left. Flip the normal and the edge must be walked the other way.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def independence(self):
        self.subhead("any surface with the same edge")
        V = View(azim=30, elev=22, scale=1.75, origin=[-3.1, -0.9, 0])
        s = ValueTracker(1.0)

        def scene_obj():
            sv = s.get_value()
            f = lambda u, v: (v * np.cos(u), v * np.sin(u), sv * np.sqrt(max(1 - v * v, 0)))
            surf = V.surface(f, (0, TAU), (0, 1), res=(24, 8), color=SURF2, opacity=0.8, sw=0.5)
            g = VGroup(surf)
            for (u, v) in ((0.6, 0.0), (0.4, 0.6), (2.4, 0.55), (4.2, 0.65), (5.6, 0.5)):
                p = np.array(f(u, v))
                # upward normal of z = s sqrt(1-r^2)
                r2 = v * v
                dz = -sv / np.sqrt(max(1 - r2, 1e-3))
                n = np.array([-dz * np.cos(u) * v, -dz * np.sin(u) * v, 1.0])
                n = n / np.linalg.norm(n)
                g.add(V.arrow(p, 0.45 * n, color=NORMC, sw=3.5, tip=0.13))
            rim = V.curve(lambda t: (np.cos(t), np.sin(t), 0), 0, TAU, color=ORIENT, sw=5)
            g.add(rim, *[arrow_on_curve(rim, a, size=0.2) for a in (0.08, 0.33, 0.58, 0.83)])
            return g
        obj = always_redraw(scene_obj)
        fdef = M(r"\F=(-y,\ x,\ 0),\qquad \curl\F=(0,\,0,\,2)", size=34).move_to([3.3, 2.5, 0])
        line = M(r"\oint_{C}\F\cdot\dr=2\pi", size=34).move_to([3.3, 1.5, 0])

        def flux_val():
            sv = s.get_value()
            us, vs = np.linspace(0, TAU, 61), np.linspace(0, 1, 41)
            # flux of (0,0,2) through z = s sqrt(1-r^2), upward: integral of 2 * (z-comp of r_u x r_v) = 2 * v
            tot = 0.0
            for i in range(len(us) - 1):
                for j in range(len(vs) - 1):
                    v = 0.5 * (vs[j] + vs[j + 1])
                    tot += 2 * v * (us[1] - us[0]) * (vs[1] - vs[0])
            return tot
        rd = always_redraw(lambda: VGroup(M(r"\iint_S(\curl\F)\cdot\dS=", size=34),
                                          DecimalNumber(flux_val(), num_decimal_places=3, font_size=34))
                           .arrange(RIGHT, buff=0.15).move_to([3.3, 0.3, 0]))
        self.say("Surprising consequence: only the edge matters, not the surface. Take F = (-y, x, 0), whose curl is (0, 0, 2).", wait=0)
        self.play(FadeIn(obj), Write(fdef), run_time=1.5)
        self.catch_up()
        self.say("The unit circle is its edge. Around it, the circulation is 2 pi.", wait=0)
        self.play(Write(line))
        self.catch_up()
        self.say("Through the upper hemisphere, the flux of the curl is 2 pi.", wait=0)
        self.play(FadeIn(rd))
        self.catch_up()
        self.say("Now squash the hemisphere down to the flat disk, keeping the same red edge. The number does not move.", wait=0)
        self.play(s.animate.set_value(0.0), run_time=4)
        self.play(s.animate.set_value(0.6), run_time=2)
        self.catch_up()
        obj.clear_updaters()
        rd.clear_updaters()
        rule = VGroup(T("Choose the easiest surface with the same edge:", size=26, weight=BOLD),
                      T("usually the flat one.", size=26, weight=BOLD, color=ANSWER)).arrange(DOWN, buff=0.12)
        if rule.width > 6.4:
            rule.scale_to_fit_width(6.4)
        rule.move_to([3.4, -1.0, 0])
        self.say("Both surfaces have the same boundary, so both equal the same line integral.", wait=0)
        self.play(FadeIn(rule))
        self.catch_up()
        self.say("Deep reason: together they enclose a potato, and the divergence of a curl is zero.")
        self.say("Practical rule: replace the given surface by the easiest one with the same edge, usually the flat one.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def example(self):
        self.subhead("worked example")
        prob = VGroup(
            M(r"\oint_C -y^3\,dx+x^3\,dy-z^3\,dz", size=34),
            M(r"C:\ x^2+y^2=1\ \cap\ x+y+z=1,\ \text{counterclockwise seen from above}", size=30),
        ).arrange(RIGHT, buff=0.5)
        if prob.width > 12.9:
            prob.scale_to_fit_width(12.9)
        pp = panel(prob, buff=0.16)
        VGroup(pp, prob).move_to([0, 2.95, 0])
        self.say("Example: this closed path is where the cylinder x² + y² = 1 meets the plane x + y + z = 1.", wait=0)
        self.play(FadeIn(pp), Write(prob), run_time=2.0)
        self.catch_up()

        V = View(azim=35, elev=20, scale=0.78, origin=[4.7, -0.65, 0])
        cyl = V.surface(lambda u, v: (np.cos(u), np.sin(u), v), (0, TAU), (-0.6, 2.6), res=(24, 4), color=GREY_D,
                        opacity=0.25, sw=0.4, shade=False)
        plane = V.surface(lambda u, v: (v * np.cos(u), v * np.sin(u), 1 - v * np.cos(u) - v * np.sin(u)), (0, TAU),
                          (0, 1), res=(24, 5), color=SURF2, opacity=0.85, sw=0.4)
        rim = V.curve(lambda t: (np.cos(t), np.sin(t), 1 - np.cos(t) - np.sin(t)), 0, TAU, color=ORIENT, sw=4)
        rtips = VGroup(*[arrow_on_curve(rim, a, size=0.2) for a in (0.1, 0.35, 0.6, 0.85)])
        shadow = V.curve(lambda t: (np.cos(t), np.sin(t), 0), 0, TAU, color=GREY_B, sw=2)
        shadow = DashedVMobject(shadow, num_dashes=40)
        axes = V.axes(1.8, 1.8, 2.9, size=20)
        nvec = np.array([1, 1, 1]) / np.sqrt(3)
        nar = V.arrow((0, 0, 1), 0.9 * nvec, color=NORMC, sw=4, tip=0.16)
        Dl = M("D", size=24, color=GREY_B).move_to(V.p((0.6, -1.25, 0)))
        pic = VGroup(axes, cyl, shadow, plane, rim, rtips, nar, Dl)
        self.play(FadeIn(axes), FadeIn(cyl), Create(rim), FadeIn(rtips), run_time=1.5)
        self.catch_up()
        card = wcc_card("along a path: curl", "yes, in space: Stokes", "curl first, flattest surface", [4.5, -2.3, 0])
        wp, wcc = card
        self.say("Parametrizing this tilted ellipse directly is messy. What? Path. Closed? Yes, in space. So Stokes.", wait=0)
        self.play(FadeIn(wp), FadeIn(wcc, lag_ratio=0.3), run_time=1.5)
        self.catch_up()

        B = Board(self, left=-6.6, top=2.15, bottom=-2.72, buff=0.24)
        s1 = VGroup(T("(1)", size=22, color=SOFT),
                    M(r"\oint_C\F\cdot\dr=\iint_S(\curl\F)\cdot\dS,\qquad \F=(-y^3,\ x^3,\ -z^3)", size=30)
                    ).arrange(RIGHT, buff=0.2)
        self.say("Step 1: Stokes' theorem, with F = (-y³, x³, -z³).", wait=0)
        B.add(s1)
        self.catch_up()
        s2a = VGroup(T("(2)", size=22, color=SOFT), tag("curl", size=20)).arrange(RIGHT, buff=0.2)
        s2b = M(r"x:\ \pd{F_3}{y}-\pd{F_2}{z}=0-0=0", size=30)
        s2c = M(r"y:\ \pd{F_1}{z}-\pd{F_3}{x}=0-0=0", size=30)
        s2d = M(r"z:\ \pd{F_2}{x}-\pd{F_1}{y}=3x^2-(-3y^2)=3(x^2+y^2)", size=30)
        s2e = M(r"\curl\F=\big(0,\ 0,\ 3(x^2+y^2)\big)", size=32)
        self.say("Step 2, climb: compute the curl one component at a time. Each component only uses the other two variables.", wait=0)
        B.add(s2a, anim=FadeIn, rt=0.6)
        B.add(s2b, indent=0.5)
        B.add(s2c, indent=0.5)
        self.catch_up()
        self.say("x and y components: F₃ = -z³ has no x or y, and F₁, F₂ have no z, so both are zero.", wait=0)
        self.wait(0.5)
        self.catch_up()
        self.say("z component: dF₂/dx = 3x², minus dF₁/dy = -3y², gives 3(x² + y²).", wait=0)
        B.add(s2d, indent=0.5)
        self.catch_up()
        B.add(s2e, indent=0.5)
        hl = SurroundingRectangle(VGroup(s2b, s2c, s2d, s2e), color=CURL, buff=0.1, stroke_width=2, corner_radius=0.08)
        self.play(Create(hl))
        B.lines.append(hl)
        self.wait(1.0)

        self.say("Step 3: choose the surface. The flattest one with this edge is the piece of the plane inside the cylinder.", wait=0)
        self.play(FadeOut(card), run_time=0.6)
        self.play(FadeIn(plane), FadeIn(shadow), FadeIn(Dl), run_time=1.5)
        self.catch_up()
        s3a = VGroup(T("(3)", size=22, color=SOFT),
                     M(r"S:\ z=f(x,y)=1-x-y,\ \ (x,y)\in D=\{x^2+y^2\le1\}", size=30)).arrange(RIGHT, buff=0.2)
        s3b = M(r"\dS=\Big(-\pd fx,\,-\pd fy,\,1\Big)dA=(1,\,1,\,1)\,dA\ \ \text{(upward)}", size=30)
        s3c = T("orientation: counterclockwise from above  ->  n points up", size=21, color=SOFT)
        self.say("Graph: use the shadow. z = 1 - x - y over the unit disk D, so dS = (1, 1, 1) dA, pointing up.", wait=0)
        B.add(s3a)
        B.add(s3b, indent=0.5)
        self.play(GrowArrow(nar))
        self.catch_up()
        self.say("Orientation check: counterclockwise seen from above, head along n, so n must point up. It does.", wait=0)
        B.add(s3c, anim=FadeIn, rt=0.6, indent=0.5)
        self.catch_up()
        s4 = VGroup(T("(4)", size=22, color=SOFT),
                    M(r"\iint_D\big(0,0,3(x^2+y^2)\big)\cdot(1,1,1)\,dA=\int_0^{2\pi}\!\!\int_0^1 3r^2\,r\,dr\,d\theta", size=30)
                    ).arrange(RIGHT, buff=0.2)
        self.say("Step 4: dot product gives 3(x² + y²), which is 3r² in polar coordinates, with dA = r dr dθ.", wait=0)
        B.add(s4)
        self.catch_up()
        s5 = VGroup(T("(5)", size=22, color=SOFT),
                    M(r"\int_0^1 3r^3\,dr=\tfrac34,\qquad \int_0^{2\pi}\tfrac34\,d\theta=", r"\tfrac{3\pi}{2}", size=32)
                    ).arrange(RIGHT, buff=0.2)
        self.say("Step 5: inner integral 3/4, outer integral 2 pi times 3/4: the answer is 3 pi over 2.", wait=0)
        B.add(s5)
        b5 = answer_box(s5[1][1], buff=0.1)
        self.play(Create(b5))
        B.lines.append(b5)
        self.catch_up()
        self.say("Notice: the curl is vertical, so only the z-component of dS, the plain dA, ever mattered.")
        self.say("The tilt of the plane does not matter at all: the flux equals the flux through the shadow disk.")
        self.clear_stage()
        self.say("Next: the second derivative of the chain, divergence, and the last arrow.")
