import os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'d7fdc55f/project'); os.makedirs(P,exist_ok=True)
def w(n,t): open(f'{P}/{n}.txt','w').write(t.strip('\n')+'\n')
def part(n,title,body,uses=True,o=True):
    u='  use s = part("sizes.part")\n' if uses else ''
    f='  frame o = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])\n' if o else ''
    w(n+'.part',f'partdown 2\npart "{title}" {{\n{u}{body.strip(chr(10))}\n{f}}}')
w('sizes.part','''
partdown 2
part "Shared sizes" {
  param height: length = 73 in 70..80 "Case height"
  param front_x: length = 38.5 in 37..42 "Case centre to front face"
  param grip_t: length = 1.5 in 1..2.5 "Rubber thickness on the rim"
  param side_t: length = 1.2 in 0.8..2 "Rubber thickness on the sides"
  param wall: length = 2 in 1.6..2.6 "Case wall"
  param half_in: length = 13.5 in 13..15 "Half width inside the case"
  param lean: angle = 1 deg in 0.5..2 deg "Mould draft"
  param blade_w: length = 25 in 19..25 "Blade width, flat"
  param blade_t: length = 0.14 in 0.12..0.2 "Blade thickness with coatings"
  param curve_r: length = 15 in 13..18 "Blade curve radius"
  param mouth_z: length = 7.5 in 7..9 "Blade height at the mouth"
  param reel_d: length = 50 in 46..52 "Reel diameter"
  param coil_r: length = 29.92 in 27..30 "Outside radius of the coiled blade"
  param hook_t: length = 0.9 in 0.7..1.2 "Hook thickness, also its travel"
  param post_d: length = 9 in 8..10 "Arbor diameter"
  param pulled: length = 120 in 0..200 "Blade shown pulled out"
  let r = height / 2
}''')
OL='''  // One outline drives the wall, the cavity and the rubber, so they stay parallel
  let lean_t = atan2(8 - s.r, s.front_x) + acos(s.r / sqrt(s.front_x * s.front_x + (s.r - 8) * (s.r - 8)))
  let tan_x = s.r * cos(lean_t)
  let tan_z = s.r + s.r * sin(lean_t)
  let outline = formula(g, is: offset(circle(r: s.r, center: [0, s.r]) + polygon([[-s.r, 0], [s.front_x, 0], [s.front_x, 8], [tan_x, tan_z], [-s.r, s.r]], corner: [5, 2, 3, 0, 0]), -g))
  let arcband = formula(r, a, b, t, is: stroke([r * cos(a), s.r + r * sin(a)], arc([r * cos(b), s.r + r * sin(b)], center: [0, s.r], way: ccw), width: t))
'''
class H:
    def __init__(self,f): self.f=f
    def pl(self,y): return f'xz({y})' if self.f else f'xz(-({y}))'
    def ext(self,n,shape,y,depth,inward,why,draft=None):
        dn = inward if self.f else not inward
        return f'  // {why}\n  sketch {n}_plan on {self.pl(y)} {{ outline = {shape} }}\n  {n} = extrude({n}_plan, {depth}'+(', down: true' if dn else '')+(f', draft: {draft}' if draft else '')+')\n'
    def outcut(self,n,shape,y,depth,why,draft=None):
        # cut away from the parting plane, towards the outside of this half
        d=(f', draft: {draft}' if draft else '')
        if self.f: return f'  // {why}\n  sketch {n}_plan on place(origin: [0, -({y}), 0], z: [0, 1, 0], x: [-1, 0, 0]) {{ outline = mirror({shape}, across: y) }}\n  {n} = cut({n}_plan, depth: {depth}{d})\n'
        return f'  // {why}\n  sketch {n}_plan on {self.pl(y)} {{ outline = {shape} }}\n  {n} = cut({n}_plan, depth: {depth}{d})\n'
    def incut(self,n,shape,y,depth,why):
        if not self.f: return f'  // {why}\n  sketch {n}_plan on place(origin: [0, {y}, 0], z: [0, 1, 0], x: [-1, 0, 0]) {{ outline = mirror({shape}, across: y) }}\n  {n} = cut({n}_plan, depth: {depth})\n'
        return f'  // {why}\n  sketch {n}_plan on {self.pl(y)} {{ outline = {shape} }}\n  {n} = cut({n}_plan, depth: {depth})\n'
F_S='[31.6, 17]'; R_S='[-30, 12]'
def case(front):
    h=H(front); t=OL
    t+='  material "PC/ABS" (density: 1150 kg/m3, modulus: 2.3 GPa, yield: 45 MPa)\n  color "#eeeeea"\n  made by injection_mold\n  or made by print, material "ABS"\n'
    t+='  let out_y = s.half_in + s.wall\n  let face_y = out_y + s.side_t\n'
    t+=h.ext('body','outline(s.grip_t)','0','out_y',False,'Outer shell of this half, drafted from the parting line','s.lean')
    t+='  // Rounded so the rubber wraps the corner\n  body_edge = fillet(edges(body.end, body.sides), 2.5)\n'
    t+=h.ext('faces',f'circle(r: 25, center: [0, s.r]) + ((circle(d: 10.4, center: {F_S}) + circle(d: 10.4, center: {R_S})) & outline(2.2))','out_y - 1','1 + s.side_t',False,'Bare plastic disc and screw pads, level with the rubber')
    t+=h.outcut('cavity','outline(s.grip_t + s.wall)','0','s.half_in','Room for the coil, with the same draft as the outside','s.lean')
    t+=h.outcut('coring','circle(r: 23, center: [0, s.r])','s.half_in - 0.5','0.5 + s.side_t','Thins the disc back to one wall, to avoid sink marks','s.lean')
    t+=h.ext('thrust_ring','circle(d: 22, center: [0, s.r])' if front else 'circle(d: 14, center: [0, s.r])','face_y - 1.4','2.2',True,'Keeps the reel off the case side')
    t+=h.ext('lock_pads','rect(1.4, 4, center: [12.2, 4]) + rect(1.4, 4, center: [15.4, 4]) + rect(1.4, 4, center: [18.6, 4])','s.half_in + 0.5','s.half_in + 0.5',True,'Floor ribs that the lock squeezes the blade against','0.5 deg')
    t+='  // Rounded roots, so the ribs do not start cracks\n  rib_roots = fillet(edges(lock_pads.sides, cavity.floor), 0.6)\n'
    t+=h.ext('guide','arcband(30.8, -8 deg, 100 deg, 0.9) - circle(r: 0.6, center: [0, s.r + 31.55]) - circle(r: 0.6, center: [31.55 * cos(73 deg), s.r + 31.55 * sin(73 deg)])','s.half_in + 0.5','2.3',True,'Rail that the lock slides on, notched for lock on and lock off')
    t+=h.ext('strap_box','(rect(9, 8, center: [-29.7, 4.6]) - rect(6.2, 6.8, center: [-29.7, 4])) & outline(s.grip_t + 0.5)','s.half_in + 0.5','s.half_in + 0.5',True,'Closes the strap notch off from the inside','0.5 deg')
    if front:
        t+=h.ext('bosses',f'(circle(d: 6.4, center: {F_S}) + circle(d: 6.4, center: {R_S})) & outline(s.grip_t + 1)','s.half_in + 0.5','s.half_in + 0.5',True,'Screw bosses','0.5 deg')
        t+=f'  // Pilot holes for 3 mm thread-forming screws\n  pilots = hole(xz, at: [{F_S}, {R_S}], d: 2.5, depth: 0.01)\n'.replace('  pilots = hole(xz, at: ['+F_S+', '+R_S+'], d: 2.5, depth: 0.01)\n','')+h.outcut('pilots',f'circle(d: 2.5, center: {F_S}) + circle(d: 2.5, center: {R_S})','0','10','Pilot depth, 2 mm past the screw tip').split('\n',1)[1]
        t+=h.outcut('arbor_key','rect(13.4, 13.4, center: [0, s.r], corner: 4.4)','face_y - 3.6','1.3','Square seat that stops the arbor from turning')
        t+='  key_soft = fillet(edges(arbor_key.floor, arbor_key.walls), 0.8)\n'
        t+=h.incut('label_recess','circle(d: 40.4, center: [0, s.r])','face_y','0.4','Seat for the label')
    else:
        t+=h.ext('bosses',f'(circle(d: 8.2, center: {F_S}) + circle(d: 8.2, center: {R_S})) & outline(s.grip_t + 1)','s.half_in + 0.5','s.half_in + 0.5',True,'Screw bosses','0.5 deg')
        t+=h.outcut('screw_holes',f'circle(d: 3.4, center: {F_S}) + circle(d: 3.4, center: {R_S}) + circle(d: 3.4, center: [0, s.r])','0','30','Clearance holes')
        t+=h.incut('head_seats',f'circle(d: 6.2, center: {F_S}) + circle(d: 6.2, center: {R_S})','face_y','face_y - 8.5','Sinks the screw heads')
        t+=h.outcut('post_seat','circle(d: s.post_d + 0.1, center: [0, s.r])','13','1.3','Holds the free end of the post')
        t+=h.ext('clip_rails','rect(1.2, 28, center: [-11.1, s.r]) + rect(1.2, 28, center: [11.1, s.r])','face_y - 0.5','1.5',False,'Stops the clip from turning')
    if front: t+=h.ext('tongue',f'outline(s.grip_t + s.wall - 0.9) - outline(s.grip_t + s.wall) - circle(d: 8.8, center: {F_S}) - rect(9, 17, center: [36, 13.1]) - circle(d: 8.8, center: {R_S})','0.5','1.9',True,'Tongue that lines up the two halves')
    else: t+=h.outcut('groove',f'outline(s.grip_t + s.wall - 1.05) - outline(s.grip_t + s.wall + 0.15) - circle(d: 8.5, center: {F_S}) - rect(8.7, 16.6, center: [36, 13.1]) - circle(d: 8.5, center: {R_S})','0','1.6','Groove for the tongue, 0.15 larger all round')
    t+=h.incut('cap_dimple','circle(d: 3.2, center: [32 * cos(136 deg), s.r + 32 * sin(136 deg)])','s.half_in + s.wall','0.8','Dimple for the corner cap snap')
    t+=h.outcut('window','arcband(34.5, 36 deg, 80 deg, 7)','-1.7','9.7','Opening for the lock button')
    t+=h.outcut('mouth','rect(8, 7.3, center: [37.5, 9.95], corner: [0.8, 0, 0, 0.8])','-1.7','14.7','Opening for the blade')
    t+=h.outcut('strap_notch','rect(11.4, 8, center: [-32.4, 2.3])','-1.7','6.2','Notch for the strap')
    t+=h.ext('strap_rib','rect(3.2, 7.4, center: [-29.7, 4.6]) & outline(s.grip_t + 0.5)','s.half_in + 0.5','s.half_in - 4.1',True,'Rib that carries the strap bar','0.5 deg')
    t+=h.ext('strap_bar','circle(d: 3.2, center: [-29.7, 3.4])','s.half_in + 0.5','s.half_in + 0.5',True,'Bar that the strap loops over')
    return t
part('case_front','Case, label side',case(True)); part('case_back','Case, clip side',case(False))
def grip(front):
    h=H(front); t=OL+'  material "SEBS TPE, 65 Shore A" (density: 1080 kg/m3, modulus: 8 MPa, yield: 4 MPa)\n  color "#44474c"\n  made by injection_mold as "Overmould"\n  or made by print, material "TPU"\n  let face_y = s.half_in + s.wall + s.side_t\n'
    t+=h.ext('skin','outline(0)','0','face_y',False,'Outside of the rubber','s.lean')
    t+='  // Soft in the hand\n  skin_edge = fillet(edges(skin.end, skin.sides), 3)\n'
    t+=h.outcut('inside','outline(s.grip_t)','0','s.half_in + s.wall','Same surface as the plastic half, which is the core of this mould','s.lean')
    t+='  inside_edge = fillet(edges(inside.floor, inside.walls), 2.5)\n'
    t+=h.outcut('faces',f'circle(r: 25, center: [0, s.r]) + ((circle(d: 10.4, center: {F_S}) + circle(d: 10.4, center: {R_S})) & outline(2))','0','30','The bare plastic disc and screw pads show through')
    t+=h.outcut('window','arcband(34.5, 36 deg, 80 deg, 10)','-3','12.6','Leaves a plastic frame round the lock')
    t+=h.outcut('mouth','rect(8, 8.1, center: [39.5, 9.95])','-3','16.6','Clears the blade')
    t+=h.outcut('strap_notch','rect(14, 10, center: [-33.2, 2.3])','-3','8','Clears the strap')
    t+=h.outcut('corner','arcband(32.6, 105 deg, 168 deg, 8.4)','-3','30','Room for the corner cap')
    t+=h.outcut('grooves',' + '.join(f'rect(1.4, 1, center: [{x}, 0])' for x in range(-20,30,5)),'-1','30','Grip lines on the base')
    return t
part('grip_front','Grip, label side',grip(True)); part('grip_back','Grip, clip side',grip(False))
f,b=H(True),H(False)
part('corner_cap','Corner cap',OL+'''  material "ABS" (density: 1050 kg/m3, modulus: 2.2 GPa, yield: 40 MPa)
  color "#f08a1c"
  made by injection_mold
  or made by print, material "ABS"
  let face_y = s.half_in + s.wall + s.side_t
'''+f.ext('front_side','outline(0)','0','face_y',False,'Same outside as the rubber','s.lean')+b.ext('back_side','outline(0)','0','face_y',False,'The other side','s.lean')+'''  // Rounded like the rubber
  rims = fillet(edges(front_side.end, front_side.sides) + edges(back_side.end, back_side.sides), 3)
  // Only the upper back corner is kept
  sketch keep_plan on xz { band = arcband(32.6, 105.3 deg, 167.7 deg, 8.2) }
  keep_corner = cut(keep_plan, outside: true)
''' + f.outcut('front_room','outline(s.grip_t)','0','s.half_in + s.wall','Hollow, so it clips over both halves','s.lean') + b.outcut('back_room','outline(s.grip_t)','0','s.half_in + s.wall','The other half','s.lean') + '''  room_edges = fillet(edges(front_room.floor, front_room.walls) + edges(back_room.floor, back_room.walls), 2.5)
''' + f.ext('front_nib','circle(d: 3, center: [32 * cos(136 deg), s.r + 32 * sin(136 deg)])','s.half_in + s.wall + 0.2','0.8',True,'Snaps into the case side','20 deg') + b.ext('back_nib','circle(d: 3, center: [32 * cos(136 deg), s.r + 32 * sin(136 deg)])','s.half_in + s.wall + 0.2','0.8',True,'Snaps into the other side','20 deg') + '''''')
part('lock','Lock slider',OL+'''  material "PA66" (density: 1140 kg/m3, modulus: 1.6 GPa, yield: 50 MPa)
  color "#2b2d31"
  made by injection_mold
  or made by print(process: "SLS"), material "PA12"
  // Wide curved strip that rides on the rails, shown unlocked
  sketch strip_plan on xz { band = arcband(32, -10 deg, 104 deg, 1.4) }
  strip = extrude(strip_plan, 2 * 13.2, both: true)
  // Narrow leg that reaches down into the hollow of the blade
  sketch leg_plan on xz { band = arcband(32, -48 deg, -9 deg, 1.4) }
  leg = extrude(leg_plan, 10, both: true)
  // Thumb button through the window
  sketch button_plan on xz { band = arcband(35.4, 58 deg, 79 deg, 6.6) }
  button = extrude(button_plan, 15, both: true)
  button_edge = fillet(edges(button.start, button.sides, near: [38.7 * cos(68.5 deg), -7.5, s.r + 38.7 * sin(68.5 deg)]) + edges(button.end, button.sides, near: [38.7 * cos(68.5 deg), 7.5, s.r + 38.7 * sin(68.5 deg)]), 1)
  // Thumb scoop, and pockets from both sides that keep the button walls even
  sketch dish_plan on xz { scoop = circle(r: 9, center: [46.2 * cos(68.5 deg), s.r + 46.2 * sin(68.5 deg)]) }
  dish = cut(dish_plan)
  sketch pocket_plan on xz(8) { hollow = arcband(34.2, 60.6 deg, 76.4 deg, 2.6) }
  pocket_front = cut(pocket_plan, depth: 7)
  sketch pocket_back_plan on place(origin: [0, 8, 0], z: [0, 1, 0], x: [-1, 0, 0]) { hollow = mirror(arcband(34.2, 60.6 deg, 76.4 deg, 2.6), across: y) }
  pocket_back = cut(pocket_back_plan, depth: 7)
  // Ridge that clicks into the rails
  sketch nib_plan on xz { nib = circle(r: 0.5, center: [0, s.r + 31.5]) }
  nib = extrude(nib_plan, 2 * 13.2, both: true)
  frame pivot = place(origin: [0, 0, s.r], z: [0, 1, 0], x: [1, 0, 0])
''',o=False)
part('lock_pad','Lock pad',OL+'''  material "TPU, 85 Shore A" (density: 1200 kg/m3, modulus: 20 MPa, yield: 8 MPa)
  color "#c9ccd1"
  made by injection_mold as "Overmould"
  or made by print, material "TPU"
  // Soft foot that grips the blade
  sketch pad_plan on xz { band = arcband(32, -51.1 deg, -48 deg, 1.4) }
  pad = extrude(pad_plan, 10, both: true)
  frame pivot = place(origin: [0, 0, s.r], z: [0, 1, 0], x: [1, 0, 0])
''',o=False)
part('reel','Reel','''  material "POM copolymer" (density: 1410 kg/m3, modulus: 2.7 GPa, yield: 62 MPa)
  color "#d9dce0"
  made by injection_mold
  or made by machine, material "Delrin"
  param wall: length = 1.5 in 1.2..2 "Drum wall"
  param web: length = 1.2 in 1..2 "Side web"
  param half: length = 12.7 in 12..13 "Half width"
  // The blade winds on this drum
  sketch drum_plan on xz(half) { ring = circle(d: s.reel_d) }
  drum = extrude(drum_plan, 2 * half, down: true, draft: 0.25 deg)
  // Holds the spring
  sketch pocket_plan on xz(half) { ring = circle(d: s.reel_d - 2 * wall) }
  pocket = cut(pocket_plan, depth: 2 * half - web, draft: 0.25 deg)
  // Seat that the cover presses into
  sketch seat_plan on xz(half) { ring = circle(d: s.reel_d - 2 * wall + 0.8) }
  seat = cut(seat_plan, depth: web)
  // Turns on the arbor
  sketch bore_plan on xz { bore = circle(d: s.post_d + 0.3) }
  bore = cut(bore_plan)
  // Slot for the outer end of the spring, open on the cover side so it moulds without a slide
  sketch spring_plan on yz { tail = rect(18.9, 1.6, center: [-3.25, 0]) }
  spring_slot = cut(spring_plan, depth: 30)
  // Slot for the blade tail
  sketch tail_plan on place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 1, 0]) { tail = rect(18.9, 1.6, center: [-3.25, 0]) }
  tail_slot = cut(tail_plan, depth: 30)
  frame axis_o = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
''',o=False)
part('reel_cover','Reel cover','''  use reel = part("reel.part")
  material "POM copolymer" (density: 1410 kg/m3, modulus: 2.7 GPa, yield: 62 MPa)
  color "#c6cad0"
  made by injection_mold
  or made by machine, material "Delrin"
  // Closes the reel over the spring, so the spring stays held when the case is open
  sketch plate_plan on xz(reel.half) { ring = circle(d: s.reel_d - 2 * reel.wall + 0.75) - circle(d: s.post_d + 0.4) }
  plate = extrude(plate_plan, reel.web, down: true)
  frame axis_o = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
''',o=False)
part('arbor','Arbor','''  material "PA66-GF30" (density: 1360 kg/m3, modulus: 6.5 GPa, yield: 100 MPa)
  color "#3a3d43"
  made by injection_mold
  or made by print(process: "SLS"), material "PA12"
  let face_y = s.half_in + s.wall + s.side_t
  // Square flange keyed into the case, so the spring has something firm to push against
  sketch flange_plan on xz(face_y - 2.4) { flange = rect(13.2, 13.2, corner: 4.3) }
  flange = extrude(flange_plan, 1.2, down: true)
  flange_edge = fillet(edges(flange.start), 0.9)
  // The reel turns on this
  sketch shank_plan on xz(face_y - 2.4) { shank = circle(d: s.post_d) }
  shank = extrude(shank_plan, face_y - 2.4 + 14.1, down: true)
  // Slot for the inner end of the spring, open at the end so the spring slides in
  sketch slot_plan on place(origin: [0, 14.1, 0], z: [0, 1, 0], x: [1, 0, 0]) { gap = slot(from: [3.1, 0], to: [8, 0], width: 1) }
  spring_slot = cut(slot_plan, depth: 25.6)
  // Pilot for the clip screw, which closes the case at its middle
  sketch pilot_plan on place(origin: [0, 14.1, 0], z: [0, 1, 0], x: [1, 0, 0]) { pilot = circle(d: 2.5) }
  pilot = cut(pilot_plan, depth: 15)
  frame axis_o = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
''',o=False)
part('spring','Return spring','''  material "C100S +QT spring strip" (density: 7850 kg/m3, modulus: 205 GPa, yield: 1700 MPa)
  color "#5c6f86"
  mass 121 g
  made by form as "Coiled strip"
  param strip_t: length = 0.14 in 0.1..0.2 "Strip thickness"
  param strip_w: length = 22 in 18..22.4 "Strip width"
  // rough: the wound strip is one solid ring, sized for 5.0 m at 92% packing, relaxed against the drum
  sketch pack_plan on xz { ring = circle(r: 23.2) - circle(r: 17.2) }
  pack = extrude(pack_plan, strip_w, both: true)
  // Inner turn that runs in to the arbor slot
  sketch lead_plan on xz { lead = stroke([2.8, 0], line([5.6, 0]), spline([[7.5, 5], [2, 10.5], [-8, 9], [-13, 0], [-9, -11], [3, -16], [14, -11.6]]), width: strip_t) }
  lead = extrude(lead_plan, strip_w, both: true)
  // Tab that locks into the reel
  sketch tab_plan on xz { tab = rect(1.4, 0.6, center: [-23.7, 0]) }
  tab = extrude(tab_plan, 12, both: true)
  frame axis_o = place(origin: [0, 0, 0], z: [0, 1, 0], x: [1, 0, 0])
''')
SECT='''  let zc = s.mouth_z
  let tip = s.front_x + s.pulled
  let sect = formula(r, z, is: stroke([-r * sin(s.blade_w / 2 / r * 180 deg / pi), z + r - r * cos(s.blade_w / 2 / r * 180 deg / pi)], arc([r * sin(s.blade_w / 2 / r * 180 deg / pi), z + r - r * cos(s.blade_w / 2 / r * 180 deg / pi)], through: [0, z]), width: s.blade_t))
'''
ticks=[]; red=[]
nums=''
def mk():
    t=[];n=[]
    for k in range(3,96):
        L=2.6 if k%5 else (3.8 if k%10 else 6)
        t.append(f'rect(0.22, {L}, center: [x0 - {k}, {-12.1+L/2:.2f}])')
        if k%5==0: t.append(f'rect(0.22, {3 if k%10 else 4}, center: [x0 - {k}, {12.1-(3 if k%10 else 4)/2}])')
    for c in range(3,10): n.append(f'turn(text("{c}", height: 5, font: bold, at: [0, 0], align: center), 0 deg)')
    return t
t=mk()
part('blade','Blade',SECT+'''  material "C75S +QT strip" (density: 7850 kg/m3, modulus: 205 GPa, yield: 1500 MPa)
  color "#f4d23c"
  mass 107 g
  made by form then coat as "Rolled strip"
  // rough: the 29.9 wound turns are one solid ring, at 85% packing
  sketch coil_plan on xz { ring = circle(r: s.coil_r, center: [0, s.r]) - circle(r: s.reel_d / 2 + 0.02, center: [0, s.r]) }
  coil = extrude(coil_plan, s.blade_w, both: true)
  // The blade opens from flat to curved on its way to the mouth
  sketch flat_end on yz(0.5) { strip = sect(300, s.r - s.coil_r + 0.09) }
  sketch opening_1 on yz(12) { strip = sect(60, zc - 0.45) }
  sketch opening_2 on yz(23) { strip = sect(24, zc - 0.1) }
  sketch curved on yz(34) { strip = sect(s.curve_r, zc) }
  lead = loft([flat_end, opening_1, opening_2, curved])
  // Curved blade outside the case
  sketch run_plan on yz(33.9) { strip = sect(s.curve_r, zc) }
  run = extrude(run_plan, tip - 33.9)
  // Holes for the hook rivets
  sketch rivet_plan on xy(zc - 3) { holes = circle(d: 2.55, center: [tip - 6, 0]) + circle(d: 2.55, center: [tip - 13, 0]) + circle(d: 2.55, center: [tip - 20, 0]) }
  rivet_holes = cut(rivet_plan)
''')
def marks(ks,cs):
    L=[]
    for k in ks:
        a=2.4 if k%5 else (3.6 if k%10 else 5.5); b=2.4 if k%5 else (3.6 if k%10 else 5.5)
        L+=[f'rect(0.25, {a}, center: [x0 - {k}, {-12.6+a/2:.2f}])',f'rect(0.25, {b}, center: [x0 - {k}, {12.6-b/2:.2f}])']
    m=''.join(f'    lines{q} = '+' + '.join(L[q:q+20])+'\n' for q in range(0,len(L),20))
    return m+'\n'.join(f'    n{c} = text("{c}", height: 5, font: bold, at: [x0 - {c*10} + 0.9, -2.5], align: left)' for c in cs)
MARKS=marks(range(27,121),[c for c in range(3,12) if c!=10])
PRED=(SECT+'''  material "Ink, red" (density: 1200 kg/m3)
  color "#c8281e"
  mass 0.01 g
  made by coat as "Offset print"
  let x0 = tip + s.hook_t
  // Every tenth centimetre is red
  sketch film_plan on yz(s.front_x + 1) { film = offset(sect(s.curve_r - 0.09, zc + 0.09), -0.055) }
  film = extrude(film_plan, s.pulled - 1.5)
  sketch marks_plan on xy(zc - 5) {
MARKS
  }
  marks = cut(marks_plan, outside: true)
''').replace('MARKS',marks([],[10]))
part('blade_print','Printed scale',SECT+'''  material "Ink" (density: 1200 kg/m3)
  color "#1d1f22"
  mass 0.1 g
  made by coat as "Offset print"
  let x0 = tip + s.hook_t
  // Thin layer on the hollow side, trimmed to the marks. Zero is the outer face of the hook
  sketch film_plan on yz(s.front_x + 1) { film = offset(sect(s.curve_r - 0.09, zc + 0.09), -0.055) }
  film = extrude(film_plan, s.pulled - 1.5)
  // Millimetre marks and centimetre numbers
  sketch marks_plan on xy(zc - 5) {
MARKS
  }
  marks = cut(marks_plan, outside: true)
'''.replace('MARKS',MARKS))
part('blade_print_red','Printed scale, red',PRED)
part('hook','End hook',SECT+'''  material "HC340LA steel, black zinc" (density: 7850 kg/m3, modulus: 210 GPa, yield: 340 MPa)
  color "#2a2c30"
  made by stamp then bend then coat
  or made by laser then bend, material "304 stainless"
  let ri = s.curve_r - s.blade_t / 2 - 0.02
  let top_c = zc + s.curve_r
  // Tongue, pressed to the same curve as the blade
  sketch tongue_plan on yz(tip - 25) { ring = (circle(r: ri, center: [0, top_c]) - circle(r: ri - s.hook_t, center: [0, top_c])) & rect(21, 12, center: [0, zc + 2]) }
  tongue = extrude(tongue_plan, 25 + s.hook_t)
  // Narrow at the back, full width at the lug
  sketch shape_plan on xy(zc - 5) { shape = polygon([[tip - 25, -4.5], [tip - 8, -4.8], [tip - 2, -10.4], [tip + 2, -10.4], [tip + 2, 10.4], [tip - 2, 10.4], [tip - 8, 4.8], [tip - 25, 4.5]], corner: [4.4, 6, 2, 0, 0, 2, 6, 4.4]) }
  shape = cut(shape_plan, outside: true)
  // Lug that catches the edge of the work, with a nail slot and a scribe notch
  sketch lug_plan on yz(tip) { lug = (rect(20.8, 12.6, center: [0, 6.8], corner: [2, 2, 0, 0]) - circle(r: ri - s.hook_t, center: [0, top_c])) - slot(from: [-3, 3.6], to: [3, 3.6], width: 1.6) - circle(d: 2.4, center: [6.5, 0.5]) }
  lug = extrude(lug_plan, s.hook_t)
  // Slots as long as the hook is thick, so that inside and outside readings agree
  sketch slot_plan on xy(zc - 5) { slots = slot(from: [tip - 6, 0], to: [tip - 6 + s.hook_t, 0], width: 2.6) + slot(from: [tip - 13, 0], to: [tip - 13 + s.hook_t, 0], width: 2.6) + slot(from: [tip - 20, 0], to: [tip - 20 + s.hook_t, 0], width: 2.6) }
  slots = cut(slot_plan)
''')
part('rivet','Hook rivet','''  material "1008 steel, nickel plated" (density: 7850 kg/m3, modulus: 200 GPa, yield: 200 MPa)
  color "#c9ccd1"
  bought
  designation "Semi-tubular rivet 2.5 mm, custom length"
  let grip = s.blade_t + s.hook_t + 0.28
  sketch shank_plan on xy { shank = circle(d: 2.5) }
  shank = extrude(shank_plan, grip)
  sketch low_plan on xy { head = circle(d: 4.4) }
  low_head = extrude(low_plan, 0.6, down: true)
  sketch top_plan on xy(grip) { head = circle(d: 4.2) }
  top_head = extrude(top_plan, 0.6)
  soft = fillet(edges(low_head.end) + edges(top_head.end), 0.4)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
''',o=False)
part('clip','Belt clip','''  material "C75S +QT, black" (density: 7850 kg/m3, modulus: 205 GPa, yield: 1100 MPa)
  color "#2a2c30"
  made by stamp then bend then heat_treat then coat
  or made by laser then bend, material "304 stainless"
  param gauge: length = 1 in 0.8..1.2 "Strip thickness"
  param width: length = 20 in 16..21 "Clip width"
  let y0 = s.half_in + s.wall + s.side_t + gauge / 2
  // Base plate, bend and spring arm in one strip
  sketch side_plan on yz { strip = stroke([y0, 24], line([y0, 49]), arc([y0 + 5.4, 49], center: [y0 + 2.7, 49], way: cw), line([y0 + 3.4, 24]), arc([y0 + 6, 14], radius: 14, way: ccw), width: gauge) }
  strip = extrude(side_plan, width, both: true)
  corners = fillet(edges(strip.side(strip.end_cap), strip.start + strip.end), 3)
  // Screw hole
  sketch screw_plan on xz { hole = circle(d: 3.3, center: [0, s.r]) }
  screw_hole = cut(screw_plan)
  // Lets a screwdriver through the arm
  sketch access_plan on xz(-(y0 + 2)) { hole = slot(from: [0, s.r - 3], to: [0, s.r + 3], width: 7) }
  access = cut(access_plan, depth: 10)
''')
part('screw','Case screw','''  material "Steel, black zinc" (density: 7850 kg/m3)
  color "#8d9299"
  bought
  designation "Thread-forming screw for plastic 3 x 16, pan head, PH1"
  param length: length = 16 in 10..20 "Length"
  sketch shank_plan on xy { shank = circle(d: 3) }
  shank = extrude(shank_plan, length, down: true)
  tip = chamfer(edges(shank.end, shank.sides), 0.8)
  sketch head_plan on xy { head = circle(d: 5.6) }
  head = extrude(head_plan, 2.1)
  dome = fillet(edges(head.end, head.sides), 1)
  // Cross recess
  sketch cross_plan on head.end { cross = rect(3, 0.8) + rect(0.8, 3) }
  cross = cut(cross_plan, depth: 1.3)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
''',uses=False,o=False)
part('label','Label','''  material "PC film, 0.3 mm" (density: 1200 kg/m3)
  color "#26282c"
  made by coat then cut as "Printed label"
  let face_y = s.half_in + s.wall + s.side_t
  sketch disc_plan on xz(face_y - 0.4) { disc = circle(d: 40, center: [0, s.r]) }
  disc = extrude(disc_plan, 0.3)
''')
part('label_print','Label print','''  material "Ink, white" (density: 1200 kg/m3)
  color "#ffffff"
  mass 0.02 g
  made by coat as "Screen print"
  let face_y = s.half_in + s.wall + s.side_t
  // Printed text, blank where your own brand goes
  sketch size_plan on xz(face_y - 0.1) { size = text("5 m", height: 9, font: bold, at: [0, s.r - 6], align: center) }
  size_text = extrude(size_plan, 0.05)
  sketch width_plan on xz(face_y - 0.1) { size = text("25 mm", height: 3.6, font: sans, at: [0, s.r - 12.5], align: center) }
  width_text = extrude(width_plan, 0.05)
  sketch ring_plan on xz(face_y - 0.1) { ring = circle(d: 38, center: [0, s.r]) - circle(d: 35.6, center: [0, s.r]) }
  ring_print = extrude(ring_plan, 0.05)
''')
part('strap','Wrist strap','''  material "Polyester webbing" (density: 900 kg/m3)
  color "#33363b"
  bought
  designation "Polyester webbing loop, 8 x 1 mm, 160 mm"
  // Loops round the bar and trails behind the case
  sketch loop_plan on xz { loop = slot(from: [-29.7, 3.4], to: [-92, 3.4], width: 5.4) - slot(from: [-29.7, 3.4], to: [-92, 3.4], width: 3.4) }
  loop = extrude(loop_plan, 8, both: true)
''',uses=False)
w('main.asm','''
partdown 2
assembly "5 m tape measure" {
  use s = part("sizes.part")
  use case_front = part("case_front.part")
  use case_back = part("case_back.part")
  use grip_front = part("grip_front.part")
  use grip_back = part("grip_back.part")
  use corner_cap = part("corner_cap.part")
  use arbor = part("arbor.part")
  use reel = part("reel.part")
  use reel_cover = part("reel_cover.part")
  use spring = part("spring.part")
  use blade = part("blade.part")
  use hook = part("hook.part")
  use rivets = part("rivet.part", copies: 3)
  use lock = part("lock.part")
  use lock_pad = part("lock_pad.part")
  use label = part("label.part")
  use label_print = part("label_print.part")
  use blade_print = part("blade_print.part")
  use blade_print_red = part("blade_print_red.part")
  use clip = part("clip.part")
  use screws = part("screw.part", copies: 3)
  use strap = part("strap.part")
  let face_y = s.half_in + s.wall + s.side_t
  let tip = s.front_x + s.pulled

  joint j_back = fixed(case_front.o, case_back.o, same_way: true)
  joint j_grip_front = fixed(case_front.o, grip_front.o, same_way: true)
  joint j_grip_back = fixed(case_front.o, grip_back.o, same_way: true)
  joint j_cap = fixed(case_front.o, corner_cap.o, same_way: true)
  frame axle = place(origin: [0, 0, s.r], z: [0, 1, 0], x: [1, 0, 0])
  joint j_arbor = fixed(axle, arbor.axis_o, same_way: true)
  joint j_reel = fixed(axle, reel.axis_o, same_way: true)
  joint j_cover = fixed(axle, reel_cover.axis_o, same_way: true)
  joint j_spring = fixed(axle, spring.axis_o, same_way: true)
  joint j_blade = fixed(case_front.o, blade.o, same_way: true)
  joint j_hook = fixed(case_front.o, hook.o, same_way: true)
  frame rivet_0 = place(origin: [tip - 6, 0, s.mouth_z - s.blade_t / 2 - 0.01], z: [0, 0, 1], x: [1, 0, 0])
  joint j_rivet_0 = fixed(rivet_0, rivets[0].seat, same_way: true)
  frame rivet_1 = place(origin: [tip - 13, 0, s.mouth_z - s.blade_t / 2 - 0.01], z: [0, 0, 1], x: [1, 0, 0])
  joint j_rivet_1 = fixed(rivet_1, rivets[1].seat, same_way: true)
  frame rivet_2 = place(origin: [tip - 20, 0, s.mouth_z - s.blade_t / 2 - 0.01], z: [0, 0, 1], x: [1, 0, 0])
  joint j_rivet_2 = fixed(rivet_2, rivets[2].seat, same_way: true)
  // Push the thumb button towards the mouth to lock
  joint lock_slide = revolute(axle, lock.pivot, same_way: true, limit: 0..17 deg, at: 0 deg)
  joint j_pad = fixed(lock.pivot, lock_pad.pivot, same_way: true)
  joint j_label = fixed(case_front.o, label.o, same_way: true)
  joint j_label_print = fixed(case_front.o, label_print.o, same_way: true)
  joint j_scale = fixed(case_front.o, blade_print.o, same_way: true)
  joint j_scale_red = fixed(case_front.o, blade_print_red.o, same_way: true)
  joint j_clip = fixed(case_front.o, clip.o, same_way: true)
  frame front_screw = place(origin: [31.6, 8.5, 17], z: [0, 1, 0], x: [1, 0, 0])
  frame rear_screw = place(origin: [-30, 8.5, 12], z: [0, 1, 0], x: [1, 0, 0])
  frame middle_screw = place(origin: [0, face_y + 1, s.r], z: [0, 1, 0], x: [1, 0, 0])
  joint j_screw_a = fixed(front_screw, screws[0].seat, same_way: true)
  joint j_screw_b = fixed(rear_screw, screws[1].seat, same_way: true)
  joint j_screw_c = fixed(middle_screw, screws[2].seat, same_way: true)
  joint j_strap = fixed(case_front.o, strap.o, same_way: true)
  fit threads = threaded(screws, case_front)
  fit clip_thread = threaded(screws, arbor)
  pose locked = [lock_slide: 17 deg]
}''')
import json
open(P+'/design.json','w').write(json.dumps({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-24T14:00:00Z"},"title":"5 m tape measure","units":"engineering","couldInjure":True,"risks":[],"suggest":[{"title":"Try it","about":"Pull, lock and release the blade"},{"title":"Build it","about":"Assembly line order, part by part"},{"title":"Drop it","about":"Estimate: a fall onto concrete"}]}))

def test(n,d): open(f'{P}/{n}.test.txt','w').write(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
T=158.5
test('hook_pull',{"title":"Hook pull 60 N","format":"3.0","target":1.5,"down":[0,0,-1],"body":"hook",
 "clamps":[{"name":"Front rivet","faces":[[T-7.3,0,8.05]]},{"name":"Middle rivet","faces":[[T-14.3,0,8.05]]},{"name":"Rear rivet","faces":[[T-21.3,0,8.05]]}],
 "forces":[{"name":"Edge of the work","faces":[[T,-5,2.5]],"newtons":[60,0,0]}],"inputs":["hook.ysize"]})
test('clip_bend',{"title":"Clip on a belt","format":"3.0","target":1.3,"down":[0,0,-1],"body":"clip",
 "clamps":[{"name":"Case face","faces":[[5,16.7,30]]}],
 "forces":[{"name":"Thick belt","spot":[0,22.2,17],"newtons":[0,20,0]}],"inputs":["clip.gauge^3","clip.width"]})
test('arbor_twist',{"title":"Spring on arbor","format":"3.0","target":2,"down":[0,0,-1],"body":"arbor",
 "clamps":[{"name":"Square seat","faces":[[0,-13.25,6.6],[0,-13.25,-6.6],[6.6,-13.25,0],[-6.6,-13.25,0]]}],
 "forces":[{"name":"Spring torque","faces":[[3.9,0,0.5]],"newtons":[0,0,0],"torque_Nmm":[0,110,0]}],"allowances":[{"name":"creep and damp","strength":0.4,"stiffness":0.4}],"inputs":["spring.strip_t^2","spring.strip_w"]})
test('stand_on',{"title":"Kneeling on it","format":"3.0","target":1.5,"down":[0,1,0],"body":"case_front",
 "clamps":[{"name":"Other half","faces":[[-34.5,0,30],[5,0,2],[35.7,0,20]]},{"name":"Arbor across the case","faces":[[0,-14.4,36.5]],"rests":True}],
 "forces":[{"name":"Knee","faces":[[12,-16.3,36.5]],"newtons":[0,400,0]}],"inputs":["case_front.xsize"]})

open(P+'/try_it.tab.txt','w').write(json.dumps({"title":"Try it","about":"Hook a panel, then lock the blade","show":"world","format":"3.154","physics":8,"result":"simulated","place":"workbench",
 "design":{"at":[-125,0,0],"flexible":["lock","blade","blade_print","blade_print_red","lock_pad","strap","spring"]},
 "joints":{"lock_slide":{"friction":"0.08 N·m","sound":"ratchet"}},
 "grips":{"design":{"kind":"claw","at":[-6,0,45],"from":[-0.3,0,1],"thumb":[0,-1,0]},"lock":{"kind":"finger","at":[14.5,0,73],"from":[0.35,0,1]}},
 "props":{"panel":{"material":"Plywood","grams":"75 g","at":["blade.xmax - 56",0,3],"shapes":[{"box":[110,140,5.6],"round":0.6,"color":"#d8b684"}]},
  "pencil":{"model":"pencil","at":[60,-120,0],"turn":[0,0,20]}},
 "camera":{"from":[24,26],"at":[25,0,30],"span":400},
 "scenes":[
 {"title":"Hook and lock","seconds":7,"expect":["design stays upright","design on floor","panel on floor"],"inputs":["100 mm <= blade.xmax <= 220 mm"],
  "steps":[{"t":0.4,"for":2.4,"carry":"design","to":[0,0,0.5],"lift":28,"button":"Hook the panel"},
   {"t":3.6,"for":0.9,"drive":"lock_slide","to":17,"grip":"lock","steady":True,"button":"Lock the blade"},
   {"t":5.6,"for":0.9,"drive":"lock_slide","to":0,"grip":"lock","steady":True,"button":"Release it"}]}]},ensure_ascii=False,indent=1))
open(P+'/saved-views.json','w').write(json.dumps({"views":[{"name":"Exploded","explode":0.7},{"name":"Inside","look":"front","section":{"axis":"y","at":0.5}},{"name":"See-through","ghost":True}]}))
mk=lambda parts,*st: {"parts":[p+'.part' for p in parts],"steps":[dict(zip(("title","note","do"),s)) for s in st]}
inj=lambda d:{"tool":"injection_molder","from":d}
build={"title":"Build it","about":"Factory order, from strip and pellets to a tested tape","show":"build","format":"3.154",
"buy":[{"name":"C75S +QT strip, 0.10 × 25 mm, edges deburred","parts":["blade.part"],"note":"5.15 m per tape. Thin-gauge hardness needs a supplier certificate.","count":1},
 {"name":"C100S +QT strip, 0.14 × 22 mm, rounded edges","parts":["spring.part"],"note":"5.0 m per tape","count":1},
 {"name":"HC340LA sheet, 0.9 mm","parts":["hook.part"],"count":1},{"name":"C75S strip, 1.0 mm","parts":["clip.part"],"count":1},
 {"name":"PC/ABS pellets","parts":["case_front.part","case_back.part"],"count":1},{"name":"SEBS TPE pellets, grade that bonds to PC/ABS","parts":["grip_front.part","grip_back.part"],"count":1},
 {"name":"ABS pellets, orange","parts":["corner_cap.part"],"count":1},{"name":"POM pellets","parts":["reel.part","reel_cover.part"],"count":1},{"name":"PA66 and PA66-GF30 pellets","parts":["lock.part","arbor.part"],"count":1},
 {"name":"TPU pellets, 85 Shore A","parts":["lock_pad.part"],"count":1},{"name":"Yellow paint, black and red ink, nylon clear coat"},{"name":"Light spring oil"}],
"tools":["Torque screwdriver, PH1","Spring winder","Rivet press","50 N pull tester"],
"inputs":["22 mm <= blade.xmax <= 260 mm"],
"making":[
 mk(["case_front","case_back"],("Mould both case halves","PC/ABS, dried 4 h at about 100 °C.\nOpens straight along the width, so no slides.",inj("+y"))),
 mk(["grip_front","grip_back"],("Mould the rubber over the case","TPE goes in while the case half sits in the second mould.",inj("-y"))),
 mk(["corner_cap"],("Mould the corner cap","The two small snap nibs strip off the core.",inj("-x"))),
 mk(["arbor"],("Mould the arbor","30% glass-filled nylon. Keep the slot free of flash.",inj("+y"))),
 mk(["reel","reel_cover"],("Mould the reel and cover","POM. Both slots are open on the cover side.",inj("-y"))),
 mk(["lock"],("Mould the lock slider","PA66. Pockets under the button keep the walls even.",inj("+y"))),
 mk(["lock_pad"],("Mould the soft foot onto the lock","TPU over the end of the leg.",inj("+y"))),
 mk(["hook"],("Stamp and bend the hook","Pierce, blank, curve and bend in one progressive die.\nLug square to the tongue within 0.05 mm."),("Plate it black","Trivalent black zinc.",{"tool":"dip_tank","on":"all"})),
 mk(["clip"],("Stamp the clip blank","Pierce the screw and access holes in the same hit."),("Bend it to shape","Overbend, since it springs back.",{"tool":"bending_machine"}),("Harden and temper it","Aim for about 42 to 48 HRC.",{"tool":"kiln","does":"heat_treat"}),("Black finish","Bake after any plating, against hydrogen cracking.",{"tool":"dip_tank","on":"all"})),
 mk(["spring"],("Form the spring","Pre-wind the strip backwards so it always pulls home.\nForm both end tabs.")),
 mk(["blade"],("Roll the curve into the strip","Curve radius {sizes.curve_r as length}. Coat and print come before this.".replace("{sizes.curve_r as length}","15 mm")),("Coat both sides","Primer, yellow, print, then nylon clear.")),
 mk(["blade_print","blade_print_red"],("Print the scale","Under 50 N pull at 20 °C, from a calibrated drum.")),
 mk(["label","label_print"],("Print and cut the label","Your own brand and the class mark go here.",{"tool":"roller","does":"coat","on":"all"}),("Die cut the disc","",{"tool":"knife","does":"cut","on":"outline"}))],
"flexible":["spring","blade","strap"],
"steps":[
 {"title":"Drop the spring into the reel","note":"Wear a face shield: the wound spring holds real energy.\nOuter tab goes in the reel slot.","moves":[{"on":"reel","up":"-y"},{"add":"spring","on":"reel","from":"-y"}]},
 {"title":"Press the cover on","note":"This closes the cassette, so the spring should stay in it from here on.","moves":[{"add":"reel_cover","on":"reel","from":"-y","by":"press"}]},
 {"title":"Wind the blade onto the reel","note":"Tail in the second slot.\nHollow side faces out.","moves":[{"add":"blade","on":"reel","from":"-y"},{"add":"blade_print","on":"blade","from":"+z"},{"add":"blade_print_red","on":"blade","from":"+z"}]},
 {"title":"Rivet the hook on","note":"The hook must slide 0.9 mm, the same as its own thickness.\nCheck with a go/no-go gauge.","moves":[{"add":"hook","on":"blade","from":"+z"},{"add":"rivets","on":"hook","from":"-z","by":"press"}]},
 {"title":"Seat the arbor in the front half","note":"Push it square into its seat.","moves":[{"on":"case_front","up":"+y"},{"add":"grip_front","on":"case_front","from":"-y"},{"add":"arbor","on":"case_front","from":"+y"}]},
 {"title":"Slide the reel onto the arbor","note":"Turn it until the spring's inner tab drops into the slot.","moves":[{"add":"reel","on":"arbor","from":"+y"}]},
 {"title":"Fit the lock and strap","note":"The lock rides behind the rail. The strap loops over its bar.","moves":[{"add":"lock","on":"case_front","from":"+y"},{"add":"lock_pad","on":"lock","from":"+y"},{"add":"strap","on":"case_front","from":"+y"}]},
 {"title":"Wind up the spring","note":"About 5 pre-turns, then lead the blade out of the mouth.\nHold the reel until the case is shut.","show":["reel","blade"]},
 {"title":"Close the case with two screws","note":"0.5 N·m, to be confirmed on moulded parts.","moves":[{"add":"case_back","on":"case_front","from":"+y"},{"add":"grip_back","on":"case_back","from":"+y"},{"add":"screws[0]","on":"case_back","from":"+y","by":"screw"},{"add":"screws[1]","on":"case_back","from":"+y","by":"screw"}]},
 {"title":"Screw on the clip","note":"This third screw pulls the middle of the case together.","moves":[{"add":"clip","on":"case_back","from":"+y"},{"add":"screws[2]","on":"clip","from":"+y","by":"screw"}]},
 {"title":"Snap on the corner cap","note":"Two nibs click into the case sides.","moves":[{"add":"corner_cap","on":"case_front","from":[-0.72,0,0.69],"by":"snap"}]},
 {"title":"Stick the label in","note":"","moves":[{"add":"label","on":"case_front","from":"-y"},{"add":"label_print","on":"label","from":"-y"}]},
 {"title":"Test every tape","note":"Full pull and return, lock hold at 10 N, hook slide gauge.\nSample the length at 1, 3 and 5 m.","show":["blade","hook","lock"]}]}
for m in build["making"]:
    for s in m["steps"]:
        if not s.get("note"): s.pop("note",None)
for s in build["steps"]:
    if not s.get("note"): s.pop("note",None)
open(P+'/build_it.tab.txt','w').write(json.dumps(build,ensure_ascii=False,indent=1))
