from common import *


class S06_Divergence(LessonScene):
    CHAPTER = (6, "Divergence: flux density")

    def construct(self):
        self.chapter(6, "Divergence: flux density", "what the blue operator measures")
        self.tiny_box()
        self.stacking()
        self.sources()
        self.end_scene()

    # ------------------------------------------------------------------------------------------
    def tiny_box(self):
        V = View(azim=25, elev=20, scale=1.25, origin=[-3.9, -0.3, 0])
        a = 1.1
        box = box_faces(V, -a, a, -a, a, -a, a)
        ax = V.axes(2.4, 2.4, 2.0, neg=0, size=24)
        flow = VGroup(*[V.arrow((-2.3, y, z), (0.9 + 0.25 * y, 0, 0), color=FIELD, sw=3, tip=0.13)
                        for y in (-0.6, 0.6) for z in (-0.6, 0.6)])
        flow_out = VGroup(*[V.arrow((1.3, y, z), (1.25 + 0.25 * y, 0, 0), color=FIELD, sw=3, tip=0.13)
                            for y in (-0.6, 0.6) for z in (-0.6, 0.6)])
        dl = VGroup(M("dx", size=26).move_to(V.p((0, a + 0.35, -a - 0.25))),
                    M("dy", size=26).move_to(V.p((a + 0.45, 0, -a - 0.2))),
                    M("dz", size=26).move_to(V.p((a + 0.2, a + 0.35, 0))))
        self.say("Divergence measures how much a field flows OUT of a point. Take a tiny box there.", wait=0)
        self.play(FadeIn(box), FadeIn(dl), run_time=1.2)
        self.catch_up()
        self.say("Its outward flux is the sum over its six faces of F dot n times the face area.", wait=0)
        self.play(FadeIn(flow), FadeIn(flow_out))
        self.catch_up()
        hl = box_faces(V, -a, a, -a, a, -a, a, highlight=["x0", "x1"])
        n1 = V.arrow((a, 0, 0), (1.0, 0, 0), color=NORMC, sw=5, tip=0.18)
        n0 = V.arrow((-a, 0, 0), (-1.0, 0, 0), color=NORMC, sw=5, tip=0.18)
        self.say("Take the two faces perpendicular to x. Their outward normals point in opposite directions.", wait=0)
        self.play(Transform(box, hl), GrowArrow(n1), GrowArrow(n0))
        self.catch_up()

        B = Board(self, left=-0.6, top=2.9, bottom=-2.72, buff=0.28)
        l1 = M(r"\text{front }(x+dx):\ +F_1(x+dx,y,z)\,dy\,dz", size=32)
        l2 = M(r"\text{back }(x):\ -F_1(x,y,z)\,dy\,dz", size=32)
        l3 = M(r"\text{sum}\approx\pd{F_1}{x}\,dx\,dy\,dz", size=32)
        self.say("Front face: plus F₁ at x + dx, times its area dy dz. Back face, normal reversed: minus F₁ at x.", wait=0)
        B.add(l1)
        B.add(l2)
        self.catch_up()
        self.say("Together: the change of F₁ across the box, which is dF₁/dx times dx dy dz.", wait=0)
        B.add(l3)
        self.catch_up()
        l4 = M(r"y\text{-faces}:\ \pd{F_2}{y}\,dV,\qquad z\text{-faces}:\ \pd{F_3}{z}\,dV", size=32)
        self.say("The y-faces give dF₂/dy dV and the z-faces give dF₃/dz dV, in exactly the same way.", wait=0)
        B.add(l4)
        self.catch_up()
        l5 = M(r"\oiint_{\text{box}}\F\cdot\dS\approx\Big(\pd{F_1}{x}+\pd{F_2}{y}+\pd{F_3}{z}\Big)dV", r"=(\dive\F)\,dV",
               size=32)
        self.say("Total outward flux of the tiny box: the divergence times its volume.", wait=0)
        B.add(l5)
        b = answer_box(l5)
        self.play(Create(b))
        B.lines.append(b)
        self.catch_up()
        l6 = M(r"\dive\F=\lim_{V\to0}\frac1V\oiint_{\partial V}\F\cdot\dS", size=34)
        self.say("So divergence is outward flux per unit volume: a flux density, exactly like curl was a circulation density.", wait=0)
        B.add(l6)
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def stacking(self):
        self.subhead("stacking boxes")
        V = View(azim=25, elev=22, scale=1.2, origin=[-3.4, -0.5, 0])
        b1 = box_faces(V, -1.6, 0, -0.8, 0.8, -0.8, 0.8, color=SURF)
        b2 = box_faces(V, 0, 1.6, -0.8, 0.8, -0.8, 0.8, color=SURF2)
        nA = V.arrow((0, 0, 0), (0.9, 0, 0), color=NORMC, sw=5, tip=0.18)
        nB = V.arrow((0, 0.15, 0.15), (-0.9, 0, 0), color=NORMC, sw=5, tip=0.18)
        lab = T("shared face: two opposite outward normals", size=22, color=NORMC).move_to([-3.4, 2.3, 0])
        self.say("Stack two boxes. On the face they share, each box's outward normal points into the other box.", wait=0)
        self.play(FadeIn(b1), FadeIn(b2), run_time=1.0)
        self.play(GrowArrow(nA), GrowArrow(nB), FadeIn(lab))
        self.catch_up()
        self.say("Whatever flows out of one box flows into its neighbour, so the shared-face fluxes cancel.", wait=0)
        self.play(FadeOut(nA), FadeOut(nB), run_time=1.5)
        self.catch_up()

        # 2D cross-section of a potato tiled with boxes
        c = np.array([3.6, 0.1, 0])
        h = 0.5
        inside = lambda x, y: (x / 2.3) ** 2 + (y / 1.75) ** 2 + 0.1 * np.sin(3 * x) < 1
        cells = [(i, j) for i in range(-5, 5) for j in range(-4, 4) if inside((i + 0.5) * h, (j + 0.5) * h)]
        cs = set(cells)
        sq = VGroup()
        inner, outer = VGroup(), VGroup()
        for (i, j) in cells:
            x0, y0 = c[0] + i * h, c[1] + j * h
            sq.add(Square(side_length=h, stroke_color=GREY_B, stroke_width=1, fill_color=POTATO,
                          fill_opacity=0.55).move_to([x0 + h / 2, y0 + h / 2, 0]))
            mid = np.array([x0 + h / 2, y0 + h / 2, 0])
            for d, nb in ((RIGHT, (i + 1, j)), (LEFT, (i - 1, j)), (UP, (i, j + 1)), (DOWN, (i, j - 1))):
                s = mid + 0.12 * d
                ar = Arrow(s, s + 0.2 * d, buff=0, color=NORMC, stroke_width=2, tip_length=0.07,
                           max_tip_length_to_length_ratio=0.5)
                (inner if nb in cs else outer).add(ar)
        cap = T("cross-section of a potato", size=20, color=SOFT).next_to(sq, UP, buff=0.2)
        self.say("Fill a whole potato with tiny boxes. Each box's outward flux is its divergence times its volume.", wait=0)
        self.play(FadeIn(sq, lag_ratio=0.01), FadeIn(cap), run_time=1.2)
        self.play(FadeIn(inner), FadeIn(outer), run_time=1.0)
        self.catch_up()
        self.say("All inner faces cancel in pairs; only the outer skin survives, with normals pointing out.", wait=0)
        self.play(FadeOut(inner), run_time=2.0)
        self.catch_up()
        thm = M(r"\oiint_{\partial E}\F\cdot\dS", r"=", r"\iiint_E\dive\F\;dV", size=38).move_to([-3.4, 0.1, 0])
        self.say("That is the divergence theorem, same proof as Green and Stokes, one dimension up.", wait=0)
        self.play(FadeOut(b1), FadeOut(b2), FadeOut(lab), run_time=0.8)
        self.play(Write(thm))
        self.play(Create(answer_box(thm, label="DIVERGENCE (GAUSS)")))
        self.catch_up()
        self.clear_stage()

    # ------------------------------------------------------------------------------------------
    def sources(self):
        self.subhead("sources, sinks, incompressible")
        specs = [
            ("source", r"\F=(x,\ y)", r"\dive\F=2>0", lambda x, y: (x, y),
             lambda p, t: (p[0] * np.exp(t), p[1] * np.exp(t)), "blob grows"),
            ("sink", r"\F=(-x,\ -y)", r"\dive\F=-2<0", lambda x, y: (-x, -y),
             lambda p, t: (p[0] * np.exp(-t), p[1] * np.exp(-t)), "blob shrinks"),
            ("incompressible", r"\F=(x,\ -y)", r"\dive\F=1-1=0", lambda x, y: (x, -y),
             lambda p, t: (p[0] * np.exp(t), p[1] * np.exp(-t)), "blob stretches, same area"),
        ]
        centers = [np.array([-4.6, 0.4, 0]), np.array([0, 0.4, 0]), np.array([4.6, 0.4, 0])]
        t = ValueTracker(0)
        sc = 0.9
        panels = []
        for (name, ftex, dtex, f, flow, note), c in zip(specs, centers):
            box = Square(side_length=4.0, color=GREY_D, stroke_width=1.5).move_to(c)
            arrows = VGroup()
            for x in np.arange(-1.8, 1.81, 0.6):
                for y in np.arange(-1.8, 1.81, 0.6):
                    v = np.array(f(x, y), dtype=float)
                    L = np.linalg.norm(v)
                    if L < 1e-6:
                        continue
                    v = v / L * min(0.42, 0.12 + 0.18 * L)
                    p = c + sc * np.array([x, y, 0])
                    arrows.add(Arrow(p, p + np.array([v[0], v[1], 0]), buff=0, color=FIELD, stroke_width=2.3,
                                     tip_length=0.09, max_tip_length_to_length_ratio=0.35).set_opacity(0.7))
            blob_c = {"source": (0.45, 0.35), "sink": (0.9, 0.7), "incompressible": (-0.35, 1.2)}[name]
            base = [np.array([blob_c[0] + 0.45 * np.cos(a), blob_c[1] + 0.45 * np.sin(a)]) for a in np.linspace(0, TAU, 50)]

            def mk(base=base, flow=flow, c=c):
                pts = [c + sc * np.array([*flow(p, t.get_value()), 0]) for p in base]
                return Polygon(*pts, fill_color=DIV, fill_opacity=0.45, stroke_color=DIV, stroke_width=2)
            blob = always_redraw(mk)
            ft = M(ftex, size=30).next_to(box, UP, buff=0.12)
            dt = M(dtex, size=30).next_to(box, DOWN, buff=0.12)
            nt = T(note, size=20, color=SOFT).next_to(dt, DOWN, buff=0.1)
            panels.append(dict(box=box, arrows=arrows, blob=blob, ft=ft, dt=dt, nt=nt))
        self.say("Meaning: positive divergence is a source, negative divergence is a sink. Follow a blob of fluid.", wait=0)
        for P in panels:
            self.play(Create(P["box"]), FadeIn(P["arrows"]), FadeIn(P["ft"]), FadeIn(P["blob"]), run_time=0.7)
        self.catch_up()
        self.say("Source: fluid is created everywhere, the blob grows. Sink: it shrinks.", wait=0)
        self.play(FadeIn(panels[0]["dt"]), FadeIn(panels[1]["dt"]), FadeIn(panels[0]["nt"]), FadeIn(panels[1]["nt"]))
        self.play(t.animate.set_value(0.7), run_time=4, rate_func=there_and_back_with_pause)
        self.catch_up()
        self.say("Zero divergence means incompressible: the blob can stretch and squeeze, but its area never changes.", wait=0)
        self.play(FadeIn(panels[2]["dt"]), FadeIn(panels[2]["nt"]))
        self.play(t.animate.set_value(0.7), run_time=4)
        self.catch_up()
        for P in panels:
            P["blob"].clear_updaters()
        self.clear_stage()

        g1 = M(r"\dive\mathbf E=\frac{\rho}{\varepsilon_0}", size=48).move_to([-3.2, 1.2, 0])
        g2 = M(r"\oiint_{\partial E}\mathbf E\cdot\dS=\frac{Q_{\text{enc}}}{\varepsilon_0}", size=44).move_to([3.0, 1.2, 0])
        arr = Arrow(g1.get_right(), g2.get_left(), buff=0.3, color=DIV, stroke_width=4)
        al = T("divergence theorem", size=20, color=DIV).next_to(arr, UP, buff=0.1)
        s1 = T("local: charge density is the source of E", size=22, color=SOFT).next_to(g1, DOWN, buff=0.4)
        s2 = T("global: flux out = charge inside", size=22, color=SOFT).next_to(g2, DOWN, buff=0.4)
        self.say("Physics: Gauss's law. Electric charge is the source of the electric field: div E = rho over epsilon zero.", wait=0)
        self.play(Write(g1), FadeIn(s1))
        self.catch_up()
        self.say("Integrate over a potato and use the divergence theorem: flux out of any closed surface equals the enclosed charge.", wait=0)
        self.play(GrowArrow(arr), FadeIn(al))
        self.play(Write(g2), FadeIn(s2))
        self.catch_up()
        self.say("Same with fluids: div v = 0 for water, so whatever flows into a region flows out.")
        self.say("Now the theorem in action, with the tricks examiners love.")
