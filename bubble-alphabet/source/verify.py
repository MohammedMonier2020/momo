"""Independent checks on the exported STL files. usage: python verify.py [LETTERS]"""
import sys, json, os, math, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); ld = lambda d, c: trimesh.load(f'{H}/../stl/{d}/{c}_{d}.stl')
def vol(a, b): m = trimesh.boolean.intersection([a, b], engine='manifold'); return float(m.volume) if len(m.faces) else 0.
def pull(Br, R, L, g):       # on-axis estimate, magnet against thick steel across gap g (mm): N
    f = lambda z: (L+z)/math.hypot(R, L+z)-z/math.hypot(R, z)
    return (Br*f(g))**2*math.pi*(R/1e3)**2/(2*4e-7*math.pi)
def mag(x, y):               # 8 x 3 disc with the usual 0.3 mm edge chamfer, sitting on its 1.2 mm cover
    m = trimesh.creation.revolve([(0, 0), (3.7, 0), (4, .3), (4, 2.7), (3.7, 3), (0, 3)], sections=96); m.apply_translation((x, y, 1.2)); return m
BR = .33; idx = (BR/2*((3.38)/math.hypot(4, 3.38)-.38/math.hypot(4, .38))*10)**2*math.pi*16
for c in (sys.argv[1] if len(sys.argv) > 1 else 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
    s, b, p = (ld(d, c) for d in ('solid', 'shell', 'backplate')); r = json.load(open(f'{H}/report/{c}.json'))
    slide = 0
    for dz in (0, 1, 2, 3, 4, 5): q = p.copy(); q.apply_translation((0, 0, -dz)); slide = max(slide, vol(b, q))
    mags = [mag(x, y) for x, y in r['magnet_xy']]
    mc = max(vol(m, x) for m in mags for x in (b, p)); back = s.triangles[s.face_normals[:, 2] < -.99999].reshape(-1, 3)
    ray = [p.ray.intersects_location([[x, y, -5]], [[0, 0, 1]])[0][:, 2] for x, y in r['magnet_xy']]; cover = min(np.sort(z)[1]-np.sort(z)[0] for z in ray)
    mass = r['shell_g']+len(mags)*math.pi*16*3/1e3*4.9; hold = len(mags)*pull(BR, 4, 3, 1.2)*.3/(mass*9.81e-3)
    ok = all(m.is_volume for m in (s, b, p)) and slide < .01 and mc < .01 and np.ptp(back[:, 2]) < .02 and cover > 1.15 and hold > 1.5 and not r['fits_small_parts_cylinder']
    r.update(insert_clash_mm3=round(slide, 3), magnet_clash_mm3=round(mc, 3), back_flatness_mm=round(float(np.ptp(back[:, 2])), 3), magnet_cover_mm=round(float(cover), 2), mass_g=round(mass, 1), hold_factor=round(hold, 1), all_ok=bool(ok))
    json.dump(r, open(f'{H}/report/{c}.json', 'w')); print(c, 'OK ' if ok else 'BAD', {k: r[k] for k in ('insert_clash_mm3', 'magnet_clash_mm3', 'back_flatness_mm', 'magnet_cover_mm', 'mass_g', 'hold_factor')}, 'flux~%.0f' % idx, flush=True)
