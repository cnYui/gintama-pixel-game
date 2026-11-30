"""爱奇艺成品包回归：只服务解包文件，以假原生回调覆盖真实阵亡流程。

运行：python 游戏/tools/test_iqiyi_ad_pkg.py --package <成品.zip> --screenshot <阵亡菜单.png>
复用原回归的剧情推进工具；不替换成品代码，不下载浏览器，不请求外部服务。
"""
import argparse
import functools
import http.server
import os
from pathlib import Path
import tempfile
import threading
import unittest
import zipfile

from playwright.sync_api import sync_playwright
import test_ad_revive as regression


INIT = r"""
window._adMode = 1001; window._showCalls = 0;
window.__$$$_qy_native_bridge_ = {};
window.iqiyi = {nativeCallback: function (domain, action, args, cb) {
  if (domain === 'Device') { cb({}); return 1; }
  if (domain !== 'Ad' || action !== 'showRewardAdByH5Game' || Object.keys(args).length)
    throw Error('原生广告调用参数不符');
  window._showCalls++;
  window._nativeReply = cb;
  if (window._adMode === 'throw') throw Error('原生桥异常');
  if (window._adMode === 'null') return null;
  if (window._adMode !== 'hold') setTimeout(function () { cb({code: window._adMode}); }, 80);
  return 1;
}};
// 只缩短专门的超时用例；其他回调等待和成品定时器照常执行。
const nativeTimeout = window.setTimeout.bind(window);
window.setTimeout = function (cb, ms) {
  return nativeTimeout(cb, window._shortDeadline && ms === 120000 ? 100 : ms);
};
const nativeRaf = window.requestAnimationFrame.bind(window);
let virtualNow = performance.now();
window.requestAnimationFrame = function (cb) {
  return nativeRaf(function () { virtualNow += window._normalSpeed ? 16.667 : 100; cb(virtualNow); });
};
"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):
        pass


class IqiyiPackageTest(unittest.TestCase):
    wait = regression.AdReviveTest.wait
    drive_until = regression.AdReviveTest.drive_until
    chapter = regression.AdReviveTest.chapter
    battle = regression.AdReviveTest.battle
    die = regression.AdReviveTest.die
    choose = regression.AdReviveTest.choose
    drive_finish_fight = regression.AdReviveTest.drive_finish_fight

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory(prefix='gt-iqiyi-ad-')
        with zipfile.ZipFile(OPTIONS.package) as package:
            assert sum(f.file_size for f in package.infolist()) < 20_000_000
            package.extractall(cls.folder.name)
        cls.server = regression.LocalServer(('127.0.0.1', 0),
            functools.partial(QuietHandler, directory=cls.folder.name))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = 'http://127.0.0.1:%d/index.html' % cls.server.server_port
        cls.pw = sync_playwright().start()
        candidates = [os.environ.get('GT_CHROME', ''),
                      r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                      r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                      cls.pw.chromium.executable_path]
        executable = next((p for p in candidates if p and Path(p).is_file()), None)
        if not executable:
            raise RuntimeError('找不到已安装的 Chrome/Chromium，请设置 GT_CHROME')
        print('浏览器：', executable, flush=True)
        cls.browser = cls.pw.chromium.launch(executable_path=executable, headless=True,
            args=['--autoplay-policy=no-user-gesture-required', '--no-proxy-server'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.folder.cleanup()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 960, 'height': 540})
        self.addCleanup(self.context.close)
        self.context.add_init_script(INIT)
        # JSSDK 和其他外网请求全部拦截，只有本机 HTTP 资源可以访问。
        self.context.route('**/*', lambda route: route.continue_()
            if route.request.url.startswith(self.url.rsplit('/', 1)[0] + '/') else route.abort())
        self.page = self.context.new_page()
        self.errors, self.missing = [], []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.on('response', lambda response: self.missing.append(response.url)
            if response.status >= 400 and response.url.startswith('http://127.0.0.1:') else None)
        self.page.goto(self.url, wait_until='domcontentloaded', timeout=60000)
        self.wait("window.G && G.scene && G.scene.name === 'title'", timeout=60000)
        self.assertTrue(self.page.evaluate('G.ads.enabled() && window.__GT_IQIYI === true'))
        self.page.evaluate(r"""() => {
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
        self.assertEqual(self.errors, [], '页面 JS 错误')
        self.assertEqual(self.missing, [], '包内资源请求失败')

    def start(self, kind):
        # 广告矩阵跳过过场视频；独立冒烟用例会实际播放包内开场视频。
        self.page.evaluate('G.S.video = async function () {}')
        if kind == 'battle':
            self.battle()
            self.page.evaluate('window._enemy = G.world.enemies()[0]; _enemy.hp -= 7; window._enemyHp = _enemy.hp')
        else:
            self.chapter(3, '!!G.world.runner')
            self.page.evaluate('window._obs = G.world.runner.obs; _obs[0].done = true')

    def exercise(self, kind):
        self.start(kind)
        self.page.evaluate('window._stage = G.world.stage')
        for mode in (1001, 1002, 1003, 'exception', 'no_bridge', 'throw', 'null', 'sdk_missing', 'no_sdk', 'timeout'):
            with self.subTest(mode=mode):
                self.page.evaluate('(mode) => { window._adMode = mode; }', mode)
                self.die()
                self.assertEqual(self.page.evaluate('G.ui.menu.options'), ['看广告复活', '本章从头开始', '回到标题'])
                if mode == 1001 and kind == 'battle' and OPTIONS.screenshot:
                    destination = Path(OPTIONS.screenshot)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    self.page.screenshot(path=str(destination))
                self.page.evaluate("""(mode) => {
                  window._savedAd = window.IqRewardAd; window._savedIq = window.iqiyi;
                  if (mode === 'no_bridge') delete window.__$$$_qy_native_bridge_;
                  if (mode === 'sdk_missing') delete window.IqRewardAd;
                  if (mode === 'no_sdk') { delete window.iqiyi; delete window.__$$$_qy_native_bridge_; }
                  if (mode === 'timeout') { window._shortDeadline = true; window._adMode = 'hold'; }
                  window._fightTime = G.world.fightT;
                }""", mode)
                self.choose(0)
                if mode == 1002:
                    self.wait("G.ui.menu && /倒下/.test(G.ui.menu.title) && !G.adWaiting", timeout=6500)
                    self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
                    self.assertIn('看完广告才能复活', self.page.evaluate('JSON.stringify(G.ui.hints)'))
                    self.assertTrue(self.page.evaluate('G.world.stage === _stage'))
                    # 未看完之后再次观看成功，仍从原战斗或原跑酷继续。
                    self.page.evaluate('window._adMode = 1001')
                    self.choose(0)
                self.wait('!G.adWaiting && !G.ui.menu && G.world.player.hp > 0')
                self.assertTrue(self.page.evaluate('G.world.stage === _stage'))
                if mode not in (1001, 1002):
                    self.assertIn('广告暂时无法播放，本次免费复活', self.page.evaluate('JSON.stringify(G.ui.hints)'))
                self.page.evaluate("""() => {
                  window.IqRewardAd = window._savedAd; window.iqiyi = window._savedIq;
                  window.__$$$_qy_native_bridge_ = {}; window._shortDeadline = false;
                }""")
                if kind == 'battle':
                    self.assertTrue(self.page.evaluate('G.world.combat && !_enemy.remove && _enemy.hp === _enemyHp'))
                    self.wait('G.world.fightT > _fightTime')
                else:
                    self.assertTrue(self.page.evaluate('G.world.runner.obs === _obs && _obs[0].done && G.world.ticks.length > 0'))
        if kind == 'battle':
            self.drive_finish_fight()
        else:
            self.page.evaluate('G.world.runner.obs.forEach(function(o){o.done=true;})')
            self.wait('_runners[0].done')

    def test_01_battle_callbacks(self):
        self.exercise('battle')

    def test_02_runner_callbacks(self):
        self.exercise('runner')

    def test_03_battle_restart(self):
        self.restart('battle', 0)

    def test_04_runner_restart(self):
        self.restart('runner', 3)

    def restart(self, kind, chapter):
        self.start(kind)
        self.die()
        self.page.evaluate('window._oldRun=G.runId; window._oldStage=G.world.stage; window._normalSpeed=false')
        self.choose(1)
        self.wait('G.runId > _oldRun && !!G.ui.chapter')
        self.assertTrue(self.page.evaluate('(index) => G.lastChapter===index && !G.world.runner && !G.adWaiting && !G.revivePending', chapter))
        if kind == 'battle':
            self.drive_until("G.world.stage && G.world.stage.id === 'war_pro' && G.world.free && !G.S.busy")
            self.assertTrue(self.page.evaluate('G.world.stage !== _oldStage && G.world.player.x === 92'))
        else:
            self.drive_until('!!G.world.runner')
            self.assertTrue(self.page.evaluate('G.world.stage !== _oldStage && G.world.runner.obs !== _obs && !_runners[0].done'))
        self.assertEqual(self.page.evaluate('_showCalls'), 0)

    def test_05_busy_cancel_and_stale_reward(self):
        self.start('battle')
        self.die()
        # 适配层自身仍在播放：引擎新请求会收到内部 busy，不能免费复活。
        self.page.evaluate("window._adMode='hold'; IqRewardAd.showAd(1,function(){})")
        self.choose(0)
        self.wait('G.ui.menu && !G.adWaiting')
        self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
        self.page.evaluate('_nativeReply({code:1001})')
        self.choose(0)
        self.wait('!!G.adWaiting && _showCalls === 2')
        self.assertEqual(self.page.evaluate("() => G.ads.watch('duplicate')"),
                         {'success': False, 'technical': True, 'reason': 'busy'})
        self.page.evaluate('G.ads.cancel()')
        self.wait('G.ui.menu && !G.adWaiting')
        self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
        self.page.evaluate('_nativeReply({code:1001})')
        self.assertEqual(self.page.evaluate('G.world.player.hp'), 0)
        self.choose(0)
        self.wait('!!G.adWaiting && _showCalls === 3')
        self.page.evaluate('G.goTitle(); _nativeReply({code:1001})')
        self.wait("G.scene.name === 'title' && !G.adWaiting")
        self.assertTrue(self.page.evaluate('!G.world.player && !G.ui.menu && !_fights[0].done'))

    def test_06_opening_title_and_first_chapter_smoke(self):
        # 从玩家键盘入口启动，并确实让开场 MP4 加载、播放，再跳过剩余视频推进剧情。
        self.page.evaluate("""() => {
          const create = document.createElement.bind(document);
          document.createElement = function (tag, options) {
            const element = create(tag, options);
            if (tag === 'video') window._openingVideo = element;
            return element;
          };
        }""")
        self.page.keyboard.press('Enter')
        self.wait("G.scene.name === 'video' && window._openingVideo && _openingVideo.currentTime > 0 && G.scene.t > 0.6", timeout=15000)
        self.assertTrue(self.page.evaluate('_openingVideo.currentSrc.endsWith(".mp4") && _openingVideo.readyState >= 2 && !_openingVideo.error'))
        self.page.keyboard.press('Enter')
        self.drive_until("G.world.stage && G.world.stage.id === 'war_pro' && G.world.free && !G.S.busy")
        self.page.evaluate('G.S.video = async function () {}')
        self.chapter(1, "G.world.stage && G.world.stage.id === 'office_ch1' && G.world.free && !G.S.busy")
        self.assertEqual(self.page.evaluate('G.lastChapter'), 1)
        print('成品开场视频、标题、序章和第一章冒烟通过', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', required=True)
    parser.add_argument('--screenshot')
    OPTIONS, remaining = parser.parse_known_args()
    unittest.main(argv=[__file__] + remaining, verbosity=2)
