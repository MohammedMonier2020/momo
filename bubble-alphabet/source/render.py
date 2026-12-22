"""Cycles renders. usage: python render.py SCENE HIRES_DIR OUT.png [samples] [scale%]"""
import sys, json, os, math, bpy
from mathutils import Vector
from letters import COLOR, PALETTE
HERE = os.path.dirname(os.path.abspath(__file__))
scene, HI, OUT = sys.argv[1:4]; SAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 64; PCT = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def lin(h): return tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (1, 3, 5))+(1,)
def mat(name, col, soap=False, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = .22
    if soap is not None:
        b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .04
        b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (3, 2.4, 2); b.inputs['Subsurface Scale'].default_value = 1
        b.inputs['Thin Film Thickness'].default_value = 330 if soap else 0; b.inputs['Thin Film IOR'].default_value = 1.33 if not soap else 1.5
        if soap: b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .2; b.inputs['Coat Weight'].default_value = .5; b.inputs['Subsurface Weight'].default_value = 0
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
mats = {}
def cm(col, soap=False):
    if (col, soap) not in mats: mats[col, soap] = mat(col, PALETTE.get(col, col), soap)
    return mats[col, soap]
def load(path, m, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True):
    (bpy.ops.wm.ply_import if path.endswith('ply') else bpy.ops.wm.stl_import)(filepath=path); o = bpy.context.object
    o.data.materials.clear(); o.data.materials.append(m); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if smooth: bpy.ops.object.shade_smooth() if path.endswith('ply') else bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    return o
def letter(ch, x, y, z=0, rot=(0, 0, 0), soap=False, col=None): return load(f'{HI}/{ch}.ply', cm(col or COLOR[ch], soap), (x, y, z), rot)
def area(loc, tgt, size, power, col=(1, 1, 1), sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = size; l.size_y = sy or size; l.energy = power; l.color = col
    o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def cam(loc, tgt, lens=85, ortho=None, fstop=None, up='Y'):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', up).to_euler(); c.lens = lens; c.clip_end = 5000
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    if fstop: c.dof.use_dof = True; c.dof.focus_distance = (Vector(tgt)-Vector(loc)).length; c.dof.aperture_fstop = fstop
def plane(col, size=4000, z=0, **k):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.data.materials.append(mat('bg', col, None, Roughness=.5, **k)); return o
def world(s, col='#FFFFFF'):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes['Background']; n.inputs[0].default_value = lin(col); n.inputs[1].default_value = s
def res(x, y): sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = x, y, PCT
def rig(s=1., w=1.):            # soft key from upper left, window-like highlight, fill right
    area((-260*w, 330, 420), (0, 0, 0), 190, 1.5e6*s, (1, .97, .94)); area((380*w, 120, 380), (0, 0, 0), 320, .45e6*s, (.93, .96, 1), 120)
    area((0, -420, 260), (0, 0, 0), 420, .3e6*s, (1, .94, .97), 60)
W = {ch: json.load(open(f'{HERE}/report/{ch}.json')) for ch in COLOR}
def row(txt, y, gap=9, z=0, **k):
    tot = sum(W[c]['size'][0] for c in txt)+gap*(len(txt)-1); x = -tot/2
    for i, c in enumerate(txt): w = W[c]['size'][0]; letter(c, x+w/2, y, z, **k); x += w+gap
    return tot

if scene == 'grid':
    plane('#FFFFFF'); world(.45); rig(1.1, 1.3); res(2400, 1640)
    for i, r in enumerate(('ABCDEFG', 'HIJKLM', 'NOPQRST', 'UVWXYZ')): row(r, 138-92*i)
    cam((0, 0, 1500), (0, 0, 0), ortho=560)
elif scene == 'hero':
    plane('#FFF6EE'); world(.45); rig(.8); res(2400, 1200)
    letter('A', -76, 6, 0, (0, 0, 8)); letter('B', 0, -4, 0, (0, 0, -4)); letter('C', 74, 5, 0, (0, 0, -9))
    letter('Q', -140, 78, 0, (0, 0, -12)); letter('S', -52, 92, 0, (0, 0, 10)); letter('M', 40, 90, 0, (0, 0, -5)); letter('E', 132, 80, 0, (0, 0, 12)); letter('K', 158, -4, 0, (0, 0, 10)); letter('G', -160, -14, 0, (0, 0, 14))
    cam((4, -330, 350), (0, 34, 0), lens=47)
elif scene == 'side':
    plane('#EAF5FD'); world(.5); rig(.7); res(1800, 1200)
    letter('R', 0, 0, 0, (0, 0, -20)); cam((-10, -210, 60), (0, 0, 3), lens=70)
elif scene == 'back':
    plane('#FDF0F4'); world(.6); rig(.8); res(1800, 1200)
    for ch, x in (('B', -46), ('K', 40)):
        h = W[ch]['size'][2]; load(f'{HERE}/../stl/shell/{ch}_shell.stl', cm(COLOR[ch]), (x, 0, h), (0, 180, 0)); load(f'{HERE}/../stl/backplate/{ch}_backplate.stl', cm(COLOR[ch]), (x, 0, h), (0, 180, 0), smooth=False)
    cam((0, -200, 230), (0, 0, 5), lens=62)
elif scene == 'inside':
    plane('#F1ECFC'); world(.6); rig(.8); res(2100, 1100); m = mat('ferrite', '#3E3E44', None, Roughness=.45)
    letter('B', -92, 0, 0, col='Lemon foam'); h = W['B']['size'][2]
    load(f'{HERE}/../stl/shell/B_shell.stl', cm('Lemon foam'), (0, 0, h), (0, 180, 0))
    load(f'{HERE}/../stl/backplate/B_backplate.stl', cm('Lemon foam'), (88, 0, 0))
    for x, y in W['B']['magnet_xy']:
        bpy.ops.mesh.primitive_cylinder_add(radius=4, depth=3, vertices=96, location=(88+x, y, 2.7)); o = bpy.context.object; o.data.materials.append(m); b = o.modifiers.new('b', 'BEVEL'); b.width = .3; b.segments = 3
    cam((-4, -190, 380), (-4, 0, 3), lens=52)
elif scene == 'finish':
    plane('#EAF3FB'); world(.7); rig(.8); res(2100, 1000)
    for i, soap in enumerate((False, True)):
        for j, c in enumerate('OK'): letter(c, (-106, -36)[j]+i*142, 0, 0, (0, 0, (6, -5)[j]), soap=soap, col=('Sky bubble', 'Bubblegum')[j])
    cam((0, -190, 400), (0, 0, 0), lens=52)
elif scene == 'fridge':
    plane('#E6EDF0'); world(.5); rig(.9); res(2400, 720)
    row('BUBBLES', 0, 7); cam((0, -190, 560), (0, 0, 0), lens=44)
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SAMP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 10; cy.sample_clamp_indirect = 4
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = float(os.environ.get('EXP', .22)); sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
