from common import *

# ---- a landscape f(x, y) for the "why" part --------------------------------------------------
LS, LCX, LCY = 1.0, -3.65, 0.3     # landscape coords -> screen


def fL(x, y):
    return (1.3 * np.exp(-((x - 1.0) ** 2 + (y - 0.6) ** 2) / 1.6)
            - 1.0 * np.exp(-((x + 1.4) ** 2 + (y + 0.5) ** 2) / 1.3) + 0.12 * x)


def scr(x, y):
    return np.array([LCX + LS * x, LCY + LS * y, 0.0])


A_ = np.array([-2.4, -1.5])
B_ = np.array([2.3, 1.35])
_perp = np.array([-(B_ - A_)[1], (B_ - A_)[0]]) / np.linalg.norm(B_ - A_)


def path1(t):
    return A_ + t * (B_ - A_) + (1.1 * np.sin(PI * t) + 0.35 * np.sin(3 * PI * t)) * _perp


def path2(t):
    return A_ + t * (B_ - A_) - (1.05 * np.sin(PI * t)) * _perp


TERRAIN = ["#1b1f3b", "#3a3f63", "#6b6886", "#a99aa8", "#d8c3b0"]


def terrain_color(v, lo, hi):
    a = np.clip((v - lo) / (hi - lo), 0, 1) * (len(TERRAIN) - 1)
    i = min(int(a), len(TERRAIN) - 2)
    return interpolate_color(ManimColor(TERRAIN[i]), ManimColor(TERRAIN[i + 1]), a - i)


class S02_Gradient(LessonScene):
    CHAPTER = (2, "Gradient theorem")

    def construct(self):
        self.chapter(2, "Gradient theorem", "Points  <-  Paths", highlight=0)
        self.why()
        self.how()
        self.example()
        self.trap()
        self.end_scene()

    # ------------------------------------------------------------------------------------------
    def why(self):
        # landscape
        xs, ys = np.linspace(-3, 3, 37), np.linspace(-2.4, 2.4, 29)
        vals = np.array([[fL(x, y) for x in xs] for y in ys])
        lo, hi = vals.min(), vals.max()
        cells = VGroup()
        dx, dy = xs[1] - xs[0], ys[1] - ys[0]
        for x in xs[:-1]:
            for y in ys[:-1]:
                c = terrain_color(fL(x + dx / 2, y + dy / 2), lo, hi)
                cells.add(Rectangle(width=dx * LS, height=dy * LS, stroke_width=1.2, stroke_color=c, fill_color=c,
                                    fill_opacity=1).move_to(scr(x + dx / 2, y + dy / 2)))
        conts = VGroup()
        for lev in np.linspace(lo + 0.2, hi - 0.15, 8):
            im = ImplicitFunction(lambda x, y: fL((x - LCX) / LS, (y - LCY) / LS) - lev,
                                  x_range=[LCX - 3 * LS, LCX + 3 * LS], y_range=[LCY - 2.4 * LS, LCY + 2.4 * LS],
                                  color=WHITE, stroke_width=1.2, stroke_opacity=0.45)
            conts.add(im)
        frame = Rectangle(width=6 * LS, height=4.8 * LS, color=GREY_B, stroke_width=1.5).move_to(scr(0, 0))
        lt = T("a landscape: height f(x, y), contour lines", size=20, color=SOFT).next_to(frame, UP, buff=0.12)
        self.say("Picture f as the height of a landscape, drawn with its contour lines.", wait=0)
        self.play(FadeIn(cells), Create(frame), FadeIn(lt), run_time=1.5)
        self.play(Create(conts), run_time=1.5)
        self.catch_up()

        # gradient field
        grads = VGroup()
        for x in np.linspace(-2.6, 2.6, 9):
            for y in np.linspace(-2.0, 2.0, 7):
                h = 1e-4
                g = np.array([(fL(x + h, y) - fL(x - h, y)) / (2 * h), (fL(x, y + h) - fL(x, y - h)) / (2 * h)])
                L = np.linalg.norm(g)
                if L < 0.05:
                    continue
                v = g / L * min(0.45, 0.2 + 0.35 * L)
                grads.add(Arrow(scr(x, y), scr(x + v[0], y + v[1]), buff=0, color=FIELD, stroke_width=2.5,
                                max_tip_length_to_length_ratio=0.35, tip_length=0.12))
        self.say("Its gradient field F = grad f points uphill, perpendicular to the contours.", wait=0)
        self.play(FadeIn(grads, lag_ratio=0.02), run_time=1.5)
        self.catch_up()

        # path and readout
        p1 = ParametricFunction(lambda t: scr(*path1(t)), t_range=[0, 1], color=WHITE, stroke_width=4)
        Ad, Bd = Dot(scr(*A_), color=WHITE, radius=0.09), Dot(scr(*B_), color=WHITE, radius=0.09)
        Al = M("A", size=30).next_to(Ad, DOWN, buff=0.1)
        Bl = M("B", size=30).next_to(Bd, UP, buff=0.1)
        self.say("Walk from A to B along some path C. The work integral adds up F dot dr along the way.", wait=0)
        self.play(FadeOut(grads), FadeIn(Ad), FadeIn(Bd), FadeIn(Al), FadeIn(Bl))
        self.play(Create(p1), run_time=1.5)
        self.catch_up()

        fA, fB = fL(*A_), fL(*B_)
        ts = np.linspace(0, 1, 200)
        f1 = np.array([fL(*path1(t)) for t in ts])
        f2 = np.array([fL(*path2(t)) for t in ts])
        ymin, ymax = min(f1.min(), f2.min()) - 0.1, max(f1.max(), f2.max()) + 0.1
        gax = Axes(x_range=[0, 1, 0.25], y_range=[ymin, ymax, 0.5], x_length=4.5, y_length=2.4, tips=False,
                   axis_config={"stroke_color": GREY_B, "include_ticks": False, "stroke_width": 2})
        gax.move_to([3.2, 1.55, 0])
        gxl = M("t", size=26, color=SOFT).next_to(gax.x_axis, RIGHT, buff=0.1)
        gyl = M(r"f(\rr(t))", size=26, color=SOFT).next_to(gax.y_axis, UP, buff=0.1)
        self.play(Create(gax), FadeIn(gxl), FadeIn(gyl))
        tr = ValueTracker(0)
        walker = always_redraw(lambda: Dot(scr(*path1(tr.get_value())), color=ANSWER, radius=0.1))
        graph1 = always_redraw(lambda: gax.plot(lambda t: fL(*path1(t)), x_range=[0, max(tr.get_value(), 1e-3)],
                                                color=WHITE, stroke_width=3))
        self.add(graph1, walker)
        self.say("Watch the height f along the way: it goes up and down as we cross the contours.", wait=0)
        self.play(tr.animate.set_value(1), run_time=4, rate_func=linear)
        self.catch_up()
        graph1.clear_updaters()
        walker.clear_updaters()

        # chain rule
        cr = M(r"\frac{d}{dt}\,f(\rr(t))", r"=", r"\grad f(\rr(t))\cdot\rr'(t)", size=36).move_to([3.45, -0.55, 0])
        self.say("The chain rule says how fast the height changes: grad f dotted with the velocity r'(t).", wait=0)
        self.play(Write(cr), run_time=1.5)
        self.catch_up()
        ft = M(r"\int_C \grad f\cdot \dr", r"=", r"\int_a^b \frac{d}{dt} f(\rr(t))\,dt", r"=", r"f(B)-f(A)",
               size=34).move_to([3.45, -1.75, 0])
        if ft.width > 6.3:
            ft.scale_to_fit_width(6.3)
        self.say("So the integrand is an exact derivative, and the fundamental theorem of calculus finishes the job.", wait=0)
        self.play(Write(ft[:3]), run_time=1.5)
        self.play(Write(ft[3:]), run_time=1.0)
        self.play(Create(answer_box(ft[4])))
        self.catch_up()
        brA = DashedLine(gax.c2p(0, fA), gax.c2p(1, fA), color=SOFT, stroke_width=1.5)
        brB = DashedLine(gax.c2p(0, fB), gax.c2p(1, fB), color=SOFT, stroke_width=1.5)
        dif = DoubleArrow(gax.c2p(1.04, fA), gax.c2p(1.04, fB), buff=0, color=ANSWER, stroke_width=3, tip_length=0.15)
        difl = M(r"f(B)-f(A)", size=24, color=ANSWER).next_to(dif, RIGHT, buff=0.08)
        self.say("Only the net climb, f(B) minus f(A), survives: all the ups and downs in between cancel.", wait=0)
        self.play(Create(brA), Create(brB), GrowFromCenter(dif), FadeIn(difl))
        self.catch_up()

        # second path
        p2 = ParametricFunction(lambda t: scr(*path2(t)), t_range=[0, 1], color=ANSWER, stroke_width=4)
        tr2 = ValueTracker(0)
        walker2 = always_redraw(lambda: Dot(scr(*path2(tr2.get_value())), color=ANSWER, radius=0.1))
        graph2 = always_redraw(lambda: gax.plot(lambda t: fL(*path2(t)), x_range=[0, max(tr2.get_value(), 1e-3)],
                                                color=ANSWER, stroke_width=3))
        self.say("Take a completely different path with the same endpoints.", wait=0)
        self.play(Create(p2), run_time=1.2)
        self.add(graph2, walker2)
        self.play(tr2.animate.set_value(1), run_time=3.5, rate_func=linear)
        self.catch_up()
        graph2.clear_updaters()
        walker2.clear_updaters()
        self.say("Different journey, same start height, same end height, so exactly the same number.")
        self.say("That is path independence, and it is the whole content of the gradient theorem.")
        self.clear_stage()

        # telescoping
        tt = T("Why only the endpoints survive: telescoping", size=30, weight=BOLD).move_to(UP * 2.6)
        tel = M(r"\big[f_1-f_0\big]", r"+", r"\big[f_2-f_1\big]", r"+", r"\big[f_3-f_2\big]", r"+\cdots+",
                r"\big[f_N-f_{N-1}\big]", r"=", r"f_N-f_0", size=40).move_to(UP * 1.0)
        sub = M(r"\text{each step: }\ f_{k+1}-f_k\approx \grad f\cdot\Delta\rr_k", size=34, color=SOFT).move_to(DOWN * 0.4)
        self.say("Chop the path into N small steps; each step changes the height by about grad f dot delta r.", wait=0)
        self.play(FadeIn(tt))
        self.play(Write(sub), run_time=1.2)
        self.play(Write(tel), run_time=2.0)
        self.catch_up()

        # glyphs: tel[0] = [ f 1 - f 0 ]  -> "+f_1" is glyphs 1:3, "-f_0" is glyphs 3:6
        def st(m, col):
            return Line(m.get_corner(DL), m.get_corner(UR), color=col, stroke_width=3)
        strikes = VGroup(
            st(tel[0][1:3], ORIENT), st(tel[2][3:6], ORIENT),
            st(tel[2][1:3], CURL), st(tel[4][3:6], CURL),
            st(tel[4][1:3], NORMC), st(tel[6][3:8], NORMC),
        )
        self.say("Adding them up, every intermediate height appears once with a plus and once with a minus.", wait=0)
        self.play(LaggedStart(*[Create(s) for s in strikes], lag_ratio=0.3), run_time=2.5)
        self.play(Create(answer_box(tel[8])))
        self.catch_up()
        phys = VGroup(
            T("Physics: a conservative force is F = - grad U, so", size=26),
            M(r"W=\int_C\F\cdot\dr = -\big[U(B)-U(A)\big] = -\Delta U", size=38),
            T("gravity: the work is mg times the drop in height, whatever the ramp looks like", size=22, color=SOFT),
        ).arrange(DOWN, buff=0.22).move_to(DOWN * 1.45)
        self.say("In physics, a conservative force is minus the gradient of a potential energy U.", wait=0)
        self.play(FadeOut(sub), FadeIn(phys[0]), Write(phys[1]))
        self.catch_up()
        self.say("So work equals minus the change in potential energy: gravity does not care which ramp you took.", wait=0)
        self.play(FadeIn(phys[2]))
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def how(self):
        t = T("How: finding a potential f with grad f = F", size=32, weight=BOLD).move_to(UP * 2.75)
        steps = VGroup(
            M(r"1.\ \ f=\int F_1\,dx \;+\; g(y,z)", size=34),
            M(r"2.\ \ \pd{f}{y}=F_2\ \Rightarrow\ \text{find } g \text{ up to } h(z)", size=34),
            M(r"3.\ \ \pd{f}{z}=F_3\ \Rightarrow\ \text{find } h(z)", size=34),
            M(r"4.\ \ \text{check: } \grad f=\F", size=34),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        steps.scale(0.9).move_to([0, 0, 0]).set_y(2.25, direction=UP)
        self.say("How do you find f? Integrate one component, then use the others to fix the leftover function.", wait=0)
        self.play(FadeIn(t))
        for s in steps:
            self.play(Write(s), run_time=0.9)
        self.catch_up()
        self.say("The constant of integration of an x-integral may depend on y and z: never forget it.")
        spot = VGroup(
            T("Spot it:", size=28, weight=BOLD, color=GRAD),
            T("the path is OPEN (no theorem to climb with)", size=24),
            T("the path is ugly (zigzags, long formula)", size=24),
            VGroup(M(r"\curl\F=\mathbf 0", size=32), T("and the domain has no holes", size=24)).arrange(RIGHT, buff=0.2),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        spot.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        p = panel(spot, buff=0.25, stroke=GRAD)
        VGroup(p, spot).next_to(steps, DOWN, buff=0.4)
        self.say("Spot it: an open or ugly path, and a field with zero curl on a domain without holes.", wait=0)
        self.play(FadeIn(p), FadeIn(spot, lag_ratio=0.2), run_time=1.5)
        self.catch_up()
        self.say("Why the curl test? Because the curl of a gradient is always zero: two arrows in a row.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def example(self):
        self.subhead("worked example")
        prob = M(r"\int_C\F\cdot\dr,\quad \F=(2xyz+z,\ \ x^2z,\ \ x^2y+x+2z),\quad \rr(t)=(t,\,2t^2,\,3t^3),\ 0\le t\le 1",
                 size=32)
        pp = panel(prob, buff=0.18)
        VGroup(pp, prob).move_to([0, 2.95, 0])
        self.say("Example: integrate this F along the twisted cubic r(t) = (t, 2t², 3t³), t from 0 to 1.", wait=0)
        self.play(FadeIn(pp), Write(prob), run_time=1.8)
        self.catch_up()

        # picture of the path (right)
        V = View(azim=30, elev=18, scale=0.62, origin=[4.3, -0.1, 0])
        axes = V.axes(1.6, 2.6, 3.4, labels=True, size=22)
        cur = V.curve(lambda t: (t, 2 * t ** 2, 3 * t ** 3), 0, 1, color=WHITE, sw=4)
        a0 = Dot(V.p((0, 0, 0)), color=WHITE, radius=0.07)
        a1 = Dot(V.p((1, 2, 3)), color=ANSWER, radius=0.08)
        l0 = M(r"(0,0,0)", size=22).next_to(a0, LEFT + DOWN * 0.3, buff=0.1)
        l1 = M(r"(1,2,3)", size=22, color=ANSWER).next_to(a1, RIGHT, buff=0.1)
        tip = arrow_on_curve(cur, 0.6, color=ORIENT, size=0.2)
        pic = VGroup(axes, cur, a0, a1, l0, l1, tip)
        self.play(FadeIn(axes), Create(cur), FadeIn(a0), FadeIn(a1), FadeIn(l0), FadeIn(l1), FadeIn(tip), run_time=1.5)

        wcc = VGroup(
            VGroup(T("What?", size=22, color=ANSWER, weight=BOLD), T("along a path", size=22)).arrange(RIGHT, buff=0.15),
            VGroup(T("Closed?", size=22, color=ANSWER, weight=BOLD), T("no, open", size=22)).arrange(RIGHT, buff=0.15),
            VGroup(T("Cheaper?", size=22, color=ANSWER, weight=BOLD), T("test the curl", size=22)).arrange(RIGHT, buff=0.15),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        wp = panel(wcc, buff=0.18)
        VGroup(wp, wcc).move_to([4.6, -1.9, 0])
        self.say("What? Along a path. Closed? No, open. So no climbing: we try to descend to the endpoints.", wait=0)
        self.play(FadeIn(wp), FadeIn(wcc, lag_ratio=0.3), run_time=1.5)
        self.catch_up()

        B = Board(self, left=-6.6, top=2.15, bottom=-2.72, buff=0.26)
        s1 = VGroup(T("(1)", size=22, color=SOFT),
                    M(r"\F=\grad f\ \Rightarrow\ \int_C\F\cdot\dr = f(\rr(1))-f(\rr(0))", size=32)).arrange(RIGHT, buff=0.2)
        self.say("Step 1, the theorem: if F is a gradient, the integral is f at the end minus f at the start.", wait=0)
        B.add(s1)
        self.catch_up()

        tg = tag("curl", "test with", size=20)
        s2a = VGroup(T("(2)", size=22, color=SOFT), tg).arrange(RIGHT, buff=0.2)
        s2b = M(r"\curl\F=\Big(\pd{F_3}{y}-\pd{F_2}{z},\ \pd{F_1}{z}-\pd{F_3}{x},\ \pd{F_2}{x}-\pd{F_1}{y}\Big)", size=30)
        s2c = M(r"=\big(x^2-x^2,\ \ (2xy+1)-(2xy+1),\ \ 2xz-2xz\big)=\mathbf 0", size=30)
        self.say("Step 2, the derivative test: compute the curl, one component at a time.", wait=0)
        B.add(s2a, anim=FadeIn, rt=0.6)
        B.add(s2b, indent=0.5)
        self.catch_up()
        self.say("x-component: dF₃/dy = x² and dF₂/dz = x², so it vanishes; the others cancel the same way.", wait=0)
        B.add(s2c, indent=0.5)
        hl = SurroundingRectangle(VGroup(s2b, s2c), color=CURL, buff=0.1, stroke_width=2, corner_radius=0.08)
        self.play(Create(hl))
        self.catch_up()
        B.lines.append(hl)
        s2d = T("polynomials, defined on all of space: no holes, so F = grad f", size=22, color=SOFT)
        self.say("Polynomial components are defined everywhere, no holes, so a potential f exists.", wait=0)
        B.add(s2d, anim=FadeIn, rt=0.6, indent=0.5)
        self.catch_up()

        tg3 = tag("grad", "descend with", size=20)
        s3a = VGroup(T("(3)", size=22, color=SOFT), tg3).arrange(RIGHT, buff=0.2)
        s3b = M(r"f=\int(2xyz+z)\,dx = x^2yz+xz+g(y,z)", size=30)
        s3c = M(r"\pd{f}{y}=x^2z+\pd{g}{y}=F_2=x^2z\ \Rightarrow\ g=h(z)", size=30)
        s3d = M(r"\pd{f}{z}=x^2y+x+h'(z)=F_3=x^2y+x+2z\ \Rightarrow\ h=z^2", size=30)
        s3e = M(r"f=x^2yz+xz+z^2", size=34)
        self.say("Step 3, descend: find f. Integrate F₁ in x, keeping a leftover g(y, z).", wait=0)
        B.add(s3a, anim=FadeIn, rt=0.6)
        B.add(s3b, indent=0.5)
        self.catch_up()
        self.say("Differentiate in y and compare with F₂: g does not depend on y, so g = h(z).", wait=0)
        B.add(s3c, indent=0.5)
        self.catch_up()
        self.say("Differentiate in z and compare with F₃: h'(z) = 2z, so h = z².", wait=0)
        B.add(s3d, indent=0.5)
        self.catch_up()
        B.add(s3e, indent=0.5)
        bx = answer_box(s3e)
        self.play(Create(bx))
        B.lines.append(bx)
        self.wait(1.0)

        s4 = VGroup(T("(4)", size=22, color=SOFT),
                    M(r"\int_C\F\cdot\dr = f(1,2,3)-f(0,0,0)", size=32)).arrange(RIGHT, buff=0.2)
        self.say("Step 4: the 'boundary' of the path is its endpoints, oriented end minus start: r(1) = (1,2,3), r(0) = 0.", wait=0)
        self.play(Indicate(a1, scale_factor=1.6, color=ANSWER), Indicate(a0, scale_factor=1.6))
        B.add(s4)
        self.catch_up()
        s5 = VGroup(T("(5)", size=22, color=SOFT),
                    M(r"= (1\cdot2\cdot3 + 1\cdot3 + 3^2) - 0 = 6+3+9 = ", r"18", size=34)).arrange(RIGHT, buff=0.2)
        self.say("Step 5: plug in. Six plus three plus nine: the answer is 18.", wait=0)
        B.add(s5)
        b5 = answer_box(s5[1][1], buff=0.12)
        self.play(Create(b5))
        B.lines.append(b5)
        self.catch_up()
        self.say("Directly you would integrate 42t⁶ + 54t⁵ + 12t³ from 0 to 1: also 18, but slower and riskier.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def trap(self):
        self.subhead("the trap: holes")
        cen = np.array([-3.4, 0.0, 0])
        sc = 0.95
        field = VGroup()
        for x in np.arange(-3, 3.01, 0.6):
            for y in np.arange(-2.4, 2.41, 0.6):
                r2 = x * x + y * y
                if r2 < 0.2:
                    continue
                v = np.array([-y, x]) / r2
                L = np.linalg.norm(v)
                v = v / L * min(0.5, 0.18 + 0.32 * L)
                p = cen + sc * np.array([x, y, 0])
                field.add(Arrow(p, p + sc * np.array([v[0], v[1], 0]), buff=0, color=FIELD, stroke_width=2.5,
                                tip_length=0.12, max_tip_length_to_length_ratio=0.35))
        wire = VGroup(Circle(radius=0.16, color=WHITE, stroke_width=2, fill_color=BG, fill_opacity=1),
                      Dot(radius=0.05, color=WHITE)).move_to(cen)
        wl = T("wire along the z-axis", size=18, color=SOFT).next_to(wire, DOWN, buff=0.15)
        wl.add_background_rectangle(color=BG, opacity=0.85, buff=0.05)
        fdef = M(r"\F=\frac{(-y,\ x)}{x^2+y^2}", size=36).move_to([3.5, 2.5, 0])
        self.say("The trap. Take F = (-y, x) divided by x² + y², the magnetic field of a straight wire.", wait=0)
        self.play(FadeIn(field, lag_ratio=0.01), FadeIn(wire), FadeIn(wl), Write(fdef), run_time=1.8)
        self.catch_up()
        c1 = M(r"\pd{F_2}{x}=\frac{y^2-x^2}{(x^2+y^2)^2},\qquad \pd{F_1}{y}=\frac{y^2-x^2}{(x^2+y^2)^2}", size=28)
        c2 = M(r"(\curl\F)\cdot\khat=\pd{F_2}{x}-\pd{F_1}{y}=0\quad (\text{away from } 0)", size=28)
        cc = VGroup(c1, c2).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([3.55, 1.0, 0])
        if cc.width > 6.6:
            cc.scale_to_fit_width(6.6)
        self.say("Its curl is zero everywhere it is defined: the two partial derivatives are identical.", wait=0)
        self.play(Write(c1), run_time=1.5)
        self.play(Write(c2), run_time=1.5)
        self.catch_up()

        # circulation around the origin
        R1 = 1.7
        circ = Circle(radius=R1 * sc, color=ORIENT, stroke_width=4).move_to(cen)
        tips = VGroup(*[arrow_on_curve(circ, a) for a in (0.1, 0.35, 0.6, 0.85)])
        k = ValueTracker(0)
        dot = always_redraw(lambda: Dot(cen + sc * R1 * np.array([np.cos(TAU * k.get_value()),
                                                                   np.sin(TAU * k.get_value()), 0]),
                                        color=ANSWER, radius=0.1))
        rd = always_redraw(lambda: VGroup(M(r"\oint\F\cdot\dr =", size=34),
                                          DecimalNumber(TAU * k.get_value(), num_decimal_places=3, font_size=34))
                           .arrange(RIGHT, buff=0.15).move_to([3.3, -0.55, 0]))
        self.say("Now walk once around the origin, counterclockwise, and add up F dot dr.", wait=0)
        self.play(Create(circ), FadeIn(tips))
        self.add(dot, rd)
        self.play(k.animate.set_value(1), run_time=4, rate_func=linear)
        self.catch_up()
        dot.clear_updaters()
        rd.clear_updaters()
        res = M(r"= 2\pi\ \neq 0", size=36, color=ANSWER).next_to(rd, RIGHT, buff=0.2)
        self.say("On the circle F dot dr is just d theta, so the total is 2 pi, not zero.", wait=0)
        self.play(Write(res))
        self.catch_up()
        amp = M(r"\text{Amp\`ere: }\oint\mathbf B\cdot\dr=\mu_0 I_{\text{enc}}", size=30, color=SOFT).move_to([3.4, -1.5, 0])
        self.say("This is Ampère's law: the loop measures the current of the wire it encloses.", wait=0)
        self.play(FadeIn(amp))
        self.catch_up()

        # circle not enclosing the origin
        cen2 = cen + sc * np.array([1.9, 1.2, 0])
        R2 = 0.6
        circ2 = Circle(radius=R2 * sc, color=ORIENT, stroke_width=4).move_to(cen2)
        tips2 = VGroup(*[arrow_on_curve(circ2, a, size=0.18) for a in (0.1, 0.6)])
        ts = np.linspace(0, 1, 400)
        X = 1.9 + R2 * np.cos(TAU * ts)
        Y = 1.2 + R2 * np.sin(TAU * ts)
        dX, dY = -R2 * TAU * np.sin(TAU * ts), R2 * TAU * np.cos(TAU * ts)
        integ = (-Y * dX + X * dY) / (X * X + Y * Y)
        cum = np.concatenate([[0], np.cumsum((integ[1:] + integ[:-1]) / 2 * np.diff(ts))])
        k2 = ValueTracker(0)
        dot2 = always_redraw(lambda: Dot(cen2 + sc * R2 * np.array([np.cos(TAU * k2.get_value()),
                                                                     np.sin(TAU * k2.get_value()), 0]),
                                         color=ANSWER, radius=0.09))
        rd2 = always_redraw(lambda: VGroup(M(r"\oint\F\cdot\dr =", size=34),
                                           DecimalNumber(np.interp(k2.get_value(), ts, cum), num_decimal_places=3,
                                                         font_size=34, include_sign=True))
                            .arrange(RIGHT, buff=0.15).move_to([3.3, -2.45, 0]))
        self.say("A loop that does not go around the origin: the field pushes forward, then back, and the total is 0.", wait=0)
        self.play(Create(circ2), FadeIn(tips2))
        self.add(dot2, rd2)
        self.play(k2.animate.set_value(1), run_time=4, rate_func=linear)
        self.catch_up()
        dot2.clear_updaters()
        rd2.clear_updaters()
        self.clear_stage()

        msg = VGroup(
            M(r"\curl\F=\mathbf 0\ \text{ is not enough}", size=40),
            T("the domain must have no holes (every loop can shrink to a point inside it)", size=26, color=SOFT),
            T("here the origin is a hole: the 'potential' would be the angle theta,", size=26),
            T("which jumps by 2 pi every time you go around", size=26),
        ).arrange(DOWN, buff=0.3)
        self.say("Lesson: zero curl is not enough. The domain must have no holes.", wait=0)
        self.play(Write(msg[0]))
        self.play(FadeIn(msg[1]))
        self.catch_up()
        self.say("Here the would-be potential is the polar angle theta, which jumps by 2 pi after each lap.", wait=0)
        self.play(FadeIn(msg[2]), FadeIn(msg[3]))
        self.catch_up()
        self.say("So whenever the field blows up somewhere, draw that point first and check if your loop goes around it.")
