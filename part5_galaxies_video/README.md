# PHYS 320 · Part 5 — The Milky Way, Galaxies, Dark Matter and Active Galactic Nuclei (Manim video)

An animated, captioned walkthrough of the course notes *“Part 5: The Milky Way, Galaxies, Dark Matter and Active
Galactic Nuclei”* (lectures Oct. 6 – Nov. 24, Maoz Ch. 7–8), built with [Manim Community](https://www.manim.community/).
Section numbers in the video match the notes. The nine key results are boxed in red where the notes box them.
There is no voice-over: on-screen captions carry the explanation, and they are timed for reading.

Anything that goes beyond the notes (history, typical values, refinements of a formula) carries a green
**EXTRA CONTEXT (not in the notes)** tag. Two places where the notes' numbers differ from a direct calculation
are flagged on screen: the solar orbital period (125 Myr vs ~2 × 10⁸ yr) and the escape-speed bound on the halo
(R > 18 kpc, 2.5 × 10¹¹ M☉ in the notes vs 16 kpc, 2.2 × 10¹¹ M☉ with v_c = 240 km/s).

Everything that is plotted is computed from the equations: summed Planck spectra of a Salpeter population, the exact
exponential-disk rotation curve (Bessel functions), Kepler's equation for S2, a Monte-Carlo light-travel-time kernel,
a numerically integrated cluster, and a ray-traced isothermal lens.

| scene file | notes section | what you see |
|---|---|---|
| `s00_intro.py` | — | zoom from a star to a galaxy to a cluster; roadmap of the eight sections |
| `s01_galaxies.py` | 1 | the Milky Way band; galaxies span 10⁷–10¹² stars; a stellar population ageing live (spectrum, colour, age slider); rotation vs random motions |
| `s02_milky_way.py` | 2 | the Galaxy to scale, edge-on (disk, bulge, globular clusters, halo); the Sun's orbit and its period; star counts N(>f) ∝ f^(−3/2) derived, then with an edge and with extinction (Monte Carlo) |
| `s03_rotation.py` | 3.1–3.3 | Doppler-coloured rotating disk, slit spectrum, inclination slider; M(<r) = r v²/G; planets vs galaxy; exact disk + bulge + halo rotation curve with a halo slider; ρ ∝ r⁻²; dark matter vs MOND; escape speed and the halo size |
| `s04_sgr_a.py` | 4 | zoom to the Galactic centre; the S2 orbit from Kepler's laws; the notes' calculation; M ∝ a³ slider; compactness ladder down to r_s; the EHT shadow |
| `s05_demographics.py` | 5 | Hubble tuning fork; ellipticity slider and projection of an oblate galaxy; Sa → Sc morph; Tully–Fisher / Faber–Jackson derived, the distance ladder, M/L |
| `s06_agn.py` | 6.1–6.3 | nucleus vs host luminosity slider; photons from a flaring sphere arriving over R/c, a flickering source smeared by size; Eddington force balance and minimum mass; accretion disk and Ṁ; quasar vs host; M_BH ≈ 10⁻³ M_bulge |
| `s07_clusters.py` | 7 | groups vs clusters; 150 galaxies orbiting in a cluster potential, live line-of-sight velocity histogram; virial mass derived, σ_v slider; three tracers (velocities, X-ray gas in hydrostatic equilibrium, lensing); mass budget |
| `s08_lensing.py` | 8 | light bending by a point mass vs a galaxy (α independent of b); Einstein-ring geometry and θ_E = 2(v_c/c)²; lens-position slider; ray-traced images → arcs → ring; weak-lensing shear and its averaged profile |
| `s09_summary.py` | — | recap: every mass in Part 5 from motion; the nine key equations, numbered as in the notes |

## Rendering

```bash
apt-get install -y libpango1.0-dev texlive texlive-latex-extra texlive-fonts-extra ffmpeg
python -m venv /opt/manimenv && /opt/manimenv/bin/pip install manim scipy
python render_all.py hd -j 4 --manim /opt/manimenv/bin/manim     # 1080p30 → PHYS320_Part5_Galaxies.mp4
python render_all.py draft -j 4 --manim /opt/manimenv/bin/manim  # quick 480p preview
```

A single scene: `cd scenes && manim -ql s07_clusters.py S07_Clusters`. During a render, any caption that would cover
content is logged in `scenes/overlaps.log`.
