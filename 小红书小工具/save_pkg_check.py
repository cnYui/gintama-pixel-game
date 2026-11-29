"""存档功能在“成品包”里的验收：小红书容器同款 CSP + 手机竖屏（393x852、触屏、整体顺时针转 90°），不改成品。

检查：localStorage 在容器里能写（G.save.persistent）、没存档时标题菜单不变、有存档时多出“继续游戏”、
竖屏旋转后手指点“继续游戏” / “选择章节” / “清除存档”点到的就是画的那一项、进的是对的章节、清除要二次确认、没有页面报错 / CSP 违规。
用法: DIST=目录 python save_pkg_check.py [名字]      截图存到 _tmp/savepkg_<名字>_*.png（另存转回正的）
"""
import functools, http.server, io, json, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.environ.get('DIST') or os.path.join(HERE, 'dist-audio')
NAME = sys.argv[1] if len(sys.argv) > 1 else os.path.basename(DIST.rstrip('/\\'))
TMP = os.path.join(HERE, '_tmp'); os.makedirs(TMP, exist_ok=True)
KEY = 'gintama_save_v1'
CSP = ("default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
       "font-src 'self'; media-src 'self'; connect-src 'none'; frame-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")


class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP); self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def log_message(self, *a): pass
class S(socketserver.ThreadingTCPServer):
    request_queue_size = 1024; daemon_threads = True
    def handle_error(self, *a): pass


srv = S(('127.0.0.1', 0), functools.partial(H, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
results, errs = [], []


def check(name, ok, detail=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail and not ok else ''), flush=True)


with sync_playwright() as p:
    try: b = p.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
    except Exception: b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.add_init_script("document.addEventListener('securitypolicyviolation', e => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text and 'favicon' not in str((m.location or {}).get('url', '')) else None)

    def boot():
        pg.goto(url, timeout=120000)
        pg.wait_for_function("() => window.G && G.scene && G.scene.name === 'title'", timeout=120000)
        pg.wait_for_timeout(1200)

    def items(): return pg.evaluate("() => G.scene.items.map(x => x.label)")

    def tap(gx, gy):
        """游戏画面坐标 → 竖屏旋转后的屏幕坐标（顺时针转 90°：frame = (fw - vy, vx)）→ 手指点一下"""
        pt = pg.evaluate("""([gx, gy]) => { const r = G.rect(G.screen); const vx = r.left + gx * r.width / G.W, vy = r.top + gy * r.height / G.H;
            return G.rot ? (G.rotDir > 0 ? { x: G.fw - vy, y: vx } : { x: vy, y: G.fh - vx }) : { x: vx, y: vy }; }""", [gx, gy])
        pg.touchscreen.tap(pt['x'], pt['y']); pg.wait_for_timeout(350)

    def shot(name):
        im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
        im.rotate(90, expand=True).save(os.path.join(TMP, f'savepkg_{NAME}_{name}.png'))      # 转回正的

    boot()
    check('旋转模式 + 触屏', pg.evaluate("() => G.rot === true && !!(G.touch && G.touch.on)"))
    check('没有 window.xhs 时用 localStorage 且可写', pg.evaluate("() => [G.save.persistent, G.save.backend]") == [True, 'localStorage'], pg.evaluate("() => [G.save.persistent, G.save.backend]"))
    check('没存档：标题 3 项，和原来一样', items() == ['从序章开始', '选择章节', '操作说明'], items())
    shot('01_nosave')

    pg.evaluate("([k]) => localStorage.setItem(k, JSON.stringify({ v: 1, cleared: [0, 1], at: Date.now() }))", [KEY])
    boot()
    check('有存档：第一项“继续游戏（第二章）”', items()[0] == '继续游戏（第二章）' and len(items()) == 4, items())
    shot('02_continue')
    tap(192, 140 + 15 * 2 + 5)                                      # 第 3 行 = 选择章节
    check('旋转后点第 3 行 = 选择章节', pg.evaluate("() => G.scene.mode") == 'chapters', pg.evaluate("() => G.scene.mode"))
    check('光标在“继续”那一章，已通关的带 ★', pg.evaluate("() => [G.scene.idx, G.scene.chapterRows().slice(0, 3).map(r => r.label.charAt(0))]") == [2, ['★', '★', '第']])
    shot('03_chapters')
    pg.evaluate("() => { G.scene.idx = G.CHAPTERS.length; }")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    check('选“清除存档”先弹确认', pg.evaluate("() => G.scene.mode") == 'wipe')
    shot('04_wipe')
    tap(192, 114 + 5)                                               # 确认框第 1 行 = 取消
    check('点“取消”不删存档', pg.evaluate("([k]) => [G.scene.mode, localStorage.getItem(k) !== null]", [KEY]) == ['chapters', True])
    boot()
    tap(192, 145)                                                   # 第 1 行 = 继续游戏
    pg.wait_for_function("() => G.scene.name === 'world'", timeout=30000)
    pg.wait_for_timeout(500)
    check('点“继续游戏”进的是第二章', pg.evaluate("() => G.lastChapter") == 2, pg.evaluate("() => G.lastChapter"))
    pg.evaluate("() => G.ui.notifySave(true)"); pg.wait_for_timeout(400)
    shot('05_badge')
    pg.evaluate("() => G.goTitle()"); pg.wait_for_timeout(500)
    check('回标题后存档不变', json.loads(pg.evaluate("([k]) => localStorage.getItem(k)", [KEY]))['cleared'] == [0, 1])

    # 容器里有 Storage JS API（客户端 9.46.2）：用假的 window.xhs.miniTool 模拟，存档要走它（官方文档：容器不保证 localStorage 可靠）
    store = {}
    ctx2 = b.new_context(viewport={'width': 393, 'height': 852}, device_scale_factor=3, is_mobile=True, has_touch=True)
    ctx2.expose_function('__xhs_set', lambda k, d: store.__setitem__(k, d))
    ctx2.expose_function('__xhs_get', lambda k: store.get(k))
    ctx2.expose_function('__xhs_remove', lambda k: store.pop(k, None))
    ctx2.add_init_script("""window.xhs = { launchOptions: { miniToolEnv: { buildVersion: 9462004 } }, miniTool: {
      setStorage: ({ key, data }) => window.__xhs_set(key, data).then(() => ({ errMsg: 'setStorage:ok' })),
      getStorage: ({ key }) => window.__xhs_get(key).then((d) => ({ errMsg: 'getStorage:ok', data: d === undefined ? null : d })),
      removeStorage: ({ key }) => window.__xhs_remove(key).then(() => ({ errMsg: 'removeStorage:ok' })) } };""")
    store[KEY] = json.dumps({'v': 1, 'cleared': [0, 1, 2], 'at': 1})
    pg2 = ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)))
    pg2.goto(url, timeout=120000); pg2.wait_for_function("() => window.G && G.scene && G.scene.name === 'title'", timeout=120000); pg2.wait_for_timeout(1200)
    check('Storage JS API：从端上读到进度，第一项“继续游戏（第三章）”', pg2.evaluate("() => [G.save.backend, G.scene.items[0].label]") == ['xhs', '继续游戏（第三章）'], pg2.evaluate("() => [G.save.backend, G.scene.items[0].label]"))
    r = pg2.evaluate("async () => await G.save.markCleared(3)")
    check('Storage JS API：通关一章后写回端上', r is True and json.loads(store[KEY])['cleared'] == [0, 1, 2, 3], store.get(KEY))
    ctx2.close()

    csp = pg.evaluate("() => window.__csp || []")
    check('没有 CSP 违规', not csp, str(csp[:3]))
    check('没有页面报错 / 控制台 error', not errs, str(errs[:3]))
    b.close()
srv.shutdown()
print('总结:', '全部通过' if all(results) else f'有 {results.count(False)} 项失败')
sys.exit(0 if all(results) else 1)
