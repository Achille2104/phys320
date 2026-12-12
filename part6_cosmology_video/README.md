# PHYS 320 · Part 6 — Cosmology (Manim video)

An animated, captioned walkthrough of the course notes *“Part 6: Cosmology”* (lectures Nov. 24 – Dec. 1, Maoz
§4.5, §9–10), built with [Manim Community](https://www.manim.community/). Section numbers in the video match the
notes. The fourteen key results are boxed in red where the notes box them, with the same numbers (1)–(14).
There is no voice-over: on-screen captions carry the explanation, and they are timed for reading.

Anything that goes beyond the notes (history, modern measurements, refinements, extra checks) carries a green
**EXTRA CONTEXT (not in the notes)** tag. Numbers recomputed on screen carry a salmon **CHECK** tag:

* **ρ_c,0** (eq. 7): 3H₀²/8πG with H₀ = 2.3 × 10⁻¹⁸ s⁻¹ gives 9.47 × 10⁻³⁰ g cm⁻³; the notes round to 9 × 10⁻³⁰.
  The 5 protons per m³ and 1.4 × 10¹¹ M☉ Mpc⁻³ agree.
* **Age at z ≈ 1100**: with the notes' own parameters (H₀ = 71, Ω_m = 0.286, Ω_Λ = 0.71, Ω_r from z_eq ≈ 3400)
  the integral gives **364,000 yr**, not the notes' 380,000 yr. That standard figure uses Planck's parameters. The
  gap comes from H₀ and Ω_m, not from the physics. Flagged in §6 and §7.
* Confirmed: the cluster example in §3 (d = 128.6 Mpc, R = 1.1 Mpc, M = 1.3 × 10¹⁴ M☉), t₀ = 2/(3H₀) = 9.2 Gyr
  (eq. 12), T₀ = 3000 K/1100 = 2.727 K (vs 2.725 K measured), and z_eq: T₀ = 2.725 K alone gives
  Ω_γ = 4.9 × 10⁻⁵, plus neutrinos Ω_r = 8.2 × 10⁻⁵, so 1 + z_eq ≈ 3470. The notes say 3400.
* The two lecture slips that the notes already flag are repeated on screen: R(t) vs R²(t) and proper vs comoving
  in the FLRW metric (§4.4), and the sign of the curvature constant (§5.1).

Everything plotted is computed from the equations:
* the Friedmann/acceleration equations integrated numerically for any (Ω_m, Ω_Λ);
* luminosity distances for the supernova Hubble diagram;
* ages, look-back times and the particle horizon (3ct₀ for matter only, 45.5 Gly for ΛCDM);
* Planck spectra redshifting from 3000 K to 2.725 K;
* the Saha ionization fraction (half neutral at 3760 K) and the Wien-tail count of ionizing photons per baryon
  (10⁹ photons per baryon → ~5850 K);
* CMB temperature power spectra from **CAMB** for the notes' model, with Ω_k and Ω_b sliders;
* an illustrative CMB sky drawn with **healpy** from that spectrum. It is labelled as illustrative and is not the
  Planck map.

| scene file | notes section | what you see |
|---|---|---|
| `s00_intro.py` | — | zoom from a star to a galaxy to a cluster to the observable Universe; roadmap of the seven sections |
| `s01_olbers.py` | 1 | adding up shells of stars: flux ∝ 1/r² × number ∝ r² (key result 1); every line of sight ends on a star; the dark sky means an assumption is wrong |
| `s02_distance_ladder.py` | 2 | the distance ladder: parallax and main-sequence fitting → Cepheids (period–luminosity) → secondary indicators (Tully–Fisher, Type Ia supernovae); SN 1987A's light echo; a homework-style Cepheid distance |
| `s03_hubble.py` | 3 | Hubble diagram building up (key result 2); the expanding-grid picture, the same law for every observer; bound systems do not expand; Hubble time (3); weighing a distant cluster (Maoz 8.2); the cosmological principle |
| `s04_relativity.py` | 4.1–4.4 | Michelson–Morley; light clock and γ slider; Euclidean circles vs Minkowski hyperbolae; curved spacetime and light bending; k = +1, 0, −1 geometries, circles on a sphere; FLRW metric (4); comoving grid and v = H D (5) |
| `s05_friedmann.py` (`S05a`) | 5.1–5.3 | Newtonian sphere → first Friedmann equation (6); the three fates; ρ_c (7) and how empty it is; Ω and geometry (8); fluid equation (9); matter, radiation, Λ dilution (10), log plot to z_eq |
| `s05_friedmann.py` (`S05b`) | 5.4–5.6 | acceleration equation (11) with a w slider; Einstein's static Universe; flat solutions (12) and ages; build-your-own-universe (Ω_m, Ω_Λ sliders); cosmic inventory (§5.6 table); 1998 supernovae |
| `s06_redshift.py` | 6 | a wave stretching with space; null-ray derivation of 1 + z (13); (1 + z) time dilation of supernova light curves; (1 + z)⁻⁴ surface brightness; cosmological vs Doppler, v_rec = c at z = 1.43; redshifts multiply; look-back time; particle horizon 3ct₀ |
| `s07_cmb.py` | 7 | plasma fog with random-walking photons → recombination (Saha) → free streaming; why 3000 K (10⁹ photons per baryon); last-scattering surface; T ∝ 1/R (14) with a live redshifting blackbody; sky maps (uniform → dipole → 10⁻⁵ ripples); acoustic oscillations; CAMB power spectrum with Ω_k and Ω_b sliders (Ω_tot = 1); matter–radiation equality; Big Bang nucleosynthesis, Y = 0.25 |
| `s08_summary.py` | — | the fourteen key equations, numbered as in the notes; the §5.6 table (0.046, 0.24, 0.71, 1.00 ± 0.02) |

## Chapters (final video, 52:07)

| Start | Notes section | What you see |
|---|---|---|
| 0:00 | intro | zoom from a star to the observable Universe; roadmap |
| 1:01 | §1 Olbers' paradox | shells of stars, eq. (1), why the night sky is dark |
| 4:22 | §2 Distance ladder | parallax → Cepheids → SNe Ia, overlapping rungs |
| 10:14 | §3 Hubble's law | live v–d fit, H₀, Hubble time (eqs. 2–3) |
| 15:59 | §4 Relativity & FLRW | curved space, lensing, FLRW metric (eq. 4), eq. (5) |
| 22:41 | §5.1 Newtonian derivation | expanding shell → Friedmann eq. (6), three fates |
| ≈25:25 | §5.2 Critical density & Ω | ρ_c (7) with check, Ω slider, eq. (8) |
| ≈27:10 | §5.3 Fluid equation | eq. (9), dilution boxes, KEY (10), log-plot of eras |
| 29:11 | §5.4 Acceleration equation | eq. (11), Einstein's static Universe |
| ≈31:00 | §5.5 Solutions | R ∝ t^{2/3}, t^{1/2}, e^{Ht} (12), build-your-own-Universe slider |
| ≈33:40 | §5.6 Composition & SNe | cosmic inventory, 1998 supernova evidence |
| 34:54 | §6 Cosmological redshift | stretching wave (13), time dilation, lookback |
| 41:28 | §7 CMB: recombination | plasma box → decoupling, Saha curve, why 3000 K |
| ≈43:16 | §7 Last scattering | sphere diagram, z ≈ 1100, age check |
| ≈44:08 | §7 Cooling | KEY (14) T ∝ 1/R, sliding blackbody 3000 K → 2.7 K |
| ≈45:12 | §7 The CMB today | 160 GHz spectrum, sky maps: uniform → dipole → ripples |
| ≈46:04 | §7 Sound waves & peaks | acoustic modes, CAMB spectrum with Ω_k and Ω_b sliders |
| ≈48:00 | §7 Matter–radiation equality | z_eq ≈ 3400 with check |
| ≈48:40 | §7 Big Bang nucleosynthesis | n/p = 1/7 → Y = 0.25, three pillars |
| 50:15 | Summary | equations (1)–(14), table of §5.6 |

## Rendering

```bash
apt-get install -y libpango1.0-dev texlive texlive-latex-extra texlive-fonts-extra ffmpeg
python -m venv /opt/manimenv && /opt/manimenv/bin/pip install manim scipy camb healpy
python render_all.py hd -j 4 --manim /opt/manimenv/bin/manim     # 1080p30 → PHYS320_Part6_Cosmology.mp4
python render_all.py draft -j 4 --manim /opt/manimenv/bin/manim  # quick 480p preview
```

A single scene: `cd scenes && manim -ql s06_redshift.py S06_Redshift`. Section 7 needs CAMB spectra and healpy
maps; they are computed on first use (about a minute) and cached in `scenes/_cache/`. To rebuild them run
`python scenes/cmb_data.py`. During a render, any caption that would cover content is logged in
`scenes/overlaps.log`.
