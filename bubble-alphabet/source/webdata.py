"""Light meshes for the web page. usage: python webdata.py HIRES_DIR OUT.js"""
import sys, json, base64, numpy as np, trimesh, fast_simplification
from scipy.spatial import cKDTree
from letters import COLOR, PALETTE
b = lambda a: base64.b64encode(a.tobytes()).decode(); out = []
for c in COLOR:
    m = trimesh.load(f'{sys.argv[1]}/{c}.ply'); v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces, target_count=7000, agg=7)
    while len(f) > 7500: v, f = fast_simplification.simplify(v, f, target_count=7000, agg=10)
    d, i = cKDTree(m.vertices).query(v, k=6); n = m.vertex_normals[i].mean(1); n /= np.linalg.norm(n, axis=1)[:, None]
    assert d[:, 0].max() < .6 and len(v) < 65536
    out.append(f'"{c}":' + json.dumps(dict(w=round(float(np.ptp(v[:, 0])), 1), c=PALETTE[COLOR[c]], v=b((v*100).astype('<i2')), n=b((n*127).astype('i1')), f=b(f.astype('<u2')))))
open(sys.argv[2], 'w').write('window.LETTERS={\n'+',\n'.join(out)+'\n};\n')
