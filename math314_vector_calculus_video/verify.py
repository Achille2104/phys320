"""Symbolic check (sympy) of every number shown in the video.

Each example is computed BOTH ways where possible: once directly (parametrize the curve / surface)
and once with the theorem, and the two must agree.   Run:  python verify.py
"""
from sympy import (sympify, symbols, sin, cos, exp, pi, sqrt, integrate, simplify, Matrix, diff, Rational,
                   atan2, oo, Abs)

x, y, z, t, r, th, ph, rho, s, u, v, a, b, R = symbols('x y z t r theta phi rho s u v a b R', real=True)
ok = True


def check(name, got, want):
    global ok
    d = simplify(sympify(got) - sympify(want))
    good = d.is_zero_matrix if hasattr(d, 'is_zero_matrix') else d == 0
    ok &= good
    print(f"[{'OK' if good else 'FAIL'}] {name}: {simplify(got)}   (expected {want})")


def curl(F):
    F1, F2, F3 = map(sympify, F)
    return Matrix([diff(F3, y) - diff(F2, z), diff(F1, z) - diff(F3, x), diff(F2, x) - diff(F1, y)])


def div(F):
    return diff(sympify(F[0]), x) + diff(sympify(F[1]), y) + diff(sympify(F[2]), z)


def line_int(F, rr, t0, t1):
    sub = dict(zip((x, y, z), rr))
    Fv = Matrix([sympify(f).subs(sub) for f in F])
    return integrate(Fv.dot(Matrix([diff(c, t) for c in rr])), (t, t0, t1))


# ---------- Chapter 1: tiny piece -------------------------------------------------------------
sph = Matrix([a * sin(ph) * cos(th), a * sin(ph) * sin(th), a * cos(ph)])
n_sph = sph.diff(ph).cross(sph.diff(th))
check("sphere r_phi x r_theta = a sin(phi) (x,y,z)", simplify(n_sph - a * sin(ph) * sph), Matrix([0, 0, 0]))
check("sphere |r_phi x r_theta| = a^2 sin(phi)", simplify(sqrt(n_sph.dot(n_sph)).subs(a, 2)), 4 * Abs(sin(ph)))
cyl = Matrix([a * cos(th), a * sin(th), z])
n_cyl = cyl.diff(th).cross(cyl.diff(z))
check("cylinder r_theta x r_z = (x, y, 0)", simplify(n_cyl - Matrix([a * cos(th), a * sin(th), 0])), Matrix([0, 0, 0]))
f = symbols('f', cls=__import__('sympy').Function)
gr = Matrix([u, v, f(u, v)])
n_gr = gr.diff(u).cross(gr.diff(v))
check("graph r_x x r_y = (-df/dx, -df/dy, 1)",
      simplify(n_gr - Matrix([-diff(f(u, v), u), -diff(f(u, v), v), 1])), Matrix([0, 0, 0]))

# ---------- Chapter 2: gradient theorem -------------------------------------------------------
F = (2 * x * y * z + z, x**2 * z, x**2 * y + x + 2 * z)
check("ch2 curl F = 0", curl(F), Matrix([0, 0, 0]))
fpot = x**2 * y * z + x * z + z**2
check("ch2 grad f = F", Matrix([diff(fpot, w) for w in (x, y, z)]) - Matrix(F), Matrix([0, 0, 0]))
path = (t, 2 * t**2, 3 * t**3)
check("ch2 direct line integral along r(t)", line_int(F, path, 0, 1), 18)
check("ch2 f(1,2,3) - f(0,0,0)", fpot.subs({x: 1, y: 2, z: 3}) - fpot.subs({x: 0, y: 0, z: 0}), 18)
straight = (t, 2 * t, 3 * t)
check("ch2 a different path (straight line) gives the same", line_int(F, straight, 0, 1), 18)

W = (-y / (x**2 + y**2), x / (x**2 + y**2), 0)
check("ch2 wire field: curl = 0 (away from axis)", simplify(curl(W)), Matrix([0, 0, 0]))
check("ch2 wire field: circulation around unit circle (encloses origin)",
      line_int(W, (cos(t), sin(t), 0), 0, 2 * pi), 2 * pi)
check("ch2 wire field: circulation around circle centred (3,0), radius 1 (no origin)",
      simplify(line_int(W, (3 + cos(t), sin(t), 0), 0, 2 * pi)), 0)

# ---------- Chapter 3: curl, paddle wheels ----------------------------------------------------
check("ch3 rotation (-y,x): scalar curl = 2", curl((-y, x, 0))[2], 2)
check("ch3 shear (y,0): scalar curl = -1 (clockwise spin)", curl((y, 0, 0))[2], -1)
check("ch3 wire field: scalar curl = 0", simplify(curl(W)[2]), 0)

# ---------- Chapter 4: Green ------------------------------------------------------------------
G = (exp(x**2) - y, x + sin(y**3), 0)
check("ch4 (curl F).k = 2", curl(G)[2], 2)
check("ch4 Green: 2 * area(disk radius 2)", integrate(integrate(2 * r, (r, 0, 2)), (th, 0, 2 * pi)), 8 * pi)
# direct numeric check of the line integral (the e^{x^2} and sin(y^3) terms integrate to 0 around a closed loop)
import sympy
circ = (2 * cos(t), 2 * sin(t), 0)
integrand = Matrix([sympify(g).subs({x: circ[0], y: circ[1], z: 0}) for g in G]).dot(Matrix([diff(c, t) for c in circ]))
num = sympy.Integral(integrand, (t, 0, 2 * pi)).evalf(30)
check("ch4 direct line integral (numerical) = 8 pi", 1 if abs(num - 8 * pi.evalf(30)) < 1e-20 else 0, 1)
ell = (a * cos(t), b * sin(t), 0)
check("ch4 area of ellipse = 1/2 closed integral (x dy - y dx)",
      Rational(1, 2) * integrate(ell[0] * diff(ell[1], t) - ell[1] * diff(ell[0], t), (t, 0, 2 * pi)), pi * a * b)

# ---------- Chapter 5: Stokes -----------------------------------------------------------------
S = (-y**3, x**3, -z**3)
check("ch5 curl F = (0,0,3(x^2+y^2))", curl(S) - Matrix([0, 0, 3 * (x**2 + y**2)]), Matrix([0, 0, 0]))
zf = 1 - x - y
dS = Matrix([-diff(zf, x), -diff(zf, y), 1])
check("ch5 dS = (1,1,1) dA", dS, Matrix([1, 1, 1]))
integrand = curl(S).dot(dS).subs(z, zf)
check("ch5 integrand = 3(x^2+y^2)", integrand, 3 * (x**2 + y**2))
check("ch5 polar integral", integrate(integrate(3 * r**2 * r, (r, 0, 1)), (th, 0, 2 * pi)), 3 * pi / 2)
C = (cos(t), sin(t), 1 - cos(t) - sin(t))
check("ch5 direct line integral around the ellipse", simplify(line_int(S, C, 0, 2 * pi)), 3 * pi / 2)
# surface independence: hemisphere vs disk for the rotation field (-y, x, 0)
hemi = Matrix([sin(ph) * cos(th), sin(ph) * sin(th), cos(ph)])
dS_h = hemi.diff(ph).cross(hemi.diff(th))
cF = Matrix([0, 0, 2])
check("ch5 morph demo: flux of curl(-y,x,0) through upper hemisphere",
      integrate(integrate(simplify(cF.dot(dS_h)), (ph, 0, pi / 2)), (th, 0, 2 * pi)), 2 * pi)
check("ch5 morph demo: through flat unit disk", 2 * pi * 1, 2 * pi)

# ---------- Chapter 7: divergence theorem -----------------------------------------------------
Fa = (x + y * z**2, y - exp(x * z), z + cos(x * y))
check("ch7a div F = 3", div(Fa), 3)
check("ch7a 3 * vol(cube)", integrate(3, (x, 0, 1), (y, 0, 1), (z, 0, 1)), 3)
# direct: flux through the six faces of the cube
faces = 0
for var, others in ((x, (y, z)), (y, (x, z)), (z, (x, y))):
    comp = Fa[(x, y, z).index(var)]
    faces += integrate(comp.subs(var, 1) - comp.subs(var, 0), (others[0], 0, 1), (others[1], 0, 1))
check("ch7a direct flux through 6 faces", simplify(faces), 3)

Fb = (x * z**2, x**2 * y - z**3, 2 * x * y + y**2 * z)
check("ch7b div F = x^2+y^2+z^2", div(Fb), x**2 + y**2 + z**2)
check("ch7b triple integral over half ball (spherical)",
      integrate(rho**2 * rho**2 * sin(ph), (rho, 0, 1), (ph, 0, pi / 2), (th, 0, 2 * pi)), 2 * pi / 5)
disk = integrate(integrate((-2 * x * y).subs({x: r * cos(th), y: r * sin(th)}) * r, (r, 0, 1)), (th, 0, 2 * pi))
check("ch7b bottom disk flux (normal -k): integral of -2xy dA", disk, 0)
sub = {x: hemi[0], y: hemi[1], z: hemi[2]}
Fh = Matrix([c.subs(sub) for c in Fb])
direct = integrate(integrate(simplify(Fh.dot(dS_h)), (ph, 0, pi / 2)), (th, 0, 2 * pi))
check("ch7b DIRECT flux through the hemisphere", simplify(direct), 2 * pi / 5)

E = (x / (x**2 + y**2 + z**2)**Rational(3, 2), y / (x**2 + y**2 + z**2)**Rational(3, 2),
     z / (x**2 + y**2 + z**2)**Rational(3, 2))
check("ch7c div(r/|r|^3) = 0 away from origin", simplify(div(E)), 0)
Rsph = R * hemi
dS_R = Rsph.diff(ph).cross(Rsph.diff(th))
ER = Matrix([c.subs({x: Rsph[0], y: Rsph[1], z: Rsph[2]}) for c in E])
flux = integrate(integrate(simplify(ER.dot(dS_R).subs(R, 7)), (ph, 0, pi)), (th, 0, 2 * pi))
check("ch7c flux through sphere radius R=7", simplify(flux), 4 * pi)

# ---------- Chapter 8: drill 5 (open zigzag path, curl 0) -------------------------------------
Fz = (2 * x * y, x**2 + 3 * y**2, 0)
check("ch8 drill5 curl = 0", curl(Fz), Matrix([0, 0, 0]))
fz = x**2 * y + y**3
check("ch8 drill5 grad f = F", Matrix([diff(fz, x), diff(fz, y), 0]) - Matrix(Fz), Matrix([0, 0, 0]))
check("ch8 drill5 f(2,1) - f(0,0)", fz.subs({x: 2, y: 1}) - fz.subs({x: 0, y: 0}), 5)
# zigzag (0,0)->(1,1)->(1,0)->(2,1) done piecewise
zz = [((0, 0), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (2, 1))]
tot = sum(line_int(Fz, (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), 0), 0, 1) for p, q in zz)
check("ch8 drill5 direct along the zigzag", tot, 5)

# ---------- two arrows in a row give zero -----------------------------------------------------
g = symbols('g', cls=sympy.Function)(x, y, z)
check("curl(grad g) = 0", curl([diff(g, x), diff(g, y), diff(g, z)]), Matrix([0, 0, 0]))
H = [symbols(f'H{i}', cls=sympy.Function)(x, y, z) for i in (1, 2, 3)]
check("div(curl H) = 0", div(list(curl(H))), 0)

print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")
