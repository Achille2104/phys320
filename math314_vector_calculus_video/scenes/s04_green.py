from common import *


def inside_region(x, y):
    # a blob: (x/2.2)^2 + (y/1.6)^2 + small wobble < 1
    return (x / 2.3) ** 2 + (y / 1.65) ** 2 + 0.12 * np.sin(2.5 * x) * np.cos(2 * y) < 1


class S04_Green(LessonScene):
    CHAPTER = (4, "Green's theorem")

    def construct(self):
        self.chapter(4, "Green's theorem", "Paths  <-  Patches, flat in the plane", highlight=1)
        self.tiling()
        self.orientation()
        self.example()
        self.area()
        self.end_scene()

    # ------------------------------------------------------------------------------------------
    def tiling(self):
        c = np.array([-3.3, 0.0, 0])
        h = 0.6
        cells = []
        for i in range(-5, 5):
            for j in range(-4, 4):
                x, y = (i + 0.5) * h, (j + 0.5) * h
                if inside_region(x, y):
                    cells.append((i, j))
        cellset = set(cells)
        squares = VGroup()
        arrows = {}   # key: (edge id, cell) -> arrow
        inset = 0.09
        for (i, j) in cells:
            x0, y0 = c[0] + i * h, c[1] + j * h
            sq = Square(side_length=h, stroke_color=GREY_B, stroke_width=1, fill_color=SURF, fill_opacity=0.7)
            sq.move_to([x0 + h / 2, y0 + h / 2, 0])
            squares.add(sq)
            P = [np.array([x0, y0, 0]), np.array([x0 + h, y0, 0]), np.array([x0 + h, y0 + h, 0]), np.array([x0, y0 + h, 0])]
            inw = [UP, LEFT, DOWN, RIGHT]
            edges = [("h", i, j), ("v", i + 1, j), ("h", i, j + 1), ("v", i, j)]
            for k in range(4):
                a, b = P[k], P[(k + 1) % 4]
                d = (b - a) / h
                s, e = a + 0.2 * h * d + inset * inw[k], b - 0.2 * h * d + inset * inw[k]
                arrows[(edges[k], (i, j))] = Arrow(s, e, buff=0, color=ORIENT, stroke_width=2.5, tip_length=0.09,
                                                   max_tip_length_to_length_ratio=0.4)
        allar = VGroup(*arrows.values())
        self.say("Why Green's theorem is true: tile the region with tiny squares.", wait=0)
        self.play(FadeIn(squares, lag_ratio=0.01), run_time=1.5)
        self.catch_up()
        self.say("Around each square, the circulation is the scalar curl times its area, as we just saw.", wait=0)
        self.play(FadeIn(allar, lag_ratio=0.005), run_time=2.0)
        self.catch_up()
        eq = M(r"\sum_{\text{squares}}\oint_{\square}\F\cdot\dr", r"\approx", r"\sum (\curl\F)\cdot\khat\,dA", size=34)
        eq.move_to([3.6, 2.2, 0])
        self.say("Add all the little circulations. The right side becomes the double integral of the curl.", wait=0)
        self.play(Write(eq), run_time=1.5)
        self.catch_up()

        # shared edges cancel
        shared = []
        for (edge, cell), ar in arrows.items():
            kind, a, b = edge
            other = (a - 1, b) if kind == "v" and cell == (a, b) else None
            if kind == "v":
                cells_of_edge = [(a - 1, b), (a, b)]
            else:
                cells_of_edge = [(a, b - 1), (a, b)]
            if all(cc in cellset for cc in cells_of_edge):
                shared.append(ar)
        sample = [arrows[(("v", 0, 0), (-1, 0))], arrows[(("v", 0, 0), (0, 0))]]
        zoom = SurroundingRectangle(VGroup(*sample), color=ANSWER, buff=0.12)
        self.say("Look at an interior edge: it is walked twice, once by each neighbour, in opposite directions.", wait=0)
        self.play(Create(zoom), *[Indicate(s, color=ANSWER, scale_factor=1.5) for s in sample], run_time=1.5)
        self.catch_up()
        self.say("So every interior contribution cancels in pairs.", wait=0)
        self.play(FadeOut(zoom), *[FadeOut(s) for s in shared], run_time=2.5)
        self.catch_up()
        boundary = Polygon(*[c + np.array([2.3 * np.cos(t) * 1.0, 1.65 * np.sin(t), 0]) for t in np.linspace(0, TAU, 80)])
        # smooth version of the true region boundary
        pts = []
        for t in np.linspace(0, TAU, 200):
            r = 0.1
            while inside_region(r * np.cos(t), r * np.sin(t)) and r < 4:
                r += 0.01
            pts.append(c + r * np.array([np.cos(t), np.sin(t), 0]))
        smooth = VMobject().set_points_smoothly(pts + [pts[0]]).set_stroke(ORIENT, 4)
        smooth_fill = smooth.copy().set_fill(SURF, 0.7).set_stroke(width=0)
        tips = VGroup(*[arrow_on_curve(smooth, a) for a in (0.0, 0.25, 0.5, 0.75)])
        self.say("Only the outer edges survive, all walked counterclockwise. Shrink the squares and they become the boundary curve.", wait=0)
        remaining = VGroup(*[a for a in allar if a not in shared])
        self.play(FadeIn(smooth_fill), FadeOut(squares), run_time=1.2)
        self.play(ReplacementTransform(remaining, smooth), run_time=2.0)
        self.play(FadeIn(tips))
        self.catch_up()
        green = M(r"\oint_{\partial D}\F\cdot\dr", r"=", r"\iint_D\Big(\pd{F_2}{x}-\pd{F_1}{y}\Big)\,dA", size=36)
        green2 = M(r"=\iint_D(\curl\F)\cdot\khat\;dA", size=36)
        gg = VGroup(green, green2).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.2, 0.3, 0])
        green2.shift(RIGHT * (green[1].get_x() - green2[0][0].get_x()))
        self.play(eq.animate.set_opacity(0.35))
        self.say("That is Green's theorem: the circulation around the boundary equals the integral of the scalar curl inside.", wait=0)
        self.play(Write(green), run_time=1.8)
        self.catch_up()
        self.say("Written with the curl, it is literally Stokes' theorem with the normal n equal to k: the surface lies flat.", wait=0)
        self.play(Write(green2), run_time=1.5)
        b = answer_box(VGroup(green, green2), label="GREEN")
        self.play(Create(b))
        self.catch_up()
        alt = M(r"\oint_{\partial D}F_1\,dx+F_2\,dy", size=30, color=SOFT).next_to(b, DOWN, buff=0.35)
        self.say("In components the left side is often written as the integral of F₁ dx + F₂ dy: same thing.", wait=0)
        self.play(FadeIn(alt))
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def orientation(self):
        self.subhead("orientation")
        c = np.array([-3.0, 0.0, 0])
        outer = Circle(radius=2.1, color=ORIENT, stroke_width=4).move_to(c)
        hole = Ellipse(width=1.6, height=1.1, color=ORIENT, stroke_width=4).move_to(c + 0.3 * RIGHT + 0.2 * UP)
        reg = Difference(Circle(radius=2.1).move_to(c), hole.copy(), fill_color=SURF, fill_opacity=0.8, stroke_width=0)
        to = VGroup(*[arrow_on_curve(outer, a) for a in (0.0, 0.25, 0.5, 0.75)])
        th = VGroup(*[arrow_on_curve(hole, a, reverse=True) for a in (0.1, 0.6)])
        self.say("Orientation rule in the plane: walk so the region is on your left.", wait=0)
        self.play(FadeIn(reg), Create(outer), FadeIn(to))
        self.catch_up()
        self.say("If the region has a hole, the inner boundary must be walked clockwise: the region is still on your left.", wait=0)
        self.play(Create(hole), FadeIn(th))
        self.catch_up()
        # a walker on the hole
        pth = hole.point_from_proportion(0.75)
        note = VGroup(T("outer curve: counterclockwise", size=24, color=ORIENT),
                      T("hole: clockwise", size=24, color=ORIENT),
                      M(r"\oint_{\partial D}=\oint_{\text{outer}}^{\circlearrowleft}+\oint_{\text{hole}}^{\circlearrowright}", size=34)
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([3.3, 0.6, 0])
        self.play(FadeIn(note[0]), FadeIn(note[1]), Write(note[2]))
        self.say("The tiling argument gives this for free: the squares next to the hole leave clockwise edges behind.")
        self.say("Holes are also where singular fields hide, like the wire field from the gradient chapter.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def example(self):
        self.subhead("worked example")
        prob = M(r"\oint_C (e^{x^2}-y)\,dx+(x+\sin(y^3))\,dy,\qquad C:\ x^2+y^2=4,\ \text{counterclockwise}", size=32)
        pp = panel(prob, buff=0.18)
        VGroup(pp, prob).move_to([0, 2.95, 0])
        self.say("Example: this closed line integral around the circle of radius 2, counterclockwise.", wait=0)
        self.play(FadeIn(pp), Write(prob), run_time=1.8)
        self.catch_up()
        # picture
        c = np.array([4.6, 0.55, 0])
        disk = Circle(radius=1.25, color=ORIENT, stroke_width=4, fill_color=SURF, fill_opacity=0.7).move_to(c)
        tips = VGroup(*[arrow_on_curve(disk, a) for a in (0.05, 0.3, 0.55, 0.8)])
        ax = VGroup(Arrow(c + LEFT * 1.7, c + RIGHT * 1.7, buff=0, color=GREY_B, stroke_width=2, tip_length=0.12),
                    Arrow(c + DOWN * 1.6, c + UP * 1.6, buff=0, color=GREY_B, stroke_width=2, tip_length=0.12))
        rl = M("2", size=26).move_to(c + RIGHT * 1.42 + DOWN * 0.22)
        dl = M("D", size=30).move_to(c + UL * 0.45)
        self.play(FadeIn(ax), FadeIn(disk), FadeIn(tips), FadeIn(rl), FadeIn(dl))
        card = wcc_card("along a path: curl", "yes, in the plane: Green", "curl kills the ugly terms", [4.4, -1.75, 0])
        wp, wcc = card
        self.say("e to the x squared has no antiderivative: going around the circle directly is hopeless.", wait=0)
        self.play(Indicate(prob[0][3:6], color=ORIENT), Indicate(prob[0][15:22], color=ORIENT), run_time=1.5)
        self.catch_up()
        self.say("What? Along a path, so curl. Closed? Yes, in the plane, so Green. Cheaper? Let us see.", wait=0)
        self.play(FadeIn(wp), FadeIn(wcc, lag_ratio=0.3), run_time=1.5)
        self.catch_up()

        B = Board(self, left=-6.6, top=2.15, bottom=-2.72, buff=0.26)
        s1 = VGroup(T("(1)", size=22, color=SOFT),
                    M(r"\oint_{\partial D}F_1\,dx+F_2\,dy=\iint_D\Big(\pd{F_2}{x}-\pd{F_1}{y}\Big)dA", size=30)
                    ).arrange(RIGHT, buff=0.2)
        self.say("Step 1, the theorem, with F₁ = e^(x²) - y and F₂ = x + sin(y³).", wait=0)
        B.add(s1)
        self.catch_up()
        s2a = VGroup(T("(2)", size=22, color=SOFT), tag("curl", size=20)).arrange(RIGHT, buff=0.2)
        s2b = M(r"\pd{F_2}{x}=\pd{}{x}\big(x+\sin(y^3)\big)=1", size=30)
        s2c = M(r"\pd{F_1}{y}=\pd{}{y}\big(e^{x^2}-y\big)=-1", size=30)
        s2d = M(r"(\curl\F)\cdot\khat=1-(-1)=2", size=32)
        self.say("Step 2, climb: differentiate F₂ in x. sin(y³) has no x in it, so it dies: we get 1.", wait=0)
        B.add(s2a, anim=FadeIn, rt=0.6)
        B.add(s2b, indent=0.5)
        self.catch_up()
        self.say("Differentiate F₁ in y. e^(x²) has no y in it, so it dies too: we get -1.", wait=0)
        B.add(s2c, indent=0.5)
        self.catch_up()
        self.say("Scalar curl: 1 minus (-1) = 2, a constant. Both ugly terms were killed by the derivative.", wait=0)
        B.add(s2d, indent=0.5)
        hl = SurroundingRectangle(VGroup(s2b, s2c, s2d), color=CURL, buff=0.1, stroke_width=2, corner_radius=0.08)
        self.play(Create(hl))
        B.lines.append(hl)
        self.catch_up()
        s3 = VGroup(T("(3)", size=22, color=SOFT),
                    M(r"D:\ \text{disk } r\le 2,\quad dA=r\,dr\,d\theta,\quad \text{ccw}=\text{region on the left}", size=30)
                    ).arrange(RIGHT, buff=0.2)
        self.say("Step 3: the region is the disk of radius 2; counterclockwise keeps it on our left, so the sign is plus.", wait=0)
        B.add(s3)
        self.catch_up()
        s4 = VGroup(T("(4)", size=22, color=SOFT),
                    M(r"\iint_D 2\,dA=\int_0^{2\pi}\!\!\int_0^{2} 2\,r\,dr\,d\theta", size=32)).arrange(RIGHT, buff=0.2)
        self.say("Step 4, set up the double integral in polar coordinates.", wait=0)
        B.add(s4)
        self.catch_up()
        s5 = VGroup(T("(5)", size=22, color=SOFT),
                    M(r"\int_0^2 2r\,dr=4,\qquad \int_0^{2\pi}4\,d\theta=", r"8\pi", size=32)).arrange(RIGHT, buff=0.2)
        self.say("Step 5: inner integral gives 4, outer integral gives 8 pi. Check: 2 times the area 4 pi.", wait=0)
        B.add(s5)
        b5 = answer_box(s5[1][1], buff=0.1)
        self.play(Create(b5))
        B.lines.append(b5)
        self.catch_up()
        self.say("Signal to remember: a term in F₁ with no y, or in F₂ with no x, means the theorem will kill it.")
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def area(self):
        self.subhead("bonus: area")
        t = T("Bonus: an area formula", size=32, weight=BOLD).move_to(UP * 2.7)
        a1 = M(r"\F=\tfrac12(-y,\ x)\ \Rightarrow\ \pd{F_2}{x}-\pd{F_1}{y}=\tfrac12+\tfrac12=1", size=34)
        a2 = M(r"\text{Area}(D)=\iint_D 1\,dA=\frac12\oint_{\partial D}x\,dy-y\,dx", size=36)
        col = VGroup(a1, a2).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([-1.9, 1.15, 0])
        self.play(FadeIn(t))
        self.say("Run Green backwards: pick a field whose scalar curl is 1, and the double integral is just the area.", wait=0)
        self.play(Write(a1), run_time=1.5)
        self.catch_up()
        self.say("So the area enclosed by a curve is one half of the closed integral of x dy minus y dx.", wait=0)
        self.play(Write(a2), run_time=1.5)
        self.catch_up()
        c = np.array([4.4, 0.9, 0])
        ell = Ellipse(width=3.6, height=2.0, color=ORIENT, stroke_width=4, fill_color=SURF, fill_opacity=0.7).move_to(c)
        tips = VGroup(*[arrow_on_curve(ell, a) for a in (0.1, 0.6)])
        la = BraceBetweenPoints(c, c + RIGHT * 1.8, direction=DOWN, color=SOFT)
        lal = M("a", size=28).next_to(la, DOWN, buff=0.05)
        lb = BraceBetweenPoints(c, c + UP * 1.0, direction=LEFT, color=SOFT)
        lbl = M("b", size=28).next_to(lb, LEFT, buff=0.05)
        self.play(FadeIn(ell), FadeIn(tips), FadeIn(la), FadeIn(lal), FadeIn(lb), FadeIn(lbl))
        e1 = M(r"x=a\cos t,\ y=b\sin t:\quad x\,dy-y\,dx=ab(\cos^2t+\sin^2t)\,dt=ab\,dt", size=32)
        e2 = M(r"\text{Area}=\frac12\int_0^{2\pi}ab\,dt=", r"\pi ab", size=36)
        VGroup(e1, e2).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([-0.6, -1.55, 0])
        self.say("Ellipse: x = a cos t, y = b sin t. Then x dy - y dx is simply ab dt.", wait=0)
        self.play(Write(e1), run_time=1.8)
        self.catch_up()
        self.say("Half of 2 pi ab: the area of an ellipse is pi a b, with no square roots anywhere.", wait=0)
        self.play(Write(e2), run_time=1.2)
        self.play(Create(answer_box(e2[1], buff=0.1)))
        self.catch_up()
        self.say("Next: lift Green's flat picture into three dimensions.")
