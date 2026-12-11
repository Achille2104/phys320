from common import *


class S09_Summary(LessonScene):
    CHAPTER = (9, "Summary")

    def construct(self):
        self.chapter(9, "Summary", "one page to remember")

        # chain + the three theorems + zero rule
        chain = make_chain(width=11.0, icon_scale=0.85, word_size=28, show_theorems=True).move_to(UP * 1.7)
        eqs = VGroup(
            M(r"\int_C \grad f\cdot \dr=f(B)-f(A)", size=30),
            M(r"\oint_{\partial S}\F\cdot\dr=\iint_S (\curl\F)\cdot \dS", size=30),
            M(r"\oiint_{\partial E}\F\cdot\dS=\iiint_E \dive\F\, dV", size=30),
        ).arrange(RIGHT, buff=0.6).move_to(DOWN * 0.45)
        if eqs.width > 13.4:
            eqs.scale_to_fit_width(13.4)
        zero = M(r"\curl(\grad f)=\mathbf 0,\qquad \dive(\curl\F)=0\qquad\text{(the boundary of a boundary is empty)}",
                 size=30, color=SOFT).move_to(DOWN * 1.65)
        self.say("Points, Paths, Patches, Potatoes, with Grad, Curl, Div in between: G, C, D.", wait=0)
        self.play(FadeIn(chain, lag_ratio=0.05), run_time=1.5)
        self.catch_up()
        self.say("Each arrow trades a closed-boundary integral for the next derivative on the inside. Two arrows in a row give zero.", wait=0)
        self.play(FadeIn(eqs, lag_ratio=0.3), run_time=1.5)
        self.play(FadeIn(zero))
        self.catch_up()
        self.clear_stage()

        # decision table
        title = T("What?  Closed?  Cheaper?  ->  the tool", size=30, weight=BOLD).move_to(UP * 2.95)
        rows = [
            ("closed path in the plane", "Green", CURL),
            ("closed path in space", "Stokes, with the simplest surface", CURL),
            ("open path", "curl = 0, no holes: potential; else direct, or close it", GRAD),
            ("closed surface", "Divergence (watch for singularities inside)", DIV),
            ("open surface", "cap it (add, then subtract the cap), or direct", DIV),
            ("flux of a curl through a surface", "its edge curve, or an easier surface with that edge", CURL),
        ]
        tab = VGroup()
        for sit, tool, col in rows:
            a = T(sit, size=24)
            b = T(tool, size=24, color=col)
            tab.add(VGroup(a, b))
        tab.arrange(DOWN, buff=0.32, aligned_edge=LEFT).move_to(DOWN * 0.1)
        c2 = -6.3 + max(r[0].width for r in tab) + 0.45
        for r in tab:
            r[0].set_x(-6.3, direction=LEFT)
            if r[1].width > 6.6 - c2:
                r[1].scale_to_fit_width(6.6 - c2)
            r[1].set_x(c2, direction=LEFT)
        seps = VGroup(*[Line([-6.4, (tab[i].get_bottom()[1] + tab[i + 1].get_top()[1]) / 2, 0],
                             [6.6, (tab[i].get_bottom()[1] + tab[i + 1].get_top()[1]) / 2, 0],
                             color=GREY_D, stroke_width=1) for i in range(len(tab) - 1)])
        self.say("The decision table: what is integrated, and is it closed, tells you the tool.", wait=0)
        self.play(FadeIn(title), Create(seps))
        for r in tab:
            self.play(FadeIn(r, shift=0.1 * RIGHT), run_time=0.5)
        self.catch_up()
        self.say("And always compute the derivative first: it is 30 seconds, and it shows which side is cheaper.")
        self.clear_stage()

        # parametrizations and orientation + legend
        t1 = T("Sphere: two angles.  Can: angle plus height.  Graph: use the shadow.", size=26, weight=BOLD)
        p = VGroup(
            M(r"\text{sphere } (a):\ \dS=a\sin\phi\,(x,y,z)\,d\phi\,d\theta", size=30),
            M(r"\text{cylinder } (a):\ \dS=(x,\,y,\,0)\,d\theta\,dz", size=30),
            M(r"\text{graph } z=f(x,y):\ \dS=\Big(-\pd fx,\,-\pd fy,\,1\Big)\,dA", size=30),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        t2 = T("Region on your left,  head along n,  potatoes push outward.", size=26, weight=BOLD)
        t3 = T("Spot it: an ugly term the derivative kills means: use the theorem.", size=26, weight=BOLD, color=ANSWER)
        left = VGroup(t1, p, t2, t3).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        if left.width > 13.0:
            left.scale_to_fit_width(13.0)
        left.move_to([0, 1.0, 0])
        lg = legend(size=22)
        lg.arrange_in_grid(rows=2, cols=3, buff=(0.7, 0.3), flow_order="rd", cell_alignment=LEFT)
        lg.move_to([0, -1.95, 0])
        self.say("Three parametrizations, one orientation rule, one spotting signal, one colour code.", wait=0)
        self.play(FadeIn(t1), FadeIn(p, lag_ratio=0.2), run_time=1.5)
        self.play(FadeIn(t2))
        self.play(FadeIn(t3))
        self.play(FadeIn(lg))
        self.catch_up()
        self.say("Good luck on the MATH 314 final.")
        self.wait(4.0)
        self.end_scene()
