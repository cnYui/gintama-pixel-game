# 第五章炸弹梗：银时的黑灰爆炸头。脸沿用当前表情那张头稿，皮肤抹成黑灰。
import math

W, H = 24, 19
FX, FY = 3, 5                         # 原头稿的 (0, 0) 落在爆炸头画布的哪里
PAL = {'A': (44, 40, 52), 'U': (112, 108, 128), 'Z': (26, 22, 34), 'x': (126, 110, 114), 'X': (94, 80, 90),
       'y': (246, 196, 154)}


def head(base_rows, frame, tear_wash=False):
    """返回 (字符稿行, (身体中线列, 下巴行))"""
    g = [['.'] * W for _ in range(H)]
    cx, cy, rx, ry = 11.5, 8.0, 11.4, 8.2
    for y in range(H):
        for x in range(W):
            a = math.atan2((y - cy) / ry, (x - cx) / rx)
            r = 1.0 + 0.085 * math.cos(a * 11 + frame * 1.7) + 0.03 * math.cos(a * 5 - frame)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= r * r and y <= 15:
                h = (x * 7 + y * 13 + frame) % 11
                g[y][x] = 'U' if h in (0, 4) and x + y < 22 else ('Z' if h in (7, 9) else 'A')
    for r in range(7, len(base_rows)):                       # 脸
        row = base_rows[r]
        for x, ch in enumerate(row):
            if ch == '.' or ch in 'WVv':
                continue
            px, py = FX + x, FY + r
            if 0 <= px < W and 0 <= py < H:
                g[py][px] = {'s': 'x', 'S': 'x', 'd': 'X'}.get(ch, ch)
    if tear_wash:
        for y in range(H):
            for x in range(W):
                if g[y][x] == '2':
                    for yy in range(y + 1, min(H, y + 4)):
                        if g[yy][x] in 'xX':
                            g[yy][x] = 'y'
    return [''.join(r) for r in g], (FX + 9, FY + 13)
