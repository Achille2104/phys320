# PHYS 320 · Part 4 — Star Formation, the ISM, and Exoplanets (Manim video)

An animated, captioned walkthrough of the course notes *“Part 4: Star Formation, the ISM, and Exoplanets”*
(lectures Oct. 22 – Nov. 10, Maoz Ch. 5–6), built with [Manim Community](https://www.manim.community/).
Section numbers in the video match the notes. Key results are boxed in red, as in the PDF.
Material that goes beyond the notes carries a yellow **EXTRA CONTEXT** tag. Places where the notes contain a slip
(1.4 pc → 0.14 pc, the missing square root in θ_E, 12π → 16π in T_eq) are flagged with a teal **NOTE ON THE NOTES** box.

Every plot is computed from the equations themselves (numpy only; no scipy needed).

| scene file | notes section | what you see |
|---|---|---|
| `s00_intro.py` | — | the cycle gas → stars → H II regions → planets; roadmap |
| `s01_jeans.py` | 1, 1.1, 1.2 | perturbed lattice and the force on each particle; 2-D N-body runs, cold gas collapses and hot gas doesn't; energy argument → r_J and M_J (eqs 1–2); live potential vs thermal energy plot; M_J(n, T) with sliders |
| `s02_collapse_birth.py` | 1.3, 1.4 | exact free-fall (cycloid) collapse and τ_ff; hierarchical fragmentation tree; opacity-limited fragmentation; rotating infall onto a disk (centrifugal barrier); protostar, jets, disk; brown dwarfs on a mass line |
| `s03_imf.py` | 2 | Salpeter IMF (eq 3) sampled live into a histogram; counting stars vs mass vs light; L/M of a population (eq 4) with an adjustable upper cutoff; an ageing population as massive stars die |
| `s04_hii.py` | 3 | ionizing photons from Planck spectra (hot vs Sun-like star); recombination balance → Strömgren radius (eq 5); the sphere growing, R(t), and the ionization-front speed (eq 6); the sharp edge (numerical ionization profile); Q/n sliders |
| `s05_ism.py` | 4 | ISM phases on a density–temperature plane; the notes' table; 21-cm spin flip; dust extinction and reddening with a live A_V; planetary nebulae and their emission lines |
| `s06_detection.py` | 5 | star vs planet brightness ruler; seeing blur; how small the stellar wobble is; the four methods at a glance |
| `s07_radial_velocity.py` | 6 | wobbling star with a live Doppler-shifted spectrum and RV curve; derivation of K (eq 7); inclination slider (m sin i); K vs P for Solar System planets, 51 Peg b |
| `s08_transits.py` | 7 | light curve from the exact overlap area; Jupiter vs Earth depth in noise; transit probability (band on the sky); duration (eq 8); bulk density (eq 9) on a mass–radius diagram |
| `s09_direct_imaging.py` | 8 | contrast and separation (eq 10); the imaging dilemma slider; infrared Planck contrast for a young hot giant; what makes imaging work |
| `s10_microlensing.py` | 9 | lens geometry and θ_E (eq 11); images and arcs from the lens equation, the Einstein ring, A(u) (eq 12); light curves with a u₀ slider and t_E; ray-traced magnification map of a star + planet and the planet's spike |
| `s11_habitable_zone.py` | 10 | energy balance → T_eq (eq 13); sliding a planet through the water band; habitable-zone edges (eq 14) and the HZ vs luminosity; Kepler-22b worked example |
| `s12_summary.py` | — | the story in one line; the four detection methods side by side; all 14 key equations |

## Rendering

```bash
pip install manim          # needs Cairo, Pango, ffmpeg and a LaTeX install
python render_all.py hd    # 1080p30, writes PHYS320_Part4_Star_Formation_ISM_Exoplanets.mp4
python render_all.py draft # quick 480p preview
```

A single scene: `cd scenes && manim -ql s04_hii.py S04_HII`.

After rendering, `render_all.py` re-encodes each scene once with x264 (same CRF 23 as Manim, `slower` preset:
about 30 % smaller at the same quality) and then joins them losslessly with ffmpeg's concat demuxer (`-c copy`),
which keeps the 40-minute 1080p file under GitHub's 100 MB limit.

`s10_microlensing.py` ray-traces 1.44 × 10⁸ light rays through a star + planet lens the first time it runs
(about a minute) and caches the result in `scenes/lens_cache.npz` (ignored by git).
