# 角色定义用的小零件：登记函数、身高表、制服躯干、头发 / 披风之类的挂件。
#   比例沿用 JoJo 第四、五部：站着 1 px ≈ 6 cm，180 cm = 30 px；头一样大，身高差放在躯干和腿上。
from . import ART
from .px import rows, shade
from .rig import Body, grid_part, chain, X, Y

SKIN, SKIN_D = '#f6c49a', '#d8946c'
BASE = {'s': SKIN, 'd': SKIN_D, 'w': '#ffffff', 'm': '#a04e44', 'b': '#1a1438'}

# cm → (躯干高, 腿长)
HEIGHT = {215: (13, 12), 200: (11, 11), 192: (10, 10), 188: (10, 9), 185: (10, 9), 184: (10, 9), 183: (10, 9), 182: (9, 9),
          180: (9, 9), 178: (9, 9), 177: (9, 9), 176: (9, 8), 175: (9, 8), 172: (9, 8), 170: (8, 8), 168: (8, 8),
          165: (8, 7), 163: (8, 7), 160: (8, 7), 158: (7, 7), 155: (7, 7), 150: (7, 6), 140: (6, 6), 130: (6, 5), 120: (5, 5)}


def P_(**kw):
    p = dict(BASE)
    p.update(kw)
    p.setdefault('S', p['s'])             # 字符稿里的大写 S = 皮肤（对齐用）
    return p


class Spec:
    def __init__(self, cid, head, chin, hax, make_body, heads, expr, weapon_len, keep_layers, on_apply, head_extra):
        self.cid, self.head, self.chin, self.hax = cid, head, chin, hax
        self.make_body, self.heads, self.expr = make_body, heads, expr
        self.weapon_len, self.keep_layers, self.on_apply, self.head_extra = weapon_len, keep_layers, on_apply, head_extra


def edit(head, **changes):
    """在一张头稿上换几行：edit(H, r8='....', r9='....')；长度必须一致"""
    out = list(rows(head) if isinstance(head, str) else head)
    for k, v in changes.items():
        i = int(k[1:])
        assert len(v) == len(out[i]), (k, v, len(v), len(out[i]))
        out[i] = v
    return out


def who(cid, cm, head, pal, torso, top, pants, shoe, chin=13, hax=9, TH=None, LH=None, arm_w=3, leg_w=3,
        heads=None, expr=None, hide_head=False, back=(), front=(), mid=None, over_head=None, sheath=None, umb=None,
        torsos=None, weapon_len=None, keep_layers=(), on_apply=None, head_extra=None, same=(), **kw):
    """登记一个角色。head = 正常脸的字符稿；chin = 下巴在第几行；heads = {表情: 字符稿 或 (字符稿, (hax, chin))}
    expr = {表情名: 借用另一个表情名}；same = 和这个角色共用一套画法的其他 id"""
    if TH is None or LH is None:
        h = HEIGHT[cm]
        TH, LH = TH or h[0], LH or h[1]
    tor = rows(torso)
    if len(tor) != TH:                      # 躯干稿比身高需要的短 / 长：重复或删掉中段
        mid_i = len(tor) // 2
        while len(tor) < TH:
            tor.insert(mid_i, tor[mid_i])
        while len(tor) > TH:
            del tor[mid_i]
    tw = len(tor[0])
    assert all(len(r) == tw for r in tor), (cid, '躯干宽度不齐', [len(r) for r in tor])
    base = rows(head) if isinstance(head, str) else list(head)
    pal = dict(pal)
    pal.setdefault('q', shade(top, -0.3))
    pal.setdefault('j', top)
    var = {}
    for name, v in (torsos or {}).items():
        v = dict(v)
        if 'torso' in v:
            t = rows(v['torso'])
            while len(t) < TH:
                t.insert(len(t) // 2, t[len(t) // 2])
            while len(t) > TH:
                del t[len(t) // 2]
            v['torso'] = t
        var[name] = v
    extra = {}
    if sheath:
        extra['sheath'] = sheath
    if umb:
        extra['umb'] = umb

    def make_body():
        from .compose import sheath_hook, weapon_hook
        return Body(lambda _n: (base, hax, chin), TH=TH, LH=LH, tw=tw, arm_w=arm_w, leg_w=leg_w, pal=dict(pal), torso=tor,
                    top=top, pants=pants, shoe=shoe, hax=hax, skin=kw.get('skin', pal.get('s', SKIN)),
                    back=chain(sheath_hook, *(back if isinstance(back, (list, tuple)) else (back,))),
                    front=chain(*(front if isinstance(front, (list, tuple)) else (front,)), weapon_hook),
                    mid=mid, over_head=over_head, torsos=var, extra=extra,
                    **{k: v for k, v in kw.items() if k != 'skin'})

    hd = {}
    for k, v in (heads or {}).items():
        if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], tuple):
            hd[k] = (rows(v[0]) if isinstance(v[0], str) else list(v[0]), v[1])
        else:
            hd[k] = (rows(v) if isinstance(v, str) else list(v), None)
    spec = Spec(cid, base, chin, hax, make_body, hd, dict(expr or {}), weapon_len, tuple(keep_layers), on_apply, head_extra)
    ART[cid] = spec
    for other in same:
        ART[other] = spec
    return spec


# ------------------------------------------------------------------ 挂件
def head_part(txt, dx, dy, when=None):
    """挂在头上 / 头后面的一块（长发、发髻、角、斗笠）：相对头稿左上角"""
    fn = grid_part(txt, dx, dy, where='head')
    if when is None:
        return fn
    return lambda cv, B, P, ctx: when(P) and fn(cv, B, P, ctx)


def torso_part(txt, dx, dy):
    return grid_part(txt, dx, dy, where='torso')


def cape(col, dark, hem=None, spread=3, lining=None):
    """身后的披风 / 长外套下摆：从肩到小腿的梯形（身体后面）"""
    def fn(cv, B, P, ctx):
        if P.get('lie'):
            return
        by = ctx['by']
        top = B.LH + B.TH - 2 + by
        bottom = max(2, (hem if hem is not None else 2) + min(0, by))
        n = max(1, top - bottom)
        for k in range(n + 1):
            y = top - k
            fl = int(round(spread * k / n))
            xo = ctx['tx'](max(0, min(B.TH - 1, y - B.LH - by)))
            x0 = -B.tw // 2 - 1 - fl + xo
            x1 = B.tw // 2 + (fl // 2) + xo
            cv.hline(X(x0), X(x1), Y(y), col)
            cv.put(X(x0), Y(y), dark)
            cv.put(X(x0 + 1), Y(y), dark)
            if lining:
                cv.put(X(x1), Y(y), lining)
    return fn


def apron(col, dark, length=4, top=3, strap=None):
    """胸下到大腿的围裙（盖在衣服前面）"""
    def fn(cv, B, P, ctx):
        if P.get('lie'):
            return
        by = ctx['by']
        for k in range(top + length):
            y = B.LH + top - 1 - k + by
            if y < 1:
                continue
            xo = ctx['tx'](max(0, min(B.TH - 1, y - B.LH - by)))
            cv.hline(X(-B.tw // 2 + 2 + xo), X(B.tw // 2 - 1 + xo), Y(y), col)
            cv.put(X(-B.tw // 2 + 2 + xo), Y(y), dark)
        if strap:
            for y in range(B.LH + top + by, B.LH + B.TH + by - 1):
                cv.put(X(-B.tw // 2 + 3 + ctx['tx'](B.TH - 1)), Y(y), strap)
    return fn


def uniform_torso(TH, collar='C', gold='G'):
    """真选组制服：白领巾 + 金边门襟 + 金腰线"""
    r = ['qjCCCjjj', 'qjCCCGjj', 'qjjCCGjj', 'qjjCCGjj', 'qjjjCGjj'] + ['qjjjjGjj'] * max(0, TH - 6) + ['qGGGGGGG']
    return '\n'.join(r[:TH - 1] + [r[-1]])
