"""第 11~14 章里“普通动作表没有”的角色画法（带参数的特殊动作、斗篷银时等），写进 ..\\游戏\\assets\\chars\\s11~s14。
各章的动作表原先在本机的章节调研脚本里（游戏\\docs，不进仓库），这里收成一份能在任何克隆里重跑的脚本。

用法：python bake_late_chapters.py [s11 s12 s13 s14]     不写就全部
"""
import json
import math
import os
import sys

import bake_characters as B          # 设好了 sys.path / chdir 到 ..\\源码

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageChops  # noqa: E402,F401

from chars import render_sprite, get_def, draw_char  # noqa: E402,F401

CHARS = os.path.join(B.ROOT, "游戏", "assets", "chars")


# ------------------------------------------------------------------ s11 / s12 的打包（每个动作一行，脚点对齐）
def default_render(cid, pose, t, p, expr, **kw):
    return render_sprite(cid, pose, t, p, expr, 1, **kw)


def bake_atlas(out_dir, atlas_id, cid, anims, render=default_render, name=None):
    rows = []
    box = [0, 0, 0, 0]                    # union bbox relative to the feet anchor
    for (aname, n, fps, kind, spec) in anims:
        frs = []
        for i in range(n):
            pose, t, p, expr, kw = spec(i)
            spr, ax, ay = render(cid, pose, t, p, expr, **dict(kw))
            bb = spr.getbbox()
            if bb:
                box = [min(box[0], bb[0] - ax), min(box[1], bb[1] - ay), max(box[2], bb[2] - ax), max(box[3], bb[3] - ay)]
            frs.append((spr, ax, ay))
        rows.append((aname, n, fps, kind, frs))
    cw, ch = box[2] - box[0] + 2, box[3] - box[1] + 2
    px, py = -box[0] + 1, -box[1] + 1
    ncol = max(r[1] for r in rows)
    sheet = Image.new("RGBA", (cw * ncol, ch * len(rows)), (0, 0, 0, 0))
    meta_anims = {}
    for r, (aname, n, fps, kind, frs) in enumerate(rows):
        for i, (spr, ax, ay) in enumerate(frs):
            bb = spr.getbbox()
            if bb:                                            # copy pixels as-is (no mask -> alpha kept exactly)
                sheet.paste(spr.crop(bb), (i * cw + px - ax + bb[0], r * ch + py - ay + bb[1]))
        meta_anims[aname] = dict(row=r, frames=n, fps=fps, kind=kind)
    os.makedirs(out_dir, exist_ok=True)
    sheet.save(os.path.join(out_dir, atlas_id + ".png"))
    meta = dict(id=atlas_id, base=cid, name=name or atlas_id, image=atlas_id + ".png", cell=[cw, ch], pivot=[px, py],
                facing="right", animations=meta_anims)
    with open(os.path.join(out_dir, atlas_id + ".json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    return meta, sheet


# ------------------------------------------------------------------ s13 / s14 的取帧和打包（规则同 bake_characters）
def rs(cid, pose, **kw):
    """frame function for render_sprite with fixed kwargs: f(t, p=None) -> (RGBA, ax, ay).
    A fixed p=... in kw freezes a one-shot pose at that progress (used when the row is baked as a loop)."""
    p_fixed = kw.pop("p", None)

    def f(t, p=None):
        spr, ax, ay = render_sprite(cid, pose, t=t, p=p if p is not None else p_fixed, **kw)
        return spr.convert("RGBA"), int(ax), int(ay)
    return f


def loop_row(name, fn):
    frames = [fn(B.tk(k)) for k in range(B.SAMPLE)]
    N, seam, score = B.find_period([B.aligned(*f) for f in frames])
    if seam is True and N == 1:
        return dict(name=name, kind="static", frames=frames[:1], fps=12)
    e = dict(name=name, kind="loop", frames=frames[:N], fps=12, seamless=seam)
    if seam == "approx":
        e["loop_error_px"] = round(score, 1)
    return e


def oneshot_row(name, fn, ps=None):
    ps = ps or [k / (B.ONESHOT_N - 1) for k in range(B.ONESHOT_N)]
    return dict(name=name, kind="oneshot", frames=[fn(B.tk(k), p) for k, p in enumerate(ps)], fps=12)


def frames_row(name, frames, kind="oneshot", fps=12):
    return dict(name=name, kind=kind, frames=frames, fps=fps)


def pack(out_dir, out_id, rows, display=None, extra=None):
    Lm = R = U = D = 0
    for e in rows:
        for img, ax, ay in e["frames"]:
            bb = img.getbbox()
            if bb:
                Lm, R, U, D = max(Lm, ax - bb[0]), max(R, bb[2] - ax), max(U, ay - bb[1]), max(D, bb[3] - ay)
    Lm, R, U, D = Lm + B.PAD, R + B.PAD, U + B.PAD, D + B.PAD
    cw, ch = Lm + R, U + D
    maxf = max(len(e["frames"]) for e in rows)
    atlas = Image.new("RGBA", (maxf * cw, len(rows) * ch), (0, 0, 0, 0))
    anims = {}
    for row, e in enumerate(rows):
        for i, (img, ax, ay) in enumerate(e["frames"]):
            atlas.paste(img, (i * cw + Lm - ax, row * ch + U - ay), img)
        a = dict(row=row, frames=len(e["frames"]), fps=e["fps"], kind=e["kind"])
        for k in ("seamless", "loop_error_px"):
            if k in e:
                a[k] = e[k]
        anims[e["name"]] = a
    os.makedirs(out_dir, exist_ok=True)
    atlas.save(os.path.join(out_dir, f"{out_id}.png"))
    meta = dict(id=out_id, name=display or out_id, work="银魂", image=f"{out_id}.png", cell=[cw, ch], pivot=[Lm, U],
                facing="right", animations=anims, aliases={}, expressions=[], variants={})
    if extra:
        meta.update(extra)
    with open(os.path.join(out_dir, f"{out_id}.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=1)
    return meta, atlas


def s11():
    from engine.core import W, H, ease_out, ease_in_out, seg, lerp, step_frame  # noqa: F401
    from engine.gfx import INK, rotate_nearest  # noqa: F401
    from bg import common as C
    import scenes._s11_art as A
    import scenes.s11_shouyou as S

    def fixed(pose, t, expr, p=None, **kw):
        return lambda i: (pose, t, p, expr, kw)


    def loop(pose, fps, expr, **kw):
        return lambda i: (pose, i / fps, None, expr, kw)


    def oneshot(pose, t, expr, n=8, **kw):
        return lambda i: (pose, t, i / (n - 1), expr, kw)


    def headbutt_seq(i):                       # film 9.25 -> 10.15 s at 30 fps (pose, p, rot) exactly as shot_B2
        t = 9.25 + i / 30
        if t < 9.55:
            return "headbutt", t, lerp(0, 0.35, seg(t, 9.25, 9.55)), None, dict(sheathed=False)
        if t < S.T_HB:
            u = seg(t, 9.55, S.T_HB)
            return "headbutt", t, lerp(0.35, 0.5, u), None, dict(sheathed=False, rot_=-int(40 * u))
        if t < 9.95:
            return "headbutt", t, lerp(0.5, 0.85, seg(t, S.T_HB, 9.95)), None, dict(sheathed=False, rot_=-40)
        u = ease_out(seg(t, 9.95, 10.15))
        return "smile", t, None, None, dict(sheathed=False, rot_=-int(40 * (1 - u)))


    def render_rot(cid, pose, t, p, expr, **kw):
        rot = kw.pop("rot_", 0)                # draw_char's rot (render_sprite rot: about (ax, ay-14))
        return render_sprite(cid, pose, t, p, expr, 1, rot=rot, **kw)


    def render_young(cid, pose, t, p, expr, **kw):
        return A.takasugi_young(pose, t, p, expr, 1, **kw)


    def render_shadowed(cid, pose, t, p, expr, rows=(56, 63), soft=3, k=0.24, **kw):
        """= A.draw_shadowed minus the paste/shadow (draw_shadowed itself crashes on RGBA canvases)."""
        spr, ax, ay = render_sprite(cid, pose, t, None, expr, 1, **kw)
        a = np.asarray(spr).astype(np.float32)
        r0, r1 = rows
        ink = np.all(a[..., :3] == np.array(INK, np.float32), axis=-1)
        m = np.zeros(a.shape[:2], np.float32)
        m[r0:r1] = 1.0
        m[r0 - soft:r0] = (C.bayer(soft, a.shape[1]) < 0.5).astype(np.float32)
        f = 1 - (1 - k) * m
        f[ink] = 1.0
        a[..., :3] *= f[..., None]
        a[..., 0] += 10 * m
        a[..., 2] += 18 * m * (a[..., 3] > 0)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), ax, ay


    def render_raise(cid, pose, t, p, expr, r=0.0, fall=0.0, glint=-1.0, **kw):
        """E3: shiroyasha (arms hidden, crying) + S.overhead_sword, layered like shot_E (sword behind while fall<0.3)."""
        cv = Image.new("RGBA", (120, 130), (0, 0, 0, 0))
        x, y = 60, 120
        if fall < 0.3:
            S.overhead_sword(cv, x, y, -1, r, fall, glint)
        draw_char(cv, "shiroyasha", x, y, "idle", t, facing=-1, expr="cry", hide_arm_f=True, hide_arm_b=True,
                  sheathed=False, weapon=None, shadow=False)
        if fall >= 0.3:
            S.overhead_sword(cv, x, y, -1, r, fall)
        return Image.fromarray(np.asarray(cv)[:, ::-1].copy(), "RGBA"), 120 - 1 - x, y   # stored facing RIGHT


    BAKES = {
        "gintoki_kid__s11": ("gintoki_kid", default_render, [
            ("eat_shock", 1, 12, "static", fixed("eat", 1.9, "shock")),
            ("jump_sword", 1, 12, "static", fixed("jump", 2.3, "angry", weapon=110)),
            ("ready_angry", 6, 12, "loop", loop("ready", 12, "angry")),
            ("lower_blade", 1, 12, "static", fixed("ready", 4.3, "shock", weapon=-62, arm_f=22, legs="stand")),
            ("walk_sad", 15, 12, "loop", loop("walk", 12, "sad", sheathed=False)),
            ("reach", 4, 4, "loop", loop("idle", 4, "sad", props=[], sheathed=False, arm_f=70, arm_b=64)),
            ("shoulder_bokuto", 12, 12, "loop", loop("shoulder", 12, "normal", weapon_kind="bokuto")),
            ("attack_bokuto", 8, 12, "oneshot", oneshot("attack", 6.8, "normal", weapon_kind="bokuto")),
            ("sit_sleep", 4, 4, "loop", loop("sit", 4, "sleep", head_dy=1, arm_f=70)),
            ("sit_crushed", 1, 12, "static", fixed("sit", 9.7, "hurt", head_dy=3, arm_f=70)),
            ("lie_ko", 1, 12, "static", fixed("lie", 10.0, "hurt", sheathed=False, legs="spread")),
            ("kneel_reach", 11, 12, "loop", lambda i: ("kneel", i / 12, None, "cry",
                                                        dict(sheathed=False, arm_f=95 + 6 * math.sin(7 * i / 12)))),
        ]),
        "takasugi_kid__s11": ("takasugi_kid", default_render, [
            ("ready_shout", 6, 12, "loop", loop("ready", 12, "shout")),
            ("run_bokuto_up", 23, 12, "loop", loop("run", 12, "shout", weapon=125, arm_f=165)),
            ("jump_bokuto_up", 1, 12, "static", fixed("jump", 6.8, "shout", weapon=100, arm_f=170)),
            ("hit_frozen", 1, 12, "static", fixed("hit", 6.9, "hurt", p=0.3)),
            ("sit_angry", 4, 4, "loop", loop("sit", 4, "angry")),
            ("sit_shock", 4, 4, "loop", loop("sit", 4, "shock")),
            ("sit_laugh", 4, 4, "loop", loop("sit", 4, "happy", arm_f=95)),
            ("kneel_angry", 1, 12, "static", fixed("kneel", 11.0, "angry")),
        ]),
        "katsura_kid__s11": ("katsura_kid", default_render, [
            ("sit_shock", 4, 4, "loop", loop("sit", 4, "shock")),
            ("sit_read", 4, 4, "loop", lambda i: ("sit", i / 4, None, "normal", dict(arm_f=62 + (6 if i % 2 else 0)))),
            ("sit_laugh", 4, 4, "loop", loop("sit", 4, "happy", arm_f=150)),
            ("kneel_cry", 1, 12, "static", fixed("kneel", 11.0, "cry")),
        ]),
        "shouyou__s11": ("shouyou", render_rot, [
            ("offer", 4, 4, "loop", loop("idle", 4, "smile", arm_f=38, arm_b=32, sheathed=False)),
            ("smile_nosword", 4, 4, "loop", loop("smile", 4, "smile", sheathed=False)),
            ("walk_smile_nosword", 15, 12, "loop", loop("walk", 12, "smile", sheathed=False)),
            ("headbutt_seq", 27, 30, "oneshot", headbutt_seq),
            ("walk_bound", 15, 12, "loop", loop("walk", 12, "normal", arm_f=-35, arm_b=-35)),
            ("idle_bound", 4, 4, "loop", loop("idle", 4, "normal", arm_f=-35, arm_b=-35)),
            ("idle_bound_smile", 4, 4, "loop", loop("idle", 4, "smile", arm_f=-35, arm_b=-35)),
            ("kneel_bound", 1, 12, "static", fixed("kneel", 18.0, "normal", hide_arm_f=True, arm_b=-22, sheathed=False)),
            ("kneel_bound_cry", 1, 12, "static", fixed("kneel", 20.0, "cry", hide_arm_f=True, arm_b=-22, sheathed=False)),
        ]),
        "shiroyasha__s11": ("shiroyasha", default_render, [
            ("battle_idle_angry", 12, 12, "loop", loop("battle_idle", 12, "angry")),
            ("battle_idle_sad", 12, 12, "loop", loop("battle_idle", 12, "sad")),
            ("battle_idle_shock", 12, 12, "loop", loop("battle_idle", 12, "shock")),
        ]),
        "shiroyasha__s11_sword": ("shiroyasha", render_raise, [
            ("raise", 6, 15, "oneshot", lambda i: ("idle", 21.15 + i / 15, None, "cry", dict(r=i / 5))),
            ("glint", 3, 20, "oneshot", lambda i: ("idle", 21.6, None, "cry", dict(r=1.0, glint=i / 2))),
            ("fall", 4, 30, "oneshot", lambda i: ("idle", 22.36, None, "cry", dict(r=1.0, fall=(i + 1) / 4))),
        ]),
        "katsura__s11": ("katsura", default_render, [
            ("kneel_bound_sad", 1, 12, "static", fixed("kneel", 18.0, "sad", arm_f=-25, arm_b=-25)),
            ("kneel_bound_shock", 1, 12, "static", fixed("kneel", 21.8, "shock", arm_f=-25, arm_b=-25)),
        ]),
        "takasugi__young": ("takasugi", render_young, [
            ("idle", 4, 4, "loop", loop("idle", 4, "normal")),
            ("kneel_bound_angry", 1, 12, "static", fixed("kneel", 18.0, "angry", arm_f=-25, arm_b=-25)),
            ("kneel_bound_shout", 1, 12, "static", fixed("kneel", 21.8, "shout", arm_f=-25, arm_b=-25)),
        ]),
        "sakamoto__s11": ("sakamoto", default_render, [
            ("laugh_noha", 12, 12, "loop", loop("laugh", 12, None, ha=False)),
        ]),
        "oboro__s11": ("oboro", default_render, [
            ("ready_low", 6, 12, "loop", loop("ready", 12, "normal", weapon=-38, arm_f=58)),
            ("lock", 1, 12, "static", fixed("ready", 24.4, "normal", arm_f=86, weapon=8, legs="lunge", lean=3, arm_b=40, bob=0)),
        ]),
        "gintoki__s11": ("gintoki", render_shadowed, [
            ("lock_shadow", 1, 12, "static", fixed("ready", 24.4, "angry", arm_f=86, weapon=16, legs="lunge", lean=3,
                                                  arm_b=40, bob=0)),
        ]),
    }

    d = os.path.join(CHARS, "s11")
    for aid, (cid, rnd, anims) in BAKES.items():
        bake_atlas(d, aid, cid, anims, render=rnd)
        print("  s11", aid)
    spk = A._YoungTakasugiSpeaker()          # 攘夷时代高杉的对话头像（两只眼睛都在）
    os.makedirs(os.path.join(d, "takasugi__young_heads"), exist_ok=True)
    for e in ("normal", "talk", "blink", "angry", "shout"):
        spk.head(e).save(os.path.join(d, "takasugi__young_heads", e + ".png"))


def s12():
    from engine.core import W, H, rng, lerp, seg  # noqa: F401
    import scenes._s12_art as A  # noqa: F401
    import scenes.s12_rakuyo as S  # noqa: F401

    def fixed(pose, t, expr, p=None, **kw):
        return lambda i: (pose, t, p, expr, kw)


    def loop(pose, fps, expr, **kw):
        return lambda i: (pose, i / fps, None, expr, kw)


    def oneshot(pose, t, expr, n=8, **kw):
        return lambda i: (pose, t, i / (n - 1), expr, kw)


    BAKES = {
        "kagura__s12": ("kagura", [
            ("ready_angry", 6, 12, "loop", loop("ready", 12, "angry")),
            ("land_angry", 8, 12, "oneshot", oneshot("land", 4.8, "angry")),
            ("thrust_shout", 1, 12, "static", fixed("thrust", 2.6, "shout", p=1.0)),
            ("attack_bind", 3, 12, "oneshot", lambda i: ("attack", 3.2, (0.28, 0.37, 0.46)[i], "shout", {})),
            ("jump_shout", 1, 12, "static", fixed("jump", 4.0, "shout")),
            ("attack_air", 3, 12, "oneshot", lambda i: ("attack", 4.3, (0.05, 0.175, 0.3)[i], "shout", {})),
            ("idle_deadpan", 4, 4, "loop", loop("idle", 4, "deadpan")),
            ("idle_determined", 4, 4, "loop", loop("idle", 4, "determined")),
            ("point_determined", 8, 12, "oneshot", oneshot("point", 7.8, "determined")),
            ("idle_sad", 4, 4, "loop", loop("idle", 4, "sad")),
            ("walk_sad", 15, 12, "loop", loop("walk", 12, "sad")),
            ("point_sad", 3, 12, "oneshot", lambda i: ("point", 11.4, 0.25 * i / 2, "sad", {})),
        ]),
        "kamui__s12": ("kamui", [
            ("land_smile", 1, 12, "static", fixed("land", 2.3, "smile", p=0.1)),
            ("thrust_open", 1, 12, "static", fixed("thrust", 2.6, "open_eyes", p=1.0)),
            ("guard_smile", 1, 12, "static", fixed("guard", 3.1, "smile", p=0.5)),
            ("ready_open_eyes", 6, 12, "loop", loop("ready", 12, "open_eyes")),
            ("idle_smug", 4, 4, "loop", loop("idle", 4, "smug")),
            ("idle_smile", 4, 4, "loop", loop("idle", 4, "smile")),
            ("walk_umbrella", 15, 12, "loop", loop("walk", 12, None, arm_f=150, weapon=95, weapon_kind="umbrella_open",
                                                   sheathed=False)),
        ]),
        "umibozu__s12": ("umibozu", [
            ("jump_angry", 1, 12, "static", fixed("jump", 4.35, "angry")),
            ("land_angry", 1, 12, "static", fixed("land", 4.5, "angry", p=0.1)),
            ("stop_normal", 6, 12, "loop", loop("stop", 12, "normal")),
            ("stop_angry", 6, 12, "loop", loop("stop", 12, "angry")),
            ("idle_sad", 4, 4, "loop", loop("idle", 4, "sad")),
        ]),
        "hijikata__s12": ("hijikata", [
            ("light", 4, 4, "loop", loop("idle", 4, "blink", arm_f=152, arm_b=-10)),
            ("inhale", 4, 12, "oneshot", lambda i: ("idle", 14.05, None, "inhale",
                                                    dict(arm_f=lerp(152, 12, i / 3), arm_b=-10))),
            ("exhale", 4, 4, "loop", loop("idle", 4, "exhale")),
        ]),
        "otae__s12": ("otae", [
            ("idle_open", 12, 12, "loop", loop("idle", 12, "open")),
        ]),
    }

    for aid, (cid, anims) in BAKES.items():
        bake_atlas(os.path.join(CHARS, "s12"), aid, cid, anims)
        print("  s12", aid)


def s13():
    import scenes._s13_art as A  # noqa: F401
    import scenes.s13_silver_soul as S  # noqa: F401

    rs, LR, OR = globals()["rs"], loop_row, oneshot_row
    rows = [
        LR("utsuro_idle_smile", rs("utsuro", "idle", expr="smile")),
        OR("utsuro_thrust_glow", rs("utsuro", "thrust", expr="glow")),
        OR("utsuro_attack_glow", rs("utsuro", "attack", expr="glow")),
        LR("utsuro_run_glow", rs("utsuro", "run", expr="glow")),
        LR("utsuro_ready_glow", rs("utsuro", "ready", expr="glow")),
        LR("gintoki_kneel_cradle", rs("gintoki", "kneel", expr="sad", arm_f=80, arm_b=40, head_dy=2, weapon=None)),
        LR("gintoki_kneel_cradle_shock", rs("gintoki", "kneel", expr="shock", arm_f=80, arm_b=40, head_dy=2, weapon=None)),
        LR("gintoki_kneel_cradle_bow", rs("gintoki", "kneel", expr="sad", arm_f=80, arm_b=40, head_dy=3, weapon=None)),
        LR("gintoki_idle_sword_down_sad", rs("gintoki", "idle", expr="sad", weapon=-60, arm_f=20)),
        LR("gintoki_idle_sword_down", rs("gintoki", "idle", weapon=-60, arm_f=15)),
        OR("gintoki_hit_shock", rs("gintoki", "hit", expr="shock")),
        LR("takasugi_guard_brace", rs("takasugi", "guard", expr="determined", arm_b=-70)),
        LR("takasugi_lie_dead", rs("takasugi", "lie", expr="sleep", sheathed=False, arm_f=175)),
        LR("otae_ready_dark", rs("otae", "ready", expr="dark_smile")),
        LR("hasegawa_box_cry", rs("hasegawa", "box", expr="cry")),
        LR("gintoki_kid_idle_bokuto", rs("gintoki_kid", "idle", expr="blink", weapon_kind="bokuto", weapon=-30)),
        LR("gintoki_kid_guard_bokuto", rs("gintoki_kid", "guard", expr="normal", weapon_kind="bokuto")),
        LR("takasugi_kid_run_angry", rs("takasugi_kid", "run", expr="angry")),
        OR("takasugi_kid_attack_shout", rs("takasugi_kid", "attack", expr="shout")),
    ]
    for sign in ("桂先生", "攘夷", "天诛"):
        rows.append(OR(f"elizabeth_sign_{sign}", rs("elizabeth", "sign", sign=sign)))


    def cradled(expr, arm):
        """pieta(): Takasugi cradled at rot=62; anchor = bottom-LEFT of his bbox (facing right bake).
        Place the pivot at (gintoki_x + 6, floor + 1); for Gintoki facing left mirror the whole cell."""
        spr, ax, ay = render_sprite("takasugi", "idle", 0.0, None, expr, 1, rot=62, sheathed=False, arm_f=arm, arm_b=-20,
                                    legs="stand", bob=0)
        bb = spr.getbbox()
        return spr.convert("RGBA"), bb[0], bb[3]


    arms = [20 + (150 - 20) * k / 7 for k in range(8)]
    rows.append(frames_row("takasugi_cradled_raise", [cradled("sad", a) for a in arms]))
    rows.append(frames_row("takasugi_cradled_smile", [cradled("happy", 150)], "static"))
    rows.append(frames_row("takasugi_cradled_drop", [cradled("sleep", a) for a in (150, 40, -70)]))

    pack(os.path.join(CHARS, "s13"), "s13_extra", rows, "s13 extra rows")
    print("  s13 s13_extra")


def s14():
    from engine.core import rng, ease_out_back  # noqa: F401
    from engine.gfx import INK  # noqa: F401
    import scenes._s14_art as A
    import scenes.s14_epilogue as S  # noqa: F401
    d = os.path.join(CHARS, "s14")

    def hg(pose, hood, **kw):
        def f(t, p=None):
            spr, ax, ay = A.hooded_gintoki(pose, t, hood, p=p, **kw)
            return spr.convert("RGBA"), int(ax), int(ay)
        return f


    rows = [loop_row("walk_hood", hg("walk", 0.0)), loop_row("idle_hood", hg("idle", 0.0)),
            loop_row("run_hood", hg("run", 0.0)),
            frames_row("hood_off", [hg("idle", 0.25, arm=150)(B.tk(0)), hg("idle", 0.45, arm=170)(B.tk(1)),
                                       hg("idle", 1.0, expr="normal")(B.tk(2))], "oneshot", fps=8),
            loop_row("idle_cloak", hg("idle", 1.0, expr="normal")), loop_row("walk_cloak", hg("walk", 1.0)),
            loop_row("idle_cloak_shock", hg("idle", 1.0, expr="shock")),
            loop_row("idle_cloak_smug", hg("idle", 1.0, expr="smug"))]

    hood = pack(d, "gintoki_hooded", rows, "银时（斗篷）")[0]
    stale = os.path.join(d, "gintoki_hooded.json")
    if os.path.exists(stale):
        os.remove(stale)
    # 同一张图集用两次：兜帽戴着（旅人）/ 摘了兜帽还披着斗篷
    for cid, name, al in (("gintoki__hooded", "斗篷旅人", dict(idle="idle_hood", walk="walk_hood", run="run_hood", talk="idle_hood")),
                          ("gintoki__cloak", "银时", dict(idle="idle_cloak", walk="walk_cloak", run="walk_cloak", talk="idle_cloak"))):
        with open(os.path.join(d, cid + ".json"), "w", encoding="utf-8") as fh:
            json.dump(dict(hood, id=cid, name=name, aliases=al), fh, ensure_ascii=False)

    rs, LR, OR, FR = globals()["rs"], loop_row, oneshot_row, frames_row
    jp = __import__("chars.gintoki", fromlist=["_jump_prop"])._jump_prop


    def chomped(t, p=None):                 # d4_world(): head in Sadaharu's maw, arms flail, legs kick
        ff = int(t * 12 + 1e-6)
        spr, ax, ay = render_sprite("gintoki", "run_away", t=t, arm_f=150 + 45 * math.sin(t * 38),
                                    arm_b=200 + 45 * math.sin(t * 38 + 2), legs="jump" if ff % 4 < 2 else "spread")
        return spr.convert("RGBA"), int(ax), int(ay) + (1 if ff % 2 else 0)


    rows2 = [
        LR("gintoki_walk_jump", rs("gintoki", "walk", props=[jp], arm_f=130, arm_b=100)),
        FR("gintoki_lie_wave", [(lambda s: (s[0].convert("RGBA"), int(s[1]), int(s[2])))(
            render_sprite("gintoki", "lie", t=B.tk(k), arm_f=170 + (90 - 170) * ease_out_back(k / 7),
                          expr="hurt" if k == 0 else "normal")) for k in range(8)]),
        FR("gintoki_barrel_twitch", [(lambda s: (s[0].convert("RGBA"), int(s[1]), int(s[2])))(
            render_sprite("gintoki", "fly", t=tw, expr="hurt")) for tw in (0.245, 0.255)], "loop", fps=8),
        FR("gintoki_chomped", [chomped(k / 12 + 1e-6) for k in range(12)], "loop"),
        OR("gintoki_kick_tilt", rs("gintoki", "kick", rot=22, expr="shout")),
        FR("gintoki_point_sky", [(lambda s: (s[0].convert("RGBA"), int(s[1]), int(s[2])))(
            render_sprite("gintoki", "point", t=B.tk(k), p=1.0, expr="shout" if k % 2 == 0 else "angry",
                          arm_f=80 + (122 - 80) * ease_out_back(k / 7), arm_b=-25)) for k in range(8)]),
        LR("kagura_umbrella_sad", rs("kagura", "umbrella_open", expr="sad")),
        LR("kagura_idle_cry", rs("kagura", "idle", expr="cry", arm_f=20)),
        LR("kagura_crouch", rs("kagura", "land", p=0.1, expr="determined")),
        LR("shinpachi_idle_sad", rs("shinpachi", "idle", expr="sad")),
        LR("shinpachi_run_shock", rs("shinpachi", "run", expr="shock")),
        LR("hijikata_idle_afro", rs("hijikata", "idle", expr="afro")),
        OR("hijikata_shock_afro", rs("hijikata", "shock", expr="afro")),
        LR("kondo_walk_love", rs("kondo", "walk", expr="love")),
        LR("otae_idle_dark", rs("otae", "idle", expr="dark_smile")),
        OR("elizabeth_sign_没错", rs("elizabeth", "sign", sign="没错")),
    ]

    pack(d, "s14_extra", rows2, "s14 extra rows")
    print("  s14 s14_extra / gintoki_hooded")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["s11", "s12", "s13", "s14"]:
        dict(s11=s11, s12=s12, s13=s13, s14=s14)[name]()
