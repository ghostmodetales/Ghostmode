"""Shot composition kit (owner brief 2027-01-01: "prevent extreme close-ups that crop faces, improve composition and positioning").

Every ITT shot is framed FROM the subject, like the Gneef/Blocko reference frames: eye-level camera, 35-50 mm lenses,
the head in the upper third, never closer than a clean close-up. Each helper returns (p0, t0, p1, t1, lens) for shot().

  frame('MCU', head=(x, y, z), facing=rz, side=25)   -> a 3/4 medium close-up with a gentle 4 % push-in
  ots(fg_head, fg_rz, subj_head, shoulder=+-0.42)    -> over-the-shoulder; the lens sits >= 1 m behind the foreground head
  two_shot(head_a, head_b, side=+1)                  -> both faces, eye level, from the open side of the pair
  wide(target, from_dir, dist)                       -> establishing shot (lens 28-32)
  head_of(char, feet_loc)                            -> head centre + head height for a cast member

Head size as a fraction of frame height: CU 0.26 (50 mm) · MCU 0.17 (45 mm) · MS 0.10 (40 mm) · WS 0.06 (35 mm).
No ECU preset: the exporter's QC ECU (> 42 %) blocks it. Portrait frames: 36 mm across the long (vertical) side.

Staging rules learned on EP06 (QC-proven):
  * cheat out: two characters talking face each other ~35 deg open toward the camera side, never pure profile
  * shoot an OTS over the shoulder OPPOSITE a raised/waving arm, and >= 1.3 m back, or the arm fills the lens
  * the subject of an OTS stands on the side of the foreground character given by `shoulder` (+ = its right)
  * head pitch: positive X on the Head bone looks UP; "eyes on the floor" = Head=(-10, 0, 0) (more turns the face away)
"""
import math

SIZES = {'CU': (0.26, 50), 'MCU': (0.17, 45), 'MS': (0.10, 40), 'WS': (0.06, 35)}
HEAD = {'kid': 1.24 * 0.254, 'mom': 1.24 * 0.3, 'dad': 1.24 * 0.335, 'theo': 1.24 * 0.2, 'pell': 1.24 * 0.306,
        'rman': 1.24 * 0.31, 'guest': 1.24 * 0.41, 'rwoman': 1.24 * 0.29, 'rboy': 1.24 * 0.23, 'rgirl': 1.24 * 0.25, 'rgran': 1.24 * 0.29}


def _v(a):
    return [float(x) for x in a]


def facing_vec(rz):
    """rig rest faces +Y; rotation rz about Z"""
    return (-math.sin(rz), math.cos(rz))


def dist_for(kind, head_m=0.36, lens=None):
    frac, l0 = SIZES[kind]
    lens = lens or l0
    return head_m * lens / (36.0 * frac), lens


def frame(kind, head, facing, side=25.0, head_m=0.36, lens=None, push=0.04, up=0.04, place_y=0.12):
    """camera in front of the face, rotated `side` degrees around it (+ = toward the subject's left), at eye level.
    place_y = how far above frame centre the head sits (fraction of frame height): 0.12 = upper third."""
    d, lens = dist_for(kind, head_m, lens)
    fx, fy = facing_vec(facing)
    a = math.radians(side)
    dx, dy = fx * math.cos(a) - fy * math.sin(a), fx * math.sin(a) + fy * math.cos(a)
    hx, hy, hz_ = _v(head)
    fh = d * 36.0 / lens                                     # frame height in metres at the subject
    t = (hx, hy, hz_ - place_y * fh)
    p0 = (hx + dx * d, hy + dy * d, hz_ + up)
    p1 = (hx + dx * d * (1 - push), hy + dy * d * (1 - push), hz_ + up)
    t1 = (hx, hy, hz_ - place_y * fh * (1 - push))
    return p0, t, p1, t1, lens


def ots(fg_head, fg_facing, subj_head, kind='MCU', head_m=0.36, shoulder=0.42, back=1.05, lens=None):
    """over the foreground character's right shoulder (shoulder < 0 = left) onto the subject."""
    lens = lens or SIZES[kind][1]
    fx, fy = facing_vec(fg_facing)
    rx, ry = fy, -fx                                         # the foreground character's right
    gx, gy, gz = _v(fg_head)
    p = (gx - fx * back + rx * shoulder, gy - fy * back + ry * shoulder, gz + 0.08)
    sx, sy, sz = _v(subj_head)
    t = (sx, sy, sz - 0.05)
    p1 = (p[0] + fx * 0.04, p[1] + fy * 0.04, p[2])
    return p, t, p1, t, lens


def two_shot(head_a, head_b, side=1, dist=None, lens=40, up=0.05):
    """both faces: the camera stands off the line between them (side = +1/-1), centred on the pair, eye level"""
    ax, ay, az = _v(head_a); bx, by, bz = _v(head_b)
    mx, my, mz = (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2
    lx, ly = bx - ax, by - ay
    ln = max(1e-6, math.hypot(lx, ly))
    nx, ny = -ly / ln * side, lx / ln * side
    d = dist or max(1.8, ln * 2.6)
    p0 = (mx + nx * d, my + ny * d, mz + up)
    t = (mx, my, mz - 0.18)
    p1 = (mx + nx * d * 0.96, my + ny * d * 0.96, mz + up)
    return p0, t, p1, t, lens


def wide(target, from_dir, dist=7.0, height=1.7, lens=30, drift=0.5):
    """establishing / environment shot: from_dir = azimuth in degrees of the camera around the target"""
    tx, ty, tz = _v(target)
    a = math.radians(from_dir)
    p0 = (tx + math.cos(a) * dist, ty + math.sin(a) * dist, height)
    p1 = (tx + math.cos(a) * (dist - drift), ty + math.sin(a) * (dist - drift), height)
    return p0, (tx, ty, tz), p1, (tx, ty, tz), lens


def head_of(char, loc, scale=1.0):
    """head centre for a cast member whose rig origin is at loc (= the feet when standing)"""
    stud = HEAD.get(char, 0.36) / 1.24 * scale
    z = loc[2] + 4.6 * stud
    return (loc[0], loc[1], z), 1.24 * stud
