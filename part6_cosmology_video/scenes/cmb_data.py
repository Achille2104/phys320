"""Data for Section 7, computed once and cached in scenes/_cache (gitignored).

* CMB temperature power spectra D_l = l(l+1)C_l/2π from CAMB, for a grid of curvature Ω_k and baryon
  density Ω_b around the notes' model (H0 = 71, Ω_b = 0.046, Ω_DM = 0.24).
* Mollweide sky maps (PNG) of a Gaussian random CMB sky drawn with healpy from the CAMB spectrum
  (illustrative: a statistically faithful sky, not the real Planck map), plus a pure dipole map.

Run `python cmb_data.py` to (re)build the cache; the Section 7 scene also calls it on demand.
"""
import os

import numpy as np

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache")
H0, OMB, OMDM = 71.0, 0.046, 0.24
OMK_GRID = np.round(np.arange(-0.10, 0.1001, 0.025), 3)
OMB_GRID = np.round(np.arange(0.02, 0.0801, 0.01), 3)
LMAX = 2000


def _camb_dl(omk=0.0, omb=OMB, raw=False, lmax=LMAX):
    import camb
    h = H0 / 100
    p = camb.set_params(H0=H0, ombh2=omb * h * h, omch2=OMDM * h * h, omk=omk, mnu=0.06, tau=0.054,
                        As=2.1e-9, ns=0.965, lmax=lmax + 300)
    r = camb.get_results(p)
    return r.get_cmb_power_spectra(p, CMB_unit="muK", raw_cl=raw)["total"][: lmax + 1, 0]


def spectra():
    """Returns dict: ell, omk (grid), dl_k (len(omk) x ell), omb (grid), dl_b (len(omb) x ell)."""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, "cmb_spectra.npz")
    if os.path.exists(f):
        return dict(np.load(f))
    dl_k = np.array([_camb_dl(omk=k) for k in OMK_GRID])
    dl_b = np.array([_camb_dl(omb=b) for b in OMB_GRID])
    d = dict(ell=np.arange(LMAX + 1), omk=OMK_GRID, dl_k=dl_k, omb=OMB_GRID, dl_b=dl_b)
    np.savez(f, **d)
    return d


_STOPS = [(-1.0, (20, 40, 120)), (-0.55, (40, 110, 220)), (-0.2, (140, 200, 245)), (0.0, (240, 240, 235)),
          (0.2, (255, 205, 120)), (0.55, (240, 120, 40)), (1.0, (150, 20, 20))]


def _cmap(v):
    """v in [-1, 1] -> RGB uint8 (blue-white-red, Planck-like)."""
    xs = np.array([s[0] for s in _STOPS])
    rgb = np.array([s[1] for s in _STOPS], float)
    v = np.clip(v, -1, 1)
    return np.stack([np.interp(v, xs, rgb[:, c]) for c in range(3)], axis=-1).astype(np.uint8)


def _mollweide_png(m, vmax, path, xsize=1000, uniform=None):
    import healpy as hp
    import healpy.projector as hpp
    from PIL import Image
    nside = hp.get_nside(m)
    proj = hpp.MollweideProj(xsize=xsize)
    img = proj.projmap(m, lambda x, y, z: hp.vec2pix(nside, x, y, z))
    valid = np.isfinite(img) & (img > -1e30)
    if uniform is not None:
        rgb = np.zeros(img.shape + (3,), np.uint8)
        rgb[...] = uniform
    else:
        rgb = _cmap(np.where(valid, img, 0) / vmax)
    alpha = np.where(valid, 255, 0).astype(np.uint8)
    out = np.dstack([rgb, alpha])[::-1]          # projmap rows run bottom -> top
    Image.fromarray(out, "RGBA").save(path)


PATCH_W, PATCH_H = 24.0, 14.4      # degrees on the sky of the zoomed patch


def _patch_png(m, vmax, path, xsize=720):
    """Small flat patch (PATCH_W x PATCH_H degrees) around (l, b) = (0, 60), bilinearly interpolated."""
    import healpy as hp
    from PIL import Image
    ysize = int(xsize * PATCH_H / PATCH_W)
    x = np.radians(np.linspace(-PATCH_W / 2, PATCH_W / 2, xsize))
    y = np.radians(np.linspace(PATCH_H / 2, -PATCH_H / 2, ysize))
    X, Y = np.meshgrid(x, y)
    b0 = np.radians(60.0)
    lat = np.arcsin(np.clip(np.sin(b0) * np.cos(np.hypot(X, Y)) + Y * np.cos(b0) * np.sinc(np.hypot(X, Y) / np.pi), -1, 1))
    lon = X / np.cos(lat)
    v = hp.get_interp_val(m, np.pi / 2 - lat, lon)
    Image.fromarray(_cmap(v / vmax), "RGB").save(path)


def sky_maps():
    """Paths of three PNGs: uniform sky, dipole (±3.36 mK), anisotropies (illustrative, from CAMB C_l)."""
    import healpy as hp
    os.makedirs(CACHE, exist_ok=True)
    paths = {k: os.path.join(CACHE, f"sky_{k}.png") for k in ("uniform", "dipole", "aniso", "patch")}
    if all(os.path.exists(p) for p in paths.values()):
        return paths
    nside = 256
    cl = _camb_dl(raw=True, lmax=3 * nside - 1)
    cl[:2] = 0
    np.random.seed(7)
    m = hp.synfast(cl, nside, lmax=3 * nside - 1, new=True)
    _mollweide_png(m, 3.2 * m.std(), paths["aniso"])
    _patch_png(m, 3.2 * m.std(), paths["patch"])
    # dipole: 3.36 mK towards galactic (l, b) = (264°, 48°) from our motion (~370 km/s)
    vec = hp.ang2vec(np.radians(90 - 48), np.radians(264))
    x, y, z = hp.pix2vec(nside, np.arange(hp.nside2npix(nside)))
    dip = 3360.0 * (x * vec[0] + y * vec[1] + z * vec[2])
    _mollweide_png(dip, 3360.0, paths["dipole"])
    _mollweide_png(dip, 1.0, paths["uniform"], uniform=(255, 159, 67))
    return paths


if __name__ == "__main__":
    d = spectra()
    for k, dl in zip(d["omk"], d["dl_k"]):
        print(f"Ω_k = {k:+.3f}: first peak at l = {50 + np.argmax(dl[50:700])}")
    print(sky_maps())
