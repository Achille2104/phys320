from common import *

CEN = np.array([-3.6, 0.05, 0])


class S03_LowMass(LessonScene):
    def make_env(self, r, Teff):
        return glow_star(r, temp_color(Teff), glow=1.25, layers=5).move_to(CEN)

    def construct(self):
        self.section(2, "Post-main-sequence evolution", "lectures Oct. 15, 20, 22 · Maoz §4.1")
        sub = T("2.1  Low- and intermediate-mass stars  (M ≲ 8 M☉)", size=32, weight=BOLD).move_to(UP * 0.3)
        self.play(FadeIn(sub))
        self.wait(1.5)
        self.play(FadeOut(sub))

        # ---------------- set up: star cross-section + HR diagram ----------
        hr = HRDiagram(logT_range=(3.4, 5.2), logL_range=(-3, 4.5), width=5.6, height=4.5,
                       T_ticks=(100000, 30000, 10000, 3000), L_ticks=[-2, 0, 2, 4], label_size=18)
        hr.move_to([3.4, 0.35, 0])
        env = self.make_env(1.0, 5800)
        core = Circle(radius=0.32, stroke_width=0, fill_color=EL["H"], fill_opacity=1).move_to(CEN)
        core_lab = T("core: H → He", size=20).next_to(env, DOWN, buff=0.35)
        star_title = T("inside the star (1 M☉)", size=20, color=SOFT).move_to(CEN + UP * 2.9)
        hr_title = T("its track on the HR diagram", size=20, color=SOFT).next_to(hr, UP, buff=0.12)
        dot = Dot(hr.p(3.762, 0.0), radius=0.08, color=ACCENT).set_z_index(5)
        trace = TracedPath(dot.get_center, stroke_color=ACCENT, stroke_width=3)
        self.play(FadeIn(env), FadeIn(core), FadeIn(core_lab), FadeIn(star_title))
        self.play(FadeIn(hr), FadeIn(hr_title), FadeIn(dot))
        self.add(trace)
        ms_tag = T("MS", size=18, color=SOFT).next_to(dot, DOWN, buff=0.1)
        self.play(FadeIn(ms_tag))
        self.say("Follow a Sun-like star. Left: a cut through the star. Right: its position on the HR "
                 "diagram. On the main sequence, hydrogen burns to helium in the core (blue).")

        def move_dot(pts, rt):
            path = VMobject().set_points_smoothly([dot.get_center()] + [hr.p(*q) for q in pts])
            return MoveAlongPath(dot, path, run_time=rt, rate_func=smooth)

        def step_title(txt):
            t = T(txt, size=26, weight=BOLD, color=ACCENT).move_to([-3.4, 3.15, 0])
            return t

        # ---------------- 1. core H exhaustion -----------------------------
        st = step_title("① Core hydrogen exhaustion")
        self.play(FadeIn(st), FadeOut(star_title), FadeOut(hr_title))
        he_core = core.copy().set_fill(EL["He"])
        self.play(Transform(core, he_core), move_dot([(3.755, 0.25)], 3), run_time=3)
        new_lab = T("inert He core (≈10% of the H burnt)", size=20).move_to(core_lab)
        self.play(Transform(core_lab, new_lab))
        self.say("Once ~10% of the star's hydrogen has been burnt, the core is nearly pure helium. Fusion "
                 "stops there, so the core loses its pressure support...")
        arrows = VGroup(*[Arrow(CEN + 0.75 * np.array([np.cos(a), np.sin(a), 0]),
                                CEN + 0.38 * np.array([np.cos(a), np.sin(a), 0]), buff=0,
                                color=WHITE, stroke_width=3, max_tip_length_to_length_ratio=0.35)
                          for a in np.linspace(0, 2 * PI, 8, endpoint=False)])
        self.play(FadeIn(arrows))
        self.play(core.animate.scale(0.65).set_fill(interpolate_color(ManimColor(EL["He"]), WHITE, 0.4)),
                  arrows.animate.scale(0.7, about_point=CEN), run_time=1.5)
        vir = VGroup(T("virial theorem:", size=20, color=SOFT),
                     M(r"E_{\rm tot}=\tfrac12 U", size=32),
                     T("contract → U more negative →\nK = −U/2 grows → core HEATS", size=18,
                       line_spacing=0.8)).arrange(DOWN, buff=0.12).move_to([-0.6, 2.2, 0])
        vir_bg = panel(vir)
        self.play(FadeIn(vir_bg), FadeIn(vir))
        self.say("... and contracts. By the virial theorem a self-gravitating gas that contracts gets HOTTER: "
                 "half the gravitational energy released goes into heating it. The core contracts and heats.",
                 extra=1)
        self.play(FadeOut(arrows), FadeOut(vir), FadeOut(vir_bg))

        # ---------------- 2. shell burning: red giant ----------------------
        self.play(FadeOut(st))
        st = step_title("② Shell burning → red giant")
        self.play(FadeIn(st), FadeOut(ms_tag))
        rc = core.width / 2
        shell = Annulus(inner_radius=rc, outer_radius=rc + 0.08, fill_color=ORANGE, fill_opacity=1,
                        stroke_width=0).move_to(CEN)
        shell_glow = Annulus(inner_radius=rc, outer_radius=rc + 0.22, fill_color=ORANGE, fill_opacity=0.35,
                             stroke_width=0).move_to(CEN)
        self.play(FadeIn(shell), FadeIn(shell_glow))
        sh_lab = T("H-burning shell", size=20, color=ORANGE).next_to(core_lab, DOWN, buff=0.1)
        self.play(FadeIn(sh_lab))
        self.say("Hydrogen keeps burning in a SHELL around the inert He core. The shell is hotter and denser "
                 "than the old core was, so it burns faster: the luminosity rises.")
        big_env = self.make_env(2.25, 3700)
        self.play(Transform(env, big_env),
                  Transform(core_lab, T("inert He core", size=20, color=BLACK).move_to(CEN + DOWN * 0.75)),
                  Transform(sh_lab, T("H-burning shell", size=18, color="#7a2e00").move_to(CEN + DOWN * 1.05)),
                  move_dot([(3.70, 0.42), (3.665, 0.6), (3.62, 1.5), (3.56, 2.6), (3.53, 3.35)], 5), run_time=5)
        rgb_tag = T("red giant\nbranch", size=17, color=SOFT, line_spacing=0.8).next_to(hr.p(3.57, 2.3), RIGHT, buff=0.15)
        self.play(FadeIn(rgb_tag))
        note = T("(not to scale: R grows ~100×)", size=16, color=SOFT).move_to(CEN + UP * 2.7)
        self.play(FadeIn(note))
        self.say("The envelope absorbs this energy and expands enormously. The star climbs the red giant "
                 "branch: huge radius, cool surface (red), very high luminosity.")

        # ---------------- 3. helium ignition -------------------------------
        self.play(FadeOut(st))
        st = step_title("③ Helium ignition")
        self.play(FadeIn(st))
        cond = VGroup(M(r"T\gtrsim 10^{8}\ {\rm K}", size=34), M(r"\rho\sim10^{4}\ {\rm g\,cm^{-3}}", size=34)
                      ).arrange(DOWN, buff=0.15).move_to([-0.35, 2.05, 0])
        cbg = panel(cond)
        self.play(FadeIn(cbg), FadeIn(cond))
        self.say("The He core keeps contracting and heating until T ≳ 10⁸ K and ρ ~ 10⁴ g cm⁻³. Why so hot? "
                 "Helium nuclei carry charge +2, so the Coulomb barrier is much higher than for H fusion (~10⁷ K).")
        stage = VGroup(env, core, shell, shell_glow, core_lab, sh_lab, note, hr, dot,
                       trace, rgb_tag, cond, cbg)
        self.play(FadeOut(stage))

        # triple alpha cartoon
        eq1 = M(r"3\,{}^4{\rm He}\;\longrightarrow\;{}^{12}{\rm C}+\gamma\qquad(7.275\ {\rm MeV})", size=44,
                color=KEY).move_to(UP * 2.1)
        self.play(Write(eq1))
        kb1 = key_box(eq1)
        self.play(Create(kb1))
        he = [nucleus(2, 2, r=0.13, seed=i) for i in range(4)]
        he[0].move_to([-5.6, 0.9, 0])
        he[1].move_to([-5.6, -0.9, 0])
        he[2].move_to([-3.4, 1.5, 0])
        labs = VGroup(*[nuc_label("He", 4, size=28).next_to(h, LEFT, buff=0.12) for h in he[:2]])
        self.play(FadeIn(he[0]), FadeIn(he[1]), FadeIn(labs))
        self.play(he[0].animate.move_to([-3.5, 0.13, 0]), he[1].animate.move_to([-3.5, -0.13, 0]),
                  FadeOut(labs), run_time=1.2)
        be = nucleus(4, 4, r=0.13, seed=11).move_to([-3.5, 0, 0])
        self.remove(he[0], he[1])
        self.add(be)
        be_lab = VGroup(nuc_label("Be", 8, size=28), T("unstable! lives ~10⁻¹⁶ s", size=18, color=KEY)
                        ).arrange(DOWN, buff=0.08).next_to(be, DOWN, buff=0.25)
        self.play(FadeIn(be_lab), Wiggle(be, scale_value=1.15, rotation_angle=0.05 * TAU, n_wiggles=8), run_time=1.6)
        self.say("Two alphas (⁴He nuclei) fuse into ⁸Be — which is unstable and falls apart almost "
                 "immediately. Only at very high density can a THIRD alpha hit it before it decays...", wait=0)
        self.play(FadeIn(he[2]))
        self.play(he[2].animate.move_to(be.get_center() + UP * 0.25), run_time=1.0)
        c12 = nucleus(6, 6, r=0.13, seed=12).move_to([-3.5, 0, 0])
        self.remove(he[2], be)
        self.add(c12)
        g1 = photon_wave([-3.2, 0.3, 0], [-1.5, 1.2, 0])
        self.play(Flash(c12, color=PHOTON, line_length=0.3, flash_radius=0.6), Create(g1),
                  Transform(be_lab, VGroup(nuc_label("C", 12, size=30)).next_to(c12, DOWN, buff=0.25)))
        self.catch_up()
        self.say("... forming carbon-12 and releasing 7.275 MeV as a gamma ray. Three alphas → one carbon: "
                 "the triple-alpha reaction (eq. 2).")
        eq2 = M(r"{}^4{\rm He}+{}^{12}{\rm C}\;\longrightarrow\;{}^{16}{\rm O}+\gamma", size=40).next_to(eq1, DOWN, buff=0.35)
        self.play(Write(eq2))
        he[3].move_to([0.5, 1.5, 0])
        c12b = VGroup(c12, be_lab)
        self.play(c12b.animate.move_to([0.6, -0.15, 0]), FadeOut(g1), FadeIn(he[3]))
        self.play(he[3].animate.move_to(c12.get_center() + UP * 0.33), run_time=1)
        o16 = nucleus(8, 8, r=0.13, seed=13).move_to(c12.get_center())
        self.remove(he[3])
        g2 = photon_wave(o16.get_center() + RIGHT * 0.4, o16.get_center() + RIGHT * 2.2 + UP * 0.6)
        self.play(Transform(c12, o16), Transform(be_lab, nuc_label("O", 16, size=30).next_to(o16, DOWN, buff=0.25)),
                  Create(g2))
        self.say("Some carbon captures one more alpha and becomes oxygen-16. So helium burning leaves a "
                 "carbon–oxygen (C/O) core.")
        self.play(FadeOut(VGroup(c12, be_lab, g2, eq1, eq2, kb1)))

        # helium flash
        fl = VGroup(T("Stars ≲ 2 M☉: the HELIUM FLASH", size=30, weight=BOLD, color=ACCENT),
                    T("the core is DEGENERATE (see Section 3): its pressure does not depend on T", size=22),
                    T("ignite → heats → no expansion → no cooling → burns faster → heats more ...", size=22),
                    T("→ thermonuclear runaway: explosive ignition", size=22, color=KEY)
                    ).arrange(DOWN, buff=0.25).move_to(UP * 0.6)
        self.play(FadeIn(fl[0]))
        self.play(FadeIn(fl[1:], lag_ratio=0.6), run_time=2.5)
        self.say("In stars below ~2 M☉ the He core is degenerate. Normally a hotter gas expands and cools "
                 "(a thermostat). A degenerate gas doesn't expand when heated, so ignition runs away: the helium flash.",
                 extra=1)
        self.play(FadeOut(fl))
        self.play(FadeIn(stage))
        self.play(FadeOut(cond), FadeOut(cbg))
        flash = Circle(radius=0.15, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(CEN)
        self.play(flash.animate.scale(8).set_opacity(0), run_time=0.8)
        self.remove(flash)
        # horizontal branch: core He burning + H shell, envelope shrinks a bit
        self.play(FadeOut(st))
        st = step_title("③ ... then the horizontal branch")
        self.play(FadeIn(st))
        hb_env = self.make_env(1.45, 5000)
        core_burn = Circle(radius=rc, fill_color=EL["He"], fill_opacity=1, stroke_width=0).move_to(CEN)
        hb_lab = T("core: He → C, O   ·   shell: H → He", size=20).move_to(CEN + DOWN * 1.85)
        self.play(Transform(env, hb_env), Transform(core, core_burn), FadeOut(core_lab), FadeOut(sh_lab),
                  FadeIn(hb_lab), move_dot([(3.62, 2.4), (3.70, 1.7)], 2.5), run_time=2.5)
        hb_tag = T("horizontal\nbranch", size=17, color=SOFT, line_spacing=0.8).next_to(dot, DOWN, buff=0.12)
        self.play(FadeIn(hb_tag))
        self.say("Now the star sits on the horizontal branch: helium burns in the core, hydrogen in a shell "
                 "around it. It's smaller and hotter than at the red-giant tip.")

        # ---------------- 4. AGB and planetary nebula ----------------------
        self.play(FadeOut(st))
        st = step_title("④ AGB and planetary nebula")
        self.play(FadeIn(st))
        co_core = Circle(radius=rc * 0.9, fill_color=EL["C"], fill_opacity=1, stroke_width=0).move_to(CEN)
        he_shell = Annulus(inner_radius=rc * 0.9, outer_radius=rc + 0.06, fill_color=EL["He"], fill_opacity=1,
                           stroke_width=0).move_to(CEN)
        h_shell = Annulus(inner_radius=rc + 0.1, outer_radius=rc + 0.16, fill_color=ORANGE, fill_opacity=1,
                          stroke_width=0).move_to(CEN)
        agb_env = self.make_env(2.45, 3300)
        agb_lab = T("C/O core · He shell · H shell", size=20).move_to(CEN + DOWN * 1.3)
        agb_lab = VGroup(BackgroundRectangle(agb_lab, color=BG, fill_opacity=0.7, buff=0.08), agb_lab)
        self.play(Transform(env, agb_env), Transform(core, co_core), FadeIn(he_shell), Transform(shell, h_shell),
                  FadeOut(shell_glow), FadeOut(hb_lab), FadeIn(agb_lab),
                  move_dot([(3.66, 2.0), (3.58, 2.8), (3.50, 3.6)], 4), run_time=4)
        agb_tag = T("AGB", size=17, color=SOFT).next_to(hr.p(3.50, 3.6), RIGHT, buff=0.15)
        self.play(FadeIn(agb_tag))
        self.say("Helium runs out in the core, leaving a C/O core. Now He AND H burn in two shells: the "
                 "asymptotic giant branch (AGB). The star swells again and drives very strong winds.")
        # planetary nebula
        rings = VGroup(Circle(radius=2.3, stroke_color="#ff6fb5", stroke_width=8, stroke_opacity=0.8).move_to(CEN),
                       Circle(radius=1.9, stroke_color="#3ddbd9", stroke_width=10, stroke_opacity=0.7).move_to(CEN),
                       Circle(radius=1.9, fill_color="#3ddbd9", fill_opacity=0.12, stroke_width=0).move_to(CEN))
        wd = icon_wd(0.12).move_to(CEN)
        self.play(FadeOut(env), FadeIn(rings), FadeOut(shell), FadeOut(he_shell), FadeOut(agb_lab),
                  Transform(core, wd), run_time=2)
        self.play(rings.animate.scale(1.15).set_opacity(0.6),
                  move_dot([(3.9, 3.65), (4.5, 3.6), (5.0, 3.3)], 3), run_time=3)
        pn_lab = T("planetary nebula", size=22, color="#ff9fd0").move_to(CEN + DOWN * 1.3)
        pn_txt = T("shells enriched in C, N, O, Ne\nionized by the hot exposed core\nglowing in emission lines",
                   size=17, color=SOFT, line_spacing=0.8).move_to(CEN + UP * 2.2 + RIGHT * 2.3)
        self.play(FadeIn(pn_lab), FadeIn(pn_txt))
        self.say("The winds expel the whole envelope as a planetary nebula: quasi-spherical shells enriched in "
                 "C, N, O and Ne, ionized by the hot exposed core and glowing in emission lines.")
        wd_lab = T("white dwarf", size=22, weight=BOLD).next_to(core, DOWN, buff=0.25)
        self.play(rings.animate.scale(1.3).set_opacity(0), FadeIn(wd_lab), FadeOut(pn_txt), FadeOut(pn_lab),
                  move_dot([(5.05, 2.0), (4.9, 0.5), (4.6, -1.2), (4.3, -2.5)], 4), run_time=4)
        wd_tag = T("white-dwarf\ncooling", size=17, color=SOFT, line_spacing=0.8).next_to(hr.p(4.55, -1.4), LEFT, buff=0.15)
        self.play(FadeIn(wd_tag))
        self.say("What remains is the bare C/O core: a white dwarf. It no longer burns anything; it just cools, "
                 "sliding down to ever lower luminosity on the HR diagram.")
        self.clear_stage()

        # summary chain
        chain_names = ["main\nsequence", "red giant", "He flash\n(≲2 M☉)", "horizontal\nbranch", "AGB",
                       "planetary nebula\n+ white dwarf"]
        boxes = VGroup()
        for n in chain_names:
            t = T(n, size=20, line_spacing=0.8)
            b = SurroundingRectangle(t, buff=0.18, corner_radius=0.1, color=GREY_B)
            boxes.add(VGroup(b, t))
        boxes.arrange(RIGHT, buff=0.45).scale_to_fit_width(13).move_to(UP * 0.5)
        arrs = VGroup(*[Arrow(boxes[i].get_right(), boxes[i + 1].get_left(), buff=0.05, stroke_width=3,
                              max_tip_length_to_length_ratio=0.3) for i in range(len(boxes) - 1)])
        self.play(LaggedStart(*[FadeIn(b) for b in boxes], lag_ratio=0.25), Create(arrs), run_time=2.5)
        self.say("Summary for M ≲ 8 M☉: core H exhaustion → shell burning (red giant) → He ignition (flash if "
                 "≲2 M☉) → horizontal branch → AGB → planetary nebula, leaving a white dwarf.")
        self.end_scene()
