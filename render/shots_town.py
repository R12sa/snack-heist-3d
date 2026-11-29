# Shots for the story "In This Town, Everyone Hated Me for No Reason" (town maker: seed 11, suburb, day).
# Main street: the sidewalk on the north side of the centre block, z = 33 (y = 0.4).
# Camera usually stands on the road in front (z 40-52) and looks toward -z. x grows to the right.
import math, random, bpy
from lib import *
from mathutils import Vector

PI = math.pi
E, Wd = .95, -.95            # 3/4 turn toward the camera: facing east / west
WY = .4                      # sidewalk height
SW = 33.0                    # sidewalk line (z)
SHOTS_T = {}
CAR = {}
XARMS = dict(armL=-1.0, armR=-1.0, armLyaw=1.3, armRyaw=-1.3, elbowL=-1.6, elbowR=-1.6)   # arms crossed

# ---------------------------------------------------------------- helpers
def cam(G, *a, **k): look(G['cam'], *a, **k)

def close(G, ch, dist=4.5, ang=0., dy=.3, fov=30, tdy=0., t=0., shake=0.):
    h = ch.headpos(); yaw = ch.facing() + ang
    p = h + V(math.sin(yaw) * dist, dy, math.cos(yaw) * dist)
    look(G['cam'], p.x, p.y, p.z, h.x, h.y + tdy, h.z, fov, shake=shake, t=t)

def chest(obj, ch, fwd=1.3, up=3.0):
    bpy.context.view_layer.update()
    obj.location = ch.body.matrix_world @ Vector((0, -fwd, up - .9)); obj.rotation_euler = (0, 0, ch.root.rotation_euler.z)

def hold(obj, ch, arm='R', off=(0, -.1, -2.3), rot=None):
    bpy.context.view_layer.update()
    h = getattr(ch, 'handR' if arm == 'R' else 'handL', None)
    if h is not None: obj.location = h.matrix_world @ Vector((0, off[1] - .1, -.15))
    else: obj.location = (ch.armR if arm == 'R' else ch.armL).matrix_world @ Vector(off)
    if rot is not None: obj.rotation_euler = rot

def handpos(ch, arm='R'):
    bpy.context.view_layer.update()
    h = ch.handR if arm == 'R' else ch.handL
    return h.matrix_world.translation.copy()

def fill(G, x, y, z, e=500, col=0xfff2dd):
    G['kfill'].location = B(x, y, z); G['kfill'].data.energy = e; G['kfill'].data.color = srgb(col)

def vis(o, v):
    for x in [o] + list(o.children_recursive):
        if x.type in ('MESH', 'FONT', 'CURVE'): x.hide_render = not v

def show(G, name, loc=None, rot=None):
    o = G['TP'][name]; vis(o, True)
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o

def wk(ch, x, z, yaw, moving, y=WY, crouch=0., **ex):
    ch.pose(V(x, y, z), yaw, x * .9, .7 if moving else 0, crouch, **ex)

def crowd(G):
    f = G['TF']; return [f['f1'], f['f2'], f['f3'], f['kmom'], f['teacher']]

def glare(G, t, xs, z=SW, yaw=Wd, face='angry', point=True, n=5):
    for i, (c, x) in enumerate(zip(crowd(G)[:n], xs)):
        c.pose(V(x, WY, z), yaw, 0, 0, 0, armR=-1.45 if point else -.15, headY=.12 * math.sin(t * 3 + i), headX=-.05)
        c.setface(face)

def cheer(G, t, xs, z=SW, yaw=0., n=5):
    for i, (c, x) in enumerate(zip(crowd(G)[:n], xs)):
        hop = abs(math.sin(t * 7 + i * 1.3)) * .7
        c.pose(V(x, WY, z), yaw, 0, 0, 0, armL=-2.9, armR=-2.9, armLz=.3, armRz=-.3, bodyZ=hop, headX=-.1)
        c.setface('happy')

def shot(fn):
    def w(t, G, L):
        for o in G['TP'].values(): vis(o, False)
        fn(t, G, L)
    SHOTS_T[fn.__name__] = w
    return w

# ---------------------------------------------------------------- props
def make_sign(name, lines, w, h, board=0x2f4a6b, size=1.4):
    root = empty(name)
    rbox(name + '_board', w, .4, h, board, root, (0, 0, h / 2 + 3), r=.1)
    for x in (-w * .38, w * .38): rbox(name + '_post', .5, .5, 3.5, 0x5a3e2b, root, (x, 0, 1.75), r=.05)
    n = len(lines)
    for i, (txt, col) in enumerate(lines):
        cu = bpy.data.curves.new(name + str(i), 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .08
        o = bpy.data.objects.new(name + '_t' + str(i), cu); link(o); o.parent = root
        o.location = (0, -.28, 3 + h / 2 + (n - 1) * size * .65 - i * size * 1.3); o.rotation_euler = (PI / 2, 0, 0)
        o.data.materials.append(mat(col, .4, 0, 1.2))
    return root

def make_car():
    c = empty('pcar')
    rbox('pc_body', 4.4, 9.5, 2.0, 0xf2f2f2, c, (0, 0, 1.6), r=.3)
    rbox('pc_stripe', 4.45, 9.55, .6, 0x1c2f6a, c, (0, 0, 1.3), r=.1)
    rbox('pc_cabin', 3.8, 4.6, 1.5, 0x2a3440, c, (0, .4, 3.1), r=.3)
    for sx in (-1, 1):
        for sy in (-1, 1): rbox('pc_wh', .8, 1.7, 1.7, 0x161616, c, (2.2 * sx, 3.0 * sy, .85), r=.2)
    CAR['lr'] = rbox('pc_red', 1.4, .8, .5, 0xff2020, c, (-.9, .4, 4.0), r=.1, emit=6)
    CAR['lb'] = rbox('pc_blue', 1.4, .8, .5, 0x2060ff, c, (.9, .4, 4.0), r=.1, emit=6)
    return c

def make_frame():
    f = empty('frame')
    W, H = 3.4, 3.4
    rbox('fr_t', W, .3, .3, 0x7a4a24, f, (0, 0, H / 2), r=.05); rbox('fr_b', W, .3, .3, 0x7a4a24, f, (0, 0, -H / 2), r=.05)
    rbox('fr_l', .3, .3, H, 0x7a4a24, f, (-W / 2, 0, 0), r=.05); rbox('fr_r', .3, .3, H, 0x7a4a24, f, (W / 2, 0, 0), r=.05)
    rbox('fr_back', W, .1, H, 0xdfe7ee, f, (0, .2, 0), r=0)
    return f

def setup(G):
    """create town-story props once, hidden; called by render.py after build()"""
    F = {c.name: c for c in G['friends']}; G['TF'] = F
    TP = {}
    bag = empty('bag'); rbox('bag_b', 1.5, 1.0, 1.7, 0xc89b5e, bag, (0, 0, 0), r=.08)
    cylz('bag_leek', .12, 1.1, 0x4caf50, bag, (.3, 0, 1.2)); sph('bag_apple', .3, 0xe02b2b, bag, (-.3, 0, .95))
    TP['bag'] = bag
    for i in range(5):
        ph = empty('phone%d' % i); rbox('ph_b', .55, .12, .95, 0x1a1a1a, ph, (0, 0, 0), r=.05); rbox('ph_s', .45, .04, .8, 0x6ec6ff, ph, (0, -.07, 0), r=.02, emit=2.5)
        TP['phone%d' % i] = ph
    bill = empty('bill')
    for i in range(3): rbox('bill_%d' % i, 1.5, .8, .05, 0x4caf50, bill, (0, 0, i * .06), r=.01)
    rbox('bill_band', .3, .82, .2, 0xf2f2f2, bill, (0, 0, .08), r=.01)
    TP['bill'] = bill
    TP['car'] = make_car()
    TP['frame'] = make_frame()
    case = empty('case'); rbox('case_b', 1.7, .55, 1.2, 0x5a3a1e, case, (0, 0, 0), r=.1); rbox('case_h', .7, .15, .35, 0x222222, case, (0, 0, .7), r=.05)
    TP['case'] = case
    pod = empty('podium'); rbox('pod_b', 6.2, 5.0, 2.2, 0x8a5a2b, pod, (0, 0, 1.1), r=.15); rbox('pod_t', 6.4, 5.2, .25, 0xc9a06a, pod, (0, 0, 2.2), r=.08)
    TP['podium'] = pod
    doc = empty('doc'); rbox('doc_p', 1.8, .08, 2.4, 0xffffff, doc, (0, 0, 0), r=.02); rbox('doc_l', 1.2, .04, .12, 0x333333, doc, (0, -.05, .5), r=0)
    rbox('doc_l2', 1.2, .04, .12, 0x333333, doc, (0, -.05, .1), r=0); rbox('doc_s', .5, .04, .12, 0x2a5fd6, doc, (.3, -.05, -.7), r=0)
    TP['doc'] = doc
    TP['sign1'] = make_sign('sign1', [('NEW MAYOR', 0xffffff), ('TAXES +500%', 0xff5050)], 11, 5.5)
    TP['sign2'] = make_sign('sign2', [('VOTE FOR ME', 0xffd34d)], 9, 3.2, board=0x3b7bff, size=1.3)
    cf = empty('confetti'); rnd = random.Random(5); G['CF'] = []
    for i in range(44):
        p = rbox('cf%d' % i, .45, .45, .06, rnd.choice([0xff4b4b, 0xffd34d, 0x4bd0ff, 0x7dff8a, 0xff8ab8, 0xffffff]), cf, (0, 0, 0), r=0, emit=1.2)
        G['CF'].append((p, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, 1), rnd.uniform(-6, 6)))
    TP['confetti'] = cf
    # mayor outfit: top hat + gold sash
    G['TF']['twinS'].body.scale = (.42,) * 3; G['TF']['twinS'].S = .42
    d = G['dad']
    cylz('dad_brim', .95, .12, 0x161616, d.head, (0, 0, 1.2)); cylz('dad_hat', .6, .95, 0x161616, d.head, (0, 0, 1.7)); cylz('dad_band', .62, .2, 0xc8102e, d.head, (0, 0, 1.4))
    rbox('dad_sash', 2.06, 1.06, .3, 0xffd34d, d.body, (0, 0, 3.0), r=.08)
    G['TP'] = TP
    for o in TP.values(): vis(o, False)
    # bake bevels so frames are not re-evaluated
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.modifiers]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me

# ---------------------------------------------------------------- shots
@shot
def t_hook(t, G, L):
    k = t / L; kid = G['kid']
    kid.pose(V(-3.5, WY, SW), E, headY=.15 * math.sin(t * 2)); kid.setface('scared')
    glare(G, t, (3.2, 6.2, 9.2, 12.2, 15.2))
    cam(G, lerp(9, 6.0, k), 5.8, 48, 5.5, 4.4, 33, lerp(56, 48, k), t=t)

@shot
def t_arrive(t, G, L):
    kid = G['kid']; k = seg(t, 0, L)
    x = lerp(-26, 4, k)
    wave = -2.7 + .4 * math.sin(t * 9) if t > .7 else 0
    wk(kid, x, SW, PI / 2, True, armR=wave); kid.setface('happy')
    cam(G, x + 7, 5.0, 47, x + 3.5, 4.2, 33, 42, t=t)

@shot
def t_bag(t, G, L):
    kid, lady, bag = G['kid'], G['TF']['f2'], show(G, 'bag')
    moving = t > 1.1; x2 = 0 + 8 * seg(t, 1.1, L)
    kx = lerp(-16, -2.4, easeOut(seg(t, 0, .95))) if t < 1.1 else -2.4 + 8 * seg(t, 1.1, L)
    wk(lady, x2, SW, PI / 2, moving, armL=-1.0, armR=-1.0, armLz=.25, armRz=-.25) if t < 1.0 else wk(lady, x2, SW, PI / 2, moving, armL=-.2, armR=-.2)
    lady.setface('scared' if t < 1.0 else 'happy')
    wk(kid, kx, SW, PI / 2, t < .95 or moving, armL=-1.0 * seg(t, .9, 1.1), armR=-1.0 * seg(t, .9, 1.1), armLz=.25 * seg(t, .9, 1.1), armRz=-.25 * seg(t, .9, 1.1)); kid.setface('happy')
    chest(bag, lady if t < 1.0 else kid)
    cx = -1 + 4 * seg(t, 1, L)
    cam(G, 4 + cx * .4, 5.0, 46.5, cx, 4.3, 33, 42, t=t)

@shot
def t_cops(t, G, L):
    kid, lady, cop, bag = G['kid'], G['TF']['f2'], G['TF']['cop'], show(G, 'bag')
    kid.pose(V(0, WY, SW), E, armL=-1.0, armR=-1.0, armLz=.25, armRz=-.25, headY=.2 * math.sin(t * 7)); kid.setface('shock'); chest(bag, kid)
    lady.pose(V(5.2, WY, SW), Wd, armL=-2.4, armR=-1.5, armLz=-.3); lady.setface('angry')
    ph = show(G, 'phone0'); hold(ph, lady, 'L', (0, -.1, -2.3), rot=(0, 0, 0)); ph.location.z += .15
    k = seg(t, 0, L * .85)
    cop.walk([V(-12, 0, 45), V(-8, WY, 36), V(-3, WY, 33.5)], k, 1.1, 1.0); cop.setface('angry')
    car = show(G, 'car', B(-17, 0, 43.5), (0, 0, E))
    on = int(t * 6) % 2 == 0; CAR['lr'].hide_render = not on; CAR['lb'].hide_render = on
    cam(G, -1.5, 5.2, 46, 0, 4.4, 33.5, 50, t=t)

@shot
def t_money(t, G, L):
    kid, ch = G['kid'], G['TF']['child']
    kid.pose(V(-1.8, WY, SW), E, armR=-1.5); kid.setface('happy')
    ch.pose(V(1.9, WY, SW), Wd, armR=-1.5 * seg(t, .5, 1.0)); ch.setface('happy')
    b = show(G, 'bill'); a, c = handpos(kid), handpos(ch); b.location = a.lerp(c, seg(t, .3, 1.0)) + Vector((0, 0, .1 * math.sin(t * 6)))
    cam(G, 0, 4.2, 44, 0, 3.8, 33, 34, t=t)

@shot
def t_kidnap(t, G, L):
    kid, ch, km = G['kid'], G['TF']['child'], G['TF']['kmom']
    kid.pose(V(-1.8, WY, SW), E, armL=-2.9, armR=-2.9, armLz=.2, armRz=-.2, headX=-.05); kid.setface('shock')
    p = seg(t, .6, L)
    if t < .6:
        km.pose(V(8, WY, SW), Wd, armR=-1.45, headY=.1 * math.sin(t * 9)); km.setface('angry')
        ch.pose(V(2.2, WY, SW), Wd); ch.setface('happy')
    else:
        x = 8 + 10 * p
        km.pose(V(x, WY, SW), E, x * .9, .8, 0, armL=-1.2, headY=-.9); km.setface('angry')
        ch.pose(V(x - 2.0, WY, SW), E, x * .9, .8); ch.setface('scared')
    cam(G, 4, 5.0, 46, 4.5, 4.3, 33, 46, t=t)

@shot
def t_dog(t, G, L):
    kid, own, cat = G['kid'], G['TF']['f1'], G['cat']
    kid.pose(V(-1.5, WY, SW), E, armL=-1.2, armR=-1.2, armLz=.3, armRz=-.3); kid.setface('shock')
    own.pose(V(3.6, WY, SW), Wd, armR=-1.45, headY=.1 * math.sin(t * 8)); own.setface('angry')
    bpy.context.view_layer.update()
    c = kid.body.matrix_world @ Vector((0, -1.3, 2.7))
    cat.root.scale = (1.35,) * 3
    cat.pose(V(0, 0, 0), 0.2, sit=0, headX=-.1, tailT=t, mouth=0)
    cat.root.location = (c.x, c.y, c.z - 1.15)
    cam(G, 1, 4.6, 44, 1, 3.9, 33, 38, t=t)

@shot
def t_done(t, G, L):
    kid = G['kid']; k = t / L
    kid.pose(V(0, WY, SW), 0, **XARMS, headY=.2 * math.sin(t * 5) * (1 - k)); kid.setface('angry')
    close(G, kid, lerp(7.5, 5.8, k), 0, .3, 32, t=t)

@shot
def t_school(t, G, L):
    kid = G['kid']; k = seg(t, 0, L - .8)
    x = lerp(-118, -97, k)
    sit = seg(t, L - .8, L - .2)
    wk(kid, x, 127, PI / 2, k < 1, crouch=.9 * sit); kid.setface('smile' if sit < .5 else 'happy')
    cam(G, lerp(-108, -100, k), 9.0, 149, -97, 8.5, 120, 50, t=t)

@shot
def t_suspend(t, G, L):
    kid, tc = G['kid'], G['TF']['teacher']
    tc.pose(V(-94, WY - .05, 123.2), 0, armR=-1.5 - .15 * math.sin(t * 9), armL=-.3); tc.setface('angry')
    kid.pose(V(-98.5, WY - .05, 123.2), PI / 2); kid.setface('shock')
    close(G, tc, lerp(7.6, 6.4, t / L), .1, .2, 32, t=t)

@shot
def t_forwhat(t, G, L):
    kid = G['kid']
    kid.pose(V(-98.5, WY - .05, 123.2), 0, headZ=.18 * math.sin(t * 5)); kid.setface('shock')
    close(G, kid, lerp(6.2, 5.2, t / L), 0, .25, 30, t=t)

@shot
def t_suspicious(t, G, L):
    tc = G['TF']['teacher']
    tc.pose(V(-94, WY - .05, 123.2), 0, **XARMS, headX=.05); tc.setface('evil')
    close(G, tc, lerp(7.2, 5.6, t / L), 0, .2, 30, t=t)

@shot
def t_locked(t, G, L):
    kid, mom = G['kid'], G['mom']
    mom.pose(V(0, .35, 22.9), 0, **XARMS); mom.setface('evil')
    kid.pose(V(-3.0, .35, 26.2), .3, armL=-.5, armR=-.5, headX=.1, headZ=.12 * math.sin(t * 4)); kid.setface('scared')
    cam(G, lerp(4.5, 3, t / L), 6.5, 37.5, -1.2, 3.9, 25, 38, t=t)

@shot
def t_chat(t, G, L):
    kid = G['kid']
    kid.pose(V(-4, WY, SW), E, headY=.15 * math.sin(t * 2)); kid.setface('scared')
    xs = (3, 6.4, 9.8, 13.2, 16.6)
    for i, (c, x) in enumerate(zip(crowd(G), xs)):
        c.pose(V(x, WY, SW), Wd, armR=-1.75, headX=.3 + .05 * math.sin(t * 3 + i)); c.setface('evil' if i % 2 else 'angry')
        p = show(G, 'phone%d' % i); hold(p, c, 'R', (0, -.1, -2.3), rot=(.3, 0, 0)); p.location.z += .25
    cam(G, -12 + 2 * t / L, 4.2, 38.5, 8, 4.6, 33, 44, t=t)

@shot
def t_mayor(t, G, L):
    kid, dad = G['kid'], G['dad']; k = seg(t, 0, L)
    dad.pose(V(16, WY, SW), Wd, armL=-.3, armR=-.3); dad.setface('happy')
    x = lerp(-20, 10, easeOut(k))
    wk(kid, x, SW, PI / 2, k < 1, armR=-.2); kid.setface('angry')
    cam(G, 2, 5.2, 52, lerp(-2, 3, k), 4.3, 33, 46, t=t)

@shot
def t_taxes(t, G, L):
    dad = G['dad']
    dad.pose(V(16, WY, SW), 0, armR=-1.9 + .25 * math.sin(t * 8), armL=-.3, headX=.05); dad.setface('angry')
    close(G, dad, lerp(7.8, 6.2, t / L), 0, .3, 30, t=t)

@shot
def t_moved(t, G, L):
    kid = G['kid']
    kid.pose(V(0, WY, SW), 0, armL=-.3, armR=-.3, headZ=.15 * math.sin(t * 6)); kid.setface('shock' if t < L * .6 else 'angry')
    close(G, kid, lerp(6.0, 4.8, t / L), 0, .25, 28, t=t)

@shot
def t_photo(t, G, L):
    dad, tw = G['dad'], G['TF']['twinS']; k = t / L
    dad.pose(V(16, WY, SW), 0, armL=-1.4, armR=-1.4, armLz=.3, armRz=-.3); dad.setface('evil')
    fy = WY + 4.7; fz = SW + 2.4
    show(G, 'frame', B(16, fy, fz), (0, 0, 0))
    tw.pose(V(16, fy - 1.45, fz - .2), 0); tw.setface('happy')
    cam(G, lerp(19, 16.4, k), lerp(WY + 5.6, fy - .2, k), lerp(SW + 10, SW + 9.0, k), 16, lerp(fy, fy - .4, k), fz, lerp(34, 27, k), t=t)

@shot
def t_sign(t, G, L):
    tw, case = G['TF']['twin'], show(G, 'case'); k = t / L
    show(G, 'sign1', B(4.5, WY, SW - .5), (0, 0, 0))
    tw.pose(V(-4.2, WY, SW), 0, armR=-.1, armL=-.9, armLyaw=-.2); tw.setface('evil')
    hold(case, tw, 'R', (0, -.1, -2.3)); case.location.z -= .55
    cam(G, lerp(-1, 1.0, k), 3.8, 47, lerp(0, 1.0, k), 5.4, 33, lerp(44, 38, k), t=t)

@shot
def t_twin(t, G, L):
    kid, tw = G['kid'], G['TF']['twin']; k = t / L
    show(G, 'sign1', B(11, WY, SW - .5), (0, 0, 0))
    kid.pose(V(-2.6, WY, SW), 0, armL=-.2, armR=-.2); kid.setface('shock')
    tw.pose(V(2.6, WY, SW), 0, armL=-.2, armR=-.2, headZ=.1 * math.sin(t * 2)); tw.setface('evil')
    cam(G, lerp(4, 2.5, k), 4.5, 45, 3.5, 4.4, 33, lerp(44, 38, k), t=t)

@shot
def t_thought(t, G, L):
    kid = G['kid']; k = t / L
    kid.pose(V(0, WY, SW), 0, armL=-.3, armR=-.3, headY=.2 * math.sin(t * 3)); kid.setface('scared')
    cs = crowd(G)
    for i, (c, x, yaw) in enumerate(zip(cs[:4], (-12, -8, 8, 12), (E, E, Wd, Wd))):
        c.pose(V(x, WY, SW), yaw, armR=-1.45, headY=.1 * math.sin(t * 4 + i)); c.setface('angry')
    cam(G, 0, lerp(8.5, 6.2, k), 48, 0, 3.9, 33, lerp(46, 40, k), t=t)

@shot
def t_run(t, G, L):
    kid = G['kid']; k = t / L
    show(G, 'podium', B(0, WY, SW), (0, 0, 0)); show(G, 'sign2', B(0, WY, SW - 3.2), (0, 0, 0))
    kid.pose(V(0, WY + 2.45, SW), 0, armR=-2.7 + .4 * math.sin(t * 8), armL=-.3); kid.setface('happy')
    for i, (c, x) in enumerate(zip(crowd(G), (-11, -7, 7, 11, 14))):
        c.pose(V(x, WY, SW), E if x < 0 else Wd, **XARMS, headY=.1 * math.sin(t * 2 + i)); c.setface('shock')
    cam(G, lerp(-3, 0, k), 5.2, 46, 0, 5.4, 33, lerp(44, 38, k), t=t)

def conf(G, t):
    show(G, 'confetti')
    for p, a, b, ph, sp in G['CF']:
        f = (t * .45 + ph) % 1.0
        p.location = B(a * 13, 17 - 16 * f, SW + 3 + b * 5); p.rotation_euler = (t * sp, t * sp * .7, ph * 6)

@shot
def t_won(t, G, L):
    kid = G['kid']; k = t / L
    show(G, 'podium', B(0, WY, SW), (0, 0, 0)); show(G, 'sign2', B(0, WY, SW - 3.2), (0, 0, 0)); conf(G, t)
    kid.pose(V(0, WY + 2.45 + abs(math.sin(t * 6)) * .5, SW), 0, armL=-2.9, armR=-2.9, armLz=.3, armRz=-.3); kid.setface('happy')
    cheer(G, t, (-12, -8.5, 8.5, 12, 15.5))
    cam(G, 0, 5.4, 46, 0, 5.6, 33, lerp(46, 40, k), t=t)

@shot
def t_lower(t, G, L):
    kid = G['kid']; k = t / L
    show(G, 'podium', B(0, WY, SW), (0, 0, 0)); show(G, 'sign2', B(0, WY, SW - 3.2), (0, 0, 0)); conf(G, t + 1)
    kid.pose(V(0, WY + 2.45, SW), 0, armR=-2.5, armL=-.3); kid.setface('happy')
    d = show(G, 'doc'); hold(d, kid, 'R', (0, -.1, -2.3), rot=(0, 0, 0)); d.location.z += .9
    cheer(G, t, (-12, -8.5, 8.5, 12, 15.5))
    cam(G, lerp(-14, -9, k), 4.4, 42, 2, 5.2, 33, 44, t=t)

@shot
def t_except(t, G, L):
    kid, tw = G['kid'], G['TF']['twin']
    show(G, 'podium', B(0, WY, SW), (0, 0, 0)); show(G, 'sign2', B(0, WY, SW - 3.2), (0, 0, 0))
    kid.pose(V(0, WY + 2.45, SW), 0, **XARMS)
    kid.setface('evil')
    tw.pose(V(8, WY, SW), 0, armL=-.3, armR=-.3, headZ=.1 * math.sin(t * 9)); tw.setface('shock' if t < L * .5 else 'angry')
    if t < L * .55: close(G, tw, lerp(6.5, 5.2, t / L), 0, .3, 30, t=t)
    else: close(G, kid, 6.0, 0, .3, 30, t=t)

@shot
def t_end(t, G, L):
    kid = G['kid']; k = t / L
    show(G, 'podium', B(0, WY, SW), (0, 0, 0))
    kid.pose(V(0, WY + 2.45, SW), 0, **XARMS); kid.setface('evil')
    close(G, kid, lerp(7.0, 4.6, easeOut(k)), 0, .25, 30, t=t)
