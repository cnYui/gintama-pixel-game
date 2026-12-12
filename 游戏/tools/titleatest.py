"""A 标准标题回归：python 游戏/tools/titleatest.py [--web]。

验证真实键盘、触摸、短名提示、绘制坐标与透明度、缺图和缺动作回退。
--web 读取当前 worktree 的 dist-web，检查 PNG→WebP 分包与运行时加载。
1280×720 页面截图和检查结果写入被忽略的 tools/_playtest/title-a/。
"""
import functools
import http.server
import json
from pathlib import Path
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
WEB = '--web' in sys.argv
SERVE = ROOT / '小红书小工具/dist-web' if WEB else ROOT / '游戏'
OUT = ROOT / '游戏/tools/_playtest/title-a'
KEY = 'gintama_save_v1'
NAMES = ['logo_main', 'logo_sub', 'logo_en', 'emblem', 'env']


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    errors, results = [], []
    prefix = 'web' if WEB else 'source'

    def check(name, ok, detail=None):
        results.append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('PASS ' if ok else 'FAIL ') + name, flush=True)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(SERVE)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    # 源码沿用 playtest 的本地入口；成品用 HTTP 验证版本目录与资源请求。
    url = (f'http://127.0.0.1:{srv.server_address[1]}/index.html' if WEB else
           (SERVE / 'index.html').as_uri()) + '?touch=0'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        ctx = browser.new_context(viewport={'width': 1280, 'height': 720}, has_touch=True)
        page = ctx.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('response', lambda r: errors.append(f'{r.status} {r.url}') if r.status >= 400 else None)

        def boot():
            page.goto(url, wait_until='domcontentloaded', timeout=120000)
            try:
                page.wait_for_function("window.G && G.scene && G.scene.name === 'title'", timeout=120000)
            except Exception:
                print(page.evaluate("({loading:document.querySelector('#loading')?.textContent,pending:window.G && Object.keys(G.images).filter(k=>!G.ready(G.images[k]))})"), errors, flush=True)
                raise
            page.wait_for_timeout(150)

        def key(k):
            page.keyboard.press(k)
            page.wait_for_timeout(100)

        def tap(x, y):
            r = page.locator('#screen').bounding_box()
            page.touchscreen.tap(r['x'] + x / 384 * r['width'], r['y'] + y / 216 * r['height'])
            page.wait_for_timeout(150)

        def freeze_shot(name):
            # 固定动画时刻便于与原型复核，截图之后继续真实输入。
            page.evaluate("() => { window.__titleUpdate = G.scene.update; G.scene.update = function () {}; G.scene.t = 1; }")
            page.wait_for_timeout(80)
            page.screenshot(path=str(OUT / f'{prefix}_{name}.png'))
            page.evaluate("() => { G.scene.update = window.__titleUpdate; }")

        boot()
        freeze_shot('01_default')
        rows = page.evaluate('G.scene.mainLayout()')
        check('无存档四项横排', [r['label'] for r in rows] == ['从序章开始', '选择章节', '万事屋三连战', '操作说明'] and all(r['y0'] == 185 and r['y1'] == 201 for r in rows))
        key('ArrowRight'); freeze_shot('02_right')
        check('右键选第二项', page.evaluate('G.scene.idx') == 1)
        key('ArrowLeft'); check('左键返回第一项', page.evaluate('G.scene.idx') == 0)
        key('ArrowLeft'); check('左键循环到末项', page.evaluate('G.scene.idx') == 3)
        key('ArrowRight'); check('右键循环到首项', page.evaluate('G.scene.idx') == 0)
        key('ArrowDown'); key('ArrowUp'); check('上下键仍可切换', page.evaluate('G.scene.idx') == 0)
        key('Enter')
        page.wait_for_function('G.lastChapter === 0 && G.scene.name !== "title"')
        check('Enter 真实进入序章', page.evaluate('G.lastChapter') == 0)

        boot()
        tap(192, 100); tap(2, 192); tap(192, 183); tap(192, 202)
        check('点击菜单外空白不确认', page.evaluate('G.scene.name === "title" && G.scene.mode === "main" && G.scene.idx === 0'))
        # 默认项同样需要先选中，随后换选项不会直接确认。
        tap(rows[0]['x'] + rows[0]['w'] / 2, 192)
        check('默认项首次触摸只选中', page.evaluate('G.scene.name === "title" && G.scene.mode === "main"'))
        tap(rows[1]['x'] + rows[1]['w'] / 2, 192)
        check('触摸另一项只选中', page.evaluate('G.scene.mode === "main" && G.scene.idx === 1'))
        tap(192, 100)
        tap(rows[1]['x'] + rows[1]['w'] / 2, 192)
        check('空白点击解除待确认状态', page.evaluate('G.scene.mode === "main"'))
        tap(rows[1]['x'] + rows[1]['w'] / 2, 192)
        check('再次触摸同项进入章节页', page.evaluate('G.scene.mode === "chapters"'))
        before = page.evaluate('G.scene.idx'); key('ArrowRight')
        check('章节页左右键不改变旧逻辑', page.evaluate('G.scene.idx') == before)
        key('Escape')
        key('ArrowRight'); key('ArrowRight'); key('Enter'); check('帮助页可进入', page.evaluate('G.scene.mode') == 'help')
        key('Escape'); check('帮助页可返回', page.evaluate('G.scene.mode') == 'main')

        page.evaluate('(k) => localStorage.setItem(k, JSON.stringify({v:1,cleared:[0,1],at:Date.now()}))', KEY)
        boot(); freeze_shot('03_saved')
        check('有存档默认继续项在第一位', page.evaluate('G.scene.idx === 0 && G.scene.items[0].act === "continue" && G.scene.nextCh === 2'))
        check('继续项短名与完整提示', page.evaluate('G.scene.mainLayout()[0].label === "继续游戏" && G.scene.mainLayout()[0].hint === "继续游戏（第二章）"'))
        key('Enter'); page.wait_for_function('G.scene.name !== "title"')
        check('继续项保留真实章节入口', page.evaluate('G.lastChapter') == 2)
        boot()

        # 用真实 Canvas 记录绘制调用，直接验证脚点、翻转、素材大小和透明度。
        draw = page.evaluate("""() => {
          const c = document.createElement('canvas'); c.width = 384; c.height = 216;
          const g = c.getContext('2d'), calls = [], texts = [], draw = g.drawImage.bind(g), font = G.f12.draw;
          g.drawImage = function (im, ...args) { const m = this.getTransform();
            calls.push({src: Object.keys(G.images).find(k => G.images[k] === im) || im.src || 'canvas', alpha:this.globalAlpha, args, matrix:[m.a,m.d,m.e,m.f]}); draw(im,...args); };
          G.f12.draw = function (ctx, text, x, y, ...args) { texts.push({text,x,y}); return font.call(this,ctx,text,x,y,...args); };
          try { G.scene.draw(g); } finally { G.f12.draw = font; }
          return {calls,texts};
        }""")
        images = [c for c in draw['calls'] if '/title_a/' in c['src']]
        env = next(c for c in images if '/env.' in c['src'])
        check('江户全景以 0.4 透明度叠加', env['alpha'] == .4 and env['args'] == [0, 0, 384, 216])
        check('三行标题纵坐标', [next(c for c in images if '/' + n + '.' in c['src'])['args'][1] for n in ['logo_sub','logo_main','logo_en']] == [6,18,70])
        actors = [c for c in draw['calls'] if len(c['args']) == 8 and c['src'] != 'canvas']
        check('三人脚点顺序和新八翻转', [c['matrix'] for c in actors] == [[1,1,130,177],[-1,1,254,177],[1,1,192,179]] and all('/cast/' in c['src'] for c in actors))
        check('提示在菜单上方且只有选中长说明显示', any(t['text'] == '继续游戏（第二章）' and t['y'] == 170 for t in draw['texts']))
        key('ArrowRight')
        check('普通项无长提示', page.evaluate('G.scene.mainLayout()[G.scene.idx].hint') == '')
        ext = 'webp' if WEB else 'png'
        ready = page.evaluate("names => names.every(n => { const k = Object.keys(G.images).find(k => k.includes('/title_a/' + n + '.')); return k && G.ready(G.images[k]); })", NAMES)
        check('五张新图均已启动预载', ready)
        if WEB:
            check('打包路径全部为 WebP 且命中分包', page.evaluate("names => names.every(n => !!PACK['assets/ui/title_a/' + n + '.webp'] && !!G.images['assets/ui/title_a/' + n + '.webp'] && !G.images['assets/ui/title_a/' + n + '.png'])", NAMES))
        fallback = page.evaluate("""ext => {
          const key = 'assets/ui/title_a/logo_main.' + ext, image = G.images[key], anim = G.D.chars.gintoki.animations.arms_crossed;
          const c = document.createElement('canvas'); c.width = 384; c.height = 216;
          const g = c.getContext('2d'), oldDraw = g.drawImage.bind(g); let legacy = false;
          g.drawImage = function(im,...args) { if (im === G.image(G.D.ui.logo)) legacy = true; oldDraw(im,...args); };
          try { G.images[key] = new Image(); delete G.D.chars.gintoki.animations.arms_crossed; G.scene.draw(g); return legacy; }
          finally { G.images[key] = image; G.D.chars.gintoki.animations.arms_crossed = anim; }
        }""", ext)
        check('缺新图退回旧 logo、缺动作退回 idle', fallback)
        page.evaluate('(k) => localStorage.setItem(k, JSON.stringify({v:1,cleared:Array.from({length:15},(_,i)=>i)}))', KEY)
        boot()
        check('全通关短名重温、完整提示保留', page.evaluate('G.scene.mainLayout()[0].label === "重温" && G.scene.mainLayout()[0].hint === "重温终章（已通关）"'))
        check('控制台与资源请求零错误', not errors, errors)
        browser.close()
    srv.shutdown()
    (OUT / f'{prefix}_results.json').write_text(json.dumps({'results': results, 'errors': errors}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{sum(r["ok"] for r in results)}/{len(results)} passed', flush=True)
    return 0 if all(r['ok'] for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
