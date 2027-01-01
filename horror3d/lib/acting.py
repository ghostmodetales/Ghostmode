"""Reaction + movement library for the R6 cast (owner brief 2027-01-01: "convincing fear, panic, confusion and shock
reactions; improve articulation, walking, running and physical interactions"). Works with any episode's pose()/face().

Bone conventions (blockrig/SoftGB): Upperarm X+ swings forward (165 = straight up), Z+ moves the LEFT arm out and
Z- moves the RIGHT arm out; Head/Uppertorso X+ tilts back (looks up), Y turns, Z rolls. Rest faces +Y.

  react(pose, face, a, f, 'flinch')      anticipation (2 f) -> overshoot (+15 %, 3 f) -> settle, then held
  REACT = flinch, cower, panic, shock, confused, scream, freeze, backstep
  run(G, a, f0, f1, p0, p1)              sprint: forward lean, high knees, pumping arms, head up
  grab(pose, a, f, side, fwd, out)       an arm reaching to touch something / someone (physical interaction)
"""
import math

# (pose dict, face) per reaction. Arms in the pose are absolute; unspecified bones go to rest via the episode's pose().
REACT = {
    'flinch':   (dict(Head=(12, 0, 4), Uppertorso=(10, 0, 0), Upperarm_L=(115, 0, -14), Upperarm_R=(115, 0, 14)), 'shock'),
    'cower':    (dict(Head=(-22, 0, 0), Uppertorso=(-16, 0, 0), Upperarm_L=(128, 0, -22), Upperarm_R=(128, 0, 22),
                      Upperleg_L=(16, 0, 0), Upperleg_R=(16, 0, 0)), 'terrified'),
    'panic':    (dict(Head=(-4, 0, 8), Uppertorso=(-6, 0, 0), Upperarm_L=(150, 0, 34), Upperarm_R=(150, 0, -34)), 'panic'),
    'shock':    (dict(Head=(10, 0, 0), Uppertorso=(8, 0, 0), Upperarm_L=(30, 0, 58), Upperarm_R=(30, 0, -58)), 'shock'),
    'confused': (dict(Head=(2, 10, 14), Uppertorso=(0, 6, 0), Upperarm_L=(0, 0, 4), Upperarm_R=(70, 0, -10)), 'confused'),
    'scream':   (dict(Head=(16, 0, 0), Uppertorso=(12, 0, 0), Upperarm_L=(-18, 0, 42), Upperarm_R=(-18, 0, -42)), 'scream'),
    'freeze':   (dict(Head=(-2, 0, 0), Upperarm_L=(8, 0, 2), Upperarm_R=(8, 0, -2)), 'terrified'),
    'backstep': (dict(Head=(8, 0, -6), Uppertorso=(12, 0, 0), Upperarm_L=(60, 0, 26), Upperarm_R=(60, 0, -26),
                      Upperleg_L=(-18, 0, 0), Upperleg_R=(14, 0, 0)), 'shock'),
}


def _scale(b, k):
    return {n: tuple(v * k for v in xyz) for n, xyz in b.items()}


def react(pose, face, a, f, name, base=None, hold=None, face_lead=1):
    """staged reaction: face changes first (the eyes lead), anticipation opposite the move, overshoot, settle.
    Returns the pose dict (hold it with pose(a, f2, **ret) before the next change)."""
    b, fc = REACT[name]
    if face and fc:
        face(a, f - face_lead, fc)
    pose(a, f, **(base or {}))
    antic = {n: (-0.18 * v[0], -0.18 * v[1], -0.18 * v[2]) for n, v in b.items() if n in ('Head', 'Uppertorso')}
    pose(a, f + 2, **dict(base or {}, **antic))
    pose(a, f + 5, **_scale(b, 1.15))
    pose(a, f + 9, **b)
    if hold:
        pose(a, f + hold, **b)
    return b


def run(G, a, f0, f1, p0, p1, step=5):
    """sprint: G.walk with long swings, plus a forward torso lean and the head up (eyes on where she runs)"""
    G.walk(a, f0, f1, p0, p1, step=step, swing=52, arm=58)
    f = f0
    while f <= f1:
        G.key(a, f, Uppertorso=(-14, 0, 0), Head=(10, 0, 0))
        f += step
    G.key(a, f1 + 6, Uppertorso=(0, 0, 0), Head=(0, 0, 0))


def grab(pose, a, f, side='R', fwd=80, out=8, base=None):
    """reach forward to touch (a door, a photo, a shoulder): the arm swings to fwd degrees, slightly in/out"""
    b = dict(base or {})
    b['Upperarm_' + side] = (fwd, 0, -out if side == 'R' else out)
    pose(a, f, **b)
    return b
