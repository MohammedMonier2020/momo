"""Writes the spec table and zips the STL sets into ../deliverables."""
import json, csv, zipfile, os
from letters import COLOR, PALETTE
H = os.path.dirname(os.path.abspath(__file__)); D = f'{H}/../deliverables'; os.makedirs(D, exist_ok=True)
with open(f'{D}/letter-specs.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['letter', 'colour', 'hex', 'width_mm', 'height_mm', 'depth_mm', 'magnets', 'est_mass_g_with_magnets', 'flat_back_mm2', 'magnet_xy_mm_front_view'])
    for c in COLOR:
        r = json.load(open(f'{H}/report/{c}.json')); assert r['all_ok'], c
        w.writerow([c, COLOR[c], PALETTE[COLOR[c]], *r['size'], r['magnets'], r['mass_g'], r['flat_back_mm2'], '; '.join(f'{x} {y}' for x, y in r['magnet_xy'])])
for d in ('solid', 'shell', 'backplate'):
    with zipfile.ZipFile(f'{D}/bubble-alphabet-{d}-stl.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for c in COLOR: z.write(f'{H}/../stl/{d}/{c}_{d}.stl', f'{d}/{c}_{d}.stl')
