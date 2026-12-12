from common import *
from scipy.optimize import brentq
from cmb_data import spectra, sky_maps, PATCH_W, PATCH_H

# ---- physics used in this section (cgs) --------------------------------------------------------------
ME_G = 9.109e-28
EV = 1.602e-12
CHI_H = 13.6 * EV                       # hydrogen ionisation energy
A_RAD = 7.566e-15                       # radiation constant a (erg cm^-3 K^-4)
T0_CMB = 2.725
RHO_C0 = 3 * H0_S ** 2 / (8 * np.pi * G_CGS)               # 9.47e-30 g cm^-3
NB0 = OM_B * RHO_C0 / MP_G                                  # baryons per cm^3 today
ZETA3 = 1.2020569
N_GAMMA0 = 16 * np.pi * ZETA3 * (KB_CGS * T0_CMB / (H_CGS * C_CGS)) ** 3     # 411 photons per cm^3
ETA_INV = N_GAMMA0 / NB0                                   # photons per baryon (1.6e9)


def saha_xe(T):
    """Ionised fraction of hydrogen from the Saha equation (pure H, equilibrium)."""
    n = NB0 * (T / T0_CMB) ** 3
    S = (2 * np.pi * ME_G * KB_CGS * T / H_CGS ** 2) ** 1.5 * np.exp(-CHI_H / (KB_CGS * T)) / n
    return (-S + np.sqrt(S * S + 4 * S)) / 2


def tail_fraction(x0):
    """Fraction of blackbody photons with E > x0 kT."""
    return quad(lambda x: x * x / np.expm1(x), x0, x0 + 80)[0] / (2 * ZETA3)


T_HALF = brentq(lambda T: saha_xe(T) - 0.5, 2000, 9000)          # 3760 K
T_ONE = CHI_H / KB_CGS / brentq(lambda x: tail_fraction(x) * ETA_INV - 1, 5, 60)   # ~5850 K
T_CHI = CHI_H / KB_CGS                                              # 158,000 K
Z_DEC = 1100
AGE_DEC_YR = age_at_z(Z_DEC) * 1e9
OM_GAMMA = A_RAD * T0_CMB ** 4 / C_CGS ** 2 / RHO_C0
OM_RAD_CHECK = OM_GAMMA * (1 + 3 * 7 / 8 * (4 / 11) ** (4 / 3))     # photons + 3 neutrino species
Z_EQ_CHECK = OM_M / OM_RAD_CHECK - 1
C_H0_GLY = C_KMS / H0_KMS * MPC_CM / LY / 1e9


class S07_CMB(LessonScene):
    """Section 7: the cosmic microwave background, and Big Bang nucleosynthesis."""

    def construct(self):
        self.section(7, "The cosmic microwave background", "lecture Nov. 26 · Maoz §10.2–10.3, §10.5")
        self.plasma_and_recombination()
        self.why_so_cold()
        self.last_scattering()
        self.cooling()
        self.today()
        self.acoustic()
        self.peaks()
        self.equality()
        self.bbn()
        self.pillars()
        self.end_scene()

    # ------------------------------------------------------------------
    def plasma_and_recombination(self):
        h = T("Early on: an opaque fog of plasma", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        BX, BY, BW, BH = -3.4, 0.3, 6.0, 3.6
        x0, x1, y0, y1 = BX - BW / 2, BX + BW / 2, BY - BH / 2, BY + BH / 2
        box = Rectangle(width=BW, height=BH, stroke_color=GREY_B, stroke_width=2).move_to([BX, BY, 0])
        fog = Rectangle(width=BW, height=BH, stroke_width=0, fill_color=CMB_COL, fill_opacity=0.16).move_to([BX, BY, 0])
        rng = np.random.default_rng(11)
        NP, NG = 12, 9
        pb = np.c_[rng.uniform(x0 + 0.4, x1 - 0.4, NP), rng.uniform(y0 + 0.4, y1 - 0.4, NP)]
        eb = np.c_[rng.uniform(x0 + 0.4, x1 - 0.4, NP), rng.uniform(y0 + 0.4, y1 - 0.4, NP)]
        ph = rng.uniform(0, TAU, (NP, 6))
        L, V = 0.32, 2.2                                       # photon step (mean free path on screen), speed

        def walk(seed):
            r = np.random.default_rng(seed)
            p = np.array([r.uniform(x0 + 0.3, x1 - 0.3), r.uniform(y0 + 0.3, y1 - 0.3)])
            pts = [p.copy()]
            for _ in range(900):
                th = r.uniform(0, TAU)
                q = p + L * np.array([np.cos(th), np.sin(th)])
                if not (x0 + 0.05 < q[0] < x1 - 0.05 and y0 + 0.05 < q[1] < y1 - 0.05):
                    q = p - L * np.array([np.cos(th), np.sin(th)])
                p = q
                pts.append(p.copy())
            return np.array(pts)

        walks = [walk(100 + i) for i in range(NG)]
        clock = ValueTracker(0.0)
        temp = ValueTracker(9000.0)
        T_DEC = 3000.0
        dec = {"c": None}                                      # clock value at decoupling, set when T crosses 3000 K

        def photon_pos(i, c):
            w = walks[i]
            cd = dec["c"]
            s = V * (c if cd is None else min(c, cd))
            k = min(int(s / L), len(w) - 2)
            f = s / L - k
            p = w[k] + f * (w[k + 1] - w[k])
            if cd is not None and c > cd:
                d = (w[k + 1] - w[k]) / L
                p = p + d * V * (c - cd)
                p = np.array([x0 + (p[0] - x0) % BW, y0 + (p[1] - y0) % BH])     # homogeneous: what leaves, re-enters
            return p

        def inside(p):
            return x0 < p[0] < x1 and y0 < p[1] < y1

        def particles():
            c = clock.get_value()
            Tn = temp.get_value()
            if dec["c"] is None and Tn <= T_DEC:
                dec["c"] = c
            xe = float(saha_xe(Tn))
            nbound = (1 - xe) * NP
            g = VGroup()
            for i in range(NP):
                p = pb[i] + 0.12 * np.array([np.sin(0.7 * c + ph[i, 0]), np.sin(0.6 * c + ph[i, 1])])
                e_free = eb[i] + 0.45 * np.array([np.sin(1.3 * c + ph[i, 2]), np.sin(1.1 * c + ph[i, 3])])
                e_orb = p + 0.15 * np.array([np.cos(4 * c + ph[i, 4]), np.sin(4 * c + ph[i, 4])])
                b = float(np.clip(nbound - i, 0, 1))
                b = b * b * (3 - 2 * b)
                e = (1 - b) * e_free + b * e_orb
                if b > 0.05:
                    g.add(Circle(radius=0.15, stroke_color=WHITE, stroke_width=1, stroke_opacity=0.35 * b).move_to([*p, 0]))
                g.add(Dot([*p, 0], radius=0.07, color=PROTON), Dot([*e, 0], radius=0.045, color=ELECTRON))
            for i in range(NG):
                trail = [photon_pos(i, c)]
                for j in range(1, 10):
                    q = photon_pos(i, c - 0.035 * j)
                    if np.linalg.norm(q - trail[-1]) > 0.5:
                        break
                    trail.append(q)
                if len(trail) >= 2:
                    g.add(VMobject(stroke_color=PHOTON, stroke_width=2, stroke_opacity=0.6).set_points_as_corners([[*q, 0] for q in trail]))
                q = photon_pos(i, c)
                if inside(q):
                    g.add(Dot([*q, 0], radius=0.055, color=PHOTON))
            return g

        P = always_redraw(particles)
        leg = VGroup(*[VGroup(Dot(radius=0.06, color=col), T(t, size=15, color=SOFT)).arrange(RIGHT, buff=0.1)
                       for col, t in ((PROTON, "proton"), (ELECTRON, "electron"), (PHOTON, "photon"))]
                     ).arrange(RIGHT, buff=0.4).next_to(box, DOWN, buff=0.15)
        Tlab = always_redraw(lambda: T(f"T ≈ {temp.get_value():,.0f} K", size=22, color=ACCENT).next_to(box, UP, buff=0.08).align_to(box, LEFT))
        self.add(fog, box, P, leg, Tlab)
        self.play(FadeIn(fog), Create(box), FadeIn(leg))
        bl = bullet_list(["hot and dense: hydrogen is ionized,", "free protons and free electrons", "photons scatter off free electrons",
                          "(Thomson scattering) every few steps", "mean free path ≪ size of the region:", "opaque, like the inside of a star"],
                         size=21).move_to([3.6, 0.6, 0])
        for k in (1, 3, 5):
            bl[k][0].set_opacity(0)
        self.say("Run the film backwards. Going back in time the Universe gets denser and hotter. Early on it was a "
                 "plasma: free protons and electrons, bathed in light.", wait=0)
        self.play(clock.animate.set_value(3.5), FadeIn(bl[:2]), run_time=4, rate_func=linear)
        self.catch_up()
        self.say("Light could not get far: each photon scatters off a free electron again and again (Thomson scattering), "
                 "a random walk like light inside the Sun. The Universe was opaque, a glowing fog.", wait=0)
        self.play(clock.animate.set_value(10), FadeIn(bl[2:]), run_time=7, rate_func=linear)
        self.catch_up()
        # cooling: Saha ionisation fraction
        self.play(FadeOut(bl))
        plot = Plot(x_range=(-6500, -2500), y_range=(0, 1.05), width=5.0, height=2.9,
                    xticks=[(-t, f"{t:,}") for t in (6000, 5000, 4000, 3000)], yticks=((0, "0"), (0.5, "0.5"), (1, "1")),
                    xlabel="temperature T (K)   ← hotter · cooler →", ylabel="fraction ionized", tick_size=15, label_size=16
                    ).move_to([3.75, 0.5, 0])
        Ts = np.linspace(2500, 6500, 300)
        xcur = plot.curve(-Ts, saha_xe(Ts), color=ELECTRON, stroke_width=3)
        half = VGroup(DashedLine(plot.c2p(-T_HALF, 0), plot.c2p(-T_HALF, 0.5), color=SOFT, stroke_width=1.5),
                      T(f"half neutral\n{T_HALF:,.0f} K", size=14, color=SOFT, line_spacing=0.8).next_to(plot.c2p(-T_HALF, 0.5), LEFT, buff=0.1).shift(DOWN * 0.2))
        notes_mark = VGroup(DashedLine(plot.c2p(-3000, 0), plot.c2p(-3000, 1.0), color=ACCENT, stroke_width=1.5),
                            T("notes:\n≈ 3000 K\ndecoupling", size=14, color=ACCENT, line_spacing=0.8).next_to(plot.c2p(-3000, 0.78), LEFT, buff=0.08))
        dot = always_redraw(lambda: Dot(plot.c2p(-float(np.clip(temp.get_value(), 2500, 6500)), float(saha_xe(np.clip(temp.get_value(), 2500, 6500)))),
                                        radius=0.07, color=WHITE))
        sa = note_box("Saha equation, pure hydrogen, with the notes' Ω_b and H₀", size=14, extra=True).next_to(plot, UP, buff=0.12)
        self.play(FadeIn(plot), Create(xcur), FadeIn(sa))
        self.add(dot)
        self.say("Meanwhile the Universe expands and cools, T ∝ 1/R. Watch the temperature fall. Below a few thousand "
                 "kelvin, electrons and protons combine into neutral hydrogen: recombination.", wait=0)
        self.play(temp.animate.set_value(4300), clock.animate.set_value(14), run_time=4, rate_func=linear)
        self.play(temp.animate.set_value(3400), clock.animate.set_value(19), FadeIn(half), run_time=5, rate_func=linear)
        self.catch_up()
        self.play(FadeIn(notes_mark))
        self.say("With the free electrons gone, nothing scatters the photons any more: they stream freely in straight "
                 "lines. This is decoupling. The fog clears and the Universe becomes transparent.", wait=0)
        self.play(temp.animate.set_value(2700), clock.animate.set_value(25), FadeOut(fog), run_time=6, rate_func=linear)
        self.catch_up()
        self.say("Those freed photons have been travelling ever since. They are the cosmic microwave background.", wait=0)
        self.play(clock.animate.set_value(28), run_time=3, rate_func=linear)
        self.catch_up()
        self.remove(P, Tlab, dot)
        self.clear_stage()

    # ------------------------------------------------------------------
    def why_so_cold(self):
        h = T("Why 3000 K, and not 13.6 eV ≈ 158,000 K?", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        top = M(r"\chi_{\rm H}=13.6\ \mathrm{eV}\ \Rightarrow\ \frac{\chi_{\rm H}}{k}\approx1.6\times10^5\ \mathrm{K}",
                size=34).move_to([-3.2, 2.2, 0])
        self.play(Write(top))
        self.say(f"A puzzle: hydrogen's binding energy, 13.6 eV, corresponds to kT at about {round(T_CHI, -3):,.0f} K. So why does "
                 "it only turn neutral near 3000 K, fifty times cooler?")
        # photon number spectrum on log y: dN/dE ∝ E^2/(e^{E/kT}-1), E in eV
        plot = Plot(x_range=(0, 16), y_range=(-12, 0.5), width=6.4, height=2.8,
                    xticks=[(e, f"{e}") for e in (0, 2, 4, 6, 8, 10, 12, 14, 16)], yticks=[(k, f"$10^{{{k}}}$") for k in (0, -4, -8, -12)],
                    xlabel="photon energy (eV)", ylabel="photons per eV (rel.)", tick_size=15, label_size=16).move_to([-2.4, -0.15, 0])
        Tt = ValueTracker(10000.0)
        kTev = lambda: KB_CGS * Tt.get_value() / EV

        def logn(E):
            x = E / kTev()
            peak = 1.594 ** 2 / np.expm1(1.594)
            return np.log10(max((x * x / np.expm1(max(x, 1e-6))) / peak, 1e-40))

        curve = always_redraw(lambda: plot.plot(logn, x_range=(0.02, 16), color=PHOTON, stroke_width=3))

        def tail():
            xs = np.linspace(13.6, 16, 30)
            ys = [max(logn(e), -12) for e in xs]
            pts = [plot.c2p(13.6, -12)] + [plot.c2p(x, y) for x, y in zip(xs, ys)] + [plot.c2p(16, -12)]
            return Polygon(*pts, stroke_width=0, fill_color=KEY, fill_opacity=0.55)

        tl = always_redraw(tail)
        line = DashedLine(plot.c2p(13.6, -12), plot.c2p(13.6, 0.5), color=KEY, stroke_width=2)
        ll = T("13.6 eV:\nionizing", size=15, color=KEY, line_spacing=0.8).next_to(plot.c2p(13.6, 0.5), LEFT, buff=0.08).shift(DOWN * 0.25)

        def readout():
            f = tail_fraction(CHI_H / (KB_CGS * Tt.get_value()))
            per = f * ETA_INV
            g = VGroup(T(f"T = {Tt.get_value():,.0f} K   (kT = {kTev():.2f} eV)", size=22, color=ACCENT),
                       T(f"fraction of photons above 13.6 eV: {sci(f, 1)}", size=19),
                       T(f"× {sci(ETA_INV, 1)} photons per baryon", size=19, color=SOFT),
                       T(f"= {per:.2g} ionizing photon{'' if round(per, 1) == 1 else 's'} per baryon" if per < 10 else f"= {per:.0f} ionizing photons per baryon" if per < 1000 else f"= {sci(per, 1)} ionizing photons per baryon",
                         size=21, color=KEY if per > 1 else COL_BAR))
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([3.95, 0.35, 0])

        ro = always_redraw(readout)
        self.play(FadeIn(plot), Create(curve), Create(line), FadeIn(ll))
        self.add(tl, ro)
        self.say(f"The key fact from the notes: there are about 10⁹ photons for every baryon. With the notes' "
                 f"parameters I get {sci(ETA_INV, 1)} (411 CMB photons per cm³ against 2.6 × 10⁻⁷ baryons).", extra=0.4)
        self.say("Even when the typical photon is far too weak, the red Wien tail above 13.6 eV can still hold more "
                 "than one ionizing photon per atom. Cool the Universe and watch.", wait=0)
        self.play(Tt.animate.set_value(T_ONE), run_time=6, rate_func=linear)
        self.catch_up()
        ck = note_box(f"Ionizing photons per baryon drop below 1 near {T_ONE:,.0f} K. Recombination then\n"
                      f"needs the full Saha balance: half neutral at {T_HALF:,.0f} K, almost all by ~3000 K.",
                      size=15, extra=True)
        ck.scale_to_fit_width(min(ck.width, 5.8)).move_to([4.0, -1.75, 0])
        self.play(FadeIn(ck))
        self.say("Only near 6000 K does that tail finally fall below one ionizing photon per baryon. The full "
                 "calculation (Saha) puts recombination between about 4000 and 3000 K: 10⁹ photons per baryon delay it.", extra=0.4)
        self.play(Tt.animate.set_value(3000), run_time=3, rate_func=linear)
        self.clear_stage()

    # ------------------------------------------------------------------
    def last_scattering(self):
        h = T("The last-scattering surface", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        C = np.array([-3.4, 0.05, 0])
        R = 2.0
        fogd = AnnularSector(inner_radius=R, outer_radius=R + 0.35, angle=TAU, fill_color=CMB_COL, fill_opacity=0.35, stroke_width=0).move_to(C)
        shell = Circle(radius=R, stroke_color=CMB_COL, stroke_width=6).move_to(C)
        me = VGroup(Dot(C, radius=0.08, color=WHITE), T("us", size=16).next_to(C, DOWN, buff=0.1))
        rng = np.random.default_rng(4)
        gals = VGroup(*[galaxy_dot(0.09, seed=i).move_to(C + r * np.array([np.cos(t), np.sin(t), 0]))
                        for i, (r, t) in enumerate(zip(rng.uniform(0.5, 1.8, 22), rng.uniform(0, TAU, 22)))])
        rays = VGroup(*[Arrow(C + (R - 0.02) * np.array([np.cos(t), np.sin(t), 0]), C + 0.25 * np.array([np.cos(t), np.sin(t), 0]),
                              buff=0, color=PHOTON, stroke_width=2, max_tip_length_to_length_ratio=0.06) for t in np.linspace(0, TAU, 13)[:-1]])
        self.play(FadeIn(me), FadeIn(gals))
        self.play(Create(shell), FadeIn(fogd))
        lab = T("last-scattering surface\nz ≈ 1100, T ≈ 3000 K", size=17, color=CMB_COL, line_spacing=0.85).move_to(C + np.array([0, R + 0.22, 0]))
        lab.add_background_rectangle(color=BG, opacity=0.8, buff=0.05)
        self.play(FadeIn(lab), LaggedStart(*[GrowArrow(r) for r in rays], lag_ratio=0.05), run_time=2)
        self.say("Look out in any direction and your line of sight ends at the moment the Universe became transparent. "
                 "We sit inside a sphere: the last-scattering surface.")
        self.say("It is like being inside a cloud: you see its glowing inner surface, but you cannot see into it. "
                 "Light from farther back was scattered and never reached us directly.")
        nums = VGroup(M(r"z\approx1100,\qquad T\approx3000\ \mathrm{K}", size=34),
                      M(r"t\approx380{,}000\ \mathrm{yr}\ \text{after the Big Bang}", size=34)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        nums.move_to([3.3, 1.6, 0])
        ck = check_box(f"Age at z = 1100 with the notes' parameters (H₀ = 71, Ω_m = 0.286, Ω_Λ = 0.71):\n"
                       f"{AGE_DEC_YR / 1e3:,.0f},000 yr. The notes' 380,000 yr is the standard Planck value;\n"
                       "the gap comes from H₀ and Ω_m, not from the physics.", size=14)
        ck.scale_to_fit_width(min(ck.width, 6.2)).move_to([3.4, 0.05, 0])
        ex = note_box(f"Light from it has travelled {age_at_z(0) - age_at_z(Z_DEC):.2f} Gyr. Because space kept expanding, that\n"
                      f"surface is now about {comoving_dist(Z_DEC) * C_H0_GLY:.0f} billion light-years away (notes' parameters).",
                      size=14, extra=True)
        ex.scale_to_fit_width(min(ex.width, 6.2)).move_to([3.4, -1.3, 0])
        self.play(Write(nums))
        self.play(FadeIn(ck))
        self.say(f"The notes give z ≈ 1100 and t ≈ 380,000 years. With the notes' own H₀ and Ω values I get "
                 f"{AGE_DEC_YR / 1e3:,.0f},000 years; the textbook 380,000 uses Planck's parameters.", extra=0.5)
        self.play(FadeIn(ex))
        self.say("Light from that surface has travelled for 13.4 billion years: it is the oldest light we can ever see.", extra=0.3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def cooling(self):
        h = T("Cooling: a blackbody stays a blackbody", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        s1 = M(r"u=aT^4", r"\quad\text{and}\quad", r"u\propto R^{-4}\ \ \text{(radiation, (10))}", size=34)
        s2 = M(r"\Rightarrow\ T^4\propto R^{-4}\ \Rightarrow", size=34)
        g = VGroup(s1, s2).arrange(DOWN, aligned_edge=LEFT, buff=0.6).move_to([-2.6, 2.05, 0])
        self.play(Write(s1))
        self.say("Why does it cool? Radiation's energy density is u = aT⁴ (Stefan–Boltzmann), and we found that "
                 "radiation dilutes as R⁻⁴: fewer photons per volume, each one redshifted.")
        self.play(Write(s2))
        key = M(r"T\propto\frac{1}{R}\propto(1+z)", size=46, color=KEY).next_to(g, RIGHT, buff=0.7)
        kbx = key_box(key, "KEY RESULT  (14)")
        self.play(Write(key), Create(kbx))
        alt = note_box("Same answer photon by photon: λ ∝ R (13), and Wien's law λ_max T = const, so T ∝ 1/R.", size=17, color=SOFT)
        alt.next_to(g, DOWN, buff=0.45).align_to(g, LEFT)
        self.play(FadeIn(alt))
        self.say("Key result (14): the temperature falls as 1/R, so it rises as (1 + z) looking back. Photon by photon: "
                 "every wavelength stretches by the same factor, so the whole spectrum just slides.", extra=0.3)
        self.play(FadeOut(alt))
        # live blackbody on log-log axes
        plot = Plot(x_range=(-7, -1.5), y_range=(-1, 17), width=6.4, height=2.55,
                    xticks=[(-7, "100 nm"), (-6, "1 μm"), (-5, "10 μm"), (-4, "100 μm"), (-3, "1 mm"), (-2, "1 cm")],
                    yticks=[(0, "$10^{0}$"), (5, "$10^{5}$"), (10, "$10^{10}$"), (15, "$10^{15}$")],
                    ylabel="B_λ (relative)", tick_size=15, label_size=16).move_to([-2.4, -0.35, 0])
        bands = VGroup()
        for a_, b_, col, name in ((-6.42, -6.12, None, "visible"), (-6.12, -3.0, "#7a2a2a", "infrared"), (-3.0, -1.5, "#3a5a7a", "microwave")):
            if col is None:
                strip = VGroup(*[Rectangle(width=(plot.c2p(a_ + (b_ - a_) * (k + 1) / 8, 0)[0] - plot.c2p(a_ + (b_ - a_) * k / 8, 0)[0]),
                                           height=0.1, stroke_width=0, fill_color=lam_color(380 + 370 * (k + 0.5) / 8), fill_opacity=1)
                                 .move_to([(plot.c2p(a_ + (b_ - a_) * (k + 0.5) / 8, 0)[0]), plot.c2p(0, 17)[1] + 0.12, 0]) for k in range(8)])
            else:
                strip = Rectangle(width=plot.c2p(b_, 0)[0] - plot.c2p(a_, 0)[0], height=0.1, stroke_width=0, fill_color=col, fill_opacity=1
                                  ).move_to([(plot.c2p(a_, 0)[0] + plot.c2p(b_, 0)[0]) / 2, plot.c2p(0, 17)[1] + 0.12, 0])
            bands.add(VGroup(strip, T(name, size=13, color=SOFT).next_to(strip, UP, buff=0.04)))
        bpk0 = planck_lam(2.898e-1 / T0_CMB, T0_CMB)
        lz = ValueTracker(np.log10(1101))
        Tz = lambda: T0_CMB * 10 ** lz.get_value()

        def bb(T_, color, w):
            xs = np.linspace(-7, -1.5, 260)
            ys = np.log10(np.maximum(planck_lam(10 ** xs * 100, T_) / bpk0, 1e-30))
            return plot.curve(xs, ys, color=color, stroke_width=w)

        ghost = bb(T0_CMB * 1101, GREY_B, 1.5).set_stroke(opacity=0.5)
        live = always_redraw(lambda: bb(Tz(), CMB_COL, 4))

        def ro():
            T_ = Tz()
            lp = 2.898e-3 / T_
            band = "visible" if lp < 7.5e-7 else ("infrared" if lp < 1e-3 else "microwave")
            lps = f"{lp * 1e6:.2f} μm" if lp < 1e-3 else f"{lp * 1e3:.2f} mm"
            g = VGroup(T(f"z = {10 ** lz.get_value() - 1:,.0f}", size=24, color=ACCENT),
                       T(f"T = 2.725 K × (1 + z) = {T_:,.1f} K" if T_ < 100 else f"T = 2.725 K × (1 + z) = {T_:,.0f} K", size=19),
                       T(f"peak λ_max = {lps}  ({band})", size=19, color=SOFT))
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([3.9, 0.15, 0])

        R_ = always_redraw(ro)

        def swatch():
            T_ = Tz()
            op = float(np.clip((T_ - 900) / 1500, 0, 1))
            c = Circle(radius=0.42, stroke_color=GREY_B, stroke_width=1.5, fill_color=temp_color(max(T_, 2500)), fill_opacity=op).move_to([3.0, -1.2, 0])
            t = T("glow of the whole sky" if op > 0.05 else "invisible to the eye", size=15, color=SOFT).next_to(c, RIGHT, buff=0.2)
            return VGroup(c, t)

        sw = always_redraw(swatch)
        self.play(FadeOut(s2), FadeOut(s1), VGroup(key, kbx).animate.move_to([3.9, 1.75, 0]))
        self.play(FadeIn(plot), FadeIn(bands), Create(ghost))
        self.add(live, R_, sw)
        self.say("At decoupling, z ≈ 1100, the Universe glowed at 3000 K, orange like the surface of a cool star, "
                 "peaking near 1 μm. Now let the Universe expand to today.", extra=0.3)
        self.play(lz.animate.set_value(0.0), run_time=10, rate_func=smooth)
        ck = check_box(f"Notes: T₀ = 3000 K / 1100 = {3000 / 1100:.3f} K;\nmeasured 2.725 K. Agreement.", size=16)
        ck.scale_to_fit_width(min(ck.width, 5.0)).move_to([3.9, -2.0, 0])
        self.play(FadeIn(ck))
        self.say("The curve keeps exactly its blackbody shape and slides by a factor 1100 in wavelength: T₀ = 3000/1100 "
                 "≈ 2.73 K, peaking near 1 mm, in the microwave. Hence the name.", extra=0.4)
        self.remove(live, R_, sw)
        self.clear_stage()

    # ------------------------------------------------------------------
    def today(self):
        h = T("The CMB today", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        # spectrum in frequency: I_nu in MJy/sr
        nu = np.linspace(1, 650, 400) * 1e9
        Inu = 2 * H_CGS * nu ** 3 / C_CGS ** 2 / np.expm1(H_CGS * nu / (KB_CGS * T0_CMB)) / 1e-17   # MJy/sr
        plot = Plot(x_range=(0, 650), y_range=(0, 420), width=5.4, height=2.9, xticks=(0, 200, 400, 600), yticks=(0, 100, 200, 300, 400),
                    xlabel="frequency (GHz)", ylabel="intensity (MJy/sr)", tick_size=15, label_size=16).move_to([-3.0, 0.15, 0])
        cur = plot.curve(nu / 1e9, Inu, color=CMB_COL, stroke_width=4)
        nu_pk = 58.79 * T0_CMB
        pk = VGroup(DashedLine(plot.c2p(nu_pk, 0), plot.c2p(nu_pk, Inu.max()), color=SOFT, stroke_width=1.5),
                    T(f"peak {nu_pk:.0f} GHz", size=15, color=SOFT).next_to(plot.c2p(nu_pk, Inu.max()), UR, buff=0.06))
        bbl = T("blackbody, T₀ = 2.725 K", size=18, color=CMB_COL).move_to(plot.c2p(430, 330))
        self.play(FadeIn(plot), Create(cur), run_time=2)
        self.play(FadeIn(pk), FadeIn(bbl))
        ex = note_box("COBE/FIRAS (1990) measured this spectrum: the most perfect\nblackbody known in nature; deviations below ~10⁻⁴ of the peak,\n"
                      f"so the error bars would be thinner than this line. That is\n{N_GAMMA0:.0f} CMB photons in every cubic centimetre.",
                      size=15, extra=True).move_to([3.5, 0.6, 0])
        self.play(FadeIn(ex))
        self.say("Today: a nearly perfect blackbody at T₀ = 2.725 K, peaking in the microwave. Only a hot, dense, "
                 "opaque early Universe makes a perfect blackbody: strong evidence for a hot Big Bang.", extra=0.4)
        self.clear_stage(keep=[h])
        maps = sky_maps()
        W = 7.6
        imgs = {k: ImageMobject(maps[k]).set_width(W).move_to([-1.7, 0.45, 0]) for k in ("uniform", "dipole", "aniso")}
        cap = lambda s, col=WHITE: T(s, size=20, color=col).next_to(imgs["uniform"], DOWN, buff=0.18)
        side = lambda s: note_box(s, size=16, color=SOFT).move_to([4.8, 0.45, 0])
        im = imgs["uniform"]
        c1 = cap("the whole sky: 2.725 K in every direction")
        s1 = side("isotropic to\n1 part in 100,000")
        self.play(FadeIn(im), FadeIn(c1), FadeIn(s1))
        self.say("Map the whole sky (this oval is the full celestial sphere). At first sight it is the same 2.725 K in "
                 "every direction.")
        c2 = cap("contrast × 1000:  ±3.4 mK dipole", ACCENT)
        s2 = note_box("our own motion: v/c = ΔT/T\n= 3.36 mK / 2.725 K\n→ v ≈ 370 km/s (Doppler)", size=16, extra=True).move_to([4.8, 0.45, 0])
        self.play(FadeIn(imgs["dipole"]), FadeOut(im), ReplacementTransform(c1, c2), FadeOut(s1), FadeIn(s2), run_time=1.5)
        self.say("Raise the contrast a thousand times: one half of the sky is slightly hotter. This dipole is our own "
                 "motion through the CMB, about 370 km/s, Doppler-shifting it.", extra=0.3)
        c3 = cap("dipole removed, contrast × 100,000:  ΔT/T ~ 10⁻⁵", KEY)
        s3 = side("illustrative sky drawn\nfrom the CAMB spectrum\nof the notes' model\n(not the Planck map)")
        self.play(FadeIn(imgs["aniso"]), FadeOut(imgs["dipole"]), ReplacementTransform(c2, c3), FadeOut(s2), FadeIn(s3), run_time=1.5)
        self.say("Remove it and raise the contrast a hundred times more: hot and cold spots of a few parts in 100,000. "
                 "These tiny ripples are the seeds of every galaxy, and they encode the Universe's geometry.", extra=0.4)
        self.clear_stage()

    # ------------------------------------------------------------------
    def acoustic(self):
        h = T("The ripples are sound waves", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        intro = bullet_list(["dark matter clumps pull the plasma in (gravity)", "photon pressure pushes it back out",
                             "→ the photon–baryon plasma oscillates: sound waves"], size=21).move_to([0, 2.05, 0])
        self.play(FadeIn(intro))
        self.say("The anisotropies are acoustic oscillations. Gravity of dark-matter clumps pulls the photon–baryon "
                 "plasma in; photon pressure pushes it back out. The plasma rings like a bell.", extra=0.3)
        tau = ValueTracker(0.0)
        rows = [(1, "fundamental: compressed once", COL_RAD), (2, "1st overtone: compressed, then rarefied", COL_BAR),
                (3, "2nd overtone: compressed again", COL_DE)]
        X0, X1 = -4.6, 0.8

        def row(n, y, col):
            def f():
                A = 0.32 * np.cos(n * PI * tau.get_value())
                xs = np.linspace(X0, X1, 120)
                pts = [[x, y + A * np.sin(n * PI * (x - X0) / (X1 - X0) * 1.0), 0] for x in xs]
                m = VMobject(stroke_color=col, stroke_width=4).set_points_smoothly(pts)
                bar = Rectangle(width=0.25, height=max(abs(np.cos(n * PI * tau.get_value())) * 0.7, 0.01), stroke_width=0,
                                fill_color=col, fill_opacity=0.9).move_to([6.15, y, 0])
                return VGroup(m, bar)
            return f

        ys = [0.7, -0.35, -1.4]
        R = VGroup()
        labs = VGroup()
        for (n, txt, col), y in zip(rows, ys):
            R.add(always_redraw(row(n, y, col)))
            labs.add(T(txt, size=16, color=col).move_to([1.2, y, 0], aligned_edge=LEFT))
            labs.add(Line([X0, y, 0], [X1, y, 0], color=GREY_D, stroke_width=1))
        tl = always_redraw(lambda: T(f"time: {tau.get_value():.2f} × (time of decoupling)", size=19, color=ACCENT).move_to([-1.5, 1.35, 0]))
        amp = T("amplitude\nat the end", size=14, color=SOFT, line_spacing=0.8).move_to([6.15, 1.35, 0])
        self.play(FadeOut(intro), FadeIn(labs), FadeIn(amp))
        self.add(R, tl)
        self.say("Waves of different sizes oscillate at different rates: smaller waves ring faster. Run the clock "
                 "from the Big Bang to decoupling, when the oscillation suddenly freezes.", wait=0)
        self.play(tau.animate.set_value(1.0), run_time=7, rate_func=linear)
        self.catch_up()
        self.say("At decoupling each wave is caught at one phase. The wave that just had time to compress once is at "
                 "its maximum: the first peak. Its overtones give the next peaks, like a flute's harmonics.", extra=0.3)
        nb = note_box("Waves caught halfway (at zero amplitude) give the troughs between the peaks.", size=16, color=SOFT).move_to([0, -2.05, 0])
        self.play(FadeIn(nb))
        self.wait(2.5)
        self.remove(R, tl)
        self.clear_stage()

    # ------------------------------------------------------------------
    def peaks(self):
        h = T("The CMB power spectrum: geometry and ingredients", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        d = spectra()
        ell = d["ell"]
        sel = np.r_[np.arange(2, 60, 2), np.arange(60, 1600, 6)]
        omk, dlk = d["omk"], d["dl_k"]
        omb, dlb = d["omb"], d["dl_b"]
        plot = Plot(x_range=(0, 1600), y_range=(0, 7500), width=6.6, height=2.8,
                    xticks=(0, 400, 800, 1200, 1600), yticks=[(v, f"{v // 1000}k") for v in (0, 2500, 5000, 7500)],
                    xlabel="multipole ℓ   (angular size ≈ 180° / ℓ)", ylabel="D_ℓ (μK²)", tick_size=15, label_size=16).move_to([-2.5, -0.1, 0])
        topax = VGroup(*[VGroup(Line(plot.c2p(180 / a, 7500), plot.c2p(180 / a, 7500) + 0.08 * DOWN, color=GREY_B),
                                T(f"{a:g}°", size=13, color=SOFT).next_to(plot.c2p(180 / a, 7500), UP, buff=0.05)) for a in (2, 1, 0.5, 0.25, 0.15)])
        kv = ValueTracker(0.0)            # Ω_k

        def interp(grid, arr, v):
            i = int(np.clip(np.searchsorted(grid, v) - 1, 0, len(grid) - 2))
            f = (v - grid[i]) / (grid[i + 1] - grid[i])
            return (1 - f) * arr[i] + f * arr[i + 1]

        flat = dlk[np.argmin(abs(omk))]
        ghost = plot.curve(ell[sel], flat[sel], color=GREY_B, stroke_width=1.5).set_stroke(opacity=0.45)
        live = always_redraw(lambda: plot.curve(ell[sel], interp(omk, dlk, kv.get_value())[sel], color=CMB_COL, stroke_width=4))

        def ro():
            dl = interp(omk, dlk, kv.get_value())
            lp = 50 + int(np.argmax(dl[50:700]))
            ot = 1 - kv.get_value()
            geo = "flat" if abs(ot - 1) < 0.005 else ("closed" if ot > 1 else "open")
            g = VGroup(T(f"Ω_total = {ot:.3f}  ({geo})", size=22, color=ACCENT),
                       T(f"first peak at ℓ = {lp}", size=19), T(f"angular size ≈ 180°/ℓ = {180 / lp:.2f}°", size=19, color=SOFT))
            return VGroup(g.arrange(DOWN, aligned_edge=LEFT, buff=0.12), self._geom(ot)).arrange(DOWN, buff=0.3).move_to([4.2, 0.1, 0])

        R_ = always_redraw(ro)
        self.play(FadeIn(plot), FadeIn(topax), Create(ghost))
        self.add(live, R_)
        cam = note_box("computed with CAMB for the notes' model (H₀ = 71, Ω_b = 0.046, Ω_DM = 0.24)", size=14, extra=True).next_to(plot, UP, buff=0.42).align_to(plot, LEFT)
        self.play(FadeIn(cam))
        self.say("Measure how strong the ripples are on each angular scale: the power spectrum, here computed for the "
                 "notes' model. The first peak sits at ℓ ≈ 220, spots about 1° across.", extra=0.3)
        self.say("The physical size of that first wave is known from the physics: the distance sound could travel "
                 "before decoupling. A known ruler at a known distance: its angle measures the geometry.", extra=0.3)
        self.play(kv.animate.set_value(-0.1), run_time=4)
        self.say("Closed space (Ω > 1) acts like a magnifying lens: the same ruler looks bigger, the peak moves to "
                 "lower ℓ.", wait=0)
        self.wait(2.0)
        self.catch_up()
        self.play(kv.animate.set_value(0.1), run_time=5)
        self.say("Open space (Ω < 1) shrinks it: the peak moves to higher ℓ. The measured peak sits where flat space "
                 "predicts: Ω_total = 1.", wait=0)
        self.play(kv.animate.set_value(0.0), run_time=3)
        self.catch_up()
        res = M(r"\theta_{\rm peak}\approx1^\circ\ \Rightarrow\ \Omega_{\rm tot}=1", size=36, color=ACCENT).move_to([4.2, -1.95, 0])
        self.play(Write(res))
        self.wait(1.5)
        self.remove(live, R_)
        self.play(FadeOut(res))
        # baryons: relative peak heights
        bv = ValueTracker(OM_B)
        live2 = always_redraw(lambda: plot.curve(ell[sel], interp(omb, dlb, bv.get_value())[sel], color=COL_BAR, stroke_width=4))
        ghost2 = plot.curve(ell[sel], interp(omb, dlb, OM_B)[sel], color=GREY_B, stroke_width=1.5).set_stroke(opacity=0.45)

        def ro2():
            dl = interp(omb, dlb, bv.get_value())
            p1, p2, p3 = dl[150:320].max(), dl[420:620].max(), dl[700:900].max()
            g = VGroup(T(f"Ω_b = {bv.get_value():.3f}", size=22, color=COL_BAR),
                       T(f"peak 1 / peak 2 = {p1 / p2:.2f}", size=19), T(f"peak 3 / peak 2 = {p3 / p2:.2f}", size=19, color=SOFT))
            return g.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.2, 0.6, 0])

        R2 = always_redraw(ro2)
        self.play(FadeOut(ghost), FadeIn(ghost2))
        self.add(live2, R2)
        self.say("The relative heights of the peaks weigh the ingredients. More baryons make the plasma heavier: it falls "
                 "deeper into the wells, so the compression peaks (1st, 3rd) grow relative to the 2nd.", wait=0)
        self.play(bv.animate.set_value(0.075), run_time=4)
        self.play(bv.animate.set_value(0.025), run_time=4)
        self.play(bv.animate.set_value(OM_B), run_time=2)
        self.catch_up()
        nb = note_box("Fitting all the peaks gives Ω_b ≈ 0.05 and Ω_DM ≈ 0.25:\nthe values in the table of §5.6.", size=17, color=SOFT)
        nb.scale_to_fit_width(min(nb.width, 4.4)).move_to([4.55, -0.65, 0])
        self.play(FadeIn(nb))
        self.say("Fitting the full spectrum gives Ω_b and Ω_DM: the numbers of the cosmic inventory in §5.6.", extra=0.3)
        self.remove(live2, R2)
        self.clear_stage()

    def _geom(self, ot):
        """Small diagram: observer, ruler at the last-scattering surface, light rays bent by curvature."""
        O = np.array([-1.3, 0, 0])
        E = np.array([1.3, 0, 0])
        hgt = 0.42
        k = (ot - 1) * 6.0                        # >0 closed: rays bow outwards -> larger apparent angle
        g = VGroup(Dot(O, radius=0.05, color=WHITE), Line(E + hgt * UP, E + hgt * DOWN, color=CMB_COL, stroke_width=5))
        for s in (1, -1):
            end = E + s * hgt * UP
            ctrl = (O + end) / 2 + s * np.array([0, 0.55 * k, 0])
            g.add(CubicBezier(O, O + (ctrl - O) * 0.67, end + (ctrl - end) * 0.67, end).set_stroke(PHOTON, 2))
        g.add(T("us", size=13, color=SOFT).next_to(O, DOWN, buff=0.08), T("known ruler", size=13, color=CMB_COL).next_to(E, DOWN, buff=0.5))
        return g

    # ------------------------------------------------------------------
    def equality(self):
        h = T("Matter–radiation equality: z ≈ 3400", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        eq = M(r"\rho_m\propto a^{-3},\qquad \rho_r\propto a^{-4}\ \Rightarrow\ \frac{\rho_r}{\rho_m}\propto\frac1a=1+z", size=34).move_to([-2.0, 2.1, 0])
        self.play(Write(eq))
        plot = Plot(x_range=(0, 4.3), y_range=(-5, 12), width=6.0, height=2.7,
                    xticks=[(k, f"$10^{k}$") for k in range(5)], yticks=[(k, f"$10^{{{k}}}$") for k in (-4, 0, 4, 8, 12)],
                    xlabel="1 + z  (looking back →)", ylabel="ρ / ρ_c,0", tick_size=15, label_size=16).move_to([-2.4, -0.2, 0])
        lx = np.linspace(0, 4.3, 100)
        cm = plot.curve(lx, np.log10(OM_M) + 3 * lx, color=COL_MAT)
        cr = plot.curve(lx, np.log10(OM_R) + 4 * lx, color=COL_RAD)
        xe = np.log10(OM_M / OM_R)
        mk = VGroup(DashedLine(plot.c2p(xe, -5), plot.c2p(xe, 12), color=WHITE, stroke_width=1.5),
                    T("equality\nz ≈ 3400", size=15, line_spacing=0.8).next_to(plot.c2p(xe, 12), LEFT, buff=0.08).shift(DOWN * 0.3))
        dec = VGroup(DashedLine(plot.c2p(np.log10(1101), -5), plot.c2p(np.log10(1101), 12), color=CMB_COL, stroke_width=1.5),
                     T("CMB\nz = 1100", size=15, color=CMB_COL, line_spacing=0.8).next_to(plot.c2p(np.log10(1101), -5), UL, buff=0.08).shift(UP * 0.5))
        ll = VGroup(T("matter ∝ (1+z)³", size=16, color=COL_MAT).move_to(plot.c2p(1.3, 7.5)),
                    T("radiation ∝ (1+z)⁴", size=16, color=COL_RAD).move_to(plot.c2p(3.2, 3.0)))
        self.play(FadeIn(plot), Create(cm), Create(cr), FadeIn(ll))
        self.say("Going back, radiation grows one power of (1 + z) faster than matter, because each photon also gains "
                 "energy. Today radiation is tiny, but at z ≈ 3400 the two were equal.")
        self.play(Create(mk), Create(dec))
        ck = check_box(f"From T₀ = 2.725 K alone: Ω_γ = aT₀⁴/(ρ_c c²) = {OM_GAMMA:.2e};\nadding the three neutrino species ×1.68: "
                       f"Ω_r = {OM_RAD_CHECK:.2e}\n→ 1 + z_eq = Ω_m/Ω_r = {Z_EQ_CHECK + 1:,.0f}, consistent with the notes' 3400.", size=14)
        ck.scale_to_fit_width(min(ck.width, 5.6)).move_to([3.9, 0.45, 0])
        self.play(FadeIn(ck))
        self.say(f"I can check this from the CMB temperature itself: photons plus neutrinos give Ω_r ≈ {OM_RAD_CHECK:.1e}, so "
                 f"equality at z ≈ {Z_EQ_CHECK:,.0f}. That matches the notes' 3400.", extra=0.4)
        nb = note_box(f"Equality was {age_at_z(3400) * 1e9 / 1e3:,.0f},000 yr after the Big Bang (notes' parameters). Before it,\n"
                      "radiation ruled the expansion; afterwards matter clumps could grow.\nThe CMB (z = 1100) left after equality.",
                      size=15, extra=True)
        nb.scale_to_fit_width(min(nb.width, 5.6)).move_to([3.9, -1.3, 0])
        self.play(FadeIn(nb))
        self.say("Why it matters: before equality radiation pressure stopped matter from clumping; after it, the "
                 "seeds we see in the CMB could start growing into galaxies.", extra=0.3)
        self.clear_stage()

    # ------------------------------------------------------------------
    def bbn(self):
        self.sub("7", "Big Bang nucleosynthesis")
        h = T("The first three minutes: making helium", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        intro = T("first few minutes, T ∼ 10⁹ K: protons and neutrons fuse into light nuclei", size=21, color=SOFT).move_to([0, 2.2, 0])
        self.play(FadeIn(intro))
        # 16 nucleons: 14 p, 2 n
        rng = np.random.default_rng(3)
        kinds = [1] * 14 + [0] * 2
        pos = [np.array([-5.6 + 0.62 * (i % 8), 1.1 - 0.62 * (i // 8), 0]) for i in range(16)]
        idx = list(range(16))
        rng.shuffle(idx)
        balls = VGroup()
        for k, j in zip(kinds, idx):
            balls.add(Circle(radius=0.15, stroke_width=1, stroke_color=BLACK, fill_color=PROTON if k else NEUTRON, fill_opacity=1).move_to(pos[j]))
        lab = T("14 protons, 2 neutrons:  n/p = 1/7", size=21).move_to([-3.4, -0.35, 0])
        self.play(LaggedStart(*[FadeIn(b, scale=0.5) for b in balls], lag_ratio=0.05), FadeIn(lab))
        ex = note_box("Why 1/7? Neutrons are heavier (1.29 MeV). In equilibrium n/p = e^(−Δmc²/kT); the reactions\n"
                      "freeze out at kT ≈ 0.8 MeV (n/p ≈ 1/5–1/6), then free neutrons decay (τ ≈ 880 s)\n"
                      "until fusion starts at ~3 minutes: n/p ≈ 1/7.", size=16, extra=True)
        ex.scale_to_fit_width(min(ex.width, 6.6)).move_to([3.4, 0.55, 0])
        self.play(FadeIn(ex))
        self.say("Seconds after the Big Bang, protons and neutrons were in equilibrium. Neutrons are slightly heavier, "
                 "so they end up outnumbered: by the time fusion starts, about one neutron for every seven protons.", extra=0.4)
        # fuse: pick the 2 neutrons + 2 protons
        nidx = [i for i, k in enumerate(kinds) if k == 0]
        pidx = [i for i, k in enumerate(kinds) if k == 1][:2]
        he = nucleus(2, 2, r=0.15, seed=1).move_to([-3.4, 1.0, 0]).shift(RIGHT * 2.9)
        grp = VGroup(*[balls[i] for i in nidx + pidx])
        self.play(FadeOut(ex))
        self.play(grp.animate.arrange_in_grid(2, 2, buff=0.02).move_to(he), run_time=1.5)
        self.play(FadeOut(grp), FadeIn(he))
        hel = T("⁴He", size=22, color=ACCENT).next_to(he, DOWN, buff=0.12)
        self.play(FadeIn(hel))
        self.say("Almost every neutron ends up locked in helium-4, the most tightly bound light nucleus: two protons "
                 "plus two neutrons. The leftover protons stay as hydrogen.")
        Y = M(r"Y=\frac{\text{mass in He}}{\text{total mass}}=\frac{4}{16}=\frac{2\,(n/p)}{1+n/p}=\frac{2/7}{8/7}=0.25", size=34, color=ACCENT)
        Y.move_to([0.6, -1.2, 0])
        self.play(Write(Y))
        self.say("Count the mass: 4 nucleons out of 16 are in helium, Y = 0.25. In general Y = 2(n/p)/(1 + n/p).", extra=0.3)
        self.clear_stage(keep=[h])
        # slider n/p -> Y
        plot = Plot(x_range=(0.05, 0.3), y_range=(0, 0.5), width=5.4, height=2.9, xticks=[(0.1, "1/10"), (1 / 7, "1/7"), (0.2, "1/5"), (0.25, "1/4")],
                    yticks=(0, 0.1, 0.2, 0.3, 0.4, 0.5), xlabel="neutron/proton ratio n/p", ylabel="helium mass fraction Y",
                    tick_size=15, label_size=16).move_to([-2.8, 0.1, 0])
        band = Rectangle(width=plot.c2p(0.3, 0)[0] - plot.c2p(0.05, 0)[0], height=plot.c2p(0, 0.255)[1] - plot.c2p(0, 0.235)[1], stroke_width=0,
                         fill_color=COL_BAR, fill_opacity=0.25).move_to([(plot.c2p(0.05, 0)[0] + plot.c2p(0.3, 0)[0]) / 2, plot.c2p(0, 0.245)[1], 0])
        bl = T("observed in the oldest gas:\nY ≈ 0.24–0.25", size=15, color=COL_BAR, line_spacing=0.8).next_to(band, DOWN, buff=0.06).align_to(band, RIGHT).shift(LEFT * 0.1)
        cur = plot.plot(lambda x: 2 * x / (1 + x), color=ACCENT, stroke_width=4)
        r = ValueTracker(0.1)
        dot = always_redraw(lambda: Dot(plot.c2p(r.get_value(), 2 * r.get_value() / (1 + r.get_value())), radius=0.08, color=WHITE))
        rd = always_redraw(lambda: T(f"n/p = 1/{1 / r.get_value():.1f}  →  Y = {2 * r.get_value() / (1 + r.get_value()):.3f}", size=22, color=ACCENT
                                     ).move_to([3.6, 1.3, 0]))
        self.play(FadeIn(plot), FadeIn(band), FadeIn(bl), Create(cur))
        self.add(dot, rd)
        self.play(r.animate.set_value(0.25), run_time=3)
        self.play(r.animate.set_value(1 / 7), run_time=2)
        self.say("The prediction depends only on n/p, set by well-known nuclear physics. It gives Y ≈ 0.25, exactly what "
                 "is measured in the most pristine gas: a second, independent confirmation of the hot Big Bang.", extra=0.3)
        ex2 = note_box("Why wait ~3 minutes? Deuterium (2.2 MeV binding)\nforms first, and the same 10⁹ photons per baryon\n"
                       "break it apart until kT ≈ 0.08 MeV, T ≈ 10⁹ K:\nthe Wien-tail argument again.", size=17, extra=True)
        ex2.scale_to_fit_width(min(ex2.width, 5.8)).move_to([3.6, -0.2, 0])
        self.play(FadeIn(ex2))
        p2 = T("This is why stars are born with X ≈ 0.75, Y ≈ 0.25 (Part 2).", size=19, color=WHITE).move_to([3.6, -1.6, 0])
        p2.scale_to_fit_width(min(p2.width, 5.8))
        self.play(FadeIn(p2))
        self.say("And this is why every star you met in Part 2 starts with X ≈ 0.75 and Y ≈ 0.25: the composition was set "
                 "in the first few minutes.", extra=0.4)
        self.remove(dot, rd)
        self.clear_stage()

    # ------------------------------------------------------------------
    def pillars(self):
        h = T("Three pillars of the hot Big Bang", size=28, weight=BOLD).to_edge(UP, buff=0.75)
        self.play(FadeIn(h))
        cols = [("expansion", "Hubble's law v = H₀d (§3)\nredshift 1 + z = R₀/R (§6)", GAS_COL),
                ("relic radiation", "CMB: perfect 2.725 K blackbody\nT ∝ (1 + z) (§7)", CMB_COL),
                ("light elements", "primordial helium Y ≈ 0.25\nfrom the first minutes (§7)", COL_BAR)]
        boxes = VGroup()
        for t, b, c in cols:
            g = VGroup(T(t, size=24, color=c, weight=BOLD), T(b, size=17, color=SOFT, line_spacing=0.9)).arrange(DOWN, buff=0.2)
            boxes.add(VGroup(RoundedRectangle(width=3.9, height=1.9, corner_radius=0.15, stroke_color=c, stroke_width=2), g))
        boxes.arrange(RIGHT, buff=0.3).move_to([0, 1.1, 0])
        for bx in boxes:
            bx[1].move_to(bx[0])
        self.play(LaggedStart(*[FadeIn(b, shift=0.2 * UP) for b in boxes], lag_ratio=0.3))
        # timeline on a log time axis
        ev = [(180, "nucleosynthesis\n~3 min"), (age_at_z(3400) * 1e9 * YR, f"equality\n~{age_at_z(3400) * 1e6:.0f},000 yr"),
              (380000 * YR, "CMB released\n380,000 yr"), (age_at_z(0) * 1e9 * YR, "today\n13.4 Gyr")]
        x0, x1 = -6.0, 6.0
        lt = lambda s: x0 + (np.log10(s) - 1) / (np.log10(age_at_z(0) * 1e9 * YR) - 1) * (x1 - x0)
        axis = Arrow([x0 - 0.3, -1.05, 0], [x1 + 0.5, -1.05, 0], buff=0, color=GREY_B, stroke_width=2, max_tip_length_to_length_ratio=0.02)
        tl = T("time since the Big Bang (log scale)", size=15, color=SOFT).next_to(axis, DOWN, buff=0.12).align_to(axis, LEFT)
        marks = VGroup()
        for n_, (s, txt) in enumerate(ev):
            x = lt(s)
            marks.add(Dot([x, -1.05, 0], radius=0.07, color=ACCENT),
                      T(txt, size=15, line_spacing=0.85).move_to([x, -1.65 if n_ == 1 else -0.5, 0]))
        self.play(GrowArrow(axis), FadeIn(tl))
        self.play(LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.15), run_time=2)
        self.say("Three independent pillars support the hot Big Bang: the expansion, the relic radiation, and the "
                 "primordial helium. Each one fits the same simple model of a Universe that expands and cools.", extra=0.5)
        self.clear_stage()
