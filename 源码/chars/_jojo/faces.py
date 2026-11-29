# 表情：每个人只手写一张“正常脸”，其余表情在眼睛 / 眉 / 嘴的位置上改几格。
#   认字符：e = 瞳孔、w = 眼白、b = 眉和眼线、m = 嘴、s / d = 皮肤。
#   表情用到的颜色是数字字符（不和各人自己的调色板撞）：1 腮红 2 眼泪 3 张开的嘴 4 抑郁竖线 5 脸上阴影 6 高光白 7 红 8 青
FACE_PAL = {'1': '#f09090', '2': '#7cc8ff', '3': '#6e1a2c', '4': '#4a6cc8', '5': '#c08070', '6': '#ffffff',
            '7': '#e0303c', '8': '#40e0e8'}
SKINLIKE = 'sdS'


class Face:
    """从正常脸里量出两只眼睛和嘴的位置。"""

    def __init__(self, rows_, eye_chars='ew'):
        self.base = [list(r) for r in rows_]
        self.H, self.W = len(self.base), len(self.base[0])
        cells = [(x, y) for y in range(self.H) for x in range(self.W) if self.base[y][x] in eye_chars]
        xs = sorted({x for x, _ in cells})
        groups = []
        for x in xs:
            if groups and x - groups[-1][-1] <= 1:
                groups[-1].append(x)
            else:
                groups.append([x])
        self.eyes = [[(x, y) for x, y in cells if x in g] for g in groups]
        self.mouth = [(x, y) for y in range(self.H) for x in range(self.W) if self.base[y][x] in 'mt']   # t = 露出来的牙

    def grid(self):
        return [r[:] for r in self.base]


def box(cells):
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    return min(xs), min(ys), max(xs), max(ys)


def put(g, x, y, ch, over=None):
    """over = 只覆盖这些字符（默认：任何实心格）"""
    if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] != '.' and (over is None or g[y][x] in over):
        g[y][x] = ch


def wipe(g, cells):
    for x, y in cells:
        g[y][x] = 's'


# ---------------------------------------------------------------- 眼睛
def clear_eye(g, cells):
    """把一只眼睛连同紧贴着的上眼线一起抹成皮肤；返回 (x0, 眼线行或眼睛第一行, x1, 眼睛最后一行)"""
    x0, y0, x1, y1 = box(cells)
    top = y0
    if y0 > 0 and any(g[y0 - 1][x] == 'b' for x in range(x0, x1 + 1)):
        top = y0 - 1
        for x in range(x0 - 1, x1 + 2):
            if 0 <= x < len(g[0]) and g[top][x] == 'b':
                g[top][x] = 's'
    wipe(g, cells)
    return x0, top, x1, y1


def eyes_closed(g, F):
    """闭眼：下面一行画成一条线"""
    for cells in F.eyes:
        x0, top, x1, y1 = clear_eye(g, cells)
        for x in range(x0, x1 + 1):
            put(g, x, y1, 'b')


def eyes_arc(g, F, only=None):
    """笑眼 ^ ^"""
    for i, cells in enumerate(F.eyes):
        if only is not None and i != only:
            continue
        x0, top, x1, y1 = clear_eye(g, cells)
        y1 = max(y1, top + 1)
        if x1 - x0 >= 2:
            for x in range(x0 + 1, x1):
                put(g, x, y1 - 1, 'b')
        else:
            put(g, x0, y1 - 1, 'b')
        put(g, x0, y1, 'b')
        put(g, x1, y1, 'b')


def eyes_half(g, F):
    """半睁（无语 / 得意）：上面一行压成眼线"""
    for cells in F.eyes:
        x0, y0, x1, y1 = box(cells)
        if y1 > y0:
            for x in range(x0, x1 + 1):
                put(g, x, y0, 'b')


def eyes_shock(g, F):
    """瞪圆：全白，中间一个小瞳孔"""
    for cells in F.eyes:
        x0, y0, x1, y1 = box(cells)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(g, x, y, 'w')
        put(g, (x0 + x1 + 1) // 2, y1, 'b')


def eyes_pain(g, F):
    """> < 吃痛"""
    for i, cells in enumerate(F.eyes):
        x0, y0, x1, y1 = clear_eye(g, cells)
        y1 = max(y1, y0 + 1)
        tip = x1 if i == 0 else x0
        tail = x0 if i == 0 else x1
        put(g, tail, y0 - 0, 'b')
        put(g, (tail + tip + (1 if i == 0 else 0)) // 2, y0, 'b')
        put(g, tip, y1, 'b')
        put(g, (tail + tip + (1 if i == 0 else 0)) // 2, y1, 'b')


def eyes_fill(g, F, ch):
    for cells in F.eyes:
        for x, y in cells:
            g[y][x] = ch


def eyes_heart(g, F):
    for cells in F.eyes:
        x0, y0, x1, y1 = box(cells)
        wipe(g, cells)
        for x in (x0, x1):
            put(g, x, y0, '7')
        for x in range(x0, x1 + 1):
            put(g, x, y0 + 1, '7')
        put(g, (x0 + x1) // 2, y0 + 2, '7', SKINLIKE)


def iris(g, F, ch):
    for cells in F.eyes:
        for x, y in cells:
            if g[y][x] == 'e':
                g[y][x] = ch


# ---------------------------------------------------------------- 眉
def brows_angry(g, F):
    """内侧压低：两只眼睛朝脸中间的那个上角画上眼线，外侧上方挑一格眉"""
    for i, cells in enumerate(F.eyes):
        x0, y0, x1, y1 = box(cells)
        inner, outer = (x1, x0) if i == 0 else (x0, x1)
        step = -1 if i == 0 else 1
        put(g, inner, y0, 'b')
        put(g, inner + step, y0, 'b')
        put(g, outer, y0 - 2, 'b', SKINLIKE)
        put(g, outer - step, y0 - 1, 'b', SKINLIKE + 'b')


def brows_sad(g, F):
    """内侧抬高、外侧耷拉"""
    for i, cells in enumerate(F.eyes):
        x0, y0, x1, y1 = box(cells)
        inner, outer = (x1, x0) if i == 0 else (x0, x1)
        put(g, outer, y0, 'b')
        put(g, inner, y0 - 2, 'b', SKINLIKE)


# ---------------------------------------------------------------- 嘴
def mouth_open(g, F, tall=1, wide=False):
    if not F.mouth:
        return
    x0, y0, x1, y1 = box(F.mouth)
    if wide:
        x0, x1 = x0 - 1, x1
    for x in range(x0, x1 + 1):
        put(g, x, y0, '3')
    for k in range(1, tall + 1):
        a, b = (x0, x1) if k < tall or tall == 1 else (x0 + 1, max(x0 + 1, x1 - 1))
        for x in range(a, b + 1):
            put(g, x, y0 + k, '3', SKINLIKE + 'm')


def mouth_small(g, F):
    if not F.mouth:
        return
    x0, y0, x1, y1 = box(F.mouth)
    for x, y in F.mouth:
        g[y][x] = 's'
    put(g, (x0 + x1 + 1) // 2, y0, '3')
    put(g, (x0 + x1 + 1) // 2, y0 + 1, '3', SKINLIKE)


def mouth_smile(g, F):
    if not F.mouth:
        return
    x0, y0, x1, y1 = box(F.mouth)
    put(g, x0 - 1, y0 - 1, 'm', SKINLIKE)
    put(g, x1 + 1, y0 - 1, 'm', SKINLIKE)


def mouth_frown(g, F):
    if not F.mouth:
        return
    x0, y0, x1, y1 = box(F.mouth)
    put(g, x0 - 1, y0 + 1, 'm', SKINLIKE)
    put(g, x1 + 1, y0 + 1, 'm', SKINLIKE)


def mouth_smirk(g, F):
    if not F.mouth:
        return
    x0, y0, x1, y1 = box(F.mouth)
    put(g, x1 + 1, y0 - 1, 'm', SKINLIKE)


# ---------------------------------------------------------------- 脸上的东西
def blush(g, F):
    for cells in F.eyes:
        x0, y0, x1, y1 = box(cells)
        put(g, x0, y1 + 1, '1', SKINLIKE)
        put(g, x0 + 1, y1 + 1, '1', SKINLIKE)


def tears(g, F):
    for i, cells in enumerate(F.eyes):
        x0, y0, x1, y1 = box(cells)
        x = x0 + 1 if i == 0 else x1 - 1
        for k in range(1, 5):
            put(g, x, y1 + k, '2', SKINLIKE + 'm13')


def gloom(g, F):
    for cells in F.eyes:
        x0, y0, x1, y1 = box(cells)
        for x in range(x0 - 1, x1 + 2, 2):
            for y in range(y0 - 3, y0):
                put(g, x, y, '4')


def shadow_top(g, F):
    """上半张脸压暗（黑化笑）"""
    if not F.eyes:
        return
    top = min(box(c)[1] for c in F.eyes)
    for y in range(max(0, top - 4), top + 1):
        for x in range(F.W):
            if g[y][x] in SKINLIKE:
                g[y][x] = '5'


# ---------------------------------------------------------------- 组合
def _e(*fns):
    def build(F):
        g = F.grid()
        for f in fns:
            f(g, F)
        return g
    return build


EXPR = {
    'normal': _e(),
    'blink': _e(eyes_closed),
    'sleep': _e(eyes_closed),
    'talk': _e(lambda g, F: mouth_open(g, F, 1)),
    'angry': _e(brows_angry),
    'shout': _e(brows_angry, lambda g, F: mouth_open(g, F, 2, True)),
    'yell': _e(brows_angry, lambda g, F: mouth_open(g, F, 2, True)),
    'shock': _e(eyes_shock, mouth_small),
    'happy': _e(eyes_arc, mouth_smile, blush),
    'smile': _e(eyes_arc, mouth_smile),
    'laugh': _e(eyes_arc, lambda g, F: mouth_open(g, F, 2, True), blush),
    'sad': _e(brows_sad, mouth_frown),
    'cry': _e(brows_sad, eyes_closed, tears, lambda g, F: mouth_open(g, F, 1)),
    'wail': _e(brows_sad, eyes_pain, tears, lambda g, F: mouth_open(g, F, 2, True)),
    'hurt': _e(eyes_pain, lambda g, F: mouth_open(g, F, 1)),
    'smug': _e(eyes_half, mouth_smirk),
    'sly': _e(eyes_half, mouth_smirk),
    'gloom': _e(gloom, eyes_half, mouth_frown),
    'determined': _e(brows_angry),
    'serious': _e(brows_angry),
    'focus': _e(brows_angry),
    'cool': _e(),
    'deadpan': _e(eyes_half),
    'cold': _e(eyes_half),
    'cold_smile': _e(eyes_half, mouth_smirk),
    'evil': _e(brows_angry, mouth_smirk, lambda g, F: iris(g, F, '7')),
    'sadist': _e(shadow_top, brows_angry, mouth_smirk, lambda g, F: iris(g, F, '7')),
    'dark_smile': _e(shadow_top, eyes_arc, mouth_smile),
    'dark': _e(shadow_top),
    'dead': _e(lambda g, F: eyes_fill(g, F, 'w')),
    'blank': _e(lambda g, F: eyes_fill(g, F, 'w')),
    'chew': _e(eyes_half, mouth_smirk),
    'chew2': _e(eyes_arc, lambda g, F: mouth_open(g, F, 1)),
    'bliss': _e(eyes_arc, blush, mouth_smile),
    'inhale': _e(eyes_half),
    'exhale': _e(eyes_half, mouth_small),
    'love': _e(eyes_heart, blush, mouth_smile),
    'peek': _e(eyes_half, blush),
    'blush': _e(blush, brows_sad),
    'drunk': _e(eyes_half, blush, lambda g, F: mouth_open(g, F, 1)),
    'wink': _e(lambda g, F: eyes_arc(g, F, only=0), mouth_smile),
    'sing': _e(eyes_arc, lambda g, F: mouth_open(g, F, 2), blush),
    'sing2': _e(lambda g, F: mouth_open(g, F, 1), blush),
    'glow': _e(brows_angry, lambda g, F: iris(g, F, '7'), lambda g, F: eyes_fill(g, F, '7')),
    'scan': _e(lambda g, F: iris(g, F, '8')),
    'glint': _e(lambda g, F: eyes_fill(g, F, '6'), mouth_smirk),
    'peace': _e(eyes_closed, mouth_smile),
    'open': _e(),
    'open_eyes': _e(),
    'down': _e(eyes_closed, tears),
    'otaku': _e(brows_angry, lambda g, F: mouth_open(g, F, 2, True), blush),
}

FALLBACK = {'scared': 'shock', 'talk_angry': 'angry', 'dizzy': 'shock'}


def make(face, name):
    fn = EXPR.get(name) or EXPR.get(FALLBACK.get(name, 'normal'))
    return [''.join(r) for r in fn(face)]
