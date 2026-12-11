# The fundamental theorems of vector calculus (MATH 314, Stewart ch. 16)

A silent explainer video made with Manim Community Edition. It has captions at the bottom and lasts about 22 minutes.
The goal is intuition: which theorem to use, why it works, and how to set the integral up quickly.

## Files

| file | what it is |
|---|---|
| `MATH314_Vector_Calculus_Theorems.mp4` | the full video (1920x1080, 30 fps, no audio) |
| `chapters/00_Roadmap.mp4` ... `chapters/09_Summary.mp4` | each chapter as its own video |
| `storyboard.md` | the storyboard: colour code, worked-example structure, every chapter |
| `verify.py` | sympy checks of every number in the video, each computed directly and via the theorem |
| `scenes/common.py` | shared style: colours, LaTeX macros, captions, the 3D projection, the derivation board |
| `scenes/s00_roadmap.py` ... `scenes/s09_summary.py` | one Manim scene per chapter |
| `render_all.py` | renders every chapter, encodes it, and joins the chapters into the full video |
| `tools/stills.sh` | makes contact sheets of still frames, used to check layout |

## Chapters

0. Roadmap: Points --Grad--> Paths --Curl--> Patches --Div--> Potatoes (GCD); two arrows in a row give zero; What? Closed? Cheaper?
1. The tiny piece: ds, dr, dS and the vector dS; sphere, can and graph parametrizations; orientation rules
2. Gradient theorem: telescoping; the worked example (answer 18); the wire-field trap (2π around the origin)
3. Curl as circulation density: the tiny square; paddle wheels in three fields
4. Green's theorem: tiling, holes oriented clockwise, the worked example (8π), area as a bonus (πab)
5. Stokes' theorem: bending the tiling, the right-hand rule, hemisphere to disk, the worked example (3π/2)
6. Divergence as flux density: the tiny box, stacking boxes, sources and sinks, Gauss's law
7. Divergence theorem: the cube (3), capping a hemisphere (2π/5), a singular field (4π)
8. Decision drill: 5 problems with a 5-second countdown
9. Summary card

## Conventions

- F = (F1, F2, F3). Partial derivatives are always written as ∂F2/∂x, or with ∇, ∇×, ∇·, never with subscripts.
- The 2D scalar curl is (∇×F)·k̂ = ∂F2/∂x − ∂F1/∂y, so Green's theorem is Stokes' theorem with n̂ = k̂.
- Spherical coordinates follow Stewart: φ from +z (0..π), θ azimuthal (0..2π), dV = ρ² sinφ dρ dφ dθ.
- Colours: ∇ green, ∇× orange, ∇· blue, fields light grey, normals yellow, boundary orientation red.

## Rebuild

```bash
cd math314_vector_calculus_video
python verify.py                                  # needs sympy
python render_all.py draft                        # fast 480p preview into chapters_draft/
python render_all.py hd --manim /path/to/manim    # final 1080p render
```

Rendering needs Manim CE (tested with 0.19-0.22), a LaTeX installation with the `esint` package, ffmpeg, and the Inter font.
