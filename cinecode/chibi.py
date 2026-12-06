"""Chibi character rig for the "Your Life as..." format.

Big heads, thick ink outlines, flat colour with one soft shade. Every character is a `Spec`
(the look) drawn in a `Pose` (what it is doing right now). The rig is front / three-quarter
facing; `turn` slides the face and hair towards one side, `flip` mirrors the whole figure.

Coordinates: origin on the ground between the feet, y grows downward (Cairo).
Arm angles in degrees: 0 = hanging straight down, 90 = straight out to the side,
180 = straight up. `elbow` bends the forearm further (+ = same direction as the arm).
"""
import math
from dataclasses import dataclass, field, replace

import cairo

from .core import hexc, mix, shade

INK = hexc("#15101d")
D2R = math.pi / 180


# ------------------------------------------------------------------ small drawing helpers
def _src(cr, c, a=1.0):
    c = c if len(c) == 4 else (*c, 1.0)
    cr.set_source_rgba(c[0], c[1], c[2], c[3] * a)


CEL = True                       # global switch: volume shading on every outlined shape
LIGHT = (-0.6, -1.0)             # light comes from the upper left
SHADOW = (0.17, 0.05, 0.30, 0.27)
HILITE = (1.0, 1.0, 1.0, 0.22)


def _cel(cr, path, w, h):
    """Shadow crescent away from the light, highlight crescent towards it (clipped to path)."""
    m = min(w, h)
    if m < 14:
        return
    d = max(2.5, min(30.0, m * 0.16))
    for col, k in ((HILITE, -0.45), (SHADOW, 1.0)):
        cr.save()
        cr.append_path(path)
        cr.clip()
        cr.new_path()
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        x0, y0, x1, y1 = -1e5, -1e5, 1e5, 1e5
        cr.rectangle(x0, y0, x1 - x0, y1 - y0)
        cr.translate(LIGHT[0] * d * k, LIGHT[1] * d * k)
        cr.append_path(path)
        _src(cr, col)
        cr.fill()
        cr.restore()


def _fs(cr, fillc, lw=5.0, stroke=INK, cel=None):
    """Fill + (cel shade) + outline. Returns the path for later clipping."""
    path = cr.copy_path()
    if isinstance(fillc, cairo.Pattern):
        cr.set_source(fillc)
    else:
        _src(cr, fillc)
    if lw:
        x0, y0, x1, y1 = cr.fill_extents()
        cr.fill()
        if (CEL if cel is None else cel):
            _cel(cr, path, x1 - x0, y1 - y0)
        cr.append_path(path)
        _src(cr, stroke)
        cr.set_line_width(lw)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
    else:
        cr.fill()
    return path


def _strands(cr, path, col, lines, lw=3.0, gloss=None):
    """Draw hair strand curves (list of 4-point beziers) and a gloss band, clipped to path."""
    cr.save()
    cr.append_path(path)
    cr.clip()
    cr.new_path()
    if gloss:
        (gx, gy, grx, gry, grot) = gloss
        _ell(cr, gx, gy, grx, gry, grot)
        _src(cr, (1, 1, 1, 0.28))
        cr.fill()
    _src(cr, col)
    cr.set_line_width(lw)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for (a, b, c, d) in lines:
        cr.move_to(*a)
        cr.curve_to(*b, *c, *d)
        cr.stroke()
    cr.restore()


def meander(cr, x0, y0, x1, y1, col, bg=None, lw=None):
    """Greek key band inside the rectangle."""
    h = y1 - y0
    cr.save()
    cr.rectangle(x0, y0, x1 - x0, h)
    cr.clip()
    if bg is not None:
        _src(cr, bg)
        cr.paint()
    u = h / 5.0
    _src(cr, col)
    cr.set_line_width(lw or max(1.2, u * 0.9))
    cr.set_line_cap(cairo.LINE_CAP_SQUARE)
    cr.set_line_join(cairo.LINE_JOIN_MITER)
    x = x0 - (x0 % (4 * u)) - 4 * u
    yb, yt = y0 + 4.2 * u, y0 + 0.8 * u
    while x < x1 + 4 * u:
        cr.move_to(x, yb)
        cr.line_to(x + 3 * u, yb)
        cr.line_to(x + 3 * u, yt)
        cr.line_to(x + u, yt)
        cr.line_to(x + u, yt + 2.2 * u)
        cr.line_to(x + 2 * u, yt + 2.2 * u)
        cr.stroke()
        x += 4 * u
    cr.restore()


def _ell(cr, x, y, rx, ry, rot=0.0):
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    cr.scale(max(rx, 0.01), max(ry, 0.01))
    cr.new_sub_path()
    cr.arc(0, 0, 1, 0, 2 * math.pi)
    cr.restore()


def _poly(cr, pts, close=True):
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    if close:
        cr.close_path()


def _smooth(cr, pts, close=True, k=0.5):
    n = len(pts)
    cr.move_to(*pts[0])
    for i in range(n if close else n - 1):
        p0 = pts[(i - 1) % n] if (close or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (close or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 3, p1[1] + (p2[1] - p0[1]) * k / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 3, p2[1] - (p3[1] - p1[1]) * k / 3)
        cr.curve_to(*c1, *c2, *p2)
    if close:
        cr.close_path()


def _limb(cr, pts, w, col, lw=5.0):
    """Thick rounded limb with outline: ink stroke then colour stroke."""
    for width, c in ((w + 2 * lw, INK), (w, col)):
        cr.move_to(*pts[0])
        for p in pts[1:]:
            cr.line_to(*p)
        _src(cr, c)
        cr.set_line_width(width)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke()


def _limb2(cr, a, b, c, w1, w2, col, lw=5.0, col2=None):
    """Two-segment tapered limb (upper w1 -> lower w2) with a single merged outline."""
    segs = ((a, b, w1, col), (b, c, w2, col2 or col))
    shapes = []
    for pass_ in (0, 1):
        for (p0, p1, w, cc) in segs:
            # tapered quad + round caps
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            w0 = w / 2
            w1_ = (w * (0.86 if p1 is c else 0.95)) / 2
            extra = lw if pass_ == 0 else 0.0
            cr.move_to(p0[0] + nx * (w0 + extra), p0[1] + ny * (w0 + extra))
            cr.line_to(p1[0] + nx * (w1_ + extra), p1[1] + ny * (w1_ + extra))
            cr.arc_negative(p1[0], p1[1], w1_ + extra, math.atan2(ny, nx), math.atan2(ny, nx) - math.pi)
            cr.line_to(p0[0] - nx * (w0 + extra), p0[1] - ny * (w0 + extra))
            cr.arc_negative(p0[0], p0[1], w0 + extra, math.atan2(-ny, -nx), math.atan2(-ny, -nx) - math.pi)
            cr.close_path()
            if pass_ == 0:
                _src(cr, INK)
                cr.fill()
            else:
                shapes.append(cr.copy_path())
                _src(cr, cc)
                cr.fill()
    if CEL:
        cr.save()
        for sh_ in shapes:
            cr.append_path(sh_)
        cr.set_fill_rule(cairo.FILL_RULE_WINDING)
        cr.clip()
        # one soft shade stripe along the side away from the light (single stroke, no overlap)
        pts = []
        for i, (p0, p1, w, cc) in enumerate(segs):
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            if nx * LIGHT[0] + ny * LIGHT[1] > 0:
                nx, ny = -nx, -ny
            off = w * 0.3
            if i == 0:
                pts.append((p0[0] + nx * off, p0[1] + ny * off))
            pts.append((p1[0] + nx * off, p1[1] + ny * off))
        cr.move_to(*pts[0])
        for q in pts[1:]:
            cr.line_to(*q)
        _src(cr, SHADOW)
        cr.set_line_width(min(w1, w2) * 0.38)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.stroke()
        cr.restore()


def glow(cr, x, y, r, col, a=0.8):
    c = col if len(col) == 4 else (*col, 1.0)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], a)
    g.add_color_stop_rgba(0.35, c[0], c[1], c[2], a * 0.45)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    cr.set_source(g)
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.fill()


def _vgrad(y0, y1, c0, c1):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *c0)
    g.add_color_stop_rgba(1, *c1)
    return g


def bolt(cr, x, y, h, rot=0.0, wr=0.5):
    """Iconic lightning-bolt glyph centred on (x, y), height h (path only)."""
    pts = [(0.30, 0.0), (0.80, 0.0), (0.55, 0.36), (0.88, 0.36), (0.18, 1.0), (0.38, 0.54), (0.08, 0.54)]
    w = h * wr / 0.8
    cr.save()
    cr.translate(x, y)
    cr.rotate(rot)
    _poly(cr, [((px - 0.48) * w, (py - 0.5) * h) for px, py in pts])
    cr.restore()


# ------------------------------------------------------------------ look + pose
@dataclass
class Spec:
    name: str = ""
    # proportions
    head_r: float = 70
    head_w: float = 1.0          # horizontal stretch of the head
    jaw: float = 0.0             # 0 round .. 1 square/heavy jaw
    torso_h: float = 125
    shoulder: float = 62         # half widths
    waist: float = 48
    hem: float = 60
    leg_l: float = 90
    leg_w: float = 24
    arm_l: float = 95
    arm_w: float = 22
    hand_r: float = 15
    # colours
    skin: tuple = hexc("#f6c39d")
    hair: tuple = hexc("#3a2a20")
    brow: tuple = None           # defaults to hair
    iris: tuple = hexc("#3b6fd1")
    eye_glow: tuple = None       # e.g. Zeus blue / Kronos orange
    cloth: tuple = hexc("#f4f1ea")
    cloth2: tuple = hexc("#2f6fdb")   # trim / sash / second layer
    sandal: tuple = hexc("#7a4b2a")
    # styles (keys understood by the draw functions below)
    eyes: str = "almond"         # almond | big
    hair_style: str = "short"
    beard: str = "none"
    outfit: str = "chiton"       # chiton | exomis | robe | toga | swaddle | loincloth
    crown: str = "none"
    extras: tuple = ()           # extra decorations: "aegis_arm", "owl_brooch", ...
    outline: float = 5.0

    def but(self, **kw):
        return replace(self, **kw)


@dataclass
class Pose:
    x: float = 0.0
    y: float = 0.0
    s: float = 1.0
    flip: bool = False
    turn: float = 0.0            # -1..1, face/hair slide towards that side
    lean: float = 0.0            # degrees, whole body
    head_tilt: float = 0.0       # degrees
    bob: float = 0.0
    # arms: (shoulder angle, elbow bend)
    arm_l: tuple = (12, 8)
    arm_r: tuple = (12, 8)
    legs: float = 6.0            # leg spread (deg)
    # face
    expr: str = "neutral"
    look: tuple = (0.0, 0.0)
    blink: bool = False
    # props in hands: callables f(cr, x, y, angle_rad, spec)
    hold_l: object = None
    hold_r: object = None
    alpha: float = 1.0

    def but(self, **kw):
        return replace(self, **kw)


# expression presets: (lid amount 0..1, lid tilt (+ = angry, - = sad), brow lift, brow tilt, mouth, pupil scale)
EXPR = {
    "neutral":  (0.15, 0.0, 0.0, 0.0, "flat", 1.0),
    "happy":    (0.10, 0.0, -0.08, -0.1, "smile", 1.0),
    "grin":     (0.12, 0.0, -0.10, -0.1, "grin", 1.0),
    "angry":    (0.42, 0.55, 0.10, 0.55, "teeth", 0.9),
    "furious":  (0.45, 0.65, 0.12, 0.7, "roar", 0.75),
    "scared":   (0.0, -0.1, -0.18, -0.45, "o", 0.6),
    "sad":      (0.35, -0.45, -0.05, -0.55, "frown", 1.0),
    "smug":     (0.45, 0.15, 0.0, 0.25, "smirk", 1.0),
    "shocked":  (0.0, 0.0, -0.25, -0.2, "open", 0.5),
    "sly":      (0.5, 0.25, 0.0, 0.35, "smirk", 1.0),
    "pain":     (1.0, 0.4, 0.05, -0.5, "teeth", 1.0),
    "sleep":    (1.0, 0.0, 0.0, 0.0, "flat", 1.0),
    "determined": (0.3, 0.35, 0.05, 0.4, "flat", 1.0),
    "kind":     (0.25, -0.15, -0.05, -0.2, "smile", 1.0),
}


# ------------------------------------------------------------------ the figure
class Chibi:
    def __init__(self, spec):
        self.sp = spec

    # geometry (all relative to the hip centre after lean)
    def _geo(self, p):
        sp = self.sp
        hip_y = -sp.leg_l + p.bob
        sh_y = hip_y - sp.torso_h
        head_y = sh_y - sp.head_r * 0.78
        return hip_y, sh_y, head_y

    def draw(self, cr, p):
        sp = self.sp
        cr.save()
        cr.translate(p.x, p.y)
        cr.scale(p.s * (-1 if p.flip else 1), p.s)
        cr.rotate(p.lean * D2R)
        if p.alpha < 1:
            cr.push_group()
        hip_y, sh_y, head_y = self._geo(p)
        J = {}
        self._legs(cr, p, hip_y)
        # arms raised above shoulder level go behind the body only when straight back;
        # for this rig, arms are always in front of the torso.
        self._hair_back(cr, p, head_y)
        self._torso(cr, p, hip_y, sh_y)
        self._head(cr, p, head_y)
        for side, arm, hold in ((-1, p.arm_l, p.hold_l), (1, p.arm_r, p.hold_r)):
            J["hand_l" if side < 0 else "hand_r"] = self._arm(cr, p, side, sh_y, arm, hold)
        if p.alpha < 1:
            cr.pop_group_to_source()
            cr.paint_with_alpha(p.alpha)
        cr.restore()
        J["head"] = (p.x, p.y + head_y * p.s)
        return J

    # -- legs + feet ---------------------------------------------------------
    def _legs(self, cr, p, hip_y):
        sp = self.sp
        if sp.outfit in ("swaddle",):
            return
        for side in (-1, 1):
            a = p.legs * D2R * side
            hx = side * sp.waist * 0.42
            fx = hx + math.sin(a) * sp.leg_l
            fy = hip_y + math.cos(a) * sp.leg_l
            if sp.outfit != "robe":
                kx_, ky_ = (hx + fx) / 2, (hip_y + fy) / 2
                _limb2(cr, (hx, hip_y), (kx_, ky_), (fx, fy - 6), sp.leg_w * 1.15, sp.leg_w * 0.92, sp.skin, sp.outline)
                if sp.outfit != "loincloth":
                    _src(cr, sp.sandal)
                    cr.set_line_width(sp.outline * 0.9)
                    for k in range(3):
                        yy = fy - 14 - k * sp.leg_l * 0.11
                        cr.move_to(fx - sp.leg_w * 0.55, yy + 5)
                        cr.line_to(fx + sp.leg_w * 0.55, yy - 5)
                        cr.stroke()
            # sandal / foot
            _ell(cr, fx + side * 6, fy - 6, sp.leg_w * 0.85, sp.leg_w * 0.45)
            _fs(cr, sp.sandal if sp.outfit != "loincloth" else sp.skin, sp.outline * 0.8)

    # -- torso / outfit ------------------------------------------------------
    def _torso_path(self, cr, hip_y, sh_y, hem_y, sw, ww, hw):
        _smooth(cr, [(-sw * 1.02, sh_y + 22), (-sw * 0.9, sh_y + 2), (-sw * 0.55, sh_y - 6), (0, sh_y - 9),
                     (sw * 0.55, sh_y - 6), (sw * 0.9, sh_y + 2), (sw * 1.02, sh_y + 22),
                     (ww * 1.02, (sh_y + hip_y) / 2 + 14), (ww * 0.96, hip_y - 10), (hw, hem_y),
                     (0, hem_y + 6), (-hw, hem_y), (-ww * 0.96, hip_y - 10), (-ww * 1.02, (sh_y + hip_y) / 2 + 14)],
                k=0.45)

    def _torso(self, cr, p, hip_y, sh_y):
        sp = self.sp
        o = sp.outline
        sw, ww, hw = sp.shoulder, sp.waist, sp.hem
        if sp.outfit == "swaddle":
            return  # the baby is drawn by its own function
        if sp.outfit == "robe":
            hem_y = -10
            hw = max(hw, sp.leg_l * 0.55)
        elif sp.outfit == "loincloth":
            hem_y = hip_y + 18
        else:
            hem_y = hip_y + sp.leg_l * 0.42
        # neck
        _poly(cr, [(-sp.head_r * 0.22, sh_y - 30), (sp.head_r * 0.22, sh_y - 30),
                   (sp.head_r * 0.26, sh_y + 4), (-sp.head_r * 0.26, sh_y + 4)])
        _fs(cr, shade(sp.skin, -0.08), o)
        cloth = sp.cloth
        if sp.outfit in ("exomis", "toga", "loincloth"):
            # bare torso underneath
            self._torso_path(cr, hip_y, sh_y, hip_y + 8, sw, ww, ww * 1.02)
            _fs(cr, _vgrad(sh_y, hip_y, sp.skin, shade(sp.skin, -0.12)), o)
            # pecs / abs hint
            _src(cr, INK, 0.45)
            cr.set_line_width(o * 0.8)
            for s in (-1, 1):
                cr.move_to(s * sw * 0.15, sh_y + sp.torso_h * 0.22)
                cr.curve_to(s * sw * 0.4, sh_y + sp.torso_h * 0.36, s * sw * 0.62, sh_y + sp.torso_h * 0.3,
                            s * sw * 0.7, sh_y + sp.torso_h * 0.2)
                cr.stroke()
        if sp.outfit == "loincloth":
            _smooth(cr, [(-ww * 1.05, hip_y - 6), (ww * 1.05, hip_y - 6), (ww * 0.9, hem_y), (0, hem_y + 10),
                         (-ww * 0.9, hem_y)], k=0.3)
            _fs(cr, cloth, o)
            return
        if sp.outfit in ("chiton", "robe"):
            self._torso_path(cr, hip_y, sh_y, hem_y, sw, ww, hw)
            _fs(cr, _vgrad(sh_y, hem_y, cloth, shade(cloth, -0.16)), o)
            # folds
            _src(cr, INK, 0.3)
            cr.set_line_width(o * 0.7)
            for fx in (-0.45, 0.0, 0.45):
                cr.move_to(fx * hw * 0.9, hip_y - 4)
                cr.curve_to(fx * hw, hip_y + 20, fx * hw * 1.1, hem_y - 30, fx * hw * 1.15, hem_y - 6)
                cr.stroke()
            # neckline
            cr.move_to(-sw * 0.38, sh_y - 4)
            cr.curve_to(-sw * 0.2, sh_y + 22, sw * 0.2, sh_y + 22, sw * 0.38, sh_y - 4)
            _src(cr, INK)
            cr.set_line_width(o * 0.8)
            cr.stroke()
        else:
            # exomis / toga: skirt + diagonal drape over the LEFT shoulder
            _smooth(cr, [(-ww * 1.08, hip_y - 14), (ww * 1.08, hip_y - 14), (hw, hem_y), (0, hem_y + 6),
                         (-hw, hem_y)], k=0.3)
            _fs(cr, _vgrad(hip_y, hem_y, cloth, shade(cloth, -0.16)), o)
            big = sp.outfit == "toga"
            _smooth(cr, [(-sw * 1.02, sh_y + 6), (-sw * 0.55, sh_y - 8), (-sw * 0.05, sh_y - 2),
                         (ww * 0.7 if big else ww * 0.35, hip_y - 30), (ww * 1.06, hip_y + (40 if big else 0)),
                         (-ww * 0.2, hip_y + (60 if big else 10)), (-ww * 1.06, hip_y - 10)], k=0.35)
            _fs(cr, _vgrad(sh_y, hip_y, shade(cloth, 0.12), shade(cloth, -0.1)), o)
            _src(cr, INK, 0.3)
            cr.set_line_width(o * 0.7)
            for k in (0.3, 0.6):
                cr.move_to(-sw * 0.8, sh_y + sp.torso_h * k * 0.6)
                cr.curve_to(-sw * 0.2, sh_y + sp.torso_h * (k + 0.15), ww * 0.2, hip_y - 20 + k * 40,
                            ww * 0.8, hip_y + k * 30 - 10)
                cr.stroke()
        if sp.outfit in ("chiton", "exomis", "toga") and sp.cloth2 is not None:
            band = 16
            _smooth(cr, [(-hw * 0.99, hem_y - band), (hw * 0.99, hem_y - band), (hw, hem_y), (0, hem_y + 6),
                         (-hw, hem_y)], k=0.2)
            tp = _fs(cr, sp.cloth2, o * 0.7, cel=False)
            cr.save()
            cr.append_path(tp)
            cr.clip()
            meander(cr, -hw, hem_y - band + 2, hw, hem_y - 1, shade(sp.cloth2, 0.55))
            cr.restore()
        # belt / sash
        if sp.cloth2 is not None and sp.outfit != "robe" or "belt" in sp.extras:
            _smooth(cr, [(-ww * 1.08, hip_y - 16), (ww * 1.08, hip_y - 16), (ww * 1.08, hip_y - 2),
                         (-ww * 1.08, hip_y - 2)], k=0.1)
            _fs(cr, sp.cloth2, o * 0.8)
            _ell(cr, ww * 0.15, hip_y - 9, 10, 10)
            _fs(cr, hexc("#ffc93a"), o * 0.6, cel=False)
            _ell(cr, ww * 0.15, hip_y - 9, 4, 4)
            _fs(cr, hexc("#fff1a8"), 0)
        if sp.outfit == "robe" and sp.cloth2 is not None:
            # trim at the hem (Greek key) and a sash
            _smooth(cr, [(-hw * 0.98, hem_y - 22), (hw * 0.98, hem_y - 22), (hw, hem_y), (0, hem_y + 6),
                         (-hw, hem_y)], k=0.2)
            tp = _fs(cr, sp.cloth2, o * 0.8)
            cr.save()
            cr.append_path(tp)
            cr.clip()
            meander(cr, -hw, hem_y - 19, hw, hem_y - 3, shade(sp.cloth2, -0.45) if sum(sp.cloth2[:3]) > 1.5
                    else shade(sp.cloth2, 0.5))
            cr.restore()
            _smooth(cr, [(-ww * 1.0, hip_y - 26), (ww * 1.0, hip_y - 26), (ww * 1.0, hip_y - 10),
                         (-ww * 1.0, hip_y - 10)], k=0.1)
            _fs(cr, sp.cloth2, o * 0.8)
        if "owl_brooch" in sp.extras:
            _ell(cr, -sw * 0.55, sh_y + 14, 12, 12)
            _fs(cr, hexc("#ffc93a"), o * 0.7)
            for s in (-1, 1):
                _ell(cr, -sw * 0.55 + s * 4.5, sh_y + 12, 3.2, 3.2)
                _fs(cr, INK, 0)
        if "brooch" in sp.extras:
            _ell(cr, -sw * 0.75, sh_y + 6, 13, 13)
            _fs(cr, hexc("#ffc93a"), o * 0.7)
        if "peacock" in sp.extras:
            _ell(cr, 0, sh_y + 22, 13, 16)
            _fs(cr, hexc("#1fa98f"), o * 0.7)
            _ell(cr, 0, sh_y + 24, 6, 7)
            _fs(cr, hexc("#1d3fa8"), 0)
        if "chains" in sp.extras:
            pass

    # -- arms -------------------------------------------------------------------
    def _arm(self, cr, p, side, sh_y, arm, hold):
        sp = self.sp
        a, e = arm
        sx = side * (sp.shoulder - sp.arm_w * 0.45)
        sy = sh_y + sp.arm_w * 0.7
        up = sp.arm_l * 0.52
        lo = sp.arm_l * 0.5
        a1 = a * D2R
        ex = sx + side * math.sin(a1) * up
        ey = sy + math.cos(a1) * up
        a2 = (a + e) * D2R
        hx = ex + side * math.sin(a2) * lo
        hy = ey + math.cos(a2) * lo
        sleeve = sp.outfit in ("chiton", "robe") or (sp.outfit in ("exomis", "toga") and side < 0 and
                                                      "bare_arms" not in sp.extras)
        # deltoid (shoulder ball) then a tapered arm
        if not sleeve:
            _ell(cr, sx, sy - sp.arm_w * 0.1, sp.arm_w * 0.72, sp.arm_w * 0.72)
            _fs(cr, sp.skin, sp.outline)
        _limb2(cr, (sx, sy), (ex, ey), (hx, hy), sp.arm_w * 1.05, sp.arm_w * 0.88, sp.skin, sp.outline)
        if sleeve:
            # short sleeve on the upper arm
            mx, my = sx + (ex - sx) * 0.55, sy + (ey - sy) * 0.55
            _limb(cr, [(sx, sy), (mx, my)], sp.arm_w + 12, sp.cloth, sp.outline)
        if "armband" in sp.extras:
            mx, my = sx + (ex - sx) * 0.7, sy + (ey - sy) * 0.7
            _limb(cr, [(mx - (ex - sx) * 0.08, my - (ey - sy) * 0.08), (mx, my)], sp.arm_w + 6,
                  hexc("#ffc93a"), sp.outline * 0.8)
        if "aegis_arm" in sp.extras and side < 0:
            self._aegis(cr, ex + (hx - ex) * 0.45, ey + (hy - ey) * 0.45, a2)
        ang = math.atan2(hy - ey, hx - ex)
        if hold:
            hold(cr, hx, hy, ang, sp, back=True)
        tx_ = hx + math.cos(ang - side * 1.35) * sp.hand_r * 0.9 - math.cos(ang) * sp.hand_r * 0.2
        ty_ = hy + math.sin(ang - side * 1.35) * sp.hand_r * 0.9 - math.sin(ang) * sp.hand_r * 0.2
        _ell(cr, tx_, ty_, sp.hand_r * 0.55, sp.hand_r * 0.36, ang - side * 0.9)
        _fs(cr, sp.skin, sp.outline * 0.85, cel=False)
        _ell(cr, hx + math.cos(ang) * sp.hand_r * 0.25, hy + math.sin(ang) * sp.hand_r * 0.25,
             sp.hand_r * 1.12, sp.hand_r * 0.92, ang)
        _fs(cr, sp.skin, sp.outline)
        # knuckle line
        kx, ky = hx + math.cos(ang) * sp.hand_r * 0.75, hy + math.sin(ang) * sp.hand_r * 0.75
        cr.move_to(kx + math.cos(ang + 1.57) * sp.hand_r * 0.5, ky + math.sin(ang + 1.57) * sp.hand_r * 0.5)
        cr.line_to(kx + math.cos(ang - 1.57) * sp.hand_r * 0.5, ky + math.sin(ang - 1.57) * sp.hand_r * 0.5)
        _src(cr, INK, 0.35)
        cr.set_line_width(sp.outline * 0.5)
        cr.stroke()
        if hold:
            hold(cr, hx, hy, ang, sp, back=False)
        return (hx, hy)

    def _aegis(self, cr, x, y, ang):
        cr.save()
        cr.translate(x, y)
        cr.rotate(ang)
        pts = []
        for i in range(16):
            a = i / 16 * 2 * math.pi
            r = 40 if i % 2 else 34
            pts.append((math.cos(a) * r, math.sin(a) * r))
        _poly(cr, pts)
        _fs(cr, hexc("#efe2c4"), 4.5)
        _ell(cr, 0, 0, 27, 27)
        _fs(cr, _vgrad(-27, 27, hexc("#fff4dc"), hexc("#d9c7a0")), 4)
        _ell(cr, 0, 0, 11, 11)
        _fs(cr, hexc("#ffc93a"), 3.5)
        cr.restore()

    # -- head ---------------------------------------------------------------------
    def _head_path(self, cr, R, w, jaw):
        rx = R * w
        j = jaw
        _smooth(cr, [(-rx, -R * 0.15), (-rx * 0.8, -R * 0.78), (0, -R), (rx * 0.8, -R * 0.78), (rx, -R * 0.15),
                     (rx * (0.9 + 0.05 * j), R * 0.45), (rx * (0.45 + 0.35 * j), R * (0.88 - 0.02 * j)),
                     (0, R * (0.98 + 0.04 * j)),
                     (-rx * (0.45 + 0.35 * j), R * (0.88 - 0.02 * j)), (-rx * (0.9 + 0.05 * j), R * 0.45)], k=0.45)

    def _head(self, cr, p, head_y):
        sp = self.sp
        R = sp.head_r
        cr.save()
        cr.translate(0, head_y)
        cr.rotate(p.head_tilt * D2R)
        t = p.turn
        # ears
        for s in (-1, 1):
            if (s < 0 and t > 0.4) or (s > 0 and t < -0.4):
                continue
            _ell(cr, s * R * sp.head_w * 0.98 + t * R * 0.08, R * 0.12, R * 0.15, R * 0.2)
            _fs(cr, shade(sp.skin, -0.05), sp.outline)
        self._head_path(cr, R, sp.head_w, sp.jaw)
        g = cairo.RadialGradient(-R * 0.35, -R * 0.4, R * 0.1, 0, 0, R * 1.2)
        g.add_color_stop_rgba(0, *shade(sp.skin, 0.12))
        g.add_color_stop_rgba(1, *shade(sp.skin, -0.1))
        _fs(cr, g, sp.outline)
        fx = t * R * 0.16  # face shift for three-quarter turn
        lid, lt, blift, btilt, mouth, pup = EXPR.get(p.expr, EXPR["neutral"])
        if p.blink:
            lid = 1.0
        # beard behind mouth
        self._beard(cr, R, fx, mouth)
        self._eyes(cr, R, fx, p, lid, lt, pup)
        self._brows(cr, R, fx, blift, btilt)
        self._nose(cr, R, fx)
        self._moustache(cr, R, fx)
        self._mouth(cr, R, fx, mouth)
        self._face_details(cr, R, fx, mouth)
        if sp.eyes == "big" and p.expr in ("happy", "grin", "kind", "neutral", "scared", "shocked"):
            for s in (-1, 1):
                _ell(cr, fx + s * R * 0.55, R * 0.38, R * 0.13, R * 0.08)
                _src(cr, hexc("#ff7f86"), 0.5)
                cr.fill()
        self._hair_front(cr, R, t)
        self._crown(cr, R, t)
        cr.restore()

    def _eyes(self, cr, R, fx, p, lid, lt, pup):
        sp = self.sp
        big = sp.eyes == "big"
        rx, ry = (R * 0.2, R * 0.25) if big else (R * 0.17, R * 0.15)
        ex, ey = R * 0.38, R * (0.05 if big else 0.0)
        lx, ly = p.look
        for s in (-1, 1):
            x = fx + s * ex * (1 - 0.15 * s * p.turn)
            y = ey
            if sp.eye_glow is not None and not p.blink and lid < 0.99:
                glow(cr, x, y, R * 0.3, sp.eye_glow, 0.35)
            if big and p.expr in ("happy", "grin"):
                cr.move_to(x - rx * 0.9, y + ry * 0.25)
                cr.curve_to(x - rx * 0.5, y - ry * 0.65, x + rx * 0.5, y - ry * 0.65, x + rx * 0.9, y + ry * 0.25)
                _src(cr, INK)
                cr.set_line_width(sp.outline * 1.1)
                cr.stroke()
                continue
            if lid >= 0.99:
                cr.move_to(x - rx, y)
                cr.curve_to(x - rx * 0.5, y + ry * 0.7, x + rx * 0.5, y + ry * 0.7, x + rx, y)
                _src(cr, INK)
                cr.set_line_width(sp.outline)
                cr.stroke()
                continue
            # eye white (or glowing white)
            cr.save()
            _ell(cr, x, y, rx, ry)
            cr.clip_preserve()
            white = hexc("#ffffff") if sp.eye_glow is None else mix(hexc("#ffffff"), sp.eye_glow, 0.15)
            _src(cr, white)
            cr.fill()
            ix = x + lx * rx * 0.35
            iy = y + ly * ry * 0.3 + (ry * 0.08 if big else 0)
            irr = (rx * 0.66 if big else rx * 0.62) * (0.8 + 0.2 * pup)
            iris = sp.iris if sp.eye_glow is None else sp.eye_glow
            _ell(cr, ix, iy, irr, irr * (1.08 if big else 1.0))
            ig = cairo.LinearGradient(0, iy - irr, 0, iy + irr)
            ig.add_color_stop_rgba(0, *shade(iris, -0.45))
            ig.add_color_stop_rgba(0.55, *iris)
            ig.add_color_stop_rgba(1, *shade(iris, 0.35))
            cr.set_source(ig)
            cr.fill()
            if sp.eye_glow is None:
                _ell(cr, ix, iy, irr * 0.52 * pup, irr * 0.56 * pup)
                _src(cr, INK)
                cr.fill()
                _ell(cr, ix + irr * 0.32, iy - irr * 0.38, irr * 0.28, irr * 0.3)
                _src(cr, hexc("#ffffff"))
                cr.fill()
                _ell(cr, ix - irr * 0.35, iy + irr * 0.42, irr * 0.13, irr * 0.13)
                _src(cr, (1, 1, 1, 0.8))
                cr.fill()
            else:
                _ell(cr, ix, iy, irr * 0.45, irr * 0.45)
                _src(cr, hexc("#ffffff"))
                cr.fill()
            # upper-lid shadow on the eyeball
            cr.rectangle(x - rx, y - ry, 2 * rx, ry * 0.45)
            _src(cr, (0.2, 0.1, 0.3, 0.12))
            cr.fill()
            # eyelid (skin) from the top; tilt: + = inner side lower (angry), - = outer lower (sad)
            if lid > 0.01:
                top = y - ry - 2
                cut = y - ry + 2 * ry * lid
                inner = cut + lt * ry * 0.9
                outer = cut - lt * ry * 0.9
                xi, xo = x - s * rx * 1.1, x + s * rx * 1.1
                _poly(cr, [(xi, top - 4), (xo, top - 4), (xo, outer), (xi, inner)])
                _src(cr, shade(sp.skin, -0.04))
                cr.fill()
                cr.move_to(xi, inner)
                cr.line_to(xo, outer)
                _src(cr, INK)
                cr.set_line_width(sp.outline)
                cr.stroke()
            if p.expr in ("happy", "grin", "kind"):
                cr.move_to(x - rx * 1.2, y + ry * 1.2)
                cr.line_to(x - rx * 1.2, y + ry * 0.75)
                cr.curve_to(x - rx * 0.4, y + ry * 0.3, x + rx * 0.4, y + ry * 0.3, x + rx * 1.2, y + ry * 0.75)
                cr.line_to(x + rx * 1.2, y + ry * 1.2)
                cr.close_path()
                _src(cr, shade(sp.skin, -0.04))
                cr.fill()
                cr.move_to(x - rx * 1.0, y + ry * 0.68)
                cr.curve_to(x - rx * 0.4, y + ry * 0.3, x + rx * 0.4, y + ry * 0.3, x + rx * 1.0, y + ry * 0.68)
                _src(cr, INK)
                cr.set_line_width(sp.outline * 0.85)
                cr.stroke()
            cr.restore()
            _ell(cr, x, y, rx, ry)
            _src(cr, INK)
            cr.set_line_width(sp.outline * 0.85)
            cr.stroke()
            # heavier upper lid line
            cr.save()
            cr.translate(x, y)
            cr.scale(rx, ry)
            cr.arc(0, 0, 1, math.radians(200), math.radians(340))
            cr.restore()
            cr.set_line_width(sp.outline * 1.5)
            cr.stroke()
            if "lashes" in sp.extras:
                for k in range(3):
                    a = math.radians(-10 - k * 18)
                    bx_ = x + s * math.cos(a) * rx
                    by_ = y + math.sin(a) * ry
                    cr.move_to(bx_, by_)
                    cr.line_to(bx_ + s * (8 + 2 * k) * math.cos(a - 0.3), by_ + (8 + 2 * k) * math.sin(a - 0.5))
                    cr.set_line_width(sp.outline * 0.75)
                    cr.stroke()

    def _face_details(self, cr, R, fx, mouth):
        sp = self.sp
        o = sp.outline
        if "lips" in sp.extras and mouth in ("smile", "flat", "smirk", "frown"):
            my = R * 0.58
            _ell(cr, fx, my + R * 0.07, R * 0.09, R * 0.035)
            _src(cr, hexc("#d9606e"), 0.75)
            cr.fill()
        if "wrinkles" in sp.extras:
            _src(cr, INK, 0.45)
            cr.set_line_width(o * 0.55)
            for k in range(3):
                yy = -R * (0.5 + k * 0.1)
                cr.move_to(fx - R * (0.35 - k * 0.05), yy)
                cr.curve_to(fx - R * 0.1, yy - R * 0.04, fx + R * 0.1, yy - R * 0.04, fx + R * (0.35 - k * 0.05), yy)
                cr.stroke()
            for s_ in (-1, 1):
                ex_ = fx + s_ * R * 0.38
                cr.move_to(ex_ - R * 0.14, R * 0.17)
                cr.curve_to(ex_ - R * 0.05, R * 0.23, ex_ + R * 0.05, R * 0.23, ex_ + R * 0.14, R * 0.17)
                cr.stroke()
                cr.move_to(fx + s_ * R * 0.62, -R * 0.02)
                cr.line_to(fx + s_ * R * 0.72, -R * 0.08)
                cr.move_to(fx + s_ * R * 0.62, R * 0.04)
                cr.line_to(fx + s_ * R * 0.73, R * 0.04)
                cr.stroke()
        if sp.eyes != "big" and sp.beard == "none":
            # cheekbone shadows
            for s_ in (-1, 1):
                _ell(cr, fx + s_ * R * 0.62, R * 0.32, R * 0.16, R * 0.07, s_ * 0.3)
                _src(cr, hexc("#e0707a") if "lips" in sp.extras else shade(sp.skin, -0.25),
                     0.35 if "lips" in sp.extras else 0.25)
                cr.fill()

    def _brows(self, cr, R, fx, lift, tilt):
        sp = self.sp
        col = sp.brow or sp.hair
        big = sp.eyes == "big"
        by = -R * (0.3 if big else 0.25) + lift * R
        bw = R * (0.2 if big else 0.24)
        th = R * (0.06 if big else 0.09)
        if sp.beard in ("full_long", "big_dark", "thin_long") or "bushy_brows" in sp.extras:
            th *= 1.35
        if "lashes" in sp.extras:
            for s in (-1, 1):
                cx_ = fx + s * R * 0.38
                cr.move_to(cx_ - s * bw, by + tilt * R * 0.12 + R * 0.02)
                cr.curve_to(cx_ - s * bw * 0.3, by - R * 0.09 + tilt * R * 0.05, cx_ + s * bw * 0.5, by - R * 0.08,
                            cx_ + s * bw * 1.05, by - tilt * R * 0.1 + R * 0.01)
                _src(cr, col)
                cr.set_line_width(R * 0.06)
                cr.set_line_cap(cairo.LINE_CAP_ROUND)
                cr.stroke()
            return
        for s in (-1, 1):
            cx_ = fx + s * R * 0.38
            inner = (cx_ - s * bw, by + tilt * R * 0.12)
            outer = (cx_ + s * bw, by - tilt * R * 0.12 - R * 0.02)
            _poly(cr, [(inner[0], inner[1] - th / 2), (outer[0], outer[1] - th * 0.6), (outer[0], outer[1] + th * 0.4),
                       (inner[0], inner[1] + th / 2)])
            _fs(cr, col, sp.outline * 0.7)

    def _nose(self, cr, R, fx):
        sp = self.sp
        if sp.eyes == "big":
            _ell(cr, fx, R * 0.3, R * 0.05, R * 0.035)
            _src(cr, shade(sp.skin, -0.25))
            cr.fill()
            return
        _ell(cr, fx + R * 0.05, R * 0.3, R * 0.07, R * 0.05)
        _src(cr, shade(sp.skin, -0.22), 0.6)
        cr.fill()
        cr.move_to(fx - R * 0.02, R * 0.1)
        cr.curve_to(fx - R * 0.1, R * 0.32, fx - R * 0.06, R * 0.38, fx + R * 0.06, R * 0.36)
        _src(cr, INK)
        cr.set_line_width(sp.outline * 0.8)
        cr.stroke()

    def _mouth(self, cr, R, fx, kind):
        sp = self.sp
        bearded = sp.beard in ("full_long", "big_dark", "short", "thin_long")
        my = R * (0.55 if sp.eyes == "big" else 0.58)
        if bearded:
            my = R * 0.72
        w = R * (0.22 if kind != "roar" else 0.3)
        o = sp.outline * 0.85
        _src(cr, INK)
        cr.set_line_width(o)
        if kind == "flat":
            cr.move_to(fx - w * 0.6, my)
            cr.line_to(fx + w * 0.6, my)
            cr.stroke()
        elif kind == "smile":
            cr.move_to(fx - w, my - R * 0.03)
            cr.curve_to(fx - w * 0.4, my + R * 0.12, fx + w * 0.4, my + R * 0.12, fx + w, my - R * 0.03)
            cr.stroke()
        elif kind == "frown":
            cr.move_to(fx - w * 0.8, my + R * 0.05)
            cr.curve_to(fx - w * 0.3, my - R * 0.06, fx + w * 0.3, my - R * 0.06, fx + w * 0.8, my + R * 0.05)
            cr.stroke()
        elif kind == "smirk":
            cr.move_to(fx - w * 0.6, my + R * 0.02)
            cr.curve_to(fx, my + R * 0.06, fx + w * 0.6, my, fx + w * 0.9, my - R * 0.06)
            cr.stroke()
        elif kind == "o":
            _ell(cr, fx, my + R * 0.02, R * 0.07, R * 0.09)
            _fs(cr, hexc("#7a2430"), o)
        elif kind == "open":
            _ell(cr, fx, my + R * 0.04, R * 0.12, R * 0.14)
            _fs(cr, hexc("#7a2430"), o)
        elif kind in ("grin", "teeth", "roar"):
            h = R * (0.12 if kind == "grin" else 0.1 if kind == "teeth" else 0.24)
            if kind == "grin":
                _smooth(cr, [(fx - w, my - R * 0.03), (fx + w, my - R * 0.03), (fx + w * 0.6, my + h),
                             (fx - w * 0.6, my + h)], k=0.4)
            else:
                _smooth(cr, [(fx - w, my - h * 0.3), (fx + w, my - h * 0.3), (fx + w * 0.85, my + h),
                             (fx - w * 0.85, my + h)], k=0.3)
            _fs(cr, hexc("#5a1520"), o)
            cr.save()
            if kind == "grin":
                _smooth(cr, [(fx - w, my - R * 0.03), (fx + w, my - R * 0.03), (fx + w * 0.6, my + h),
                             (fx - w * 0.6, my + h)], k=0.4)
            else:
                _smooth(cr, [(fx - w, my - h * 0.3), (fx + w, my - h * 0.3), (fx + w * 0.85, my + h),
                             (fx - w * 0.85, my + h)], k=0.3)
            cr.clip()
            if kind == "roar":
                for i in range(-3, 4):
                    xx = fx + i * w * 0.27
                    _poly(cr, [(xx - w * 0.1, my - h * 0.35), (xx + w * 0.1, my - h * 0.35), (xx, my - h * 0.05)])
                    _src(cr, hexc("#f4ead2"))
                    cr.fill()
            else:
                cr.rectangle(fx - w, my - R * 0.06, 2 * w, R * 0.07)
                _src(cr, hexc("#f7f3ea"))
                cr.fill()
            cr.restore()

    # -- hair / beard / crowns ------------------------------------------------------
    def _hair_back(self, cr, p, head_y):
        sp = self.sp
        R = sp.head_r
        hs = sp.hair_style
        cr.save()
        cr.translate(0, head_y)
        cr.rotate(p.head_tilt * D2R)
        t = p.turn
        col = sp.hair
        if hs in ("wavy_long", "king"):
            _smooth(cr, [(-R * 1.18, -R * 0.3), (-R * 1.0, -R * 1.05), (0, -R * 1.22), (R * 1.0, -R * 1.05),
                         (R * 1.18, -R * 0.3), (R * 1.15, R * 0.75), (R * 0.75, R * 1.0), (-R * 0.75, R * 1.0),
                         (-R * 1.15, R * 0.75)], k=0.45)
            hp = _fs(cr, col, sp.outline)
            _strands(cr, hp, shade(col, -0.3), [((s_ * R * 1.0, -R * 0.5), (s_ * R * 1.15, R * 0.0), (s_ * R * 1.1, R * 0.5),
                     (s_ * R * 0.9, R * 0.95)) for s_ in (-1, 1)] + [((s_ * R * 0.85, -R * 0.3), (s_ * R * 0.98, R * 0.2),
                     (s_ * R * 0.95, R * 0.6), (s_ * R * 0.75, R * 0.95)) for s_ in (-1, 1)], sp.outline * 0.55)
        elif hs == "long_straight":
            _smooth(cr, [(-R * 1.12, -R * 0.4), (-R * 0.95, -R * 1.05), (0, -R * 1.18), (R * 0.95, -R * 1.05),
                         (R * 1.12, -R * 0.4), (R * 1.08, R * 1.9), (R * 0.4, R * 2.05), (-R * 0.4, R * 2.05),
                         (-R * 1.08, R * 1.9)], k=0.4)
            hp = _fs(cr, col, sp.outline)
            _strands(cr, hp, shade(col, -0.3), [((x_, -R * 0.2), (x_ * 1.05, R * 0.6), (x_ * 1.1, R * 1.4), (x_ * 1.05, R * 2.2))
                                                  for x_ in (-R * 1.0, -R * 0.8, R * 0.8, R * 1.0)], sp.outline * 0.55)
        elif hs == "bun":
            _ell(cr, t * R * 0.1, -R * 1.05, R * 0.42, R * 0.36)
            _fs(cr, col, sp.outline)
        elif hs == "wild":
            pts = []
            for i in range(14):
                a = math.pi * (0.95 + i / 13 * 1.1)
                rr = R * (1.32 if i % 2 else 1.05)
                pts.append((math.cos(a) * rr * 1.05, math.sin(a) * rr + R * 0.05))
            pts += [(R * 1.1, R * 0.6), (-R * 1.1, R * 0.6)]
            _poly(cr, pts)
            _fs(cr, col, sp.outline)
        elif hs == "sea":
            _smooth(cr, [(-R * 1.12, -R * 0.4), (-R * 0.95, -R * 1.05), (0, -R * 1.18), (R * 0.95, -R * 1.05),
                         (R * 1.12, -R * 0.4), (R * 1.35, R * 0.9), (R * 1.0, R * 1.5), (R * 0.2, R * 1.2),
                         (-R * 0.4, R * 1.6), (-R * 1.3, R * 1.0)], k=0.5)
            _fs(cr, col, sp.outline)
        cr.restore()

    def _hair_front(self, cr, R, t):
        sp = self.sp
        hs = sp.hair_style
        col = sp.hair
        o = sp.outline
        sx = t * R * 0.12
        if hs == "none":
            return
        if hs == "baby_curl":
            _smooth(cr, [(-R * 0.18, -R * 0.92), (sx, -R * 1.22), (R * 0.32, -R * 1.12), (R * 0.2, -R * 0.94),
                         (R * 0.02, -R * 1.0)], k=0.5)
            _fs(cr, col, o)
            return
        if hs == "curly_short":
            for i in range(9):
                a = math.pi * (1.0 + i / 8)
                _ell(cr, sx + math.cos(a) * R * 0.86, math.sin(a) * R * 0.82 - R * 0.08, R * 0.3, R * 0.27)
                cp = _fs(cr, col, o)
                _strands(cr, cp, shade(col, -0.3), [((sx + math.cos(a) * R * 0.86 - R * 0.12, math.sin(a) * R * 0.82 - R * 0.05),
                         (sx + math.cos(a) * R * 0.86 - R * 0.05, math.sin(a) * R * 0.82 - R * 0.2),
                         (sx + math.cos(a) * R * 0.86 + R * 0.1, math.sin(a) * R * 0.82 - R * 0.18),
                         (sx + math.cos(a) * R * 0.86 + R * 0.12, math.sin(a) * R * 0.82 - R * 0.02))], o * 0.5)
            # inner fill to hide inner outlines
            _ell(cr, sx, -R * 0.55, R * 0.82, R * 0.42)
            _src(cr, col)
            cr.fill()
            for i in range(5):
                _ell(cr, sx + (i - 2) * R * 0.3, -R * 0.42 + abs(i - 2) * R * 0.06, R * 0.17, R * 0.15)
                _fs(cr, col, o * 0.8)
            return
        if hs in ("short", "wavy_long", "king", "long_straight", "bun", "sea"):
            # cap with a swept fringe
            _smooth(cr, [(-R * 1.02, -R * 0.1), (-R * 0.98, -R * 0.7), (-R * 0.5, -R * 1.06), (sx, -R * 1.1),
                         (R * 0.5, -R * 1.06), (R * 0.98, -R * 0.7), (R * 1.02, -R * 0.1), (R * 0.85, -R * 0.35),
                         (R * 0.45, -R * 0.52 + sx * 0.2), (sx + R * 0.1, -R * 0.42), (-R * 0.25, -R * 0.55),
                         (-R * 0.7, -R * 0.42), (-R * 0.9, -R * 0.3)], k=0.45)
            hp = _fs(cr, col, o)
            lines = []
            for k in range(-3, 4):
                x0_ = sx + k * R * 0.24
                lines.append(((x0_, -R * 1.08), (x0_ + R * 0.12, -R * 0.95), (x0_ + R * 0.2, -R * 0.7),
                              (x0_ + R * 0.12 - k * R * 0.04, -R * 0.45)))
            _strands(cr, hp, shade(col, -0.3), lines, o * 0.55,
                     gloss=(sx - R * 0.35, -R * 0.86, R * 0.32, R * 0.08, -0.35))
            if hs in ("long_straight", "sea"):
                for side in (-1, 1):
                    _smooth(cr, [(side * R * 1.04, -R * 0.35), (side * R * 1.16, R * 0.4), (side * R * 1.2, R * 1.3),
                                 (side * R * 1.05, R * 2.15), (side * R * 0.82, R * 1.9), (side * R * 0.86, R * 1.0),
                                 (side * R * 0.84, R * 0.15)], k=0.45)
                    lp = _fs(cr, col, o)
                    _strands(cr, lp, shade(col, -0.3), [((side * R * 0.95, -R * 0.1), (side * R * 1.05, R * 0.6),
                             (side * R * 1.08, R * 1.3), (side * R * 0.96, R * 2.0))], o * 0.55)
            if hs == "long_straight" or hs == "bun":
                cr.move_to(sx, -R * 1.08)
                cr.line_to(sx + R * 0.05, -R * 0.62)
                _src(cr, INK, 0.5)
                cr.set_line_width(o * 0.7)
                cr.stroke()
            return
        if hs == "wild":
            _smooth(cr, [(-R * 1.02, -R * 0.15), (-R * 0.95, -R * 0.75), (-R * 0.4, -R * 1.08), (R * 0.4, -R * 1.08),
                         (R * 0.95, -R * 0.75), (R * 1.02, -R * 0.15), (R * 0.75, -R * 0.4), (R * 0.55, -R * 0.62),
                         (R * 0.3, -R * 0.42), (R * 0.05, -R * 0.66), (-R * 0.25, -R * 0.42), (-R * 0.5, -R * 0.62),
                         (-R * 0.75, -R * 0.38)], k=0.25)
            _fs(cr, col, o)
            return
        if hs == "bald_sparse":
            for s in (-1, 1):
                _smooth(cr, [(s * R * 0.98, -R * 0.45), (s * R * 1.12, -R * 0.2), (s * R * 1.08, R * 0.25),
                             (s * R * 0.9, R * 0.15), (s * R * 0.92, -R * 0.2)], k=0.5)
                _fs(cr, col, o)
            _src(cr, INK, 0.35)
            cr.set_line_width(o * 0.6)
            for i in range(3):
                cr.move_to(-R * 0.3 + i * R * 0.2, -R * 0.6 - i * R * 0.05)
                cr.curve_to(-R * 0.2 + i * R * 0.2, -R * 0.68, -R * 0.1 + i * R * 0.2, -R * 0.6, 0 + i * R * 0.2,
                            -R * 0.66)
                cr.stroke()
            return

    def _beard(self, cr, R, fx, mouth):
        sp = self.sp
        b = sp.beard
        if b == "none":
            return
        col = sp.hair if "beard_col" not in sp.extras else sp.brow
        o = sp.outline
        if b == "full_long":
            _smooth(cr, [(-R * 0.98, R * 0.0), (-R * 0.9, R * 0.65), (-R * 0.6, R * 1.35), (fx, R * 1.85),
                         (R * 0.6, R * 1.35), (R * 0.9, R * 0.65), (R * 0.98, R * 0.0), (R * 0.65, R * 0.32),
                         (fx + R * 0.25, R * 0.42), (fx, R * 0.48), (fx - R * 0.25, R * 0.42), (-R * 0.65, R * 0.32)],
                    k=0.45)
            _fs(cr, _vgrad(0, R * 1.8, shade(col, 0.1), shade(col, -0.12)), o)
            _src(cr, INK, 0.3)
            cr.set_line_width(o * 0.7)
            for x in (-0.5, -0.2, 0.1, 0.4):
                cr.move_to(fx + x * R, R * 0.7)
                cr.curve_to(fx + x * R - R * 0.05, R * 1.0, fx + x * R * 0.8, R * 1.3, fx + x * R * 0.55, R * 1.55)
                cr.stroke()
        elif b == "big_dark":
            _smooth(cr, [(-R * 1.0, R * 0.12), (-R * 1.04, R * 0.75), (-R * 0.7, R * 1.45), (-R * 0.25, R * 1.6),
                         (fx, R * 1.95), (R * 0.25, R * 1.6), (R * 0.7, R * 1.45), (R * 1.04, R * 0.75),
                         (R * 1.0, R * 0.12), (R * 0.7, R * 0.42), (fx, R * 0.5), (-R * 0.7, R * 0.42)], k=0.35)
            _fs(cr, _vgrad(0, R * 1.9, shade(col, 0.08), shade(col, -0.1)), o)
            _src(cr, INK, 0.35)
            cr.set_line_width(o * 0.7)
            for x in (-0.55, -0.15, 0.25, 0.6):
                cr.move_to(fx + x * R, R * 0.75)
                cr.line_to(fx + x * R * 0.7, R * 1.4)
                cr.stroke()
        elif b == "short":
            _smooth(cr, [(-R * 0.98, R * 0.0), (-R * 0.8, R * 0.7), (-R * 0.35, R * 1.02), (fx, R * 1.1),
                         (R * 0.35, R * 1.02), (R * 0.8, R * 0.7), (R * 0.98, R * 0.0), (R * 0.6, R * 0.38),
                         (fx, R * 0.48), (-R * 0.6, R * 0.38)], k=0.45)
            _fs(cr, col, o)
        elif b == "thin_long":
            _smooth(cr, [(-R * 0.7, R * 0.4), (-R * 0.45, R * 1.0), (fx, R * 1.7), (R * 0.45, R * 1.0),
                         (R * 0.7, R * 0.4), (fx, R * 0.55)], k=0.45)
            _fs(cr, col, o)
        # mouth hole so expressions read over the beard
        if mouth in ("open", "o", "teeth", "roar", "grin", "shocked"):
            _ell(cr, fx, R * 0.76, R * 0.24, R * 0.16)
            _src(cr, shade(sp.skin, -0.05))
            cr.fill()

    def _moustache(self, cr, R, fx):
        sp = self.sp
        if sp.beard in ("full_long", "big_dark", "short", "thin_long"):
            col = sp.hair
            my = R * 0.47
            _smooth(cr, [(fx, my - R * 0.02), (fx - R * 0.22, my - R * 0.06), (fx - R * 0.5, my + R * 0.1),
                         (fx - R * 0.3, my + R * 0.12), (fx, my + R * 0.06), (fx + R * 0.3, my + R * 0.12),
                         (fx + R * 0.5, my + R * 0.1), (fx + R * 0.22, my - R * 0.06)], k=0.45)
            _fs(cr, shade(col, 0.15), sp.outline * 0.85)

    def _crown(self, cr, R, t):
        sp = self.sp
        c = sp.crown
        o = sp.outline
        if c == "none":
            return
        if c == "laurel":
            for side in (-1, 1):
                for i in range(6):
                    a = math.radians(200 + i * 13) if side < 0 else math.radians(340 - i * 13)
                    x, y = R * 1.0 * math.cos(a), -R * 0.28 + R * 0.95 * math.sin(a) * 0.72
                    _ell(cr, x, y, R * 0.19, R * 0.085, a + (0.9 if side < 0 else -0.9))
                    _fs(cr, hexc("#ffc93a"), o * 0.75)
        elif c == "spikes":
            _smooth(cr, [(-R * 0.92, -R * 0.62), (R * 0.92, -R * 0.62), (R * 0.95, -R * 0.42), (-R * 0.95, -R * 0.42)],
                    k=0.1)
            _fs(cr, hexc("#3a3440"), o)
            for i in range(-2, 3):
                x = i * R * 0.36
                hgt = R * (0.62 - abs(i) * 0.12)
                _poly(cr, [(x - R * 0.15, -R * 0.6), (x, -R * 0.6 - hgt), (x + R * 0.15, -R * 0.6)])
                _fs(cr, hexc("#3a3440"), o)
            for i in (-1, 1):
                _ell(cr, i * R * 0.45, -R * 0.52, R * 0.06, R * 0.06)
                _fs(cr, hexc("#ff7a1a"), 0)
        elif c == "diadem":
            _smooth(cr, [(-R * 0.8, -R * 0.66), (0, -R * 1.02), (R * 0.8, -R * 0.66), (R * 0.72, -R * 0.55),
                         (0, -R * 0.84), (-R * 0.72, -R * 0.55)], k=0.4)
            _fs(cr, hexc("#ffc93a"), o * 0.8)
            _ell(cr, 0, -R * 0.9, R * 0.09, R * 0.11)
            _fs(cr, hexc("#1fa98f"), o * 0.6)
        elif c == "shell":
            _smooth(cr, [(-R * 0.4, -R * 0.75), (0, -R * 1.15), (R * 0.4, -R * 0.75)], k=0.5)
            _fs(cr, hexc("#ffd6e0"), o * 0.8)
            _src(cr, INK, 0.5)
            cr.set_line_width(o * 0.5)
            for i in (-1, 0, 1):
                cr.move_to(0, -R * 0.78)
                cr.line_to(i * R * 0.25, -R * 1.05)
                cr.stroke()
        elif c == "helmet":
            _smooth(cr, [(-R * 1.05, -R * 0.05), (-R * 1.0, -R * 0.75), (0, -R * 1.12), (R * 1.0, -R * 0.75),
                         (R * 1.05, -R * 0.05), (R * 0.8, -R * 0.35), (-R * 0.8, -R * 0.35)], k=0.45)
            _fs(cr, _vgrad(-R, 0, hexc("#e9c46a"), hexc("#b98a2e")), o)
            _smooth(cr, [(-R * 0.15, -R * 1.08), (-R * 0.3, -R * 1.7), (R * 0.6, -R * 1.55), (R * 0.15, -R * 1.08)],
                    k=0.5)
            _fs(cr, hexc("#d6453d"), o)


# ------------------------------------------------------------------ props (hold_l / hold_r)
def prop_bolt(size=150, col=hexc("#fff6b0"), halo=hexc("#4fc3ff")):
    def f(cr, x, y, ang, sp, back):
        if back:
            glow(cr, x, y - size * 0.45, size * 0.9, halo, 0.85)
            bolt(cr, x + size * 0.05, y - size * 0.42, size, -0.12, 0.44)
            _fs(cr, col, sp.outline * 1.1)
    return f


def prop_sickle(size=120, col=hexc("#9aa3ad")):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        cr.save()
        cr.translate(x, y)
        _limb(cr, [(0, size * 0.35), (0, -size * 0.55)], 14, hexc("#6b4628"), sp.outline * 0.8)
        cr.arc_negative(-size * 0.42, -size * 0.55, size * 0.42, 0, math.pi * 1.1)
        cr.arc(-size * 0.42, -size * 0.45, size * 0.3, math.pi * 1.1, 0)
        cr.close_path()
        _fs(cr, _vgrad(-size, 0, shade(col, 0.3), col), sp.outline)
        cr.restore()
    return f


def prop_torch(size=110):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        glow(cr, x, y - size * 0.75, size * 0.8, hexc("#ffb347"), 0.9)
        _limb(cr, [(x, y + size * 0.2), (x, y - size * 0.45)], 14, hexc("#8a6a3a"), sp.outline * 0.8)
        _smooth(cr, [(x - size * 0.18, y - size * 0.5), (x - size * 0.1, y - size * 0.85), (x, y - size * 1.1),
                     (x + size * 0.12, y - size * 0.82), (x + size * 0.18, y - size * 0.5)], k=0.5)
        _fs(cr, hexc("#ff8a1f"), sp.outline * 0.8)
        _smooth(cr, [(x - size * 0.08, y - size * 0.52), (x, y - size * 0.82), (x + size * 0.08, y - size * 0.52)], k=0.5)
        _fs(cr, hexc("#fff1a8"), 0)
    return f


def prop_cup(col=hexc("#ffc93a"), drink=hexc("#7ee08a")):
    def f(cr, x, y, ang, sp, back):
        if back:
            return
        glow(cr, x, y - 34, 50, drink, 0.6)
        _smooth(cr, [(x - 28, y - 48), (x + 28, y - 48), (x + 18, y - 14), (x - 18, y - 14)], k=0.3)
        _fs(cr, col, sp.outline * 0.8)
        _ell(cr, x, y - 48, 28, 7)
        _fs(cr, drink, sp.outline * 0.6)
        _limb(cr, [(x, y - 14), (x, y + 4)], 8, col, sp.outline * 0.6)
    return f


def prop_trident(size=230, col=hexc("#2ec4b6")):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        _limb(cr, [(x, y + size * 0.35), (x, y - size * 0.55)], 10, hexc("#c9a227"), sp.outline * 0.8)
        for dx in (-1, 0, 1):
            _poly(cr, [(x + dx * size * 0.12 - 7, y - size * 0.55), (x + dx * size * 0.12, y - size * 0.82),
                       (x + dx * size * 0.12 + 7, y - size * 0.55)])
            _fs(cr, col, sp.outline * 0.8)
        _smooth(cr, [(x - size * 0.14, y - size * 0.62), (x + size * 0.14, y - size * 0.62), (x + size * 0.12, y - size * 0.5),
                     (x - size * 0.12, y - size * 0.5)], k=0.2)
        _fs(cr, col, sp.outline * 0.8)
    return f


def prop_caduceus(size=160):
    def f(cr, x, y, ang, sp, back):
        if not back:
            return
        _limb(cr, [(x, y + size * 0.3), (x, y - size * 0.55)], 9, hexc("#ffc93a"), sp.outline * 0.7)
        for s in (-1, 1):
            _smooth(cr, [(x, y - size * 0.62), (x + s * size * 0.22, y - size * 0.72), (x + s * size * 0.12, y - size * 0.58)],
                    k=0.6)
            _fs(cr, hexc("#ffffff"), sp.outline * 0.6)
    return f


# ------------------------------------------------------------------ special bodies
def draw_baby(cr, x, y, s, expr="scared", skin=hexc("#ffd8bd"), hair=hexc("#ffd75e"), spark=True,
              look=(0.0, 0.0)):
    """Swaddled baby Zeus (matches the thumbnail)."""
    sp = Spec(head_r=78, skin=skin, hair=hair, eyes="big", hair_style="baby_curl", iris=hexc("#2b6fd1"),
              outfit="swaddle")
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    _smooth(cr, [(-80, -150), (0, -172), (80, -150), (95, -60), (55, 0), (-55, 0), (-95, -60)])
    _fs(cr, _vgrad(-170, 0, hexc("#ffffff"), hexc("#c3cfdd")), 5)
    _src(cr, INK, 0.5)
    cr.set_line_width(4)
    for pts in [[(-78, -105), (0, -80), (82, -115)], [(-70, -48), (8, -32), (70, -55)]]:
        _smooth(cr, pts, close=False)
        cr.stroke()
    if spark:
        glow(cr, 72, -138, 90, hexc("#5fd0ff"), 0.9)
        bolt(cr, 78, -150, 70, 0.25)
        _fs(cr, hexc("#fff6b0"), 4)
    _ell(cr, 55, -118, 20, 18)
    _fs(cr, skin, 4.5)
    Chibi(sp)._head(cr, Pose(expr=expr, look=look), -230)
    cr.restore()


def draw_goat(cr, x, y, s, broken_horn=False, expr="happy", star=False):
    """Amalthea: a big, gentle, cream-coloured goat (three-quarter side view, facing right)."""
    body = hexc("#f3ead8") if not star else hexc("#e8f4ff")
    dark = hexc("#d8c7a6") if not star else hexc("#b8d8ff")
    o = 5
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    if star:
        glow(cr, 0, -120, 260, hexc("#8fd8ff"), 0.6)
    # legs
    for lx in (-85, -55, 45, 75):
        _limb(cr, [(lx, -70), (lx + 2, -8)], 26, dark if lx in (-55, 75) else body, o)
        _ell(cr, lx + 4, -6, 17, 10)
        _fs(cr, hexc("#4a3a30"), o * 0.8)
    # body
    _smooth(cr, [(-130, -120), (-60, -150), (60, -150), (120, -125), (125, -75), (70, -58), (-70, -58),
                 (-135, -78)], k=0.5)
    _fs(cr, _vgrad(-150, -55, shade(body, 0.05), dark), o)
    # tail
    _smooth(cr, [(-128, -122), (-160, -150), (-150, -112)], k=0.5)
    _fs(cr, body, o)
    # neck + head (head drawn 1.45x for a chibi read)
    _smooth(cr, [(70, -140), (110, -200), (150, -205), (140, -120), (110, -100)], k=0.5)
    _fs(cr, body, o)
    cr.save()
    cr.translate(130, -190)
    cr.scale(1.45, 1.45)
    cr.translate(-130, 190)
    # horns (behind head)
    for i, hx in enumerate((118, 146)):
        if broken_horn and i == 1:
            _smooth(cr, [(hx - 8, -255), (hx - 2, -285), (hx + 12, -280), (hx + 8, -252)], k=0.3)
            _fs(cr, hexc("#cdb68a"), o)
            continue
        cr.move_to(hx - 6, -255)
        cr.curve_to(hx - 30, -300, hx - 70, -300, hx - 80, -262)
        _src(cr, INK)
        cr.set_line_width(22)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
        cr.move_to(hx - 6, -255)
        cr.curve_to(hx - 30, -300, hx - 70, -300, hx - 80, -262)
        _src(cr, hexc("#cdb68a"))
        cr.set_line_width(12)
        cr.stroke()
    # head
    _smooth(cr, [(100, -255), (165, -262), (205, -215), (200, -180), (170, -168), (120, -185), (95, -225)], k=0.5)
    _fs(cr, _vgrad(-265, -165, shade(body, 0.08), body), o)
    # ears
    for ex_, ang in ((100, 0.6), (165, -0.5)):
        _ell(cr, ex_, -238, 30, 12, ang)
        _fs(cr, dark, o)
    # beard
    _smooth(cr, [(175, -175), (190, -140), (170, -150)], k=0.5)
    _fs(cr, hexc("#ffffff"), o * 0.8)
    # eye (big, kind)
    if expr == "sleep":
        cr.move_to(140, -222)
        cr.curve_to(148, -212, 162, -212, 168, -222)
        _src(cr, INK)
        cr.set_line_width(o)
        cr.stroke()
    else:
        _ell(cr, 154, -222, 15, 17)
        _fs(cr, hexc("#ffffff"), o * 0.8)
        _ell(cr, 157, -220, 9, 10)
        _fs(cr, hexc("#6b4a2a"), 0)
        _ell(cr, 157, -220, 4, 7)
        _fs(cr, INK, 0)
        _ell(cr, 160, -225, 3, 3)
        _fs(cr, hexc("#ffffff"), 0)
    # nose + smile
    _ell(cr, 198, -196, 5, 4)
    _fs(cr, INK, 0)
    if expr in ("happy", "kind"):
        cr.move_to(180, -182)
        cr.curve_to(186, -176, 194, -176, 198, -184)
        _src(cr, INK)
        cr.set_line_width(o * 0.8)
        cr.stroke()
    _ell(cr, 178, -200, 9, 5)
    _src(cr, hexc("#ff9aa2"), 0.6)
    cr.fill()
    cr.restore()
    cr.restore()


def draw_typhon(cr, x, y, s, n_heads=7, eyes=hexc("#ff5a1f")):
    """Boss monster: huge serpent body, wings, a crown of snake heads (simplified to n_heads)."""
    o = 6
    skin = hexc("#3f5a3a")
    belly = hexc("#9bb36a")
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    # wings
    for side in (-1, 1):
        _smooth(cr, [(side * 60, -330), (side * 230, -470), (side * 330, -430), (side * 300, -330),
                     (side * 250, -360), (side * 230, -280), (side * 180, -310), (side * 120, -250)], k=0.3)
        _fs(cr, hexc("#2a2440"), o)
    # coils
    for i, (cx_, cy_, rx, ry) in enumerate(((-120, -40, 150, 55), (110, -60, 140, 50), (0, -110, 120, 45))):
        _ell(cr, cx_, cy_, rx, ry)
        _fs(cr, _vgrad(cy_ - ry, cy_ + ry, shade(skin, 0.15), shade(skin, -0.15)), o)
        _ell(cr, cx_, cy_ + ry * 0.35, rx * 0.8, ry * 0.4)
        _fs(cr, belly, o * 0.6)
    # torso
    _smooth(cr, [(-110, -130), (-130, -300), (-80, -400), (80, -400), (130, -300), (110, -130)], k=0.4)
    _fs(cr, _vgrad(-400, -130, shade(skin, 0.1), skin), o)
    _smooth(cr, [(-55, -150), (-60, -340), (60, -340), (55, -150)], k=0.4)
    _fs(cr, belly, o * 0.7)
    _src(cr, INK, 0.4)
    cr.set_line_width(4)
    for yy in range(-320, -150, 34):
        cr.move_to(-55, yy)
        cr.line_to(55, yy)
        cr.stroke()
    # snake heads on long necks
    for i in range(n_heads):
        t = i / (n_heads - 1)
        a = math.radians(-160 + t * 140)
        nx, ny = math.cos(a) * 230, -400 + math.sin(a) * 200
        cr.move_to(0, -380)
        cr.curve_to(nx * 0.3, -470, nx * 0.7, ny - 40, nx, ny)
        _src(cr, INK)
        cr.set_line_width(36)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
        cr.move_to(0, -380)
        cr.curve_to(nx * 0.3, -470, nx * 0.7, ny - 40, nx, ny)
        _src(cr, skin)
        cr.set_line_width(24)
        cr.stroke()
    for i in range(n_heads):
        t = i / (n_heads - 1)
        a = math.radians(-160 + t * 140)
        nx, ny = math.cos(a) * 230, -400 + math.sin(a) * 200
        f = 1 if nx >= 0 else -1
        cr.save()
        cr.translate(nx, ny)
        cr.scale(f, 1)
        _smooth(cr, [(-28, -10), (0, -30), (42, -18), (58, 2), (36, 20), (-20, 18)], k=0.5)
        _fs(cr, shade(skin, 0.12), o * 0.8)
        glow(cr, 18, -12, 26, eyes, 0.9)
        _ell(cr, 18, -12, 7, 5)
        _fs(cr, hexc("#ffe08a"), 0)
        cr.move_to(58, 4)
        cr.line_to(78, 0)
        cr.line_to(84, -6)
        cr.move_to(78, 0)
        cr.line_to(84, 6)
        _src(cr, hexc("#d6453d"))
        cr.set_line_width(3)
        cr.stroke()
        cr.restore()
    # main head
    _smooth(cr, [(-70, -400), (-80, -470), (0, -510), (80, -470), (70, -400), (0, -380)], k=0.5)
    _fs(cr, shade(skin, 0.08), o)
    for sdx in (-1, 1):
        glow(cr, sdx * 30, -450, 55, eyes, 0.95)
        _poly(cr, [(sdx * 12, -455), (sdx * 50, -465), (sdx * 46, -440), (sdx * 14, -442)])
        _fs(cr, hexc("#ffe08a"), o * 0.6)
    _smooth(cr, [(-40, -415), (40, -415), (30, -395), (-30, -395)], k=0.3)
    _fs(cr, hexc("#3a0a10"), o * 0.7)
    for i in range(-2, 3):
        _poly(cr, [(i * 14 - 5, -414), (i * 14 + 5, -414), (i * 14, -402)])
        _src(cr, hexc("#f4ead2"))
        cr.fill()
    cr.restore()


def draw_hundred_hander(cr, x, y, s):
    """A Hundred-Handed giant: grey-blue, a fan of muscular bent arms, three grim heads."""
    o = 6
    skin = hexc("#8aa0b8")
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    n = 12
    for i in range(n):
        side = -1 if i < n // 2 else 1
        k = (i if side < 0 else n - 1 - i) / (n // 2 - 1)
        a = math.radians(70 + k * 100)
        sx_, sy_ = side * 85, -300 + k * 60
        ex_ = sx_ + side * math.sin(a) * 120
        ey_ = sy_ + math.cos(a) * 120
        a2 = a + math.radians(35)
        hx_ = ex_ + side * math.sin(a2) * 105
        hy_ = ey_ + math.cos(a2) * 105
        _limb(cr, [(sx_, sy_), (ex_, ey_), (hx_, hy_)], 30, shade(skin, -0.04 * (i % 3)), o)
        _ell(cr, hx_, hy_, 22, 20)
        _fs(cr, shade(skin, -0.08), o)
    for side in (-1, 1):
        _limb(cr, [(side * 50, -150), (side * 62, -24)], 50, skin, o)
        _ell(cr, side * 68, -14, 38, 18)
        _fs(cr, shade(skin, -0.25), o)
    _smooth(cr, [(-115, -150), (-140, -300), (-70, -370), (70, -370), (140, -300), (115, -150), (0, -130)], k=0.4)
    _fs(cr, _vgrad(-370, -130, shade(skin, 0.12), shade(skin, -0.1)), o)
    _src(cr, INK, 0.4)
    cr.set_line_width(4.5)
    for sd in (-1, 1):
        cr.move_to(sd * 10, -320)
        cr.curve_to(sd * 50, -300, sd * 80, -305, sd * 95, -325)
        cr.stroke()
    _smooth(cr, [(-100, -175), (100, -175), (85, -118), (-85, -118)], k=0.3)
    _fs(cr, hexc("#5b4a3a"), o)
    for (hx, hy, r) in ((-82, -395, 40), (82, -395, 40), (0, -420, 52)):
        _ell(cr, hx, hy, r, r * 0.95)
        _fs(cr, skin, o)
        for sdx in (-1, 1):
            _ell(cr, hx + sdx * r * 0.36, hy, r * 0.15, r * 0.13)
            _fs(cr, hexc("#ffe08a"), o * 0.6)
            _poly(cr, [(hx + sdx * r * 0.12, hy - r * 0.2), (hx + sdx * r * 0.6, hy - r * 0.32),
                       (hx + sdx * r * 0.58, hy - r * 0.2), (hx + sdx * r * 0.14, hy - r * 0.1)])
            _fs(cr, INK, 0)
        cr.move_to(hx - r * 0.3, hy + r * 0.5)
        cr.line_to(hx + r * 0.3, hy + r * 0.5)
        _src(cr, INK)
        cr.set_line_width(o * 0.8)
        cr.stroke()
    cr.restore()


def draw_cyclops(cr, x, y, s):
    sp = Spec(head_r=80, skin=hexc("#c58c6a"), hair=hexc("#4a2c1d"), hair_style="wild", outfit="loincloth",
              cloth=hexc("#6b4a2a"), cloth2=hexc("#3a2a1a"), shoulder=78, waist=62, hem=66, torso_h=130,
              leg_l=80, leg_w=30, arm_w=30, hand_r=20, beard="short", jaw=0.8)
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    fig = Chibi(sp)
    # draw everything but the face, then a single eye
    p = Pose(arm_l=(30, 40), arm_r=(150, -40), hold_r=_hammer)
    hip_y, sh_y, head_y = fig._geo(p)
    fig._legs(cr, p, hip_y)
    fig._hair_back(cr, p, head_y)
    fig._torso(cr, p, hip_y, sh_y)
    R = sp.head_r
    cr.save()
    cr.translate(0, head_y)
    fig._head_path(cr, R, 1.0, sp.jaw)
    _fs(cr, sp.skin, sp.outline)
    fig._beard(cr, R, 0, "flat")
    glow(cr, 0, -R * 0.05, R * 0.6, hexc("#ffcf5a"), 0.5)
    _ell(cr, 0, -R * 0.05, R * 0.34, R * 0.3)
    _fs(cr, hexc("#ffffff"), sp.outline)
    _ell(cr, 0, -R * 0.03, R * 0.17, R * 0.17)
    _fs(cr, hexc("#d98b1f"), 0)
    _ell(cr, 0, -R * 0.03, R * 0.08, R * 0.08)
    _fs(cr, INK, 0)
    _poly(cr, [(-R * 0.4, -R * 0.42), (R * 0.4, -R * 0.42), (R * 0.36, -R * 0.32), (-R * 0.36, -R * 0.32)])
    _fs(cr, sp.hair, sp.outline * 0.7)
    fig._moustache(cr, R, 0)
    fig._hair_front(cr, R, 0)
    cr.restore()
    for side, arm, hold in ((-1, p.arm_l, None), (1, p.arm_r, p.hold_r)):
        fig._arm(cr, p, side, sh_y, arm, hold)
    cr.restore()


def _hammer(cr, x, y, ang, sp, back):
    if not back:
        return
    _limb(cr, [(x, y + 30), (x, y - 110)], 14, hexc("#6b4628"), sp.outline * 0.8)
    _smooth(cr, [(x - 50, y - 150), (x + 50, y - 150), (x + 50, y - 105), (x - 50, y - 105)], k=0.15)
    _fs(cr, hexc("#7d8792"), sp.outline)
