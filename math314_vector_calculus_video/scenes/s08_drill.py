from common import *


def pic_circle():
    c = Circle(radius=0.9, color=ORIENT, stroke_width=4, fill_color=SURF, fill_opacity=0.6)
    return VGroup(c, *[arrow_on_curve(c, a) for a in (0.1, 0.6)])


def pic_cube():
    V = View(azim=25, elev=22, scale=1.1)
    return VGroup(box_faces(V, 0, 1, 0, 1, 0, 1, color=SURF, opacity=0.55),
                  V.arrow((1, 0.5, 0.5), (0.55, 0, 0), color=NORMC, sw=3.5, tip=0.13),
                  V.arrow((0.5, 0.5, 1), (0, 0, 0.55), color=NORMC, sw=3.5, tip=0.13))


def pic_ellipse():
    V = View(azim=35, elev=20, scale=0.65)
    cyl = V.surface(lambda u, v: (np.cos(u), np.sin(u), v), (0, TAU), (-0.6, 2.6), res=(20, 3), color=GREY_D,
                    opacity=0.25, sw=0.3, shade=False)
    rim = V.curve(lambda t: (np.cos(t), np.sin(t), 1 - np.cos(t) - np.sin(t)), 0, TAU, color=ORIENT, sw=4)
    return VGroup(cyl, rim, *[arrow_on_curve(rim, a, size=0.18) for a in (0.1, 0.6)])


def pic_hemi():
    V = View(azim=25, elev=20, scale=1.0)
    h = V.surface(lambda u, v: (np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)), (0, TAU), (0, PI / 2),
                  res=(20, 6), color=SURF2, opacity=0.7, sw=0.3)
    return VGroup(h, V.arrow((0, 0, 1), (0, 0, 0.5), color=NORMC, sw=3.5, tip=0.13),
                  V.curve(lambda t: (np.cos(t), np.sin(t), 0), 0, TAU, color=GREY_A, sw=2))


def pic_zigzag():
    pts = [np.array([0, 0, 0]), np.array([1, 1, 0]), np.array([1, 0, 0]), np.array([2, 1, 0])]
    pts = [0.8 * p + np.array([-0.8, -0.4, 0]) for p in pts]
    path = VMobject(stroke_color=WHITE, stroke_width=4).set_points_as_corners(pts)
    return VGroup(path, Dot(pts[0], color=WHITE), Dot(pts[-1], color=ANSWER),
                  M("(0,0)", size=22).next_to(pts[0], DOWN, buff=0.1),
                  M("(2,1)", size=22, color=ANSWER).next_to(pts[-1], UP, buff=0.1),
                  arrow_on_curve(path, 0.2, size=0.18), arrow_on_curve(path, 0.85, size=0.18))


DRILLS = [
    dict(prob=[r"\oint_C (e^{x^2}-y)\,dx+(x+\sin(y^3))\,dy", r"C:\ x^2+y^2=4,\ \text{counterclockwise}"],
         pic=pic_circle,
         what=r"along a path $\Rightarrow$ curl world", closed=r"yes, a loop in the plane",
         cheaper=r"$(\curl\F)\cdot\khat=1-(-1)=2$: kills $e^{x^2}$ and $\sin(y^3)$",
         s1="What? Along a path. Closed? Yes, a loop in the plane.",
         s2="Cheaper? The scalar curl is 2: the derivative kills both ugly terms.",
         tool="Green's theorem", col=CURL, ans=r"2\cdot 4\pi=8\pi", a="Answer: the curl 2 times the disk area 4 pi, so 8 pi."),
    dict(prob=[r"\oiint_S\F\cdot\dS,\ \ \F=(x+yz^2,\ y-e^{xz},\ z+\cos(xy))", r"S=\text{surface of }[0,1]^3,\ \text{outward}"],
         pic=pic_cube,
         what=r"through a surface $\Rightarrow$ divergence world", closed=r"yes, the whole cube",
         cheaper=r"$\dive\F=3$: one triple integral instead of six faces",
         s1="What? Through a surface. Closed? Yes, the whole surface of the cube.",
         s2="Cheaper? The divergence is 3, so one easy triple integral instead of six faces.",
         tool="Divergence theorem", col=DIV, ans=r"3\cdot 1=3", a="Answer: 3 times the volume 1, so 3."),
    dict(prob=[r"\oint_C -y^3\,dx+x^3\,dy-z^3\,dz", r"C:\ x^2+y^2=1\ \cap\ x+y+z=1,\ \text{ccw from above}"],
         pic=pic_ellipse,
         what=r"along a path $\Rightarrow$ curl world", closed=r"yes, a loop in space",
         cheaper=r"$\curl\F=(0,0,3(x^2+y^2))$, flat ellipse, $\dS=(1,1,1)\,dA$",
         s1="What? Along a path. Closed? Yes, a loop in space.",
         s2="Cheaper? The curl is simple, and the flat piece of plane is the easiest surface with that edge.",
         tool="Stokes, flattest surface", col=CURL, ans=r"\tfrac{3\pi}{2}", a="Answer: 3 pi over 2, as in chapter 5."),
    dict(prob=[r"\iint_S\F\cdot\dS,\ \ \F=(xz^2,\ x^2y-z^3,\ 2xy+y^2z)", r"S:\ \text{upper unit hemisphere, upward}"],
         pic=pic_hemi,
         what=r"through a surface $\Rightarrow$ divergence world", closed=r"NO: cap it with the disk $z=0$",
         cheaper=r"$\dive\F=\rho^2$ (spherical), cap flux $=0$ by symmetry",
         s1="What? Through a surface. Closed? No, so cap it with the flat disk.",
         s2="Cheaper? The divergence is rho squared, perfect for spherical coordinates, and the cap gives 0.",
         tool="cap + Divergence theorem", col=DIV, ans=r"\tfrac{2\pi}{5}-0=\tfrac{2\pi}{5}", a="Answer: 2 pi over 5 from the half ball, minus 0 from the cap."),
    dict(prob=[r"\int_C\F\cdot\dr,\ \ \F=(2xy,\ x^2+3y^2)", r"C:\ \text{zigzag }(0,0)\to(1,1)\to(1,0)\to(2,1)"],
         pic=pic_zigzag,
         what=r"along a path $\Rightarrow$ curl world", closed=r"NO, an open path",
         cheaper=r"$(\curl\F)\cdot\khat=2x-2x=0$, no holes: $f=x^2y+y^3$",
         s1="What? Along a path. Closed? No, it is open, so no climbing.",
         s2="Cheaper? The curl is zero and there are no holes, so find the potential f = x²y + y³.",
         tool="potential (gradient theorem)", col=GRAD, ans=r"f(2,1)-f(0,0)=5", a="Answer: f at the end minus f at the start, 4 + 1 - 0 = 5. The zigzag never mattered."),
]


class S08_Drill(LessonScene):
    CHAPTER = (8, "Decision drill")

    def construct(self):
        self.chapter(8, "Decision drill", "What?  Closed?  Cheaper?")
        self.say("Five problems. For each one, pause the video when the timer starts and decide which tool you would use.")
        for i, d in enumerate(DRILLS):
            self.drill(i, d)
        self.say("If you answered all five in under a minute each, you are ready for this part of the final.")
        self.end_scene()

    def drill(self, i, d):
        head = T(f"Problem {i + 1} / 5", size=26, color=SOFT).move_to([-5.6, 2.95, 0])
        p1 = M(d["prob"][0], size=36)
        p2 = M(d["prob"][1], size=30, color=SOFT)
        pg = VGroup(p1, p2).arrange(DOWN, buff=0.2, aligned_edge=LEFT).move_to([-1.3, 2.05, 0])
        pg.set_x(-6.4, direction=LEFT)
        pic = d["pic"]()
        pic.move_to([4.9, 1.75, 0])
        if pic.height > 2.2:
            pic.scale_to_fit_height(2.2)
        self.play(FadeIn(head), Write(pg), FadeIn(pic), run_time=1.5)
        # countdown
        k = ValueTracker(5.0)
        ring_bg = Circle(radius=0.55, color=GREY_D, stroke_width=6).move_to([0, -0.9, 0])
        ring = always_redraw(lambda: Arc(radius=0.55, start_angle=PI / 2, angle=TAU * k.get_value() / 5, color=ANSWER,
                                         stroke_width=6).move_arc_center_to([0, -0.9, 0]))
        num = always_redraw(lambda: T(str(int(np.ceil(k.get_value() - 1e-6))), size=40, weight=BOLD)
                            .move_to([0, -0.9, 0]))
        lab = T("pause and decide", size=24, color=ANSWER).move_to([0, 0.0, 0])
        self.say("Pause and decide: What? Closed? Cheaper? Which tool?", wait=0)
        self.play(FadeIn(ring_bg), FadeIn(ring), FadeIn(num), FadeIn(lab), run_time=0.5)
        self.play(k.animate.set_value(0.0), run_time=5, rate_func=linear)
        ring.clear_updaters()
        num.clear_updaters()
        self.play(FadeOut(VGroup(ring_bg, ring, num, lab)), run_time=0.4)
        self.catch_up()
        rows = VGroup()
        for key, name in (("what", "What?"), ("closed", "Closed?"), ("cheaper", "Cheaper?")):
            rows.add(VGroup(T(name, size=26, color=ANSWER, weight=BOLD), TX(d[key], size=32)).arrange(RIGHT, buff=0.3))
        for r in rows:
            r[1].set_x(-3.6, direction=LEFT)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.25).move_to([-1.6, -0.35, 0])
        for r in rows:
            r[0].set_x(-6.3, direction=LEFT)
            r[1].set_x(-3.9, direction=LEFT)
        tool = VGroup(T("Tool:", size=28, weight=BOLD), T(d["tool"], size=30, weight=BOLD, color=d["col"]))
        tool.arrange(RIGHT, buff=0.25)
        ans = M(r"\text{answer: }" + d["ans"], size=34)
        tg = VGroup(tool, ans).arrange(RIGHT, buff=0.8).move_to([0, -2.2, 0])
        tb = SurroundingRectangle(tool, color=d["col"], buff=0.15, corner_radius=0.1)
        self.say(d["s1"], wait=0)
        self.play(FadeIn(rows[0], shift=0.1 * RIGHT))
        self.play(FadeIn(rows[1], shift=0.1 * RIGHT))
        self.catch_up()
        self.say(d["s2"], wait=0)
        self.play(FadeIn(rows[2], shift=0.1 * RIGHT))
        self.catch_up()
        self.say("Tool: " + d["tool"] + ".", wait=0)
        self.play(FadeIn(tool), Create(tb))
        self.catch_up()
        self.say(d["a"], wait=0)
        self.play(Write(ans))
        self.catch_up()
        self.clear_stage()
