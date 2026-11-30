// 爱奇艺激励广告转接层（普通脚本，ES2017；只给接广告的爱奇艺包带上，要放在作品脚本前面）。
//
// 四个作品的广告流程（薄命司看广告得指点、旅馆 / 天堂岛看广告得提示、JoJo 看广告放水 / 复活）是照 233 乐园 MetaH5Ad 的接口写的，
// 在 233 上线验证过。爱奇艺包打包时把作品代码里的 MetaH5Ad 统一改名成 IqRewardAd，由这里提供同样的两个方法：
//   isAdSupport(type, cb)  → cb({ code: 0, data: 1 })  能放激励广告；cb({ code: 0, data: 0 }) 不能
//   showAd(type, cb)       → cb({ code: 0, data: { status: 4 } })    激励成功（爱奇艺 1001）
//                            cb({ code: 0, data: { status: 1 } })    拉起广告成功但激励失败（1002，中途退出）→ 按“没看完”处理
//                            cb({ code: -1, data: { status: -1 } })  广告加载失败（1003）、未分类异常、调不到原生、正忙
// 每次 showAd 只回调一次。作品自己的封装还有 120 秒超时，这里另留一道 130 秒的保险，免得一次没回调就永远“正忙”。
//
// 底下是开发手册「展示激励广告」：iqiyi.nativeCallback('Ad', 'showRewardAdByH5Game', {}, callback)
//   - 第二个参数固定传空对象；结果只看 callback 的第一个参数 data：data.code 1001 / 1002 / 1003 / 'exception'
//   - 有未完成的激励广告请求时不要重复调用
// 不在爱奇艺 App 里（PC 预览、普通浏览器）没有原生桥：JSSDK 的 nativeCallback 照样能调，但永远不回调。
// 所以先看原生桥在不在（JSSDK 自己发消息用的就是它：iOS 的 webkit.messageHandlers.__$$$_qy_native_bridge_，
// Android 的 window.__$$$_qy_native_bridge_），不在就报“不能放广告”，各作品按自己的规矩处理（白给 / 提示稍后再试）。
// 原生桥是 App 在页面一开始就注入的；JSSDK 是 async 加载的：JSSDK 还没到就最多等 2.5 秒，JSSDK 到了却没有桥就是不在 App 里，马上回“不能”。
(function () {
  'use strict';
  if (window.IqRewardAd) return;
  window.__IQ_ADS = true;            // 旅馆 / 天堂岛读它显示“提示”按钮（原来的 233 开关改名而来）

  var REWARD_VIDEO = 1;
  var WAIT_SDK_MS = 2500;
  var GUARD_MS = 130000;
  var pending = false;

  function log(event, detail) {
    try { console.log('[IqRewardAd] ' + event, detail === undefined ? '' : detail); } catch (e) { /* 忽略 */ }
  }

  function hasBridge(w) {
    try {
      if (!w || !w.iqiyi || typeof w.iqiyi.nativeCallback !== 'function') return false;
      var mh = w.webkit && w.webkit.messageHandlers;
      return !!((mh && mh.__$$$_qy_native_bridge_) || w.__$$$_qy_native_bridge_);
    } catch (e) {
      return false;               // 跨域的上层窗口读不了，当作没有
    }
  }

  // JSSDK 被套在子窗口里时会把调用转给 window.top.iqiyi，所以上层窗口有桥也算
  function bridgeReady() {
    if (hasBridge(window)) return true;
    try { return window.top !== window && hasBridge(window.top); } catch (e) { return false; }
  }

  function sdkLoaded() {
    try { return !!(window.iqiyi && typeof window.iqiyi.nativeCallback === 'function'); } catch (e) { return false; }
  }

  function waitBridge(ms) {
    return new Promise(function (resolve) {
      var t0 = Date.now();
      (function poll() {
        if (bridgeReady()) { resolve(true); return; }
        if (sdkLoaded() || Date.now() - t0 >= ms) { resolve(false); return; }   // JSSDK 到了还没有桥：不在 App 里
        setTimeout(poll, 100);
      })();
    });
  }

  function isAdSupport(type, cb) {
    waitBridge(WAIT_SDK_MS).then(function (ok) {
      var yes = ok && Number(type) === REWARD_VIDEO;
      log('support', yes);
      try { cb({ code: 0, data: yes ? 1 : 0 }); } catch (e) { log('support_cb_error', String(e)); }
    });
  }

  function showAd(type, cb) {
    var answered = false;
    function reply(res) {
      if (answered) return;
      answered = true;
      log('result', res);
      try { cb(res); } catch (e) { log('show_cb_error', String(e)); }
    }
    function fail(message) { return { code: -1, data: { status: -1 }, message: message }; }

    if (Number(type) !== REWARD_VIDEO) { reply(fail('only reward video')); return; }
    if (pending) { reply(fail('busy')); return; }
    if (!bridgeReady()) { reply(fail('no native bridge')); return; }

    pending = true;
    var guard = setTimeout(function () { pending = false; reply(fail('timeout')); }, GUARD_MS);
    function settle(res) { clearTimeout(guard); pending = false; reply(res); }

    try {
      var id = window.iqiyi.nativeCallback('Ad', 'showRewardAdByH5Game', {}, function (data) {
        var code = data && data.code;
        var message = String((data && data.message) || '');
        if (Number(code) === 1001) settle({ code: 0, data: { status: 4 }, message: message });
        else if (Number(code) === 1002) settle({ code: 0, data: { status: 1 }, message: message });
        else settle(fail(message || String(code)));
      });
      if (id === null) settle(fail('nativeCallback returned null'));   // JSSDK 发不出去（toNative 出错）
    } catch (e) {
      settle(fail(String((e && e.message) || e)));
    }
  }

  window.IqRewardAd = { isAdSupport: isAdSupport, showAd: showAd };
})();
