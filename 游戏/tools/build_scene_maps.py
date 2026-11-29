"""生成可重复构建的 2.5D 场景图层与资源清单，不改动剧情和原 data.js。"""
from pathlib import Path
import json
import random
from PIL import Image, ImageDraw, ImageFont

GAME = Path(__file__).resolve().parents[1]
OUT = GAME / "assets" / "maps"
OUT.mkdir(parents=True, exist_ok=True)
MANIFEST = {}
FONT = ImageFont.truetype("C:/Windows/Fonts/simsun.ttc", 10)
INK = "#302a32"


def canvas(w=384, h=216):
    return Image.new("RGBA", (w, h))


def save(key, im):
    path = OUT / f"{key}.png"
    im.save(path, optimize=True)
    MANIFEST[key] = f"assets/maps/{path.name}"
    return im


def rect(d, box, fill, outline=None):
    d.rectangle(tuple(round(v) for v in box), fill, outline)


def text(d, pos, words, fill="#efddae"):
    d.fontmode = "1"
    d.text(pos, words, fill=fill, font=FONT)


def grain(d, box, colors, seed, count=200):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(count):
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        d.line((x, y, x + rng.randrange(1, 5), y), fill=rng.choice(colors))


def boards(im, box, base="#806248", seed=4):
    d = ImageDraw.Draw(im)
    rect(d, box, base)
    x0, y0, x1, y1 = box
    rng = random.Random(seed)
    for row, y in enumerate(range(y0, y1, 8)):
        d.line((x0, y, x1, y), fill="#523e35")
        d.line((x0, y + 1, x1, y + 1), fill="#aa8056")
        for x in range(x0 - 50 + (row % 3) * 29, x1, 82):
            d.line((x, y, x, min(y1, y + 8)), fill="#543f34")
            for _ in range(3):
                yy = y + rng.randrange(3, 7)
                xx = x + rng.randrange(8, 42)
                d.line((xx, yy, xx + rng.randrange(6, 28), yy), fill=rng.choice(["#8e6a49", "#745540"]))


def paving(im, box, seed=2, dark=False):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    colors = ["#777879", "#818184", "#888586", "#717477"] if not dark else ["#343b51", "#3a4157", "#42475d", "#30384d"]
    rng = random.Random(seed)
    rect(d, box, "#484c57" if not dark else "#242b3f")
    for row, y in enumerate(range(y0, y1, 10)):
        for x in range(x0 - 20 + row % 2 * 17, x1, 34):
            col = rng.choice(colors)
            rect(d, (x + 1, y + 1, x + 32, min(y + 9, y1 - 1)), col)
            d.line((x + 2, y + 1, x + 30, y + 1), fill="#a5a1a0" if not dark else "#565b70")
            if rng.random() < .4:
                d.line((x + 19, y + 6, x + 24, y + 7), fill="#626974" if not dark else "#292f42")


def plant(key, w=24, h=38, flower=False):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    rect(d, (5, h - 13, w - 5, h - 3), "#966248", INK)
    rect(d, (3, h - 14, w - 3, h - 11), "#c28d5b", INK)
    d.line((6, h - 10, 6, h - 5), fill="#d4a776")
    rng = random.Random(11)
    for i in range(19):
        x, y = rng.randrange(3, w - 4), rng.randrange(4, h - 15)
        rect(d, (x, y, x + 3, y + 2), ["#456148", "#5b7855", "#8da46a"][i % 3])
        if flower and i % 4 == 0:
            rect(d, (x, y, x + 2, y + 1), "#e99b8f")
    return save(key, im)


def furniture():
    for side in ["left", "right"]:
        im = canvas(80, 55)
        d = ImageDraw.Draw(im)
        rect(d, (3, 48, 77, 52), "#352c31")
        rect(d, (7, 4, 72, 25), "#643b49", INK)
        rect(d, (10, 6, 69, 23), "#915365")
        rect(d, (11, 8, 68, 9), "#b8787b")
        for x in (30, 49):
            d.line((x, 10, x, 22), fill="#623e4c")
        rect(d, (8, 25, 72, 39), "#a06972", INK)
        rect(d, (8, 37, 72, 47), "#59343f", INK)
        for x in (3, 69):
            rect(d, (x, 14, x + 7, 43), "#71404c", INK)
            rect(d, (x + 1, 15, x + 6, 19), "#b37479")
        for x in (9, 65):
            rect(d, (x, 47, x + 4, 54), "#372e32")
        if side == "right":
            rect(d, (47, 23, 61, 26), "#b3ad94", INK)
        grain(d, (11, 10, 67, 23), ["#9e6070", "#7d4757"], 7, 60)
        grain(d, (12, 28, 67, 35), ["#bb8488", "#986170"], 12, 34)
        save("sofa_" + side, im)
        rear, front = im.copy(), im.copy()
        ImageDraw.Draw(rear).rectangle((0, 28, 79, 54), fill=(0, 0, 0, 0))
        ImageDraw.Draw(front).rectangle((0, 0, 79, 27), fill=(0, 0, 0, 0))
        save("sofa_" + side + "_rear", rear)
        save("sofa_" + side + "_front", front)
    im = canvas(94, 30)
    d = ImageDraw.Draw(im)
    rect(d, (8, 19, 86, 24), "#493d38")
    rect(d, (5, 9, 10, 28), "#5f4539", INK)
    rect(d, (82, 9, 87, 28), "#5f4539", INK)
    rect(d, (0, 3, 93, 13), "#98754f", INK)
    rect(d, (3, 4, 90, 5), "#cfaa76")
    grain(d, (5, 7, 88, 11), ["#7d5d44", "#a3865d"], 3, 18)
    rect(d, (54, 0, 59, 9), "#d782a0", INK)
    rect(d, (55, 0, 58, 2), "#f8e5cb")
    rect(d, (24, 4, 31, 6), "#789b82", INK)
    save("office_table", im)
    im = canvas(86, 48)
    d = ImageDraw.Draw(im)
    rect(d, (8, 0, 42, 22), "#68414b", INK)
    rect(d, (11, 2, 39, 16), "#9c6c66")
    rect(d, (0, 20, 85, 25), "#ad8c61", INK)
    rect(d, (4, 25, 80, 47), "#836349", INK)
    for y in (27, 34, 41):
        rect(d, (7, y, 24, y + 5), "#967651", "#5c4338")
        rect(d, (13, y + 2, 18, y + 3), "#d0b28b")
    rect(d, (30, 29, 74, 43), "#997c54", "#5c4338")
    rect(d, (58, 11, 74, 19), "#ece3c8", INK)
    d.line((61, 14, 70, 14), fill="#675865")
    save("office_desk", im)
    plant("plant")
    plant("flowers", flower=True)


def office():
    im = canvas()
    d = ImageDraw.Draw(im)
    rect(d, (0, 0, 383, 215), "#c1b191")
    for x in range(0, 384, 64):
        rect(d, (x, 26, x + 3, 132), "#6d5142")
        rect(d, (x + 4, 28, x + 62, 111), "#d4c4a2")
    grain(d, (6, 32, 378, 107), ["#bdaf91", "#e0d3b4"], 9, 380)
    rect(d, (0, 0, 383, 22), "#4d3c36")
    rect(d, (0, 21, 383, 26), "#8d6c4b")
    rect(d, (0, 111, 383, 135), "#6f5142")
    for x in range(0, 384, 7):
        d.line((x, 115, x, 134), fill="#967454")
    boards(im, (0, 136, 383, 215), base="#92704f")
    d = ImageDraw.Draw(im)
    # 墙上调查物保留原位置，家具另存为排序图层。
    rect(d, (149, 60, 237, 104), "#604a3e", INK)
    rect(d, (153, 63, 233, 99), "#84aab0")
    rect(d, (154, 65, 232, 76), "#c3d7ce")
    for x, y, w in [(154, 87, 24), (178, 80, 21), (201, 85, 31)]:
        rect(d, (x, y, x + w, 98), "#64858d")
        rect(d, (x + 2, y - 2, x + w - 2, y), "#566d7d")
    d.line((193, 63, 193, 100), fill="#b18c66", width=2)
    rect(d, (145, 103, 241, 107), "#a78760", INK)
    rect(d, (172, 32, 211, 56), "#725141", INK)
    rect(d, (175, 35, 208, 53), "#f1e4c6")
    text(d, (181, 39), "糖分", "#403237")
    d.ellipse((118, 49, 136, 67), fill="#ebe2cf", outline=INK)
    d.line((127, 51, 127, 58, 132, 59), fill=INK)
    rect(d, (292, 54, 312, 84), "#eee0bc", INK)
    rect(d, (292, 55, 312, 59), "#b86461")
    text(d, (294, 61), "十月", "#645044")
    for y in range(73, 82, 4):
        for x in range(295, 311, 4):
            rect(d, (x, y, x, y), "#735a53")
    rect(d, (11, 116, 51, 150), "#77573e", INK)
    rect(d, (13, 124, 49, 146), "#956f4b", "#604438")
    rect(d, (16, 83, 47, 118), "#46404a", INK)
    rect(d, (19, 87, 41, 111), "#758b99")
    for y in range(89, 112, 3):
        d.line((20, y, 40, y), fill="#be8a9e")
    d.line((27, 82, 21, 75), fill="#605966")
    d.line((29, 82, 35, 71), fill="#605966")
    rect(d, (319, 89, 359, 152), "#513e36", INK)
    rect(d, (322, 92, 356, 147), "#ad8c68")
    for y in range(95, 144, 13):
        for x in range(325, 355, 10):
            rect(d, (x, y, x + 7, y + 10), "#e0d5b9", "#654c3f")
    rect(d, (323, 136, 326, 141), "#453c3a")
    rect(d, (316, 151, 361, 155), "#cfad7b", "#654b3e")
    rect(d, (317, 156, 360, 160), "#79563f")
    # 门槛与后廊给纵向移动明确的视觉落点。
    rect(d, (132, 127, 250, 130), "#d2b17d")
    rect(d, (132, 131, 250, 134), "#5d4639")
    # 光斑的棋盘抖色与原图集保持同一像素密度。
    for y in range(141, 215):
        x = 149 + (y - 141) // 2
        for xx in range(x, x + 47):
            if (xx + y) % 3 == 0:
                d.point((xx, y), fill="#b5986a")
    for i, col in enumerate(["#aa655b", "#7693a1", "#beab6e", "#648365"]):
        rect(d, (249, 136 - i * 4, 273 + i % 2 * 2, 139 - i * 4), col, INK)
    save("office_base", im)
    rect(d, (314, 201, 364, 215), "#c1aa84", "#695444")
    for x in range(318, 362, 3):
        d.line((x, 204, x, 212), fill="#ae916a")
    save("office_room", im)


def street():
    for tod in ["day", "night", "dusk"]:
        im = canvas(1152, 216)
        dark = tod == "night"
        paving(im, (0, 152, 1151, 215), dark=dark)
        d = ImageDraw.Draw(im)
        rect(d, (0, 152, 1151, 160), "#877e6e" if not dark else "#3c4154")
        for x in range(0, 1152, 22):
            rect(d, (x, 153, x + 20, 156), "#b5a994" if not dark else "#5b6073")
        d.line((0, 161, 1151, 161), fill="#383740" if not dark else "#1c2335")
        d.line((0, 162, 1151, 162), fill="#c0ad8e" if not dark else "#616879")
        for x in range(12, 1152, 91):
            rect(d, (x, 164, x + 25, 169), "#41434a" if not dark else "#242c41", INK)
            for xx in range(x + 2, x + 24, 4):
                d.line((xx, 165, xx, 167), fill="#87909a" if not dark else "#4b5267")
        for x in (57, 248, 353, 502, 856, 1044):
            rect(d, (x - 18, 143, x + 18, 148), "#b1936e" if not dark else "#686176", INK)
            rect(d, (x - 20, 149, x + 20, 153), "#776752" if not dark else "#42445a", INK)
            d.line((x - 17, 144, x + 17, 144), fill="#d5bd98" if not dark else "#9892a1")
        # 凹进去的玄关和带踏面的外楼梯，底端与街面重叠以保证连续可走。
        rect(d, (336, 122, 374, 144), "#423837" if not dark else "#282b42")
        rect(d, (340, 124, 370, 140), "#66513e" if not dark else "#38364c")
        text(d, (343, 126), "登势", "#d9c49c")
        for j in range(12):
            u = j / 11
            x, y = round(386 + 51 * u), round(164 - 80 * u)
            rect(d, (x - 8, y - 6, x + 8, y - 2), "#b28e66" if not dark else "#6a6375", INK)
            rect(d, (x - 8, y - 2, x + 8, y + 2), "#6d4e3f" if not dark else "#39384e", INK)
            d.line((x - 7, y - 6, x + 7, y - 6), fill="#e0bd8a" if not dark else "#a39aad")
        rect(d, (294, 76, 438, 89), "#a48b68" if not dark else "#5e586c", INK)
        for x in range(298, 436, 13):
            d.line((x, 78, x, 87), fill="#755c48" if not dark else "#393a51")
        rect(d, (294, 89, 438, 94), "#5c453c" if not dark else "#292c44", INK)
        d.line((294, 77, 438, 77), fill="#ceb88e" if not dark else "#91899b")
        if dark:
            for x in (50, 353, 502, 856):
                for yy in range(176, 194, 4):
                    d.line((x - 10, yy, x + 14, yy), fill="#585062")
        save("street_" + tod, im)
    im = canvas(146, 26)
    d = ImageDraw.Draw(im)
    rect(d, (0, 2, 145, 4), "#b3946b", INK)
    rect(d, (0, 15, 145, 17), "#785a46", INK)
    for x in range(2, 146, 12):
        rect(d, (x, 3, x + 2, 24), "#85674c", INK)
    save("balcony_rail", im)
    im = canvas(20, 25)
    d = ImageDraw.Draw(im)
    rect(d, (1, 4, 3, 24), "#8f7353", INK)
    d.line((1, 6, 19, 0), fill=INK, width=3)
    d.line((1, 4, 19, 0), fill="#c8a47a", width=1)
    save("stair_post", im)


def interiors():
    im = canvas()
    d = ImageDraw.Draw(im)
    rect(d, (0, 0, 383, 215), "#796248")
    boards(im, (0, 140, 383, 215), seed=18)
    d = ImageDraw.Draw(im)
    rect(d, (0, 25, 383, 133), "#baa580")
    for x in range(8, 384, 46):
        rect(d, (x, 25, x + 5, 138), "#5f463b")
    rect(d, (0, 0, 383, 23), "#46363a")
    rect(d, (0, 21, 383, 26), "#ab7c52")
    rect(d, (27, 53, 118, 106), "#5c463b", INK)
    rect(d, (30, 57, 115, 103), "#5d7983")
    for x in range(33, 116, 13):
        d.line((x, 57, x, 103), fill="#b08b60", width=2)
    for y in range(61, 104, 13):
        d.line((30, y, 115, y), fill="#b08b60", width=2)
    rect(d, (164, 36, 222, 53), "#543a3b", INK)
    text(d, (173, 39), "酒馆 登势")
    rect(d, (145, 113, 366, 141), "#644336", INK)
    rect(d, (140, 104, 371, 114), "#aa7d51", INK)
    d.line((145, 106, 366, 106), fill="#dcad70")
    for x in range(150, 365, 28):
        rect(d, (x, 73, x + 10, 99), "#557263", INK)
        rect(d, (x + 2, 68, x + 8, 73), "#ad9a75", INK)
        rect(d, (x + 2, 81, x + 8, 91), "#d6c29a")
    rect(d, (137, 98, 373, 102), "#76523c", INK)
    for x in (177, 235, 293, 351):
        rect(d, (x, 153, x + 13, 168), "#634137", INK)
        rect(d, (x - 3, 146, x + 16, 153), "#a66b56", INK)
    for x in (173, 232, 287):
        d.ellipse((x - 7, 101, x + 7, 105), fill="#c5bfb1", outline=INK)
        d.line((x - 2, 102, x + 4, 102), fill="#856047")
    for x in (150, 335):
        rect(d, (x - 4, 23, x + 4, 47), "#ca8353", INK)
        rect(d, (x - 3, 24, x + 3, 44), "#eab66c")
        for y in range(27, 44, 4):
            d.line((x - 3, y, x + 3, y), fill="#b97848")
        d.line((x, 16, x, 23), fill=INK)
    for x in range(166, 345, 21):
        rect(d, (x, 53, x + 14, 69), "#dac797", "#725440")
        d.line((x + 5, 56, x + 5, 62), fill="#836353")
        d.line((x + 9, 58, x + 9, 65), fill="#836353")
    grain(d, (149, 116, 365, 137), ["#78513e", "#5b3e35"], 41, 120)
    rect(d, (174, 200, 218, 215), "#ccb08b", "#5d4b42")
    save("bar_room", im)
    im = canvas()
    d = ImageDraw.Draw(im)
    rect(d, (0, 0, 383, 140), "#b7ae92")
    boards(im, (0, 140, 383, 215), base="#907453", seed=22)
    d = ImageDraw.Draw(im)
    for x in (0, 127, 255, 380):
        rect(d, (x, 16, x + 4, 141), "#634e43")
    rect(d, (0, 0, 383, 18), "#554139")
    rect(d, (161, 32, 224, 94), "#605044", INK)
    rect(d, (165, 36, 220, 90), "#d6cfb3")
    for x in range(169, 219, 12):
        d.line((x, 36, x, 90), fill="#91795e")
    text(d, (174, 100), "后侧房间", "#483a33")
    for x, y in [(40, 122), (290, 130), (315, 106)]:
        rect(d, (x, y - 25, x + 28, y), "#9c7852", INK)
        d.line((x + 3, y - 22, x + 25, y - 3), fill="#c8a779", width=2)
        d.line((x + 25, y - 22, x + 3, y - 3), fill="#6a4d38", width=2)
    rect(d, (54, 169, 129, 197), "#9b8763", INK)
    rect(d, (58, 172, 125, 193), "#c1ab7f")
    for y in range(173, 193, 3):
        d.line((59, y, 124, y), fill="#b19c72")
    rect(d, (174, 201, 218, 215), "#c9af87", "#695445")
    save("back_room", im)
    # 厨房与后廊分开，功能和入口外观保持一致。
    kitchen = canvas()
    kd = ImageDraw.Draw(kitchen)
    rect(kd, (0, 0, 383, 215), "#d2c5a8")
    for y in range(27, 141, 12):
        kd.line((0, y, 383, y), fill="#b1a68c")
        for x in range(0, 384, 22):
            kd.line((x + y % 24, y, x + y % 24, y + 12), fill="#b1a68c")
    rect(kd, (0, 0, 383, 23), "#67534a")
    paving(kitchen, (0, 145, 383, 215), seed=53)
    rect(kd, (20, 80, 128, 141), "#807e74", INK)
    rect(kd, (16, 76, 132, 83), "#c4c0ab", INK)
    rect(kd, (38, 80, 109, 95), "#3f4e57", INK)
    rect(kd, (50, 83, 102, 90), "#708987")
    kd.line((68, 76, 68, 65, 76, 65, 76, 70), fill="#818b8b", width=3)
    rect(kd, (234, 103, 364, 146), "#74796e", INK)
    rect(kd, (232, 96, 366, 104), "#b2b5a1", INK)
    for x in (246, 281, 324):
        kd.ellipse((x - 4, 98, x + 12, 103), fill="#3c3c40")
        rect(kd, (x - 4, 84, x + 11, 97), "#53696a", INK)
        kd.ellipse((x - 5, 81, x + 12, 85), fill="#a5b2a7", outline=INK)
        kd.line((x - 4, 87, x - 9, 87), fill=INK, width=2)
    rect(kd, (210, 34, 366, 42), "#7f664b", INK)
    for x in range(218, 358, 25):
        kd.line((x, 43, x, 59), fill="#514540", width=2)
        kd.ellipse((x - 4, 55, x + 5, 66), fill="#879786", outline=INK)
    for x in (156, 176):
        rect(kd, (x, 110, x + 13, 128), "#d7c79f", INK)
        rect(kd, (x - 1, 127, x + 14, 134), "#7d5c41", INK)
    rect(kd, (159, 133, 196, 159), "#98734f", INK)
    kd.line((162, 136, 193, 155), fill="#bd9765", width=2)
    rect(kd, (174, 201, 218, 215), "#cbb693", INK)
    save("kitchen_room", kitchen)


def floors():
    im = canvas()
    paving(im, (0, 161, 383, 215), seed=29)
    d = ImageDraw.Draw(im)
    # 餐厅不改吧台与厨房动画，只重绘前场地面和入口台阶。
    rect(d, (11, 153, 65, 157), "#d3b997", INK)
    rect(d, (8, 158, 69, 164), "#96745a", INK)
    rect(d, (12, 159, 66, 160), "#e8cda4")
    rect(d, (12, 196, 80, 204), "#8f5757", INK)
    for x in range(16, 78, 8):
        d.line((x, 198, x + 3, 202), fill="#b87c6d")
    save("restaurant_floor", im)
    im = canvas()
    boards(im, (0, 138, 383, 215), base="#987250", seed=31)
    d = ImageDraw.Draw(im)
    rect(d, (0, 137, 383, 140), "#ddbc86", INK)
    rect(d, (0, 141, 383, 145), "#66483b")
    for x in (95, 141):
        rect(d, (x, 157, x + 18, 163), "#675469", INK)
        rect(d, (x + 2, 158, x + 16, 160), "#a1869a")
    for x in (15, 351):
        rect(d, (x, 191, x + 17, 194), "#d0b787", INK)
        rect(d, (x + 2, 186, x + 15, 190), "#6b5140", INK)
    save("dojo_floor", im)
    portal = canvas(58, 99)
    pd = ImageDraw.Draw(portal)
    rect(pd, (0, 0, 57, 98), "#674e40", INK)
    rect(pd, (4, 4, 37, 89), "#4a4b48", INK)
    rect(pd, (7, 7, 34, 80), "#718171")
    rect(pd, (7, 76, 34, 89), "#8d876b")
    for x in range(39, 56, 4):
        rect(pd, (x, 5, x + 2, 87), "#d6c4a2", "#957b5c")
    rect(pd, (2, 91, 55, 95), "#d0ad79", INK)
    rect(pd, (2, 96, 55, 98), "#79533c")
    save("dojo_side_door", portal)
    im = canvas()
    d = ImageDraw.Draw(im)
    rect(d, (0, 152, 383, 215), "#948277")
    grain(d, (0, 156, 384, 216), ["#ac9280", "#756f67", "#bda08a"], 5, 650)
    paving(im, (123, 168, 261, 215), seed=27)
    d = ImageDraw.Draw(im)
    for i in range(4):
        y = 146 + i * 6
        x0, x1 = 146 - i * 8, 238 + i * 8
        rect(d, (x0, y, x1, y + 4), "#9b9184", INK)
        d.line((x0 + 1, y, x1 - 1, y), fill="#d7c4a2")
        d.line((x0 + 3, y + 3, x1 - 3, y + 3), fill="#726b66")
    rect(d, (143, 137, 241, 145), "#afa18a", INK)
    for x in range(146, 240, 22):
        d.line((x, 138, x, 144), fill="#756d66")
    for x, y in [(36, 192), (298, 179), (314, 201)]:
        for i in range(6):
            d.line((x + i * 3, y, x + i * 3 + 1, y - 5 - i % 3), fill="#616e50")
    save("gate_floor", im)
    im = canvas()
    d = ImageDraw.Draw(im)
    rect(d, (0, 0, 383, 215), "#b9ad8b")
    rect(d, (0, 48, 383, 92), "#73684f")
    rect(d, (0, 44, 383, 48), "#4c433b")
    for x in range(10, 384, 28):
        rect(d, (x, 48, x + 2, 88), "#c7b386")
    rect(d, (0, 90, 383, 94), "#b79866")
    paving(im, (0, 95, 383, 215), seed=43)
    d = ImageDraw.Draw(im)
    for x in (14, 334):
        rect(d, (x, 111, x + 35, 178), "#4c6251", INK)
        grain(d, (x + 1, 112, x + 34, 176), ["#799268", "#657e5a"], x, 110)
        rect(d, (x - 1, 176, x + 37, 183), "#b49b76", INK)
    rect(d, (160, 26, 225, 42), "#5c463b", INK)
    text(d, (170, 28), "道场 后院")
    rect(d, (174, 201, 218, 215), "#c5ad86", INK)
    save("garden_room", im)


def main():
    furniture()
    office()
    street()
    interiors()
    floors()
    (OUT / "manifest.js").write_text("window.SCENE_MAP_ASSETS = " + json.dumps(MANIFEST, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"已生成 {len(MANIFEST)} 张场景图层：{OUT}")


if __name__ == "__main__":
    main()
