# 银魂人物的 JoJo 现行画法（2026-11 起游戏里用这一套）。
#   chars/rig.py 的姿势和各人模块的道具不动；每个人的头、躯干、身材、配色在 cast_*.py 里重画，
#   注册角色时 apply() 把原来大头 Q 版的美术换掉。要临时退回旧画法：环境变量 GINTAMA_OLD_ART=1。
import copy
import os

from . import faces
from .px import Cv, OUTLINE, rgba

ART = {}                      # 角色 id（路人配色是 id__vN）-> Spec
ENABLED = not os.environ.get('GINTAMA_OLD_ART')

_STD = ('normal', 'blink', 'talk', 'angry', 'shout', 'shock', 'happy', 'sad', 'cry', 'hurt', 'smug', 'gloom', 'sleep')


def _load():
    from . import cast_main, cast_more, cast_extra  # noqa: F401  （导入时往 ART 里登记）


class _Look:
    """挂在角色定义上的新画法"""

    def __init__(self, spec, body, pal):
        self.spec, self.body, self.pal = spec, body, pal
        self.anchor = (spec.hax, spec.chin)
        self._pal_cache = (None, None)

    def live_pal(self, head_pal):
        """头的调色板可能被场景临时改过（黑灰脸），躯干和零件跟着用同一份"""
        p = dict(self.pal)
        for k, v in head_pal.items():
            p[k] = '#%02x%02x%02x' % tuple(v[:3]) if len(v) == 3 or v[3] == 255 else v
        return p


def head_image(d, expr):
    """带描边的头像（对话框、场景里单独贴头时用）"""
    from chars.rig import EXPR_FALLBACK
    from .compose import resolve
    key = resolve(d.heads_art, expr, EXPR_FALLBACK)
    s = d._heads.get(key)
    if s is None:
        rows = d.heads_art[key].split('\n')
        cv = Cv(len(rows[0]) + 2, len(rows) + 2)
        cv.grid(rows, 1, 1, d.jj.live_pal(d.head_pal))
        hook = d.jj.spec.head_extra
        if hook:
            hook(cv, 1, 1, d.jj.live_pal(d.head_pal))
        cv.outline(OUTLINE)
        s = cv.img()
        bb = s.getbbox()
        s = s.crop(bb) if bb else s
        d._heads[key] = s
    return s


def variant(d, key):
    """同一个角色换一套画法（比如还没缠绷带的高杉）：复制定义再换美术"""
    d2 = copy.copy(d)
    d2.jj_key = None
    return apply(d2, key)


def head_raw(d, expr):
    """不裁边的描边头像：贴在 compose() 给出的头框左上角往左上 1 px 处正好对齐"""
    from chars.rig import EXPR_FALLBACK
    from .compose import resolve
    key = resolve(d.heads_art, expr, EXPR_FALLBACK)
    rows = d.heads_art[key].split('\n')
    cv = Cv(len(rows[0]) + 2, len(rows) + 2)
    cv.grid(rows, 1, 1, d.jj.live_pal(d.head_pal))
    cv.outline(OUTLINE)
    return cv.img()


def apply(d, key=None):
    if not ENABLED or d is None:
        return d
    if not ART:
        _load()
    key = key or getattr(d, 'id', None)
    spec = ART.get(key)
    if spec is None or not hasattr(d, 'heads_art') or getattr(d, 'jj_key', None) == key:
        return d
    body = spec.make_body()
    pal = dict(faces.FACE_PAL)
    pal.update(body.pal)
    rgb_pal = {k: rgba(v)[:3] for k, v in pal.items() if v is not None}
    keys = list(dict.fromkeys(list(_STD) + list(d.heads_art) + list(spec.heads)))
    arts, anchors = {}, {}
    face = faces.Face(spec.head)
    for k in keys:
        if d.heads_art.get(k) == '.' and k not in spec.heads:          # 原来就是“不画头”
            rows, anchor = ['.'], None
        elif k in spec.heads:
            rows, anchor = spec.heads[k]
        else:
            alias = spec.expr.get(k, k)
            if alias in spec.heads:
                rows, anchor = spec.heads[alias]
            else:
                rows, anchor = faces.make(face, alias), None
        arts[k] = '\n'.join(rows)
        if anchor:
            anchors[k] = anchor
    d.heads_art, d.head_pal, d.jj_anchor = arts, rgb_pal, anchors
    TH, tw = body.TH, body.tw
    torsos = {'default': '\n'.join(body.torso)}
    for name, v in body.torsos.items():
        if 'torso' in v:
            torsos[name] = '\n'.join(v['torso'])
    d.torso_art = torsos if len(torsos) > 1 else torsos['default']
    d.torso_pal = rgb_pal
    d._heads, d._torsos, d._ports = {}, {}, {}
    d.jj = _Look(spec, body, pal)
    d.jj_key = key
    d.head_anchor = (spec.hax - body.hx, spec.chin)
    d.neck = (tw // 2 + body.hx, 0)
    d.hip = (tw // 2, TH - 1)
    d.shoulder_f = (tw - 1 + body.shoulder, body.arm_y)
    d.shoulder_b = (-body.shoulder, body.arm_y)
    d.arm_len, d.arm_w, d.leg_w = body.arm_len, body.arm_w, body.leg_w
    d.leg_len, d.leg_gap, d.shoe_h = body.LH, 3, body.shoe_h
    c = lambda v: rgba(v)[:3]
    d.sleeve_f, d.sleeve_b = c(body.sleeveF or body.sleeve), c(body.sleeve)
    d.hand, d.pants, d.shoes = c(body.glove or body.hand), c(body.pants), c(body.shoe)
    d.jj_weapon0 = getattr(d, 'jj_weapon0', None) or d.weapon_len
    d.weapon_len = spec.weapon_len or max(8, int(round(d.jj_weapon0 * 0.75)))
    if getattr(d, 'behind', None) is not None:          # 旧画法的后发层：新画法画在 back 钩子里
        d.behind = None
    if getattr(d, 'back_layers', None):
        d.back_layers = tuple(f for f in d.back_layers if f.__name__ in spec.keep_layers)

    def head(expr=None, variant=0, _d=d):
        if variant:
            sub = _d._variant(variant)
            if sub is not None:
                return sub.head(expr)
        return head_image(_d, expr)
    d.head = head

    def portrait_fn(expr, t, talking, _d=d):
        from engine.gfx import scale_nearest
        return scale_nearest(head_image(_d, expr or 'normal'), 2)
    if hasattr(type(d), 'portrait_fn'):
        d.portrait_fn = portrait_fn
    if spec.on_apply:
        spec.on_apply(d)
    return d
