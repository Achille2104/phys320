# MATH 314: The fundamental theorems of vector calculus (Stewart ch. 16)

Silent video, dark background, one caption sentence at a time at the bottom (about 3 s per line).
Every number below is checked by `verify.py` (sympy), both directly and through the theorem.

**Colour code (legend shown in chapter 0, reused in the summary)**

| object | colour |
|---|---|
| gradient operator (nabla) | green `#4CD964` |
| curl operator (nabla cross) | orange `#FF9F1C` |
| divergence operator (nabla dot) | blue `#4EA8FF` |
| vector-field arrows | light grey `#D0D4DC` |
| unit normals n | yellow `#FFD60A` |
| boundary orientation arrows | red `#FF4D4D` |
| answers / key results | violet box `#C792EA` |

The colours of the three operators are LaTeX macros (`\grad`, `\curl`, `\dive`), so every equation in the
video uses them automatically. 3D pictures are drawn with a small hand-made projection (painter's algorithm)
so every scene stays a plain 2D Manim scene with fully controlled text placement.

Worked examples always follow the same five panels:
(1) general theorem, (2) the **climb** step, tagged "climb with curl" / "climb with div" (or "descend"),
computed component by component, (3) surface/volume + parametrization + dS + orientation check,
(4) the set-up integral, (5) inner integral, outer integral, boxed answer.

---

## Chapter 0: Roadmap (about 1 min) `s00_roadmap.py`
- Title card: "The fundamental theorems of vector calculus", subtitle "MATH 314, Stewart chapter 16".
- Chain animates in: four icons (a pair of points, a curve, a surface patch, a potato-shaped solid) with
  words **Points, Paths, Patches, Potatoes**, arrows between them labelled **G**rad, **C**url, **D**iv (green,
  orange, blue), and "GCD" pulled out underneath as the memory hook.
- Under each arrow the theorem name appears: Gradient theorem, Stokes (Green in the plane), Divergence.
- One sentence: each arrow trades an integral over a CLOSED boundary for the next derivative over the inside.
- "Two arrows in a row give zero": curl grad f = 0, div curl F = 0, "the boundary of a boundary is empty"
  (a sphere's equator vanishes when the patch closes up).
- Card: **What? Closed? Cheaper?** with the three explanations.
- Colour legend card.

## Chapter 1: The tiny piece (2 min) `s01_tiny_piece.py`
- Left: (u,v) parameter plane with a small rectangle du dv. Right: a curved surface (projected 3D);
  the rectangle maps to a small parallelogram spanned by r_u du and r_v dv (arrows), area |r_u x r_v| du dv.
- 1D version: a curve, tiny step r'(t) dt, ds = |r'(t)| dt.
- Keep the vector: dr = r'(t) dt (work, F.dr) and dS = (r_u x r_v) du dv (flux, F.dS), with the yellow normal.
- Mnemonic card: "Sphere: two angles. Can: angle plus height. Graph: use the shadow." with the three dS formulas.
- Orientation card: "Region on your left, head along n, potatoes push outward."

## Chapter 2: Gradient theorem (2.5 min) `s02_gradient.py`
- Contour landscape of f (filled level sets); a path from A to B; a dot moves along it with a live
  readout of f; chain rule d/dt f(r(t)) = grad f . r'(t); telescoping sum of tiny changes.
- Two different paths, same endpoints, same number. Physics: W = -Delta U.
- How: potential-finding steps (integrate F1 in x, differentiate in y, ...).
- Spot: open path, ugly path, curl F = 0 and no holes.
- Example (all five panels, "descend" tag): F = (2xyz+z, x^2 z, x^2 y + x + 2z), r(t) = (t, 2t^2, 3t^3):
  curl component by component = 0, f = x^2yz + xz + z^2, f(1,2,3) - f(0,0,0) = 18.
- Trap: wire field (-y, x)/(x^2+y^2): curl 0 but circulation 2 pi around the origin (Ampere), 0 around a circle
  missing the origin. Hole = the theorem's hypothesis fails.

## Chapter 3: Curl as circulation density (2 min) `s03_curl.py`
- Tiny square, four red edge arrows; bottom/top pair gives -dF1/dy dx dy, right/left pair gives dF2/dx dx dy;
  sum (curl F).k dA.
- Paddle wheels: rotation (-y, x) spins (curl 2), shear (y, 0) spins clockwise although the flow lines are
  straight (curl -1), wire field orbits without spinning (curl 0).

## Chapter 4: Green's theorem (2.5 min) `s04_green.py`
- Region tiled by small squares each with its red circulation; interior edges flash and cancel in pairs;
  only the outer boundary survives.
- Statement: closed integral of F.dr = double integral of (curl F).k dA, i.e. Stokes with n = k.
- Orientation: region on your left; region with a hole: outer counterclockwise, hole clockwise.
- Example: closed integral (e^{x^2} - y)dx + (x + sin(y^3))dy, circle radius 2 ccw.
  Climb: dF2/dx = 1, dF1/dy = -1, curl.k = 2 (the ugly terms die). Answer 2 x 4 pi = 8 pi.
- Bonus: area = (1/2) closed integral (x dy - y dx); ellipse gives pi a b.

## Chapter 5: Stokes' theorem (3 min) `s05_stokes.py`
- The Green tiling lifted and bent into a 3D cap (projected); right-hand rule: red boundary arrows, yellow
  normal, curling-fingers icon.
- Surface independence: hemisphere morphs into the flat disk with the same red boundary circle; readout of
  the flux of curl stays 2 pi for the demo field (-y, x, 0).
- Example: closed integral -y^3 dx + x^3 dy - z^3 dz, C = cylinder x^2+y^2=1 cut by plane x+y+z=1, ccw from
  above. Climb: curl = (0, 0, 3(x^2+y^2)) component by component. Surface: the flat tilted ellipse
  z = 1 - x - y over the unit disk ("graph: use the shadow"), dS = (1,1,1) dA upward, consistent with ccw.
  Integrand 3(x^2+y^2) -> polar -> 3 pi/2. Remark: the curl is vertical, so the tilt does not matter.

## Chapter 6: Divergence as flux density (2 min) `s06_divergence.py`
- Tiny box, the x-faces: F1(x+dx) - F1(x) gives dF1/dx dV; the same for y and z; total div F dV.
- Stacked boxes: the shared face's two outward normals are opposite, fluxes cancel; only the outer skin survives.
- Sources (div > 0), sinks (div < 0), incompressible flow (div = 0); Gauss's law div E = rho/eps0.

## Chapter 7: Divergence theorem (3 min) `s07_divthm.py`
- Statement: closed surface integral of F.dS = triple integral of div F dV, outward normal.
- (a) cube [0,1]^3, F = (x + y z^2, y - e^{xz}, z + cos(xy)): each ugly term misses its own variable;
  div = 3; answer 3.
- (b) capping trick: open upper unit hemisphere, upward; F = (x z^2, x^2 y - z^3, 2xy + y^2 z);
  div = rho^2; half ball in spherical coordinates gives 2 pi/5; bottom disk (normal -k) gives
  double integral of -2xy dA = 0 by symmetry; hemisphere flux = 2 pi/5 - 0.
- (c) singularity: F = r/|r|^3, sphere radius R: F.n = 1/R^2, flux = 4 pi for any R; div = 0 away from 0;
  cut out a tiny sphere; any closed surface around the origin gives 4 pi, Gauss's law.

## Chapter 8: Decision drill (2 min) `s08_drill.py`
Five problems, each with a 5-second "pause and decide" countdown ring, then the What / Closed / Cheaper
reveal and the tool:
1. Circle integral with e^{x^2}, sin(y^3) -> Green.
2. Flux out of the cube -> Divergence.
3. Tilted ellipse closed path in space -> Stokes, flat surface.
4. Flux through the open hemisphere -> cap it + Divergence.
5. Open zigzag path from (0,0) to (2,1), F = (2xy, x^2 + 3y^2): curl 0 -> potential f = x^2 y + y^3 -> 5.

## Chapter 9: Summary (1 min) `s09_summary.py`
- The chain, the three questions, the decision table, the legend.
