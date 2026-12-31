"""Entity kit (owner brief 2027-01-01: "make supernatural events visually frightening, not merely described"). PG-13, no gore.
Turns any SoftGB cast member into the town's entity ON SCREEN, so the scare is a picture, not a line of narration.

  eyes = glow_eyes(a)                   two small emissive eyes on the Head bone, over the decal's eyes (hidden until used)
  eyes_on(eyes, f, on)                  switch them at frame f
  possess(a, f, eyes, face, pose, ...)  at frame f: face -> 'hollow' (void eyes + stitched grin), eyes glow,
                                        the head snaps in 3 frames and rolls too far, the body grows 8 %
  wrong_stand(a, f0, f1, pose, ...)     standing too still while the head slowly rolls past natural (uncanny hold)
  closer(at, a, spots)                  'closer every time we cut back'

Faces: paint.py EXPR now has 'grin' (white-ringed unblinking eyes + too-wide stitched smile) and 'hollow' (void eyes).
Uses the episode's own face()/pose()/at() helpers."""
import math
import bpy
import hz
from mathutils import Matrix, Vector

R = math.radians
D = bpy.data


def glow_eyes(a, col=(1.0, 0.12, 0.06), strength=18.0):
    """two emissive discs parented to the Head bone, just in front of the face decal's eyes. Returns the objects.
    (Bone parenting needs matrix_parent_inverse = the bone-tail matrix in rest pose; setting matrix_world right after
    parenting leaves them at the world origin - EP06 bug.)"""
    rig = a.rig
    pb = rig.pose.bones.get('Head')
    if pb is None:
        return []
    m = D.materials.get('ent_eye_%s' % a.name) or hz.mat_emit('ent_eye_%s' % a.name, col, strength)
    rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
    hc = a.head.matrix_world.translation.copy()
    mw = rig.matrix_world.to_3x3()
    fwd = (mw @ Vector((0, 1, 0))).normalized()
    rgt = (mw @ Vector((1, 0, 0))).normalized()
    up = (mw @ Vector((0, 0, 1))).normalized()
    s = rig.scale.z                                           # metres per stud
    pbm = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    out = []
    for k in (-1, 1):
        pos = hc + fwd * (0.64 * s) + rgt * (k * 0.19 * s) + up * (0.15 * s)
        o = hz.sphere('ent_eye_%s_%d' % (a.name, k), (0, 0, 0), 0.09 * s, m, scale=(1, 0.35, 1.25), seg=12)
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'Head'
        o.matrix_parent_inverse = pbm.inverted()
        o.location = pos
        o.rotation_euler = rig.matrix_world.to_euler()
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
        out.append(o)
    rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()
    return out


def eyes_on(eyes, f, on=True):
    for o in eyes:
        o.hide_render = not on; o.keyframe_insert('hide_render', frame=f)


def possess(a, f, eyes, face, pose, base=None, snap_to=(0, 30, 0), tilt=24, grow=1.08):
    """the turn: face 'hollow', eyes on, head snaps in 3 frames to snap_to (+tilt roll) and the rig grows by `grow`.
    base = the pose dict held before the snap (other bones keep it). Returns the new pose dict."""
    b = dict(base or {})
    pose(a, f, **b)
    face(a, f, 'hollow'); eyes_on(eyes, f, True)
    h = b.get('Head', (0, 0, 0))
    b2 = dict(b); b2['Head'] = (h[0] + snap_to[0], h[1] + snap_to[1], h[2] + snap_to[2] + tilt)
    pose(a, f + 3, 'LINEAR', **b2)
    s0 = a.rig.scale.copy()
    a.rig.keyframe_insert('scale', frame=f)
    a.rig.scale = s0 * grow; a.rig.keyframe_insert('scale', frame=f + 3)
    a.rig.scale = s0
    return b2


def wrong_stand(a, f0, f1, pose, base=None, tilt_to=38):
    """an uncanny hold: everything still, only the head rolls slowly past natural"""
    b = dict(base or {}); h = b.get('Head', (0, 0, 0))
    pose(a, f0, 'LINEAR', **b)
    b2 = dict(b); b2['Head'] = (h[0], h[1], h[2] + tilt_to)
    pose(a, f1, 'LINEAR', **b2)


def closer(at, a, spots):
    """spots = [(frame, loc, rz), ...] nearer each time (location keys are CONSTANT via finish_cast)"""
    for f, loc, rz in spots:
        at(a, f, loc, rz)
