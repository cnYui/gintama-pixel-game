# 把原 rig 的姿势参数（手臂角度、腿的模式、起伏、前倾、武器角度……）翻译成 JoJo 骨架的一帧。
#   原来每个动作有几帧、什么时候出手、道具挂在哪，全部不变；换掉的只是人长什么样。
#   返回的 ctx 和原 compose() 同名同义（hand_f / head / torso / hip…），各人模块里的道具函数照常能用。
import math

from PIL import Image

from . import rig as R
from .px import Cv, OUTLINE, shade

OFF_X = 48 - R.OX            # 原画布脚点 (48, 80)，地面那一行是 79
OFF_Y = 79 - R.OY

CURRENT_POSE = ['idle']      # chars.render_sprite 进来时记下动作名（挥手和吃东西的角度一样，要靠名字分）

OUTWARD = ('cheer', 'shock', 'run_away', 'jump', 'hit', 'fly', 'cheer_crowd', 'flee', 'otaku_cheer', 'dangle', 'hit_sad',
           'jump_angry', 'jump_shout', 'laugh_noha')


# ------------------------------------------------------------------ 手臂
def _pt(a, r):
    a = math.radians(a)
    return int(round(math.sin(a) * r)), int(round(-math.cos(a) * r))


def _norm(a):
    a = a % 360
    return a - 360 if a > 180 else a


def arm_specs(pp, L, armed):
    """返回 (aF, aN, 附加标志)。原角度：0 垂下、90 朝前、180 举高"""
    pose = CURRENT_POSE[0]
    af, ab = _norm(pp['arm_f']), _norm(pp['arm_b'])
    flags = {}
    raised_f, raised_b = abs(af) >= 100, abs(ab) >= 100
    outward = pose in OUTWARD or (raised_f and raised_b and pp['expr'] not in ('cry', 'wail'))

    def bent(a):
        if 35 <= a <= 105:
            return (_pt(a - 30, L * 0.55), _pt(a, L))
        return _pt(a, L)

    # 远侧（朝右时在前面）的手：拿武器的那只
    if raised_f and not armed:
        wob = int(round(math.sin(math.radians(af * 5)) * 1.0))
        if pp['expr'] in ('cry', 'wail') and raised_b:
            aF = ((2, 0), (-1, 3 + wob))
        elif outward or pose in ('wave', 'wave_mic'):
            h = max(L - 1, int(round(-math.cos(math.radians(af)) * L)))
            aF = ((3, 1), (4 + int(round(math.sin(math.radians(af)) * 2)), h))
        elif af > 0:                                      # 单手抬到脸边：吃、喝、想、挖鼻孔、抽烟
            reach = (af - 100) / 80.0                     # 角度越大手越靠近脸
            aF = ((3, 0), (int(round(4 - 4 * reach)), int(round(2 + 2.5 * reach))))
        else:
            aF = _pt(af, L)
        flags['aF_top'] = True
    else:
        aF = bent(af)
        if raised_f:
            flags['aF_top'] = True
        elif 40 <= af < 100 or (armed and af >= 20):
            flags['aF_front'] = True
    # 近侧的手
    if raised_b and ab != 180 and (outward or ab > 0 or pose in ('lie',)):
        if pp['expr'] in ('cry', 'wail') and raised_f:
            aN = ((0, 0), (3, 3))
        else:
            h = max(L - 2, int(round(-math.cos(math.radians(ab)) * L)))
            aN = ((-3, 1), (-4 - int(round(abs(math.sin(math.radians(ab))) * 2)), h))
    elif raised_b:
        aN = _pt(ab, L)
        flags['aN_back'] = True
    else:
        aN = bent(ab)
    if armed and pose == 'shoulder':                      # 刀扛在肩上：手收在胸前，刀从脑后过去
        aF, flags['aF_front'] = ((2, -2), (3, 0)), True
        flags.pop('aF_top', None)
        flags['wpn_back'] = True
    if pose == 'arms_crossed' or pose.startswith('arms_crossed'):
        aF = ((0, -3), (-4, -2))
        aN = ((1, -3), (5, -2))
        flags['aF_front'] = True
        flags.pop('aF_top', None)
    return aF, aN, flags


# ------------------------------------------------------------------ 腿
def leg_specs(pp, B):
    """返回 (lN, lF, 身体下沉)"""
    mode = pp['legs']
    L = B.LH - B.shoe_h
    kn = max(2, (L + 1) // 2)
    k = B.LH / 7.0
    if mode in ('walk', 'run'):
        ph, st, lift = pp['leg_phase'], pp['stride'], pp['lift']
        out = []
        for i in range(2):
            a = ph + (math.pi if i else 0)
            dx = int(round(math.sin(a) * st * k))
            up = int(round(max(0.0, math.cos(a)) * lift * (k if mode == 'run' else 1)))
            if up >= 1:
                out.append(((dx // 2 + 1, -kn + 1), (dx, up)))
            else:
                out.append((dx, 0))
        return out[0], out[1], 0
    if mode == 'jump':
        return ((0, -kn + 1), (-2, 3)), ((2, -kn + 1), (3, 2)), 0
    if mode == 'sit':
        return (L + 1, 0), (L + 2, 0), max(0, B.LH - 2)
    if mode == 'kneel':
        d = max(2, min(3, L - 2))
        return ((1, -kn), (-kn, 0)), ((kn + 1, 0), (kn + 1, 0)), d
    if mode == 'spread':
        return (-2, 0), (2, 0), 0
    if mode == 'lunge':
        return (-4, 0), ((3, -kn + 1), (4, 0)), 1
    if mode == 'none':
        return None, None, B.LH
    return None, None, 0


# ------------------------------------------------------------------ 手里的东西
def _stroke(cv, x0, y0, x1, y1, col, wide=1, edge=None):
    cv.line(x0, y0, x1, y1, col)
    if wide > 1:
        dx, dy = x1 - x0, y1 - y0
        ox, oy = (0, 1) if abs(dx) >= abs(dy) else (1, 0)
        for k in range(1, wide):
            sgn = -1 if k % 2 == 0 else 1
            n = (k + 1) // 2 * sgn
            cv.line(x0 + ox * n, y0 + oy * n, x1 + ox * n, y1 + oy * n, edge if (edge and k == 1) else col)


def draw_weapon(cv, kind, hx, hy, angle, length, umb):
    a = math.radians(angle)
    vx, vy = math.cos(a), -math.sin(a)

    def pt(t, off=0.0):
        return int(round(hx + vx * t - vy * off)), int(round(hy + vy * t + vx * off))

    def seg(t0, t1, col, wide=1, edge=None):
        (x0, y0), (x1, y1) = pt(t0), pt(t1)
        _stroke(cv, x0, y0, x1, y1, col, wide, edge)

    canopy, dark = umb
    if kind == 'bokuto':
        seg(-2, 2, '#4a2e20')
        seg(3, length, '#d4a868', 2, '#8a5c30')
    elif kind in ('katana', 'sword'):
        seg(-2, 1, '#2c2438')
        x, y = pt(2)
        for off in (-1, 0, 1):
            cv.put(*pt(2, off), '#d8b04a')
        seg(3, length + 1, '#d6e0ee', 2, '#8e98b4')          # 刀身用原画法的钢色：过场剪影按这个颜色认刀
        cv.put(*pt(length + 1), '#ffffff')
    elif kind == 'benizakura':
        seg(-2, 1, '#3c141e')
        seg(2, length + 1, '#d0203a', 3, '#7a1020')
        seg(3, length, '#ff8080')
    elif kind == 'umbrella':
        seg(-3, 1, '#5a4040')
        seg(2, length - 3, canopy, 3, dark)
        seg(length - 2, length, '#d4d8e4')
    elif kind == 'umbrella_open':
        seg(-2, length - 1, '#5a4a3a')
        r = length * 0.62
        cx, cy = pt(length)
        px_, py_ = -vy, vx
        for k in range(0, 5):
            w = r * (1.0, 0.95, 0.8, 0.55, 0.25)[k]
            bx, by = cx + vx * (k - 2), cy + vy * (k - 2)
            _stroke(cv, int(round(bx - px_ * w)), int(round(by - py_ * w)), int(round(bx + px_ * w)), int(round(by + py_ * w)),
                    dark if k == 0 else canopy, 2)
        for s in (-0.5, 0.5):
            _stroke(cv, int(round(cx + vx * 2)), int(round(cy + vy * 2)), int(round(cx + px_ * r * s - vx * 2)),
                    int(round(cy + py_ * r * s - vy * 2)), dark)
        cv.put(*pt(length + 4), '#d4d8e4')
    elif kind == 'bazooka':
        seg(-8, length * 0.75, '#4a6046', 5, '#33422f')
        seg(-7, length * 0.7, '#82a070')
        seg(length * 0.75 - 1, length * 0.75, '#26262e', 6)
    elif kind == 'kunai':
        seg(-1, 1, '#3a2438')
        seg(2, 6, '#dce2ee')
    elif kind == 'naginata':
        seg(-8, length + 2, '#96603c')
        seg(length + 3, length + 8, '#e6ecf6', 2, '#8e98b4')
    elif kind == 'kiseru':
        seg(-1, 7, '#3c2832')
        seg(7, 8, '#dcb43c', 2)
    elif kind == 'staff':
        seg(-7, length, '#96703c')
    return pt(length)


def sheath_hook(cv, B, P, ctx):
    """腰上的刀 / 背着的伞（身体后面）；扛在肩上的武器也画在这一层"""
    if P.get('wpn_back') and P.get('wpn'):
        kind, angle, length = P['wpn']
        sx, sy = ctx['shF']
        ctx['tip'] = draw_weapon(cv, kind, R.X(sx + 1), R.Y(sy), angle, length + 2, B.extra.get('umb', ('#b49ad8', '#7a5ca8')))
    spec = B.extra.get('sheath')
    if not spec or not P.get('sheath') or P.get('lie'):
        return
    kind = spec.get('kind', 'katana')
    by, bx = ctx['by'], ctx['bx']
    y0 = max(2, B.LH + 3 + by)
    front, back = spec.get('front', 2), spec.get('back', 5)
    fx, fy = B.tw // 2 + front + bx, y0 + 2
    kx, ky = -B.tw // 2 - back + bx, y0 - 1
    X, Y = R.X, R.Y
    if kind == 'umbrella':
        canopy, dark = B.extra.get('umb', ('#b49ad8', '#7a5ca8'))
        cv.line(X(fx), Y(fy), X(fx - 3), Y(fy - 1), '#5a4040')
        cv.line(X(fx - 4), Y(fy - 1), X(kx), Y(ky), canopy)
        cv.line(X(fx - 4), Y(fy - 2), X(kx + 1), Y(ky - 1), dark)
        cv.line(X(fx - 4), Y(fy), X(kx + 2), Y(ky + 1), canopy)
        return
    col, dk, hilt = spec.get('col', '#3a3446'), spec.get('dark', '#1e1a26'), spec.get('hilt', '#c8a034')
    cv.line(X(fx), Y(fy), X(fx - 2), Y(fy - 1), hilt)
    cv.line(X(fx - 3), Y(fy - 1), X(kx), Y(ky), col)
    cv.line(X(fx - 3), Y(fy - 2), X(kx + 1), Y(ky - 1), dk)


def weapon_hook(cv, B, P, ctx):
    w = P.get('wpn')
    h = ctx.get('handF')
    if not w or not h or P.get('wpn_back'):
        return
    kind, angle, length = w
    hx, hy = R.X(h[0]), R.Y(h[1])
    ctx['tip'] = draw_weapon(cv, kind, hx, hy, angle, length, B.extra.get('umb', ('#b49ad8', '#7a5ca8')))
    if kind not in ('bazooka',):                  # 指节压在握柄上
        hand = B.glove or B.hand
        cv.rect(hx - 1, hy, hx, hy + 1, hand)
        cv.put(hx - 1, hy + 1, shade(hand, -0.25))


# ------------------------------------------------------------------ 一帧
def resolve(arts, e, fallback):
    e = e or 'normal'
    seen = set()
    while e not in arts and e not in seen:
        seen.add(e)
        e = fallback.get(e, 'normal')
    return e if e in arts else 'normal'


def compose(d, img, pp, t):
    from chars.rig import EXPR_FALLBACK
    J = d.jj
    B = J.body
    key = resolve(d.heads_art, pp['expr'], EXPR_FALLBACK)
    hrows = d.heads_art[key].split('\n')
    hax, chin = d.jj_anchor.get(key, J.anchor)
    B.head_of = lambda _name: (hrows, hax, chin)
    B.pal = J.live_pal(d.head_pal)

    kind = pp['weapon_kind'] or d.weapon
    wa = pp['weapon']
    armed = wa is not None and bool(kind)
    aF, aN, flags = arm_specs(pp, B.arm_len, armed)
    lN, lF, drop = leg_specs(pp, B)
    lean = pp['lean']
    half = int(lean / 2)
    P = dict(dy=-pp['bob'], bx=pp['dx'] + half, lean=lean - half, drop=drop,
             hx=pp['head_dx'], hy=-pp['head_dy'], aF=aF, aN=aN, lN=lN, lF=lF,
             hideF=pp['hide_arm_f'], hideN=pp['hide_arm_b'],
             no_legs=bool(d.legs_hidden) or pp['legs'] in ('none', 'custom'),
             torso=pp['torso'], item=None, expr=key,
             sheath=bool(d.sheathed) and pp['sheathed'] and (wa is None or kind != d.weapon),
             wpn=(kind, wa, d.weapon_len) if armed else None)
    P.update(flags)
    cv = R.draw(B, P)
    ctx = cv.ctx

    dy = int(pp['dy'])
    ox, oy = OFF_X, OFF_Y + dy
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    layer.paste(cv.img(), (ox, oy))
    img.alpha_composite(layer)

    def at(p):
        return None if p is None else (R.X(p[0]) + ox, R.Y(p[1]) + oy)

    TH, tw = B.TH, B.tw
    top_y = R.Y(B.LH + TH - 1 + ctx['by']) + oy
    tx = R.X(-tw // 2 + ctx['tx'](TH - 1)) + ox
    hand_f = at(ctx.get('handF'))
    tip = ctx.get('tip')
    tip = (tip[0] + ox, tip[1] + oy) if tip else None
    if pp['trail']:
        a0, a1, prog, rad = pp['trail']
        from engine.fx import slash_arc
        s = at(ctx['shF'])
        slash_arc(img, s[0], s[1], rad * 0.85, a0, a1, prog, (255, 255, 255), 2)
    return {'hand_f': hand_f, 'hand_b': at(ctx.get('handN')), 'tip': tip,
            'head': (ctx['hx0'] + ox, ctx['hy0'] + oy, len(hrows[0]), len(hrows)),
            'torso': (tx, top_y, tw, TH), 'hip': (R.X(ctx['bx']) + ox, R.Y(B.LH + ctx['by']) + oy + 0.5),
            'shoulder_f': at(ctx['shF']), 'shoulder_b': at(ctx['shN']), 't': t, 'def': d, 'params': pp}


# ------------------------------------------------------------------ 道具函数直接画手脚（踢腿、单独抬一只手）
def _stamp(cv, pts, cols):
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        vert = abs(y1 - y0) >= abs(x1 - x0)
        w = len(cols)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for k in range(w):
                if vert:
                    cv.put(int(round(x)) - (w - 1) // 2 + k, int(round(y)), cols[k])
                else:
                    cv.put(int(round(x)), int(round(y)) + (w - 1) // 2 - k, cols[k])


def _paste_part(img, cv):
    cv.outline(OUTLINE)
    img.alpha_composite(cv.img())


def draw_leg(img, d, hip, foot, back=False):
    B = d.jj.body
    pant = R._seg_cols(B.pants, B.leg_w, back)
    cv = Cv(img.width, img.height)
    _stamp(cv, [hip, foot], pant)
    fx, fy = int(round(foot[0])), int(round(foot[1]))
    shoe = shade(B.shoe, -0.26) if back else B.shoe
    cv.rect(fx - 1, fy - B.shoe_h + 2, fx + 2, fy + 1, shoe)
    _paste_part(img, cv)


def draw_arm(img, d, s, a_deg, sleeve, back=False):
    B = d.jj.body
    a = math.radians(a_deg)
    L = B.arm_len
    h = (s[0] + math.sin(a) * L, s[1] + math.cos(a) * L)
    m = (s[0] + math.sin(a) * L * 0.7, s[1] + math.cos(a) * L * 0.7)
    col = '#%02x%02x%02x' % tuple(sleeve[:3])
    cv = Cv(img.width, img.height)
    _stamp(cv, [s, m], R._seg_cols(col, B.arm_w, False))
    _stamp(cv, [m, h], R._seg_cols(B.glove or B.hand, B.arm_w, back))
    _paste_part(img, cv)
    return h
