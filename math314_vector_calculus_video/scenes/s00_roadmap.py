from common import *


class S00_Roadmap(LessonScene):
    CHAPTER = (0, "Roadmap")

    def construct(self):
        # ---------------- title ------------------------------------------------------------
        t1 = T("The fundamental theorems", size=58, weight=BOLD)
        t2 = T("of vector calculus", size=58, weight=BOLD)
        t3 = T("MATH 314   ·   Stewart, Multivariable Calculus, chapter 16", size=26, color=SOFT)
        title = VGroup(t1, t2, t3).arrange(DOWN, buff=0.25).move_to(UP * 0.6)
        t3.shift(DOWN * 0.2)
        self.play(Write(t1), Write(t2), run_time=1.6)
        self.play(FadeIn(t3, shift=0.2 * UP))
        self.say("Goal: when you see a line or surface integral on the exam, know instantly which theorem to use.")
        self.say("And know why it works, and how to set it up in under a minute.")
        self.play(FadeOut(title))

        hdr = T("0   Roadmap", size=20, color=SOFT).to_corner(UL, buff=0.25)
        self.play(FadeIn(hdr))
        self.header = hdr

        # ---------------- the chain -------------------------------------------------------
        chain = make_chain(width=11.4, icon_scale=1.0, word_size=32).move_to(UP * 1.75)
        self.say("Everything in chapter 16 lives on one chain of four objects.", wait=0)
        for ic, w in zip(chain.icons, chain.words):
            self.play(FadeIn(ic, scale=0.7), FadeIn(w, shift=0.15 * UP), run_time=0.7)
        self.say("Points, Paths, Patches, Potatoes: dimension 0, 1, 2 and 3.", wait=0)
        dims = VGroup(*[T(f"dim {k}", size=18, color=SOFT).next_to(chain.words[k], DOWN, buff=0.12)
                        for k in range(4)])
        self.play(FadeIn(dims, lag_ratio=0.2), run_time=1.2)
        self.catch_up()
        self.say("Between them sit the three derivatives: Grad, Curl, Div.", wait=0)
        for a, l in zip(chain.arrows, chain.letters):
            self.play(GrowArrow(a), FadeIn(l, shift=0.1 * DOWN), run_time=0.8)
        self.catch_up()
        gcd = VGroup(*[T(c, size=64, color=col, weight=BOLD) for c, col in (("G", GRAD), ("C", CURL), ("D", DIV))])
        gcd.arrange(RIGHT, buff=0.25)
        gcdt = T("like the greatest common divisor", size=22, color=SOFT)
        gcdg = VGroup(gcd, gcdt).arrange(DOWN, buff=0.15).move_to(DOWN * 1.65)
        self.say("Their initials spell G, C, D, like GCD, so the order is impossible to forget.", wait=0)
        self.play(*[TransformFromCopy(l[0], g) for l, g in zip(chain.letters, gcd)], run_time=1.4)
        self.play(FadeIn(gcdt))
        self.catch_up()
        self.play(FadeOut(gcdg), FadeOut(dims))

        # ---------------- one theorem per arrow -------------------------------------------
        self.say("Each arrow is one theorem.", wait=0)
        for th in chain.thms:
            self.play(FadeIn(th, shift=0.1 * UP), run_time=0.6)
        self.catch_up()
        eqs = VGroup(
            M(r"\int_C \grad f\cdot \dr", r"=", r"f(B)-f(A)", size=30),
            M(r"\iint_S (\curl\F)\cdot \dS", r"=", r"\oint_{\partial S}\F\cdot\dr", size=30),
            M(r"\iiint_E \dive\F\, dV", r"=", r"\oiint_{\partial E}\F\cdot\dS", size=30),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(DOWN * 1.62)
        for e in eqs:
            e.shift((eqs[0][1].get_x() - e[1].get_x()) * RIGHT)
        lbl_in = T("derivative, integrated over the inside", size=18, color=SOFT)
        lbl_bd = T("field, integrated over the boundary", size=18, color=SOFT)
        lbl_in.next_to(eqs, LEFT, buff=0.3).shift(UP * 1.1 + RIGHT * 3.0)
        lbl_bd.next_to(eqs, RIGHT, buff=0.3).shift(UP * 1.1 + LEFT * 2.6)
        self.say("Left side: a derivative of the field, integrated over the inside of the object.", wait=0)
        self.play(FadeIn(eqs[0]), run_time=0.9)
        self.play(FadeIn(eqs[1]), run_time=0.9)
        self.play(FadeIn(eqs[2]), run_time=0.9)
        self.catch_up()
        boxes_l = VGroup(*[SurroundingRectangle(e[0], color=SOFT, buff=0.06, stroke_width=1.5) for e in eqs])
        boxes_r = VGroup(*[SurroundingRectangle(e[2], color=ORIENT, buff=0.06, stroke_width=1.5) for e in eqs])
        self.play(Create(boxes_l))
        self.say("Right side: the field itself, integrated over the CLOSED boundary of that object.", wait=0)
        self.play(ReplacementTransform(boxes_l, boxes_r))
        self.catch_up()
        self.say("The boundary of a path is its two endpoints, of a patch its edge curve, of a potato its skin.")
        self.say("So each arrow trades a closed-boundary integral for one more derivative on the inside.")
        self.say("Going left to right we say we 'climb' one dimension, paying with one derivative.")
        self.play(FadeOut(boxes_r), FadeOut(eqs), FadeOut(chain.thms))

        # ---------------- two arrows give zero --------------------------------------------
        z1 = M(r"\curl(\grad f)=\mathbf 0", size=34)
        z2 = M(r"\dive(\curl\F)=0", size=34)
        z1.move_to([(chain.arrows[0].get_x() + chain.arrows[1].get_x()) / 2, -1.0, 0])
        z2.move_to([(chain.arrows[1].get_x() + chain.arrows[2].get_x()) / 2, -1.0, 0])
        yb = chain.words.get_bottom()[1] - 0.25
        br1 = BraceBetweenPoints([chain.arrows[0].get_x(), yb, 0], [chain.arrows[1].get_x(), yb, 0],
                                 direction=DOWN, color=GRAD)
        br2 = BraceBetweenPoints([chain.arrows[1].get_x(), yb - 1.25, 0], [chain.arrows[2].get_x(), yb - 1.25, 0],
                                 direction=DOWN, color=CURL)
        z1.next_to(br1, DOWN, buff=0.12)
        z2.next_to(br2, DOWN, buff=0.12)
        self.say("Rule: two arrows in a row always give zero.", wait=0)
        self.play(FadeIn(br1), Write(z1))
        self.play(FadeIn(br2), Write(z2))
        self.catch_up()
        self.say("The curl of a gradient is zero, and the divergence of a curl is zero.")
        self.say("The geometric reason: the boundary of a boundary is empty.", wait=0)
        self.play(FadeOut(br1), FadeOut(br2), z1.animate.scale(0.85).move_to([-3.0, -0.2, 0]),
                  z2.animate.scale(0.85).move_to([3.0, -0.2, 0]))
        self.catch_up()

        # a path closing up: its endpoints meet and disappear
        cen1 = np.array([-3.0, -1.45, 0])
        k = ValueTracker(0.6)

        def arc():
            ang = TAU * k.get_value()
            a = Arc(radius=0.75, start_angle=-PI / 2 + (TAU - ang) / 2, angle=ang, color=WHITE,
                    stroke_width=4).shift(cen1)
            g = VGroup(a)
            if k.get_value() < 0.995:
                g.add(Dot(a.get_start(), color=WHITE, radius=0.07), Dot(a.get_end(), color=WHITE, radius=0.07))
            return g
        arcm = always_redraw(arc)
        lab1 = T("endpoints of the path", size=18, color=SOFT).next_to(cen1, DOWN, buff=0.95)
        # a cap closing into a sphere: its edge curve shrinks to nothing
        V = View(azim=25, elev=18, scale=0.85, origin=[3.0, -1.4, 0])
        cap = ValueTracker(0.45)

        def capm():
            pm = PI * cap.get_value()
            surf = V.surface(lambda u, v: (np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)),
                             (0, TAU), (0, pm), res=(22, 9), color=SURF, opacity=0.9, sw=0.3)
            g = VGroup(surf)
            if cap.get_value() < 0.99:
                g.add(V.curve(lambda t: (np.sin(pm) * np.cos(t), np.sin(pm) * np.sin(t), np.cos(pm)), 0, TAU,
                              color=ORIENT, sw=4))
            return g
        capg = always_redraw(capm)
        lab2 = T("edge curve of the patch", size=18, color=SOFT).next_to(V.origin, DOWN, buff=0.95)
        self.play(FadeIn(arcm), FadeIn(capg), FadeIn(lab1), FadeIn(lab2))
        self.say("Close a path into a loop: its two endpoints meet, and the loop has no boundary.", wait=0)
        self.play(k.animate.set_value(1.0), run_time=2.5)
        self.catch_up()
        self.say("Close a patch into a full surface: its edge curve shrinks away, a potato skin has no edge.", wait=0)
        self.play(cap.animate.set_value(1.0), run_time=3.0)
        self.catch_up()
        self.say("No boundary means nothing to integrate over, which is exactly why those two combinations vanish.")
        arcm.clear_updaters()
        capg.clear_updaters()
        self.clear_stage(keep=[])

        # ---------------- What? Closed? Cheaper? ------------------------------------------
        head = T("Three questions, every time", size=40, weight=BOLD).move_to(UP * 2.75)
        self.play(FadeIn(head, shift=0.2 * DOWN))
        rows = VGroup()
        specs = [
            ("What?", "What is integrated?",
             [VGroup(T("along a path,", size=24), M(r"\F\cdot\dr", size=36), T("->  curl world (Green, Stokes, potential)", size=24, color=CURL)).arrange(RIGHT, buff=0.15),
              VGroup(T("through a surface,", size=24), M(r"\F\cdot\dS", size=36), T("->  divergence world", size=24, color=DIV)).arrange(RIGHT, buff=0.15)]),
            ("Closed?", "Is the boundary closed?",
             [T("yes: you may climb", size=24),
              T("no: cap it (add the piece, subtract it after), or go direct", size=24)]),
            ("Cheaper?", "Which side is easier?",
             [T("compute the derivative first (30 seconds),", size=24),
              T("then integrate on whichever side is simpler", size=24)]),
        ]
        for qt, sub, body in specs:
            left = VGroup(T(qt, size=40, weight=BOLD, color=ANSWER), T(sub, size=20, color=SOFT)).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
            right = VGroup(*body).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
            row = VGroup(left, right)
            right.next_to(left, RIGHT, buff=0.0)
            rows.add(row)
        rows.arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        for r in rows:
            r[1].set_x(-2.6, direction=LEFT)
        rows.set_x(0).shift(DOWN * 0.25)
        for r in rows:
            r[0].set_x(-6.3, direction=LEFT)
            r[1].set_x(-2.8, direction=LEFT)
        pans = VGroup(*[panel(VGroup(r, Line([-6.4, r.get_y(), 0], [6.4, r.get_y(), 0])), buff=0.12) for r in rows])
        self.say("Before computing anything, ask three questions: What? Closed? Cheaper?", wait=0)
        for p, r in zip(pans, rows):
            self.play(FadeIn(p), FadeIn(r[0]), run_time=0.6)
        self.catch_up()
        self.say("What: along a path means F dot dr, which belongs to curl; through a surface means F dot dS, divergence.", wait=0)
        self.play(FadeIn(rows[0][1], lag_ratio=0.3), run_time=1.2)
        self.catch_up()
        self.say("Closed: the theorems only speak about closed boundaries, so if it is open, close it first or go direct.", wait=0)
        self.play(FadeIn(rows[1][1], lag_ratio=0.3), run_time=1.2)
        self.catch_up()
        self.say("Cheaper: the derivative takes 30 seconds, and it often kills the ugly terms.", wait=0)
        self.play(FadeIn(rows[2][1], lag_ratio=0.3), run_time=1.2)
        self.catch_up()
        self.say("We will reuse these three questions in every example and in the final drill.")
        self.clear_stage()

        # ---------------- legend --------------------------------------------------------
        lt = T("One colour code for the whole video", size=36, weight=BOLD).move_to(UP * 2.6)
        lg = legend(size=30).move_to(DOWN * 0.2)
        self.play(FadeIn(lt))
        self.say("One colour code everywhere: gradient green, curl orange, divergence blue.", wait=0)
        self.play(LaggedStart(*[FadeIn(r, shift=0.1 * RIGHT) for r in lg[:3]], lag_ratio=0.3), run_time=1.5)
        self.catch_up()
        self.say("Field arrows light grey, unit normals yellow, boundary orientation red.", wait=0)
        self.play(LaggedStart(*[FadeIn(r, shift=0.1 * RIGHT) for r in lg[3:]], lag_ratio=0.3), run_time=1.5)
        self.catch_up()
        self.say("First, the tiny piece that every one of these integrals is built from.")
        self.end_scene()
