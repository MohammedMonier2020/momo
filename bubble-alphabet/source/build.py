"""Builds, for each letter: solid master, hollow shell, welded back plate with magnet cups. Then measures them.
usage: python build.py [LETTERS]   (outputs go to ../stl and ../source/report)"""
import sys, json, os, numpy as np, trimesh, fast_simplification
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt, label
from letters import L
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
BACK, K, FIL = -4.0, 6.0, 1.6                      # back plane, joint blend, back-edge rounding
WALL, LIP, PLATE, CLR = 2.6, 2.0, 2.0, 0.12        # shell wall, plate rebate inset, plate thickness, side clearance
MR, MT, COVER, CUP = 4.0, 3.0, 1.2, 1.1            # magnet radius (dia 8 x 3), plastic over magnet, cup wall
S = 0.4                                            # voxel mm

def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k/4
def smax(a, b, k): return -smin(-a, -b, k)
def planar(ch, X, Y):
    """per stroke: planar distance to centre-line and local radius"""
    out = []
    for P, r, s0, s1 in L[ch]:
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        rad = r + 1.7*s0*np.exp(-(s/10)**2) + 1.7*s1*np.exp(-((s[-1]-s)/10)**2)
        best = np.full(X.shape, 1e9); D = best.copy(); Rr = best.copy()
        for a, b, ra, rb in zip(P[:-1], P[1:], rad[:-1], rad[1:]):
            v = b-a; q = v@v
            if q < 1e-12: continue
            t = np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/q, 0, 1)
            d = np.hypot(X-a[0]-t*v[0], Y-a[1]-t*v[1]); rr = ra+t*(rb-ra); m = d-rr < best
            best[m] = (d-rr)[m]; D[m] = d[m]; Rr[m] = rr[m]
        out.append((D, Rr))
    return out
def field(pl, z):
    f = None
    for D, r in pl:
        g = np.sqrt(D[..., None]**2+z**2)-r[..., None]; f = g if f is None else smin(f, g, K)
    return f
def mesh(f, o, tris, planes=()):
    f = np.where(np.abs(f) < .004, .004, f)          # keep samples off exact zero: avoids degenerate triangles
    v, fc, _, _ = marching_cubes(f.astype(np.float32), 0., allow_degenerate=False, spacing=(S,)*3)
    v = v+o; m = trimesh.Trimesh(v, fc[:, ::-1] if trimesh.Trimesh(v, fc).volume < 0 else fc)
    n = len(m.faces)
    if n > tris:
        a, b = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces, target_count=tris, agg=3)
        m2 = trimesh.Trimesh(a, b)
        if m2.is_volume: m = m2
    v = m.vertices.copy()
    for p in planes: v[np.abs(v[:, 2]-p) < .05, 2] = p
    m = trimesh.Trimesh(v, m.faces); return m
def magnets(g0, xs, ys):
    need = CUP+MR+.1+WALL+.2
    ok = np.argwhere(g0 < -need); P = np.c_[xs[ok[:, 0]], ys[ok[:, 1]]]; depth = -g0[ok[:, 0], ok[:, 1]]
    if not len(P): return P
    c = P.mean(0); pick = [P[np.argmax(((P-c)**2).sum(1)*1.0 + depth)]]
    while len(pick) < 5:
        d = np.min([np.hypot(*(P-p).T) for p in pick], 0); j = d.argmax()
        if d[j] < 20: break
        pick.append(P[j])
    return np.array(pick)
def fits_small_parts(m):
    """True if any orientation goes entirely inside the 31.7 mm cylinder (deepest end 57.1 mm)."""
    v = m.convex_hull.vertices; n = 4000; i = np.arange(n)+.5
    ph = np.arccos(1-i/n); th = np.pi*(1+5**.5)*i
    for d in np.c_[np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)]:
        h = v@d
        if np.ptp(h) > 57.1: continue
        u = np.cross(d, [1, 0, 0] if abs(d[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        a = np.linspace(0, np.pi, 24, endpoint=False); q = np.c_[v@u, v@w]@np.array([np.cos(a), np.sin(a)])
        if np.ptp(q, axis=0).max() <= 31.7: return True
    return False

def build(ch):
    P = np.vstack([s[0] for s in L[ch]]); lo, hi = P.min(0)-14, P.max(0)+14
    xs = np.arange(lo[0], hi[0], S); ys = np.arange(lo[1], hi[1], S); zs = np.arange(-6.013, 17, S)
    X, Y = np.meshgrid(xs, ys, indexing='ij'); pl = planar(ch, X, Y); o = np.array([lo[0], lo[1], zs[0]])
    f = field(pl, zs); g0 = field(pl, np.array([0.]))[..., 0]; z = zs[None, None]
    outer = smax(f, np.broadcast_to(BACK-z, f.shape), FIL*2)
    solid = mesh(outer, o, 22000, (BACK,)); hires = mesh(outer, o, 10**9, (BACK,)) if os.environ.get('HIRES') else None
    # hollow shell: cavity follows the dome, and drops straight down below the widest line so a core can pull out
    cav = field(pl, np.maximum(zs, 0))+WALL
    reb = np.maximum(g0[..., None]+LIP, z-(BACK+PLATE)); void = np.minimum(cav, reb)
    M = magnets(g0, xs, ys); top = BACK+COVER+MT       # top face of magnet
    posts = np.full(f.shape, 9., np.float32); cups = posts.copy(); pock = posts.copy()
    for c in M:
        d = np.hypot(X-c[0], Y-c[1])[..., None]
        posts = np.minimum(posts, np.maximum(np.maximum(d-2.6, 1.3-d), top+.2-z))
        cups = np.minimum(cups, np.maximum(np.maximum(d-(MR+.1+CUP), z-(top-.3)), BACK+PLATE-.5-z))
        pock = np.minimum(pock, np.maximum(d-(MR+.1), BACK+COVER-z))
    shell = np.maximum(outer, -np.maximum(void, -posts)); shell = np.maximum(shell, -np.maximum(reb, -posts))
    plate = np.maximum(np.maximum(g0[..., None]+LIP+CLR, z-(BACK+PLATE)), BACK-z)
    plate = np.maximum(np.minimum(plate, cups), -pock)
    ms = mesh(shell, o, 30000, (BACK, BACK+PLATE)); mp = mesh(plate, o, 10000, (BACK, BACK+PLATE, BACK+COVER))
    # --- measurements
    inside = outer < 0; empty = np.maximum(cav, -9) < 0
    de = distance_transform_edt(inside, sampling=S)          # distance from cavity to outside = wall
    face = empty & (np.broadcast_to(z, f.shape) > BACK+PLATE+.4); wall = de[face].min() if face.any() else 0
    low = (reb < 0) & (np.broadcast_to(z, f.shape) > BACK+1.7) # rim beside the plate, clear of the open back
    dr = distance_transform_edt((outer < 0) | (np.broadcast_to(z, f.shape) < BACK+.3), sampling=S)
    n = label((plate < 0))[1]
    hit = trimesh.boolean.intersection([ms, mp], engine='manifold'); clash = float(hit.volume) if len(hit.faces) else 0.
    r = dict(letter=ch, size=[round(float(v), 1) for v in solid.extents], magnets=len(M), magnet_xy=np.round(M, 1).tolist(),
      solid_cm3=round(solid.volume/1e3, 1), shell_g=round((ms.volume+mp.volume)/1e3*1.05, 1),
      wall_min=round(float(wall), 2), rim_min=round(float(dr[low].min()), 2), plate_pieces=int(n), clash_mm3=round(clash, 3),
      watertight=[bool(m.is_watertight and m.is_winding_consistent) for m in (solid, ms, mp)], bodies=[int(m.body_count) for m in (solid, ms, mp)],
      flat_back_mm2=round(float(solid.area_faces[(solid.face_normals[:, 2] < -.9999)].sum())),
      fits_small_parts_cylinder=bool(fits_small_parts(solid)), tris=[len(m.faces) for m in (solid, ms, mp)])
    c = [solid.bounds[:, 0].mean(), solid.bounds[:, 1].mean(), BACK]
    for m, d in ((solid, 'solid'), (ms, 'shell'), (mp, 'backplate')):
        m.apply_translation(-np.array(c)); os.makedirs(f'{OUT}/stl/{d}', exist_ok=True); m.export(f'{OUT}/stl/{d}/{ch}_{d}.stl')
    if hires is not None: hires.apply_translation(-np.array(c)); hires.export(f"{os.environ['HIRES']}/{ch}.ply")
    r['magnet_xy'] = np.round(M-c[:2], 1).tolist() if len(M) else []
    os.makedirs(f'{OUT}/source/report', exist_ok=True); json.dump(r, open(f'{OUT}/source/report/{ch}.json', 'w'))
    print(json.dumps({k: v for k, v in r.items() if k != 'magnet_xy'}), flush=True)
for ch in (sys.argv[1] if len(sys.argv) > 1 else ''.join(sorted(L))): build(ch)
