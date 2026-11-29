"""广告复活回归：本地服务器、真实章节入口和可控 MetaH5Ad。

运行：python 游戏/tools/test_ad_revive.py
可用 GT_CHROME 指定系统 Chrome/Chromium；不下载浏览器，不连接真实广告服务。
剧情翻页和时钟会加速；伤害、菜单和复活均调用实际引擎代码。
"""
import functools
import http.server
import os
from pathlib import Path
import threading
import time
import unittest

from playwright.sync_api import sync_playwright

GAME = Path(__file__).resolve().parents[1]
INIT = r"""
window.__GT_233 = true;
window._adMode = 'ok'; window._showCalls = 0; window._supportCalls = 0;
window.MetaH5Ad = {
  isAdSupport: function (type, cb) {
    window._supportCalls++;
    if (type !== 1) throw Error('wrong support type');
    cb(JSON.stringify({response: {code: 0, data: window._adMode === 'unsupported' ? 0 : 1}}));
  },
  showAd: function (type, cb) {
    if (type !== 1) throw Error('wrong show type');
    window._showCalls++; window._adCb = cb;
    logBlue('fake SDK');
    const send = function (status) { cb({code: 0, data: {status: status}}); };
    send(0); send(3);
    if (window._adMode === 'hold') return;
    if (window._adMode === 'closed_ok') {
      send(1); setTimeout(function () { send(4); send(4); send(1); }, 600);
    } else setTimeout(function () {
      const mode = window._adMode;
      send(mode === 'ok' ? 4 : mode === 'closed' ? 1 : mode === 'skip' ? 2 : -1);
      if (mode === 'ok') { send(4); send(1); }
    }, 350);
  }
};
// 只加速游戏时钟，广告宽限期仍用真实的 setTimeout。
const nativeRaf = window.requestAnimationFrame.bind(window);
let virtualNow = performance.now();
window.requestAnimationFrame = function (cb) {
  return nativeRaf(function () { virtualNow += window._normalSpeed ? 16.667 : 100; cb(virtualNow); });
};
"""
DRIVE = r"""() => {
  const u = G.ui;
  if (u.menu || G.adWaiting) return;
  ['dlg', 'narr', 'notice', 'choiceBox'].forEach(function (key) {
    const box = u[key];
    if (box) { u[key] = null; box.res(0); }
  });
  if (u.chapter) u.chapter.t = u.chapter.dur;
  if (u.waitKey) G.input.hits.ok = true;
}"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_GET(self):
        if self.path.split('?')[0] == '/main.js':
            # 全剧有 2805 张预载入图；本测试仅延后非标题资源的预载入，
            # 地图/角色仍由真实 G.image 按需载入，所有剧情和引擎保持原代码。
            source = (GAME / 'main.js').read_text(encoding='utf-8')
            source = source.replace('const srcs = [...collectImages(G.D, new Set())];',
                                    'const srcs = [G.D.bg.title.image];')
            source = source.replace('if (window.SCENE_MAP_ASSETS) srcs.push(...Object.values(window.SCENE_MAP_ASSETS));', '')
            data = source.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/javascript; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def log_message(self, *args):
        pass


class LocalServer(http.server.ThreadingHTTPServer):
    request_queue_size = 128

    def handle_error(self, request, client_address):
        # Chrome 关页会中止仍在传输的预载入文件。
        pass


class AdReviveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(GAME))
        cls.server = LocalServer(('127.0.0.1', 0), handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = 'http://127.0.0.1:%d/index.html' % cls.server.server_port
        cls.pw = sync_playwright().start()
        candidates = [os.environ.get('GT_CHROME', ''),
                      r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                      r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                      cls.pw.chromium.executable_path]
        executable = next((p for p in candidates if p and Path(p).is_file()), None)
        if not executable:
            raise RuntimeError('找不到系统 Chrome/Chromium，请设置 GT_CHROME')
        print('Browser:', executable, flush=True)
        cls.browser = cls.pw.chromium.launch(executable_path=executable, headless=True,
                                            args=['--autoplay-policy=no-user-gesture-required', '--no-proxy-server'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 960, 'height': 540})
        self.addCleanup(self.context.close)
        self.context.add_init_script(INIT)
        self.page = self.context.new_page()
        self.errors = []
        self.failed_requests = []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.on('requestfailed', lambda request: self.failed_requests.append(request.url + ': ' + str(request.failure)))
        self.page.goto(self.url, wait_until='domcontentloaded', timeout=60000)
        try:
            self.wait("window.G && G.scene && G.scene.name === 'title'", timeout=60000)
        except Exception:
            print('Boot diagnostic:', self.page.evaluate("""() => ({
              loading:document.getElementById('loading') && document.getElementById('loading').textContent,
              scene:window.G && G.scene && G.scene.name,
              images:window.G && Object.keys(G.images).length,
              ready:window.G && Object.keys(G.images).filter(function(k){return G.ready(G.images[k]);}).length
            })"""), 'errors:', self.errors, 'requests:', self.failed_requests[:8], flush=True)
            raise
        self.page.evaluate(r"""() => {
          G.S.video = async function () {}; // 过场媒体不是本测试对象。
          window._fights = []; window._runners = [];
          ['fight', 'runner'].forEach(function (key) {
            const original = G.S[key];
            G.S[key] = async function (spec) {
              const record = {spec: spec, done: false};
              window[key === 'fight' ? '_fights' : '_runners'].push(record);
              await original.call(this, spec); record.done = true;
            };
          });
        }""")

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [], '页面 JS 错误')

    def wait(self, expression, timeout=15000):
        self.page.wait_for_function('() => (' + expression + ')', timeout=timeout)

    def drive_until(self, expression, timeout=25000):
        deadline = time.monotonic() + timeout / 1000
        while time.monotonic() < deadline:
            if self.page.evaluate('() => !!(' + expression + ')'):
                return
            self.page.evaluate(DRIVE)
            self.page.wait_for_timeout(40)
        self.fail('剧情推进超时: ' + expression + ' ' + str(self.page.evaluate(
            '() => ({stage:G.world.stage && G.world.stage.id,busy:G.S.busy,menu:G.ui.menu && G.ui.menu.title})')))

    def chapter(self, index, target):
        self.page.evaluate('(index) => { window._normalSpeed = false; G.goTitle(); G.playFrom(index); }', index)
        self.drive_until(target)
        self.page.evaluate('window._normalSpeed = true')

    def battle(self):
        self.chapter(0, "G.world.stage && G.world.stage.id === 'war_pro' && G.world.free && !G.S.busy")
        self.page.evaluate('() => { G.world.player.x = 488; }')
        self.drive_until('G.world.combat && G.world.enemies().length > 0')

    def die(self):
        self.page.evaluate('() => { G.world.player.hp = 0; G.world.ko(G.world.player, {facing:1}); }')
        self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title)")

    def choose(self, index):
        self.page.evaluate('(index) => { window._chosenMenu = G.ui.menu; G.ui.menu.idx = index; }', index)
        self.page.keyboard.press('Enter')
        self.wait('G.ui.menu !== window._chosenMenu')

    def test_01_battle_reward_preserves_enemies_and_finishes(self):
        self.battle()
        self.page.evaluate("""() => {
          window._enemy = G.world.enemies()[0]; _enemy.hp -= 7;
          window._enemyHp = _enemy.hp;
        }""")
        for mode in ('ok', 'closed_ok'):
            # 手动交付回调，让冻结断言不受测试机调度和 Playwright 往返耗时影响。
            self.page.evaluate("window._adMode = 'hold'")
            self.die()
            self.assertEqual(self.page.evaluate('G.ui.menu.options'), ['看广告复活', '本章从头开始', '回到标题'])
            self.assertEqual(self.page.evaluate('G.ui.menu.note'), '不看广告就从本章开头重新开始')
            self.page.evaluate('window._fightT = G.world.fightT')
            self.choose(0)
            self.wait('!!G.adWaiting')
            frozen = self.page.evaluate('({t:G.world.fightT,time:G.time,x:G.world.player.x,hp:_enemy.hp})')
            self.page.wait_for_timeout(180)
            self.assertEqual(self.page.evaluate('({t:G.world.fightT,time:G.time,x:G.world.player.x,hp:_enemy.hp})'), frozen)
            self.assertTrue(self.page.evaluate('G.audio.el === null || G.audio.el.paused'))
            self.page.evaluate('G.audio.sfx("thud")')  # 页面冻结时的意外音效也应静音。
            self.assertTrue(self.page.evaluate('Object.keys(G.audio.pools).every(function(k){return G.audio.pools[k].every(function(el){return el.paused;});})'))
            if mode == 'closed_ok':
                self.assertTrue(self.page.evaluate('() => { _adCb({code:0,data:{status:1}}); return !!G.adWaiting; }'))
            self.page.evaluate('() => { _adCb({code:0,data:{status:4}}); _adCb({code:0,data:{status:4}}); _adCb({code:0,data:{status:1}}); }')
            self.wait('!G.adWaiting && !G.ui.menu && G.world.player.hp === G.world.player.maxHp')
            self.assertTrue(self.page.evaluate('_enemy.hp === _enemyHp && !_enemy.remove && G.world.player.invuln > 1'))
        self.assertEqual(self.page.evaluate('_showCalls'), 2)
        self.drive_finish_fight()

    def drive_finish_fight(self):
        # 用实际 KO 逻辑结束所有波次，观察原 fight Promise 返回。
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if self.page.evaluate('_fights[0].done'):
                return
            self.page.evaluate("""() => {
              G.world.enemies().forEach(function(e) { e.hp = 0; G.world.ko(e, {facing:1}); });
            }""")
            self.page.evaluate(DRIVE)
            self.page.wait_for_timeout(60)
        self.fail('复活后战斗未结束')

    def test_02_all_failures_return_to_same_menu(self):
        self.battle()
        self.die()
        self.page.evaluate('window._stage = G.world.stage; window._enemy = G.world.enemies()[0]; window._enemyHp = _enemy.hp')
        for mode, text in [('closed', '看完广告才能复活'), ('skip', '看完广告才能复活'),
                           ('fail', '广告暂时看不了，稍后再试'), ('unsupported', '广告暂时看不了，稍后再试')]:
            with self.subTest(mode=mode):
                self.page.evaluate('(mode) => { window._adMode = mode; }', mode)
                self.choose(0)
                self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title) && !G.adWaiting", timeout=6500)
                self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
                self.assertTrue(self.page.evaluate('G.world.stage === _stage && _enemy.hp === _enemyHp && !_enemy.remove'))
                self.assertIn(text, self.page.evaluate('JSON.stringify({note:G.ui.menu.note,hints:G.ui.hints})'))
                self.page.evaluate('() => { if (window._adCb) _adCb({code:0,data:{status:4}}); }')
                self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
        self.assertEqual(self.page.evaluate('_showCalls'), 3)
        self.choose(2)
        self.wait("G.scene.name === 'title'")

    def test_03_chapter_restart_cleans_old_state(self):
        self.battle()
        self.die()
        self.page.evaluate("""() => {
          window._oldRun = G.runId; window._oldStage = G.world.stage;
          window._oldScriptDone = _fights[0]; window._badTimer = false;
          G.timers.push({t:0.3,res:function(){window._badTimer = true;}});
          G.world.ticks.push(function(){ window._badTimer = true; return false; });
          G.ui.timer = {until:999,label:'old'}; G.ui.boss = G.world.enemies()[0];
          G.input.down.right = true;
          window._normalSpeed = false; // 每帧六次逻辑更新，稳定覆盖菜单确认后的 Promise 空隙。
        }""")
        self.choose(1)
        self.page.evaluate('window._normalSpeed = true')
        self.wait('G.runId > _oldRun && !!G.ui.chapter')
        clean = self.page.evaluate("""() => ({
          hud:!G.ui.hud,boss:!G.ui.boss,timer:!G.ui.timer,
          ticks:G.world.ticks.length===0,shots:G.world.shots.length===0,runner:!G.world.runner,
          input:Object.keys(G.input.down).every(function(k){return !G.input.down[k];}),
          oldTimer:!_badTimer,oldScript:!_oldScriptDone.done,
          ad:!G.adWaiting,pending:!G.revivePending
        })""")
        # keyup 可以在重启后写入 ok:false；应检查没有按住的键，而不是空对象。
        self.assertEqual(clean, dict.fromkeys(clean, True))
        self.drive_until("G.world.stage && G.world.stage.id === 'war_pro' && G.world.free && !G.S.busy")
        self.assertTrue(self.page.evaluate('G.lastChapter === 0 && G.world.stage !== _oldStage && G.world.player.x === 92 && !_badTimer && !_oldScriptDone.done'))

    def test_04_non_233_legacy_retry(self):
        self.page.evaluate('delete window.__GT_233')
        self.battle()
        self.die()
        self.assertEqual(self.page.evaluate('G.ui.menu.options'), ['再来一次', '回到标题'])
        self.choose(0)
        self.wait('!G.ui.menu && G.world.combat && G.world.player.hp > 0')
        self.assertEqual(self.page.evaluate('_showCalls'), 0)

    def test_05_ad_free_never_calls_sdk(self):
        self.page.evaluate('window.__ArkSupport = {adFree:function(){return true;}}')
        self.battle()
        self.die()
        self.assertEqual(self.page.evaluate('G.ui.menu.options[0]'), '复活（已免广告）')
        self.assertFalse(self.page.evaluate('!!G.ui.menu.note'))
        self.choose(0)
        self.wait('!G.ui.menu && G.world.player.hp === G.world.player.maxHp')
        self.assertEqual(self.page.evaluate('[_supportCalls,_showCalls]'), [0, 0])

    def test_06_runner_resumes_same_camera_obstacles_tick(self):
        self.chapter(3, '!!G.world.runner')
        self.page.evaluate('window._obs = G.world.runner.obs; _obs[0].done = true; window._props = G.world.stage.props.slice()')
        for mode in ('closed', 'ok', 'closed_ok'):
            self.page.evaluate('(mode) => { window._adMode = mode === "closed" ? mode : "hold"; }', mode)
            self.die()
            snapshot = self.page.evaluate('({x:G.world.stage.camX,target:G.world.stage.camTarget,obs:G.world.runner.obs.map(function(o){return o.done;})})')
            self.choose(0)
            self.wait('!!G.adWaiting')
            self.page.wait_for_timeout(160)
            self.assertEqual(self.page.evaluate('({x:G.world.stage.camX,target:G.world.stage.camTarget,obs:G.world.runner.obs.map(function(o){return o.done;})})'), snapshot)
            if mode == 'closed':
                self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title)", timeout=6500)
                self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
            else:
                if mode == 'closed_ok':
                    self.page.evaluate('_adCb({code:0,data:{status:1}})')
                self.page.evaluate('_adCb({code:0,data:{status:4}})')
                self.wait('!G.ui.menu && !G.adWaiting && G.world.player.hp > 0')
                self.assertTrue(self.page.evaluate('G.world.runner.obs === _obs && _obs[0].done && G.world.ticks.length > 0 && _props.every(function(p){return G.world.stage.props.indexOf(p)>=0;})'))
        self.assertEqual(self.page.evaluate('_showCalls'), 3)
        self.page.evaluate('G.world.runner.obs.forEach(function(o){o.done = true;})')
        self.wait('_runners[0].done')

    def test_07_runner_legacy_menu(self):
        self.page.evaluate('delete window.__GT_233')
        self.chapter(3, '!!G.world.runner')
        self.die()
        self.assertEqual(self.page.evaluate('G.ui.menu.options'), ['再来一次', '回到标题'])

    def test_08_chapter11_practice_stays_free(self):
        self.chapter(11, "G.world.stage && G.world.stage.id === 'yard_ch11' && G.world.free && !G.S.busy")
        self.page.evaluate("""() => {
          const a = G.world.stage.actors.find(function(a){return a.cid === 'takasugi_kid';});
          if (!a || !a.talk) throw Error('找不到练习战互动');
          G.S.run(function(S){return a.talk(S,a);});
        }""")
        self.drive_until('G.world.combat')
        self.assertTrue(self.page.evaluate('_fights[0].spec.practice === true'))
        self.die()
        self.assertEqual(self.page.evaluate('G.ui.menu.options'), ['再来一次', '回到标题'])
        self.choose(0)
        self.wait('G.world.combat && !G.ui.menu && G.world.player.hp > 0')
        self.assertEqual(self.page.evaluate('_showCalls'), 0)

    def test_09_stale_reward_and_busy_cannot_touch_new_run(self):
        self.battle()
        self.page.evaluate("window._adMode = 'hold'")
        self.die()
        self.choose(0)
        self.wait('_showCalls === 1')
        self.assertEqual(self.page.evaluate("() => G.ads.watch('duplicate')"), {'success': False, 'technical': True, 'reason': 'busy'})
        self.page.keyboard.press('Enter')
        self.page.keyboard.press('Escape')
        self.assertEqual(self.page.evaluate('_showCalls'), 1)
        self.page.evaluate('G.goTitle()')
        self.wait('!G.adWaiting')
        self.page.evaluate('_adCb({code:0,data:{status:4}})')
        self.page.wait_for_timeout(100)
        self.assertTrue(self.page.evaluate("G.scene.name === 'title' && !G.world.player && !G.ui.menu && !_fights[0].done"))

    def test_10_adapter_mock_gating_and_platform_override(self):
        # 单独隔离 adapter：确保线上即使带 debug / adMock 也真正检查 SDK。
        source = (GAME / 'engine' / 'ads.js').read_text(encoding='utf-8')
        for url, mocked in [('https://example.org/?adMock=ok&debug=1', False),
                            ('http://localhost/?adMock=ok', True),
                            ('http://127.0.0.1/?adMock=ok', True), ('file:///test.html?adMock=ok', True)]:
            result = self.page.evaluate("""async (args) => {
              const win = {G:{},__GT_233:true};
              const loc = new URL(args[0]);
              new Function('window','location',args[1])(win,loc);
              return win.G.ads.watch('mock');
            }""", [url, source])
            self.assertEqual(result['success'], mocked)
        self.assertTrue(self.page.evaluate("""(source) => {
          const original = {}, win = {G:{ads:original}};
          new Function('window','location',source)(win,new URL('https://example.org'));
          return win.G.ads === original;
        }""", source))

    def test_11_events_timer_waves_allies_and_vip_survive_revive(self):
        self.battle()
        self.page.evaluate("""() => {
          // 真实章节地图上的定向夹具：不改剧情源文件，覆盖普通序章战没有的事件/倒计时/护送组合。
          const W = G.world, S = G.S, st = W.stage, p = W.player;
          const cid = W.enemies()[0].cid;
          G.runId++; G.timers = []; G.waiters = []; W.ticks = []; W.shots = [];
          st.actors = st.actors.filter(function(a){return a.team !== 'enemy';});
          W.combat = false; W.free = false; G.ui.reset(); S.busy = false;
          window._ally = S.spawn('katsura', p.x - 20, p.y, {id:'test_ally'});
          window._vip = S.spawn('katsura', p.x - 40, p.y, {id:'test_vip'});
          window._events = 0; window._waves = []; window._fixtureDone = false;
          S.fight({arena:[400,800],music:null,allies:['test_ally'],vip:'test_vip',
            timer:{label:'test',until:100},
            events:[{when:function(t){return t > 0.1;},run:async function(){window._events++;}}],
            waves:[[{cid:cid,hp:50}],[{cid:cid,hp:60}]],
            onWave:async function(s,wi){window._waves.push(wi);}
          }).then(function(){window._fixtureDone = true;});
        }""")
        self.wait('G.world.combat && _events === 1')
        self.page.evaluate("""() => {
          window._enemy = G.world.enemies()[0]; _enemy.hp = 31;
          _ally.hp = 0; _ally.state = 'down'; _ally.dead = true; _ally.cool = 10;
          _vip.hp = 0; _vip.state = 'down';
        }""")
        self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title)")
        self.page.evaluate('window._timer = G.ui.timer; window._fightT = G.world.fightT')
        self.page.evaluate("G.world.shoot(_enemy,{kind:'bullet',speed:200,dmg:5})")
        self.page.evaluate("window._adMode = 'hold'")
        self.choose(0)
        self.wait('G.adWaiting !== null && !!G.adWaiting')
        self.page.wait_for_timeout(100)
        self.assertTrue(self.page.evaluate('G.world.fightT === _fightT && G.ui.timer === _timer && _events === 1 && _waves.length === 1'))
        self.page.evaluate('_adCb({code:0,data:{status:4}})')
        self.wait('!G.adWaiting && !G.ui.menu && G.world.player.hp > 0')
        self.assertTrue(self.page.evaluate('''_enemy.hp === 31 && _ally.hp === _ally.maxHp &&
          !_ally.dead && _ally.state !== 'down' && _vip.hp === _vip.maxHp && _vip.state !== 'down' &&
          G.ui.timer === _timer && _events === 1 && _waves.length === 1'''))
        self.assertEqual(self.page.evaluate('G.world.shots.length'), 0)
        for unused in range(100):
            if self.page.evaluate('_fixtureDone'):
                break
            self.page.evaluate("G.world.enemies().forEach(function(e){e.hp=0;G.world.ko(e,{facing:1});})")
            self.page.wait_for_timeout(50)
        self.assertTrue(self.page.evaluate('_fixtureDone && _events === 1 && _waves.join() === "0,1"'))

    def test_12_adapter_deadlines_and_strict_flags(self):
        source = (GAME / 'engine' / 'ads.js').read_text(encoding='utf-8')
        result = self.page.evaluate("""async (source) => {
          const win = {G:{},__GT_233:1,MetaH5Ad:{
            isAdSupport:function(type,cb){cb({code:0,data:1});},showAd:function(){}}};
          const deadlines = [];
          const schedule = function(fn,ms){deadlines.push(ms);return setTimeout(fn, ms === 120000 ? 30 : ms);};
          new Function('window','location','setTimeout',source)(win,new URL('https://example.org'),schedule);
          const strict = !win.G.ads.enabled();
          win.__GT_233 = true;
          win.__ArkSupport = {adFree:function(){return 1;}};
          const hook = !win.G.ads.adFree();
          const outcome = await win.G.ads.watch('timeout');
          return {strict:strict,hook:hook,result:outcome,deadlines:deadlines};
        }""", source)
        self.assertTrue(result['strict'] and result['hook'])
        self.assertEqual(result['result'], {'success': False, 'technical': True, 'reason': 'timeout'})
        self.assertIn(120000, result['deadlines'])

    def test_13_keyboard_touch_stairs_rooms_and_furniture(self):
        self.page.goto(self.url + '?touch=1', wait_until='domcontentloaded')
        self.wait("window.G && G.scene && G.scene.name === 'title'")
        self.page.evaluate('G.S.video = async function() {}')
        self.chapter(1, "G.world.stage && G.world.stage.id === 'office_ch1' && G.world.free && !G.S.busy")
        self.page.evaluate("() => G.S.setStage('street_ch1',{x:380,y:166,fade:false})")
        x0 = self.page.evaluate('G.world.player.x')
        self.page.keyboard.down('ArrowRight')
        self.page.wait_for_timeout(200)
        self.page.keyboard.up('ArrowRight')
        self.assertGreater(self.page.evaluate('G.world.player.x'), x0)
        # 连续走上/走下楼梯，楼层投影不能写进跳跃高度 z。
        result = self.page.evaluate("""() => {
          const W = G.world, p = W.player;
          p.x = 385; p.y = 164;
          G.spatial.move(W,p,51,-80); const upper = [p.x,p.y,p.z];
          G.spatial.move(W,p,-51,80); return {upper:upper,lower:[p.x,p.y,p.z]};
        }""")
        self.assertLess(result['upper'][1], 95)
        self.assertGreater(result['lower'][1], 150)
        self.assertEqual([result['upper'][2], result['lower'][2]], [0, 0])
        self.page.evaluate('() => {G.world.player.x=419;G.world.player.y=77;}')
        self.page.keyboard.down('ArrowUp')
        self.wait('!!G.world.stage.spatial.room')
        self.page.keyboard.up('ArrowUp')
        self.assertEqual(self.page.evaluate('G.world.stage.spatial.room.name'), '万事屋')
        self.assertTrue(self.page.evaluate("""() => {
          const W=G.world,p=W.player; p.x=130;p.y=159;
          G.spatial.move(W,p,100,0);
          return p.x<=148 && G.spatial.props(W.stage).length>0;
        }"""))
        self.page.evaluate('() => G.preload([G.spatial.props(G.world.stage)[1].image])')
        self.assertEqual(self.page.evaluate("""() => {
          const W=G.world,p=W.player,g=G.g;
          const sofa=G.image(G.spatial.props(W.stage)[1].image), order=[];
          const drawImage=g.drawImage, drawPlayer=p.draw, y=p.y;
          try {
            g.drawImage=function(){if(arguments[0]===sofa)order.push('sofa');return drawImage.apply(this,arguments);};
            p.draw=function(){order.push('player');};
            p.y=150;W.drawScene(g);const behind=order.slice();order.length=0;
            p.y=180;W.drawScene(g);return [behind.join(),order.join()];
          } finally {g.drawImage=drawImage;p.draw=drawPlayer;p.y=y;}
        }"""), ['player,sofa', 'sofa,player'])
        self.page.wait_for_timeout(500)
        self.page.evaluate('() => {G.world.player.x=339;G.world.player.y=207;}')
        self.page.keyboard.down('ArrowDown')
        self.wait('!G.world.stage.spatial.room')
        self.page.keyboard.up('ArrowDown')
        self.assertLess(self.page.evaluate('G.world.player.y'), 100)
        # 实际触摸事件经过 touch.js 的方向盘处理器进入游戏输入。
        self.page.evaluate('() => {G.world.player.x=200;G.world.player.y=185;}')
        self.wait("G.touch.ctx === 'explore'")
        rect = self.page.locator('#tc-pad').bounding_box()
        x, y = rect['x'] + rect['width'] * .85, rect['y'] + rect['height'] * .5
        cdp = self.context.new_cdp_session(self.page)
        cdp.send('Emulation.setTouchEmulationEnabled', {'enabled': True, 'maxTouchPoints': 5})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y, 'id': 1}]})
        self.page.wait_for_timeout(250)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        self.assertGreater(self.page.evaluate('G.world.player.x'), 200)
        self.assertFalse(self.page.evaluate('G.input.isDown("right")'))

    def test_14_runner_death_at_finish_still_requires_reward(self):
        self.chapter(3, '!!G.world.runner')
        self.page.evaluate("""() => {
          const W=G.world;
          W.stage.camX=_runners[0].spec.endX;W.stage.camTarget=W.stage.camX;
          W.player.hp=0;
        }""")
        self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title)")
        self.assertEqual(self.page.evaluate('G.ui.menu.options[0]'), '看广告复活')
        self.assertFalse(self.page.evaluate('_runners[0].done'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
