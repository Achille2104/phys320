# PHYS 320 · Part 3 — Stellar Evolution and Stellar Remnants (Manim video)

An animated, captioned walkthrough of the course notes *“Part 3: Stellar Evolution and Stellar Remnants”*
(lectures Oct. 15 – Nov. 3, Maoz Ch. 4), built with [Manim Community](https://www.manim.community/).
Section numbers in the video match the notes. Key results are boxed in red, as in the PDF.

| scene file | notes section | what you see |
|---|---|---|
| `s00_intro.py` | — | the three life paths (WD / NS / BH), roadmap |
| `s01_main_sequence.py` | 1 | mass sets everything; τ ∝ M/L ∝ M⁻²·⁵ derived; where 10¹⁰ yr comes from; fuel-tank race on a log clock; log–log lifetime plot and the 0.8 M☉ cut |
| `s02_clusters.py` | 1.1 | globular clusters in the halo; an HR diagram of a cluster ageing live, turn-off mass readout; dating clusters; radii from L = 4πR²σT⁴ and an eclipsing-binary light curve |
| `s03_low_mass.py` | 2.1 | star cross-section side-by-side with its HR track: core H exhaustion (virial theorem), shell burning / red giant, triple-alpha nuclear cartoon, helium flash, horizontal branch, AGB, planetary nebula, white dwarf |
| `s04_massive.py` | 2.2, 2.3 | the onion built shell by shell; burning-stage durations (and “if H burning lasted 1 day”); binding energy per nucleon with the energy staircase to iron; neutrino losses; Fe core growing to M_Ch; life overview table |
| `s05_white_dwarfs.py` | 3 | Sirius B vs Earth; de Broglie overlap and ρ_q; Fermi sea filling in momentum space; P_e ∝ n^(5/3), independent of T; cooling comparison; R ∝ M^(−1/3); pressure balance (×R⁴) showing how the Chandrasekhar limit appears; full mass–radius curve |
| `s06_core_collapse.py` | 4.1, 4.2 | photodisintegration and neutronization cartoons; collapse, bounce and supernova; energy budget; 10 000-square picture of 99 % / 1 % / 0.01 %; neutrino random-walk escape; Type Ia |
| `s07_neutron_stars.py` | 4.3 | R ∝ 1/m (WD → NS); density, maximum mass; conservation of angular momentum and flux (ω, B ∝ R⁻²) |
| `s08_pulsars.py` | 5 | lighthouse model with live pulse train; break-up period (NS vs WD); Ė_rot derivation, Crab; magnetic-dipole radiation and B_surf, field-strength scale; characteristic age with an adjustable birth period that lands on SN 1054 |
| `s09_black_holes.py` | 6 | bound / marginal / unbound trajectories; r_s = 2GM/c²; squeezing the Sun until v_esc = c; examples; no-hair, the frozen clock; light bending |
| `s10_accretion.py` | 7 | Roche lobes computed from the Roche potential, L₁ stream and Keplerian disk; L = ηṀc²; efficiency comparison (fusion vs WD/NS/BH) |
| `s11_summary.py` | 8 | mass ladder → remnant, endpoint table, all 12 key equations |

## Rendering

```bash
pip install manim          # needs Cairo, Pango, ffmpeg and a LaTeX install
python render_all.py hd    # 1080p30, writes PHYS320_Part3_Stellar_Evolution.mp4
python render_all.py draft # quick 480p preview
```

A single scene: `cd scenes && manim -ql s05_white_dwarfs.py S05_WhiteDwarfs`.
