from common import *


def field_arrows(f, center, scale, xr, yr, step, maxlen=0.42, minlen=0.12, skip=None, sw=2.5):
    g = VGroup()
    for x in np.arange(xr[0], xr[1] + 1e-9, step):
        for y in np.arange(yr[0], yr[1] + 1e-9, step):
            if skip is not None and skip(x, y):
                continue
            v = np.array(f(x, y), dtype=float)
            L = np.linalg.norm(v)
            if L < 1e-6:
                continue
            v = v / L * np.clip(minlen + 0.25 * L, minlen, maxlen)
            p = center + scale * np.array([x, y, 0])
            g.add(Arrow(p, p + np.array([v[0], v[1], 0]), buff=0, color=FIELD, stroke_width=sw,
                        tip_length=0.1, max_tip_length_to_length_ratio=0.35).set_opacity(0.75))
    return g


class S03_Curl(LessonScene):
    CHAPTER = (3, "Curl: circulation density")

    def construct(self):
        self.chapter(3, "Curl: circulation density", "what the orange operator measures")
        self.tiny_square()
        self.paddles()
        self.end_scene()

    def tiny_square(self):
        c = np.array([-4.1, 0.1, 0])
        side = 2.8
        bg = field_arrows(lambda x, y: (0.6 - 0.5 * y, 0.3 + 0.55 * x), c, 1.0, (-2.4, 2.4), (-2.4, 2.4), 0.6,
                          skip=lambda x, y: abs(x) < 1.6 and abs(y) < 1.6)
        sq = Square(side_length=side, color=WHITE, stroke_width=2).move_to(c)
        dl, dr, ur, ul = sq.get_corner(DL), sq.get_corner(DR), sq.get_corner(UR), sq.get_corner(UL)
        e_b = red_arrow(dl + 0.15 * RIGHT, dr + 0.15 * LEFT)
        e_r = red_arrow(dr + 0.15 * UP, ur + 0.15 * DOWN)
        e_t = red_arrow(ur + 0.15 * LEFT, ul + 0.15 * RIGHT)
        e_l = red_arrow(ul + 0.15 * DOWN, dl + 0.15 * UP)
        lx = M("dx", size=30).next_to(sq, DOWN, buff=0.45)
        ly = M("dy", size=30).next_to(sq, LEFT, buff=0.45)
        pxy = M("(x,y)", size=24, color=SOFT).next_to(dl, DL, buff=0.05)
        self.say("Curl measures how much a field circulates around a point. Take a tiny square there.", wait=0)
        self.play(FadeIn(bg), Create(sq), FadeIn(lx), FadeIn(ly), FadeIn(pxy), run_time=1.5)
        self.catch_up()
        self.say("Go around it counterclockwise and add up F dot dr on each of the four edges.", wait=0)
        for e in (e_b, e_r, e_t, e_l):
            self.play(GrowArrow(e), run_time=0.5)
        self.catch_up()

        B = Board(self, left=-0.9, top=2.9, bottom=-2.72, buff=0.3)
        lb = M(r"\text{bottom: }\ F_1(x,y)\,dx", size=32)
        lt = M(r"\text{top: }\ -F_1(x,y+dy)\,dx", size=32)
        st = M(r"\text{sum: }\ -\big[F_1(x,y+dy)-F_1(x,y)\big]dx\approx-\pd{F_1}{y}\,dy\,dx", size=32)
        self.say("Bottom edge: F₁ at height y, times dx. Top edge, walked to the left: minus F₁ at height y + dy.", wait=0)
        self.play(Indicate(e_b, color=ANSWER), run_time=0.8)
        B.add(lb)
        self.play(Indicate(e_t, color=ANSWER), run_time=0.8)
        B.add(lt)
        self.catch_up()
        self.say("Together they leave only the change of F₁ across the square: minus dF₁/dy times dy dx.", wait=0)
        B.add(st)
        self.catch_up()
        lr = M(r"\text{right: }\ F_2(x+dx,y)\,dy", size=32)
        ll = M(r"\text{left: }\ -F_2(x,y)\,dy", size=32)
        sr = M(r"\text{sum: }\ \big[F_2(x+dx,y)-F_2(x,y)\big]dy\approx\pd{F_2}{x}\,dx\,dy", size=32)
        self.say("Right edge: F₂ at x + dx, times dy. Left edge, walked downward: minus F₂ at x.", wait=0)
        self.play(Indicate(e_r, color=ANSWER), run_time=0.8)
        B.add(lr)
        self.play(Indicate(e_l, color=ANSWER), run_time=0.8)
        B.add(ll)
        self.catch_up()
        self.say("Together: dF₂/dx times dx dy.", wait=0)
        B.add(sr)
        self.catch_up()
        tot = M(r"\oint_{\square}\F\cdot\dr\approx\Big(\pd{F_2}{x}-\pd{F_1}{y}\Big)\,dA", r"=", r"(\curl\F)\cdot\khat\;dA",
                size=34)
        self.say("Sum of all four edges: the circulation around the tiny square is the scalar curl times its area.", wait=0)
        B.add(tot)
        bx = answer_box(tot)
        self.play(Create(bx))
        B.lines.append(bx)
        self.catch_up()
        dens = M(r"(\curl\F)\cdot\nhat=\lim_{A\to0}\frac{1}{A}\oint_{\partial A}\F\cdot\dr", size=36)
        self.say("So curl is circulation per unit area: a circulation density.", wait=0)
        B.add(dens)
        self.catch_up()
        self.say("In space, do the same in a tiny loop around any direction n: the curl dotted with n is the circulation density around n.")
        self.say("That is why the curl is a vector: it points along the axis of strongest swirling.")
        self.clear_stage()

    def paddles(self):
        self.subhead("paddle wheels")
        self.say("Physical picture: drop a tiny paddle wheel in a flow. It spins at an angular speed of half the curl.", wait=0)
        specs = [
            ("rotation", r"\F=(-y,\ x)", r"(\curl\F)\cdot\khat=2", lambda x, y: (-y, x), lambda x, y: 2.0,
             [(1.0, 0.0), (-0.5, 0.9), (-0.6, -1.1), (1.5, 1.0)]),
            ("shear", r"\F=(y,\ 0)", r"(\curl\F)\cdot\khat=-1", lambda x, y: (y, 0.0), lambda x, y: -1.0,
             [(-1.0, 1.2), (0.6, 0.6), (-0.4, -0.7), (1.2, -1.3)]),
            ("wire", r"\F=\frac{(-y,\ x)}{x^2+y^2}", r"(\curl\F)\cdot\khat=0", lambda x, y: (-y / (x * x + y * y), x / (x * x + y * y)),
             lambda x, y: 0.0, [(1.0, 0.0), (-1.4, 0.4), (0.2, -1.6), (0.9, 1.2)]),
        ]
        centers = [np.array([-4.6, 0.35, 0]), np.array([0.0, 0.35, 0]), np.array([4.6, 0.35, 0])]
        sc = 0.95
        panels = []
        for (name, ftex, ctex, f, curl, starts), c in zip(specs, centers):
            box = Square(side_length=4.0, color=GREY_D, stroke_width=1.5).move_to(c)
            skip = (lambda x, y: x * x + y * y < 0.3) if name == "wire" else None
            arrows = field_arrows(f, c, sc, (-1.8, 1.8), (-1.8, 1.8), 0.6, skip=skip)
            ft = M(ftex, size=30).next_to(box, UP, buff=0.12)
            ctx = M(ctex, size=30).next_to(box, DOWN, buff=0.15)
            extra = VGroup()
            if name == "wire":
                extra.add(VGroup(Circle(radius=0.13, color=WHITE, stroke_width=2, fill_color=BG, fill_opacity=1),
                                 Dot(radius=0.04, color=WHITE)).move_to(c))
            wheels = VGroup()
            for (x, y) in starts:
                w = paddle(0.3).move_to(c + sc * np.array([x, y, 0]))
                w.pos = np.array([x, y], dtype=float)
                wheels.add(w)
            panels.append(dict(name=name, f=f, curl=curl, c=c, box=box, arrows=arrows, ft=ft, ctx=ctx, extra=extra,
                               wheels=wheels))
        for P in panels:
            self.play(Create(P["box"]), FadeIn(P["arrows"]), FadeIn(P["ft"]), FadeIn(P["extra"]), FadeIn(P["wheels"]),
                      run_time=0.8)
        self.catch_up()

        speed = 0.45

        def make_updater(P):
            def upd(group, dt):
                for w in group:
                    x, y = w.pos
                    n = 4
                    for _ in range(n):
                        vx, vy = P["f"](x, y)
                        if P["name"] == "wire":
                            vx, vy = 1.3 * vx, 1.3 * vy
                        x, y = x + vx * speed * dt / n, y + vy * speed * dt / n
                    if P["name"] == "shear":
                        if x > 1.9:
                            x -= 3.8
                        if x < -1.9:
                            x += 3.8
                    old = w.get_center()
                    w.pos = np.array([x, y])
                    w.shift(P["c"] + sc * np.array([x, y, 0]) - old)
                    w.rotate(0.5 * P["curl"](x, y) * speed * dt, about_point=w.get_center())
            return upd

        for P in panels:
            P["wheels"].add_updater(make_updater(P))
        self.say("Rotation field (-y, x): the wheels orbit AND spin, always showing the same face to the center. Curl 2.", wait=0)
        self.play(FadeIn(panels[0]["ctx"]))
        self.wait(5)
        self.catch_up()
        self.say("Shear (y, 0): the flow lines are straight, yet the wheels spin clockwise, because the top moves faster than the bottom.", wait=0)
        self.play(FadeIn(panels[1]["ctx"]))
        self.wait(3)
        self.catch_up()
        self.say("So straight flow can have curl: curl is about local spinning, not about curved flow lines.")
        self.say("Wire field: the wheels travel all the way around the wire, but their orange markers never turn. Curl 0.", wait=0)
        self.play(FadeIn(panels[2]["ctx"]))
        self.wait(4)
        self.catch_up()
        self.say("Yet its circulation around the wire was 2 pi: all of it is concentrated at the hole in the middle.")
        for P in panels:
            P["wheels"].clear_updaters()
        self.say("Green's theorem turns this local picture into a global statement. That is next.")
