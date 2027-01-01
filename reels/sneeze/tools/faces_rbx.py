"""Classic-Roblox-style face decals v10 (owner brief 2027-01-01: match Gneef's "Never Be Caught Awake At Night").
Measured against the reference frames: bold solid black eyes with one white glint, NO eyelash strokes, NO white
sclera in fear faces, thick rounded strokes, mouths drawn as big simple shapes (black "o", outlined white-teeth
mouths, closed "u" sleep eyes, squeezed "> <" eyes). Our own drawings (no Roblox decal copied).
Writes <out>/<char>_face_<expr>.png on the same 2000x2000 uv1 canvas the R6 export uses (same filenames, so the
engine needs no change).   python3 faces_rbx.py <out_dir> kid mom rman rwoman rgirl rboy"""
import sys, math
from PIL import Image, ImageDraw

S = 4                      # supersampling
N = 2000
EX, EY, MY = (760, 1240), 800, 1250    # eye centres x, eye centre y, mouth centre y (canvas px)
BLK, WHT, DRK = (20, 18, 22, 255), (255, 255, 255, 255), (60, 12, 16, 255)
EXPR = ('neutral', 'smile', 'uneasy', 'scared', 'terrified', 'blink', 'hollow', 'grin', 'shock', 'panic',
        'confused', 'scream', 'blank', 'void')

def P(*v): return [int(x * S) for x in v]

def oval(d, cx, cy, w, h, fill, outline=None, ow=0):
    d.ellipse(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=fill, outline=outline, width=int(ow * S))

def thick(d, pts, w, col=BLK):
    pts = [(x * S, y * S) for x, y in pts]
    d.line(pts, fill=col, width=int(w * S), joint='curve')
    for x, y in (pts[0], pts[-1]):
        r = w * S / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=col)

def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def eye(d, cx, w=150, h=230, glint=True, dy=0):
    oval(d, cx, EY + dy, w, h, BLK)
    if glint: oval(d, cx - w * 0.18, EY + dy - h * 0.2, w * 0.3, h * 0.24, WHT)

def lid_cut(d, cx, side, tilt, depth):
    """worried upper lid: cut the top of the eye with a skin-coloured slanted polygon (transparent = skin shows)"""
    x0, x1 = cx - 110, cx + 110
    yi, yo = EY - 150 + depth - tilt * side * 0, EY - 150 + depth
    # inner end (towards the nose) higher -> worried
    inner = x1 if side < 0 else x0
    outer = x0 if side < 0 else x1
    poly = [(outer, EY - 200), (inner, EY - 200), (inner, EY - 150 + depth - tilt), (outer, EY - 150 + depth + tilt)]
    d.polygon([(x * S, y * S) for x, y in poly], fill=(0, 0, 0, 0))
    thick(d, [(outer, EY - 150 + depth + tilt), (inner, EY - 150 + depth - tilt)], 26)

def brow(d, cx, side, up_inner, y=EY - 205, w=26, L=150):
    inner = cx + (75 if side < 0 else -75); outer = cx + (-75 if side < 0 else 75)
    thick(d, [(outer, y + up_inner * 0.2), (inner, y - up_inner)], w)

def mouth_o(d, w, h, y=MY, fill=BLK):
    oval(d, 1000, y, w, h, fill)

def teeth_mouth(d, w, h, y=MY, top=True, bottom=False, smile=False):
    """outlined open mouth: black outline, dark inside, white teeth band"""
    box = P(1000 - w / 2, y - h / 2, 1000 + w / 2, y + h / 2)
    if smile:
        d.chord(P(1000 - w / 2, y - h, 1000 + w / 2, y + h), 0, 180, fill=DRK, outline=BLK, width=int(26 * S))
        d.rectangle(P(1000 - w / 2 + 40, y, 1000 + w / 2 - 40, y + h * 0.28), fill=WHT)
        d.arc(P(1000 - w / 2, y - h, 1000 + w / 2, y + h), 0, 180, fill=BLK, width=int(26 * S))
        return
    d.rounded_rectangle(box, radius=int(min(w, h) * 0.45 * S), fill=DRK, outline=BLK, width=int(26 * S))
    if top: d.rounded_rectangle(P(1000 - w / 2 + 30, y - h / 2 + 26, 1000 + w / 2 - 30, y - h / 2 + 26 + h * 0.24), radius=int(20 * S), fill=WHT)
    if bottom: d.rounded_rectangle(P(1000 - w / 2 + 30, y + h / 2 - 26 - h * 0.2, 1000 + w / 2 - 30, y + h / 2 - 26), radius=int(20 * S), fill=WHT)

def face(expr):
    im = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    L, R = EX
    if expr == 'blank':
        pass
    elif expr == 'neutral':
        eye(d, L); eye(d, R); thick(d, arc_pts(1000, MY - 70, 95, 60, 30, 150), 26)
    elif expr == 'smile':
        eye(d, L); eye(d, R); teeth_mouth(d, 320, 170, MY - 60, smile=True)
    elif expr == 'blink':        # closed, sleeping: thick "u" lids
        for cx in EX: thick(d, arc_pts(cx, EY - 20, 80, 55, 10, 170), 30)
        thick(d, arc_pts(1000, MY - 70, 80, 45, 30, 150), 24)
    elif expr == 'uneasy':
        eye(d, L, 140, 210); eye(d, R, 140, 210); brow(d, L, -1, 40); brow(d, R, 1, 40)
        thick(d, [(900, MY - 20), (950, MY - 45), (1000, MY - 20), (1050, MY - 45), (1100, MY - 20)], 24)
    elif expr == 'scared':
        eye(d, L, 150, 240); eye(d, R, 150, 240); brow(d, L, -1, 60); brow(d, R, 1, 60); mouth_o(d, 120, 150, MY - 30)
    elif expr == 'terrified':
        eye(d, L, 170, 260); eye(d, R, 170, 260); lid_cut(d, L, -1, 45, 40); lid_cut(d, R, 1, 45, 40)
        teeth_mouth(d, 300, 240, MY - 10)
        d.polygon([(x * S, y * S) for x, y in [(1385, 640), (1355, 720), (1415, 720)]], fill=(130, 200, 255, 255)); oval(d, 1385, 730, 62, 62, (130, 200, 255, 255))
    elif expr == 'panic':
        eye(d, L, 180, 270); eye(d, R, 180, 270); lid_cut(d, L, -1, 60, 30); lid_cut(d, R, 1, 60, 30)
        teeth_mouth(d, 380, 280, MY, top=True, bottom=True)
        for cx in EX: thick(d, [(cx, EY + 150), (cx - 10, EY + 280)], 22, (130, 200, 255, 255))
    elif expr == 'shock':        # the reference's "tink" take: round eyes, tall outlined white mouth
        oval(d, L, EY, 150, 170, BLK); oval(d, R, EY, 150, 170, BLK)
        d.rounded_rectangle(P(900, MY - 150, 1100, MY + 120), radius=int(90 * S), fill=WHT, outline=BLK, width=int(30 * S))
    elif expr == 'scream':       # squeezed > < eyes, huge open mouth
        thick(d, [(L - 80, EY - 70), (L + 70, EY), (L - 80, EY + 70)], 32); thick(d, [(R + 80, EY - 70), (R - 70, EY), (R + 80, EY + 70)], 32)
        teeth_mouth(d, 420, 340, MY + 10, top=True, bottom=False)
    elif expr == 'confused':
        eye(d, L, 140, 220); eye(d, R, 150, 240); brow(d, L, -1, -10); thick(d, [(R - 80, EY - 190), (R + 70, EY - 240)], 26)
        thick(d, [(900, MY - 30), (960, MY - 60), (1020, MY - 25), (1100, MY - 55)], 24)
    elif expr == 'grin':         # entity: unblinking, too-wide stitched smile
        oval(d, L, EY, 170, 250, BLK); oval(d, R, EY, 170, 250, BLK)
        oval(d, L, EY, 30, 30, WHT); oval(d, R, EY, 30, 30, WHT)
        pts = arc_pts(1000, MY - 190, 430, 230, 20, 160, 40); thick(d, pts, 28)
        for i in range(2, 39, 3):
            x, y = pts[i]; thick(d, [(x, y - 40), (x, y + 40)], 14)
    elif expr == 'hollow':
        oval(d, L, EY, 200, 290, BLK); oval(d, R, EY, 200, 290, BLK); oval(d, L + 20, EY - 30, 22, 22, WHT); oval(d, R - 20, EY - 30, 22, 22, WHT)
        for cx in EX: thick(d, [(cx, EY + 140), (cx + 8, EY + 420)], 30, (40, 30, 35, 255))
        mouth_o(d, 90, 60, MY)
    elif expr == 'void':
        oval(d, L, EY, 200, 290, BLK); oval(d, R, EY, 200, 290, BLK); mouth_o(d, 260, 330, MY + 20)
    im = im.resize((N, N), Image.LANCZOS)
    # v10b: features 1.5x larger (measured: reference eyes ~14 % of the head width, ours were ~7 %)
    k, cy = 1.5, 1020
    w = N / k
    return im.crop((int(1000 - w / 2), int(cy - w / 2), int(1000 + w / 2), int(cy + w / 2))).resize((N, N), Image.LANCZOS)

if __name__ == '__main__':
    out, chars = sys.argv[1], sys.argv[2:]
    for e in EXPR:
        im = face(e)
        for c in chars: im.save(f'{out}/{c}_face_{e}.png')
    print('faces v10:', len(EXPR), 'expressions x', len(chars), 'characters')
