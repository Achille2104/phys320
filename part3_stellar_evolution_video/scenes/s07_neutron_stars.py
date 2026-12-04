from common import *


class S07_NeutronStars(LessonScene):
    def construct(self):
        self.section("4.3", "Neutron stars", "lectures Oct. 22, 27 · Maoz §4.3")

        # same physics, m_e -> m_n
        e1 = M(r"P_{\rm deg}\propto\frac{\hbar^2}{m}\,n^{5/3}\quad\Rightarrow\quad R\propto\frac{1}{m}\,M^{-1/3}", size=40)
        e2 = M(r"R_{\rm NS}\sim R_{\rm WD}\,\frac{m_e}{m_n}\approx\frac{6000\ {\rm km}}{1840}\approx3\ {\rm km}"
               r"\;\;\to\;\;\sim10\ {\rm km}", size=38, color=KEY)
        VGroup(e1, e2).arrange(DOWN, buff=0.5).move_to(UP * 1.8)
        self.play(Write(e1))
        self.say("A neutron star is held up by the same physics as a white dwarf — degeneracy pressure — but of NEUTRONS. "
                 "The degenerate pressure scales as 1/m (eq. 3), so at a given mass the radius scales as 1/m.")
        self.play(Write(e2))
        self.say("Swap m_e for m_n (1840× heavier): the radius drops by ~2000, from Earth-size to a few km. Detailed models "
                 "(with nuclear forces) give R ≈ 10–12 km.")
        wd = Circle(radius=1.6, fill_color="#eef3ff", fill_opacity=1, stroke_width=0).move_to([-3.3, -1.0, 0])
        wl = T("white dwarf\n~6000 km", size=20, line_spacing=0.8).next_to(wd, LEFT, buff=0.25)
        self.play(FadeIn(wd), FadeIn(wl))
        ns_pt = Dot([-3.3, -1.0, 0], radius=0.012, color="#9fd3ff")
        self.play(Transform(wd, ns_pt), run_time=2)
        zoom = Circle(radius=0.25, color=ACCENT).move_to([-3.3, -1.0, 0])
        self.play(Create(zoom))
        box = Square(side_length=2.6, color=ACCENT).move_to([0.9, -1.0, 0])
        ln1 = Line(zoom.get_top(), box.get_corner(UL), color=ACCENT, stroke_width=1)
        ln2 = Line(zoom.get_bottom(), box.get_corner(DL), color=ACCENT, stroke_width=1)
        ns = glow_star(0.55, "#cfe0ff", glow=1.5).move_to(box)
        nl = T("neutron star, ~10–12 km:\nroughly the size of a city\n(like the island of Montreal)", size=19,
               line_spacing=0.8).next_to(box, RIGHT, buff=0.25)
        self.play(Create(box), Create(ln1), Create(ln2), FadeIn(ns), FadeIn(nl))
        self.say("Visualise it: a white dwarf the size of Earth, crushed to a ball the size of a city. "
                 "1.4 M☉ in a sphere you could drive around in an hour.")
        self.clear_stage()

        facts = VGroup(
            VGroup(T("density", size=24, color=ACCENT), T("nuclear: 10¹⁴ – 10¹⁵ g cm⁻³", size=24),
                   T("one sugar cube ≈ 10⁸–10⁹ tonnes ≈ the mass of all 8 billion humans", size=20, color=SOFT)),
            VGroup(T("maximum mass", size=24, color=ACCENT), T("~2 – 3 M☉", size=24),
                   T("uncertain: the nuclear equation of state is not well known", size=20, color=SOFT)),
        )
        for f in facts:
            f.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        facts.arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(UP * 1.2)
        self.play(FadeIn(facts[0], lag_ratio=0.3))
        self.play(FadeIn(facts[1], lag_ratio=0.3))
        self.say("The density is that of an atomic nucleus. And like white dwarfs, neutron stars have a maximum mass — "
                 "~2–3 M☉ — but its exact value depends on poorly known nuclear physics. Above it: a black hole (Section 6).")
        self.clear_stage()

        # conservation laws during collapse
        h = T("Collapse conserves angular momentum and magnetic flux", size=28, weight=BOLD).to_edge(UP, buff=0.7)
        self.play(FadeIn(h))
        cen = np.array([-3.2, -0.3, 0])
        R = ValueTracker(2.0)
        R0 = 2.0
        ang = ValueTracker(0.0)

        def star():
            r = R.get_value()
            body = Circle(radius=r, fill_color="#3a4f7a", fill_opacity=0.9, stroke_color="#9fd3ff", stroke_width=2).move_to(cen)
            spoke = Line(cen, cen + r * np.array([np.cos(ang.get_value()), np.sin(ang.get_value()), 0]),
                         color=ACCENT, stroke_width=4)
            tipd = Dot(spoke.get_end(), color=ACCENT, radius=0.06)
            # 7 field lines threading the star: their number (the flux) is fixed, so they crowd together
            lines = VGroup()
            for k in np.linspace(-0.75, 0.75, 7):
                x = cen[0] + k * r
                lines.add(Line([x, cen[1] - 2.2, 0], [x, cen[1] + 2.4, 0], color="#80deea", stroke_width=1.5,
                               stroke_opacity=0.8))
            return VGroup(lines, body, spoke, tipd)

        s = always_redraw(star)

        def spin(m, dt):
            ang.increment_value(dt * min(1.0 * (R0 / R.get_value()) ** 2, 16))  # capped to avoid strobing

        driver = Mobject()
        driver.add_updater(spin)
        self.add(driver, s)
        eqs = VGroup(M(r"L=I\omega\propto MR^2\omega=\text{const}\;\Rightarrow\;\omega\propto R^{-2}", size=34),
                     M(r"\Phi=B\,\pi R^2=\text{const}\;\Rightarrow\;B\propto R^{-2}", size=34)).arrange(DOWN, buff=0.35)
        eqs.move_to([3.2, 1.3, 0])
        self.play(Write(eqs[0]))
        self.play(Write(eqs[1]))
        ro = always_redraw(lambda: VGroup(
            T(f"R shrinks ×{R0 / R.get_value():.1f}", size=24),
            T(f"ω and B grow ×{(R0 / R.get_value()) ** 2:.0f}", size=24, color=ACCENT)).arrange(DOWN, buff=0.15).move_to([3.2, -0.6, 0]))
        self.add(ro)
        self.say("The collapsing core keeps its angular momentum (ω ∝ R⁻², the spinning figure-skater) and its magnetic "
                 "flux (field lines are frozen into the plasma, so B ∝ R⁻²). Shrink it ×10 →", wait=0)
        self.play(R.animate.set_value(0.2), run_time=6)
        self.catch_up()
        real = T("for real: R from ~10⁴ km → 10 km = ×1000 → ×10⁶ in spin and field!", size=22, color=KEY).move_to([1.5, -1.9, 0])
        self.play(FadeIn(real))
        self.say("... and ω, B grow ×100. A real core shrinks ~1000×, so spin and field grow by ~a million: neutron stars "
                 "are born spinning fast with HUGE magnetic fields. That's exactly what we see as pulsars.")
        driver.clear_updaters()
        self.remove(driver)
        self.end_scene()
