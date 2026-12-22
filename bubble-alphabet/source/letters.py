"""Original bubble letterform: every letter is a set of centre-line strokes with a radius that swells at
free ends. Units are mm; centre-lines run y = 0..52, so finished letters are about 73 mm tall."""
import numpy as np
from scipy.interpolate import splprep, splev
H, R, THIN = 52.0, 9.6, 8.8
J = 6.5    # side strokes start this far off the spine, so the blend does not make the spine lumpy

def line(*p, n=60):
    p = np.array(p, float); return np.vstack([np.linspace(a, b, n) for a, b in zip(p[:-1], p[1:])])
def arc(cx, cy, rx, ry, a0, a1, n=160):
    t = np.radians(np.linspace(a0, a1, n)); return np.c_[cx + rx*np.cos(t), cy + ry*np.sin(t)]
def join(*a): return np.vstack(a)
def curve(p, n=240):
    tck, _ = splprep(np.array(p, float).T, s=0, k=3); return np.array(splev(np.linspace(0, 1, n), tck)).T
def bowl(y0, y1, x):                       # D-shaped lobe leaving and re-joining a spine at x=0
    r = (y1-y0)/2
    return join(line((J, y1), (x, y1)), arc(x, y0+r, r, r, 90, -90), line((x, y0), (J, y0)))

# letter: [(points, radius, swell start?, swell end?)]
L = {
 'A': [(join(line((0,0),(17,45)), arc(24,43,7.4,9,165,15), line((31,45),(48,0))), 9.2,1,1), (line((9,14),(39,14)),7.6,0,0)],
 'B': [(line((0,0),(0,H)),9.2,0,0), (bowl(26.6,H,15),8.3,0,0), (bowl(0,26.6,19),8.5,0,0)],
 'C': [(arc(24,26,23,26,46,314),R,1,1)],
 'D': [(line((0,0),(0,H)),R,0,0), (join(line((J,H),(13,H)),arc(13,26,26,26,90,-90),line((13,0),(J,0))),R,0,0)],
 'E': [(line((0,0),(0,H)),R,0,0)]+[(line((J,y),(x,y)),8.5,0,1) for y,x in((H,31),(26,27),(0,31))],
 'F': [(line((0,0),(0,H)),R,1,0),(line((J,H),(32,H)),THIN,0,1),(line((J,25),(27,25)),THIN,0,1)],
 'G': [(arc(24,26,24,26,57,345),9.0,1,0),(line((46.5,19.5),(33,19.5)),8.4,0,0)],
 'H': [(line((0,0),(0,H)),R,1,1),(line((37,0),(37,H)),R,1,1),(line((J,26),(37-J,26)),THIN,0,0)],
 'I': [(line((17,J),(17,H-J)),R,0,0),(line((2,H),(32,H)),THIN,1,1),(line((2,0),(32,0)),THIN,1,1)],
 'J': [(join(line((33,H),(33,16.5)),arc(16.5,16.5,16.5,16.5,0,-172)),R,1,1)],
 'K': [(line((0,0),(0,H)),R,1,1),(line((4,22),(35,H)),THIN,0,1),(line((14,30),(37,0)),THIN,0,1)],
 'L': [(line((0,0),(0,H)),R,0,1),(line((J,0),(33,0)),R,0,1)],
 'M': [(line((0,0),(0,H)),THIN,1,0),(line((56,0),(56,H)),THIN,1,0),(line((0,H),(28,14)),8.4,0,0),(line((56,H),(28,14)),8.4,0,0)],
 'N': [(line((0,0),(0,H)),THIN,1,0),(line((43,0),(43,H)),THIN,0,1),(line((0,H),(43,0)),THIN,0,0)],
 'O': [(arc(25,26,25,26,0,360),R,0,0)],
 'P': [(line((0,0),(0,H)),R,1,0),(bowl(21,H,17),9.0,0,0)],
 'Q': [(arc(25,26,25,26,0,360),R,0,0),(line((40,8),(50,-3)),THIN,0,1)],
 'R': [(line((0,0),(0,H)),R,1,0),(bowl(23,H,17),8.8,0,0),(line((15,23),(36,0)),THIN,0,1)],
 'S': [(curve([(37,45.5),(29.5,51),(19,52),(7,48.5),(2.5,39),(8,30),(20,26),(33,21.5),(38,12),(33,3.5),(20,0),(8.5,1.2),(1,6.8)]),8.5,.6,.6)],
 'T': [(line((0,H),(46,H)),R,1,1),(line((23,0),(23,H-J)),R,1,0)],
 'U': [(join(line((0,H),(0,19)),arc(19.5,19.5,19.5,19.5,180,360),line((39,19),(39,H))),R,1,1)],
 'V': [(line((0,H),(23,0)),R,1,0),(line((46,H),(23,0)),R,1,0)],
 'W': [(line((0,H),(15,0)),8.6,1,0),(line((15,0),(31,36)),8.4,0,0),(line((31,36),(47,0)),8.4,0,0),(line((47,0),(62,H)),8.6,0,1)],
 'X': [(line((0,0),(42,H)),9.2,1,1),(line((0,H),(42,0)),9.2,1,1)],
 'Y': [(line((0,H),(22,23)),R,1,0),(line((44,H),(22,23)),R,1,0),(line((22,23),(22,0)),R,0,1)],
 'Z': [(line((2,H),(40,H)),THIN,1,0),(line((40,H),(1,0)),THIN,0,0),(line((1,0),(42,0)),THIN,0,1)],
}

# pastel palette (sRGB). Vowels share one colour so children can spot them.
PALETTE = {'Bubblegum':'#F7A8BE','Peach fizz':'#FFC79E','Lemon foam':'#FBE58F','Mint pop':'#A9E3C2',
           'Sky bubble':'#A5D3F5','Lavender':'#C9B6F0'}
_c = ['Sky bubble','Lemon foam','Mint pop','Lavender','Peach fizz']
COLOR, i = {}, 0
for ch in sorted(L):
    if ch in 'AEIOU': COLOR[ch] = 'Bubblegum'
    else: COLOR[ch] = _c[i % 5]; i += 1
