r"""Eazo 版（build_minitool.py --eazo → dist-eazo）验收：画面铺满 + 设备 / 嵌入方式识别 + 没有遮罩挡路。
  铺满      各种窗口 / 手机 / 平板，画面在“游戏横屏坐标”里至少占满 94%（受 16:9 限制的那条边除外）
  设备识别  电脑独立窗口（含拉窄）不转画面、不弹手机按键；手机竖屏转 90°、横屏不转；Eazo 手机预览框（窄竖 iframe）转画面 + 显示按键
  不挡路    iframe 预览里即使浏览器有 requestPermission，也不弹“轻点屏幕”的陀螺仪遮罩，游戏没被暂停
  全屏按钮  iframe 不允许全屏时隐藏；允许全屏（allow="fullscreen"）时显示
  素材      data.js / 场景地图清单里的每个素材路径都存在、文件名全是 ASCII（Eazo 沙箱的 unzip 会把非 ASCII 名弄成乱码）；加载过程没有 4xx
  稳定      没有页面报错、没有请求失败
用法: DIST=目录 python eazo_check.py        （默认 dist-eazo）    截图存到 _tmp/eazo_*.png
"""
import functools, http.server, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.environ.get('DIST') or os.path.join(HERE, 'dist-eazo')
TMP = os.path.join(HERE, '_tmp'); os.makedirs(TMP, exist_ok=True)
UA = 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):      # 外壳页：模拟 Eazo 把游戏嵌进手机预览框（跨域 iframe：外壳用 localhost、游戏用 127.0.0.1）。?allow=1 给 iframe 加 allow="fullscreen"
        if self.path.startswith('/__wrap.html'):
            q = dict(kv.split('=') for kv in self.path.split('?', 1)[1].split('&'))
            allow = ' allow="fullscreen"' if q.get('allow') == '1' else ''
            body = (f'<body style="margin:0;background:#222"><iframe src="http://127.0.0.1:{self.server.server_address[1]}/index.html"{allow} style="border:0;width:{q["w"]}px;height:{q["h"]}px"></iframe>').encode()
            self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()


class S(socketserver.ThreadingTCPServer):      # 一次几百个图片请求：默认的连接队列太小会随机失败
    request_queue_size = 1024; daemon_threads = True
    def handle_error(self, *a): pass
srv = S(('127.0.0.1', 0), functools.partial(H, directory=DIST))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}'
WRAP = f'http://localhost:{srv.server_address[1]}'      # 和 BASE 不同源 → iframe 默认不允许全屏，和 Eazo（eazo.ai 外壳 + *.app 游戏）一致

STATE = """() => {
  const r = G.rect(G.screen);
  const full = document.getElementById('tc-full');
  return { rot: !!G.rot, touchDev: !!G.touchDev, inferred: !!G.touchInferred, tcOn: document.body.classList.contains('tc-on'),
           vw: G.vw, vh: G.vh, cw: r.width, ch: r.height, canvas: [G.screen.width, G.screen.height], ir: G.screen.style.imageRendering,
           suspended: !!G.suspended, held: !!(G.orient && G.orient.held), fullDisplay: full ? full.style.display : null,
           fsEnabled: document.fullscreenEnabled, scene: G.scene && G.scene.name }
}"""

results = []
def check(name, ok, detail=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail else ''))

# ---- 静态审计：素材路径都在、文件名全是 ASCII
def refs(o, out):
    if isinstance(o, str):
        if o.startswith('assets/') and o.rsplit('.', 1)[-1].lower() in ('webp', 'png', 'mp3', 'mp4', 'webm'): out.add(o)
    elif isinstance(o, list): [refs(v, out) for v in o]
    elif isinstance(o, dict): [refs(v, out) for v in o.values()]
    return out
src = open(os.path.join(DIST, 'data.js'), encoding='utf-8').read()
used = refs(json.loads(src[len('window.GAME_DATA = '):].strip().rstrip(';')), set())
mp = os.path.join(DIST, 'assets/maps/manifest.js')
if os.path.exists(mp):
    ms = open(mp, encoding='utf-8').read(); used |= refs(json.loads(ms[len('window.SCENE_MAP_ASSETS = '):].strip().rstrip(';')), set())
missing = sorted(u for u in used if not os.path.exists(os.path.join(DIST, u)))
non_ascii = sorted(os.path.relpath(os.path.join(dp, f), DIST) for dp, _, fs in os.walk(DIST) for f in fs if any(ord(c) > 127 for c in os.path.join(dp, f)[len(DIST):]))
check(f'素材审计：data.js + 地图清单引用了 {len(used)} 个素材，全部存在', not missing, str(missing[:5]))
check('素材审计：dist 里没有非 ASCII 文件名（Eazo 沙箱 unzip 会改成乱码 → 404）', not non_ascii, str(non_ascii[:5]))

# 名字, 视口, dpr, 手机(UA + 触屏), 嵌入(iframe), 期望: (转画面, 屏幕按键)
CASES = [
    ('电脑 1280x720 dpr1', (1280, 720), 1, False, False, (False, False)),
    ('电脑 1366x768 dpr1.25', (1366, 768), 1.25, False, False, (False, False)),
    ('电脑 1920x1080 dpr1', (1920, 1080), 1, False, False, (False, False)),
    ('电脑 窗口拉窄 500x900 dpr1', (500, 900), 1, False, False, (False, False)),
    ('手机竖屏 393x852 @3x', (393, 852), 3, True, False, (True, True)),
    ('手机竖屏 360x640 @2x', (360, 640), 2, True, False, (True, True)),
    ('手机横屏 852x393 @3x', (852, 393), 3, True, False, (False, True)),
    ('平板竖屏 768x1024 @2x', (768, 1024), 2, True, False, (True, True)),
    ('Eazo 手机预览框 330x660 dpr1', (330, 660), 1, False, True, (True, True)),
    ('Eazo 手机预览框 330x660 dpr2', (330, 660), 2, False, True, (True, True)),
    ('Eazo 手机预览框 390x844 dpr1', (390, 844), 1, False, True, (True, True)),
    ('Eazo 电脑预览框 900x560 dpr1', (900, 560), 1, False, True, (False, False)),
]
# 浏览器有 requestPermission（新版 Chrome / Safari）也不能弹遮罩
PERM_STUB = "DeviceOrientationEvent.requestPermission = () => Promise.resolve('granted');"

with sync_playwright() as p:
    try: b = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
    except Exception: b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for i, (name, (w, h), dpr, mobile, framed, (want_rot, want_tc)) in enumerate(CASES):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, is_mobile=mobile, has_touch=mobile, user_agent=UA if mobile else None)
        ctx.add_init_script(PERM_STUB)
        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('requestfailed', lambda r: errs.append('请求失败 ' + r.url[-60:]))
        pg.on('response', lambda r: errs.append(f'{r.status} ' + r.url[-60:]) if r.status >= 400 else None)
        if framed:
            pg.goto(f'{WRAP}/__wrap.html?w={w}&h={h}')
            fr = pg.wait_for_selector('iframe').content_frame(); fr.wait_for_function('() => window.G && G.scene', timeout=120000)
        else:
            pg.goto(f'{BASE}/index.html'); pg.wait_for_function('() => window.G && G.scene', timeout=120000); fr = pg
        pg.wait_for_timeout(2500)        # 超过 orient.js 的 1.2 秒“要不要问陀螺仪权限”判断
        s = fr.evaluate(STATE)
        ideal = min(s['vw'], s['vh'] * 384 / 216)             # 受 16:9 限制，画面最多能到的宽度（游戏横屏坐标）
        check(f'{name}：画面铺满（{s["cw"]:.0f}x{s["ch"]:.0f} / 最大 {ideal:.0f} 宽）', s['cw'] >= ideal * 0.94 - 1 and s['cw'] <= ideal + 1, f'画布 {s["canvas"]} 缩放={s["ir"]}')
        check(f'{name}：转画面={want_rot}、屏幕按键={want_tc}', s['rot'] == want_rot and s['tcOn'] == want_tc, str({k: s[k] for k in ('rot', 'touchDev', 'inferred', 'tcOn')}))
        if not mobile:        # 真手机竖着拿 + 有 requestPermission（iPhone）本来就要弹“轻点屏幕”，由 orient_test.py 覆盖；这里只管电脑 / 预览框
            check(f'{name}：没有遮罩挡路、游戏没被暂停', not s['held'] and not s['suspended'], str({k: s[k] for k in ('held', 'suspended')}))
        if framed:
            check(f'{name}：iframe 不允许全屏 → 全屏按钮隐藏', s['fsEnabled'] is False and s['fullDisplay'] == 'none', str({k: s[k] for k in ('fsEnabled', 'fullDisplay')}))
        check(f'{name}：没有页面报错 / 请求失败', not errs, str(errs[:3]))
        pg.screenshot(path=os.path.join(TMP, f'eazo_{i:02d}.png'))
        ctx.close()
    # 允许全屏的 iframe：按钮应该显示
    ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page()
    pg.goto(f'{WRAP}/__wrap.html?w=390&h=844&allow=1')
    fr = pg.wait_for_selector('iframe').content_frame(); fr.wait_for_function('() => window.G && G.scene', timeout=120000)
    s = fr.evaluate(STATE)
    check('Eazo 手机预览框（允许全屏）：全屏按钮显示', s['fsEnabled'] is True and s['fullDisplay'] != 'none', str({k: s[k] for k in ('fsEnabled', 'fullDisplay')}))
    ctx.close()
    # 窗口大小变化：手机预览框被拉宽变成电脑预览框，画面自动转回横着、重新铺满
    ctx = b.new_context(viewport={'width': 900, 'height': 900}); pg = ctx.new_page()
    pg.goto(f'{WRAP}/__wrap.html?w=330&h=660')
    fr = pg.wait_for_selector('iframe').content_frame(); fr.wait_for_function('() => window.G && G.scene', timeout=120000)
    pg.wait_for_timeout(1500)
    a = fr.evaluate(STATE)
    pg.evaluate('() => { const f = document.querySelector("iframe"); f.style.width = "860px"; f.style.height = "540px"; }'); pg.wait_for_timeout(800)
    c = fr.evaluate(STATE)
    check('预览框从手机尺寸拉成电脑尺寸：先转后正，并重新铺满', a['rot'] and not c['rot'] and abs(c['cw'] - min(860, 540 * 384 / 216)) <= 1, f'前 rot={a["rot"]} 宽={a["cw"]:.0f}；后 rot={c["rot"]} 宽={c["cw"]:.0f}')
    ctx.close()
    b.close()

fails = results.count(False)
print(f'总结: {"全部通过" if not fails else f"有 {fails} 项失败"} / 共 {len(results)} 项')
sys.exit(1 if fails else 0)
