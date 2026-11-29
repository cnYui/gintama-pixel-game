"""验证完整公网产物；默认开启本地 HTTP 服务，--url 可验证公网入口。失败时退出码为 1。

图片分包必须实际解码并与源 PNG 像素一致，静态文件存在不足以证明成品可运行。
"""
import argparse
import base64
import functools
import http.server
import io
import json
from pathlib import Path
import re
import socketserver
import threading
import time

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE / 'dist-web'
GAME = HERE.parent / '游戏'
POS = '() => ({x:G.world.player.x,y:G.world.player.y,room:G.world.stage.spatial.room && G.world.stage.spatial.room.asset})'


def verify(url=None, label='local'):
    checks = []
    out = HERE / '_tmp'
    out.mkdir(exist_ok=True)

    def check(name, ok, detail=None):
        checks.append({'name': name, 'ok': bool(ok), 'detail': detail})
        print(('通过 ' if ok else '失败 ') + name + (f'：{detail}' if detail is not None else ''), flush=True)
        if not ok:
            raise AssertionError(name)

    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    version = re.search(r'<base href="(v\d+-\d+)/">', html).group(1)
    release = ROOT / version
    scripts = re.findall(r'<script src="([^"]+)">', html)
    check('入口引用的脚本全部存在', all((release / s).is_file() for s in scripts), len(scripts))
    pack = {}
    for file in (release / 'pack').glob('*.js'):
        pack.update(json.loads(re.search(r'Object.assign\(window.PACK,(.*)\);', file.read_text(encoding='utf-8')).group(1)))
    manifest = json.loads((release / 'assets/maps/manifest.js').read_text(encoding='utf-8').split(' = ', 1)[1].strip().rstrip(';'))
    check('地图清单的 WebP 全部进入图片分包', len(manifest) == 25 and all(s.endswith('.webp') and s in pack for s in manifest.values()), len(manifest))
    same = []
    for src in manifest.values():
        built = Image.open(io.BytesIO(base64.b64decode(pack[src].split(',', 1)[1]))).convert('RGBA')
        original = Image.open(GAME / re.sub(r'\.webp$', '.png', src)).convert('RGBA')
        same.append(built.size == original.size and built.tobytes() == original.tobytes())
    check('25 张重绘地图无损转换', all(same))

    srv = None
    if not url:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
        srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), handler)
        srv.daemon_threads = True
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{srv.server_address[1]}/index.html'

    errors, bad, missing = [], [], []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='chrome', args=['--autoplay-policy=no-user-gesture-required'])
            ctx = browser.new_context(viewport={'width': 1152, 'height': 648})
            page = ctx.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('response', lambda r: bad.append([r.status, r.url]) if r.status >= 400 else None)
            page.on('console', lambda m: missing.append(m.text) if m.type == 'warning' and m.text.startswith('缺图') else None)
            page.goto(url, timeout=120000)
            page.wait_for_function("() => window.G && G.scene && G.scene.name === 'title'", timeout=120000)
            check('浏览器加载的是待部署版本', f'/{version}/' in page.evaluate('() => document.baseURI'), version)
            asset_state = page.evaluate('''() => ({maps:Object.values(G.D.sceneMaps).map(s => ({src:s,packed:!!PACK[s],ready:G.ready(G.image(s))})),
              broken:Object.entries(G.images).filter(([s,im]) => !G.ready(im)).map(([s]) => s)})''')
            check('浏览器预载入所有地图与其他图片', len(asset_state['maps']) == 25 and all(s['packed'] and s['ready'] for s in asset_state['maps']) and not asset_state['broken'], len(asset_state['maps']))

            def stage(key, x, y):
                page.evaluate('''([key,x,y]) => { G.goTitle(); const W=G.world;
                  W.player=new G.Actor('gintoki',x,y,{team:'player'});
                  W.setStage(G.STAGES[key],{player:W.player,x,y}); W.free=true;
                  G.flags={verify:'保持剧情条件'}; G.setScene(G.worldScene); }''', [key, x, y])
                page.wait_for_timeout(100)

            def hold(key, ms):
                page.keyboard.down(key)
                page.wait_for_timeout(ms)
                page.keyboard.up(key)
                page.wait_for_timeout(80)

            def through(key, room):
                page.keyboard.down(key)
                try:
                    page.wait_for_function('asset => { const room=G.world.stage.spatial.room; return (room && room.asset) === asset; }', arg=room, timeout=4000)
                finally:
                    page.keyboard.up(key)
                page.wait_for_timeout(450)

            def walk(x, y):
                start = time.monotonic()
                held = set()
                try:
                    while time.monotonic() - start < 10:
                        pos = page.evaluate(POS)
                        dx, dy = x - pos['x'], y - pos['y']
                        if abs(dx) <= 2 and abs(dy) <= 2:
                            return pos
                        want = ({'d' if dx > 0 else 'a'} if abs(dx) > 2 else set()) | ({'s' if dy > 0 else 'w'} if abs(dy) > 2 else set())
                        for key in held - want:
                            page.keyboard.up(key)
                        for key in want - held:
                            page.keyboard.down(key)
                        held = want
                        page.wait_for_timeout(30)
                    raise AssertionError(f'走位未到达 {(x, y)}，当前位置 {pos}')
                finally:
                    for key in held:
                        page.keyboard.up(key)

            stage('street', 220, 180)
            for key, axis, sign in [('d', 'x', 1), ('a', 'x', -1), ('w', 'y', -1), ('s', 'y', 1)]:
                old = page.evaluate(POS)
                hold(key, 350)
                new = page.evaluate(POS)
                check(f'键盘 {key.upper()} 移动', (new[axis] - old[axis]) * sign > 4)
            stage('street', 390, 164)
            # 角色纵向速度低于横向速度，短目标点保持路线沿楼梯中心，避免走入街面后方的墙。
            stairs = [(round(385.5 + (166 - y) * 53 / 88, 1), y) for y in [*range(160, 90, -6), 90]]
            for target in stairs:
                walk(*target)
            check('沿连续楼梯到达二楼', page.evaluate(POS)['y'] < 94, page.evaluate(POS))
            page.screenshot(path=str(out / f'web_release_{label}_stairs.png'))
            walk(419, 86)
            through('w', 'office_base')
            check('W 进入二楼万事屋', page.evaluate(POS)['room'] == 'office_base')
            page.screenshot(path=str(out / f'web_release_{label}_room.png'))
            through('s', None)
            check('S 返回二楼回廊', page.evaluate(POS)['room'] is None)
            for target in [*reversed(stairs), (390, 164)]:
                walk(*target)
            check('沿楼梯返回街面', page.evaluate(POS)['y'] > 160)
            check('可选房间往返没有改动剧情条件', page.evaluate('() => G.flags') == {'verify': '保持剧情条件'})

            for key, x, y, room in [('office', 338, 141, 'back_room'), ('restaurant', 38, 162, 'kitchen_room'), ('dojo', 346, 153, 'garden_room')]:
                stage(key, x, y)
                through('w', room)
                check(f'{key} 进入可选房间', page.evaluate(POS)['room'] == room)
                through('s', None)
                check(f'{key} 从可选房间返回', page.evaluate(POS)['room'] is None)
            stage('office', 138, 160)
            hold('d', 500)
            check('家具碰撞阻止穿桌', page.evaluate(POS)['x'] < 149)
            for depth, behind in [(145, True), (188, False)]:
                drawing = page.evaluate('''y => {const W=G.world,p=W.player; p.x=138;p.y=y;
                  const draws=[], original=G.g.drawImage;
                  G.g.drawImage=function(im,...args){draws.push(im);return original.call(this,im,...args)};
                  try{W.drawScene(G.g)}finally{G.g.drawImage=original}
                  const actor=draws.indexOf(p.atlasFor(p.anim).img),table=draws.indexOf(G.image(G.D.sceneMaps.office_table));
                  return {actor,table,legacy:W.stage.props.some(p=>p.screen && draws.includes(G.image(p.image)))};}''', depth)
                check(f'家具脚点遮挡 y={depth}', drawing['actor'] >= 0 and drawing['table'] >= 0 and (drawing['actor'] < drawing['table']) == behind and not drawing['legacy'], drawing)

            touch = browser.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            phone = touch.new_page()
            phone.on('pageerror', lambda e: errors.append(str(e)))
            phone.on('response', lambda r: bad.append([r.status, r.url]) if r.status >= 400 else None)
            phone.goto(url, timeout=120000)
            phone.wait_for_function("() => window.G && G.scene && G.scene.name === 'title'", timeout=120000)
            phone.evaluate('''() => { G.goTitle(); const W=G.world;
              W.player=new G.Actor('gintoki',220,180,{team:'player'});W.setStage(G.STAGES.street,{player:W.player,x:220,y:180});
              W.free=true;G.setScene(G.worldScene); }''')
            phone.wait_for_timeout(300)
            cdp = touch.new_cdp_session(phone)
            center = phone.locator('#tc-pad').bounding_box()
            for name, dx, dy, axis, sign in [('右', .7, 0, 'x', 1), ('左', -.7, 0, 'x', -1), ('前', 0, -.7, 'y', -1), ('后', 0, .7, 'y', 1)]:
                old = phone.evaluate(POS)
                point = {'x': center['x'] + center['width'] * (1 + dx) / 2, 'y': center['y'] + center['height'] * (1 + dy) / 2, 'id': 1}
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [point]})
                phone.wait_for_timeout(350)
                cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
                new = phone.evaluate(POS)
                check(f'触屏方向盘向{name}移动', (new[axis] - old[axis]) * sign > 4)
            check('浏览器无脚本错误、缺图或资源 404', not errors and not bad and not missing, {'errors': errors, 'http': bad, 'missing': missing})
            browser.close()
    finally:
        if srv:
            srv.shutdown()
            srv.server_close()
        (out / f'web_release_{label}.json').write_text(json.dumps({'url': url, 'version': version, 'checks': checks, 'errors': errors, 'http': bad, 'missing': missing}, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    parser.add_argument('--label', default='local')
    args = parser.parse_args()
    verify(args.url, args.label)
