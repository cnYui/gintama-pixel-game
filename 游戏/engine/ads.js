// 233 激励视频适配层；其他平台可先提供 G.ads，剧情只依赖这个接口。
'use strict';
(function () {
  const G = window.G;
  if (G.ads) return;
  let active = null;
  ['logBlue', 'logGreen', 'logRed', 'logYellow'].forEach(function (name) {
    if (typeof window[name] !== 'function') window[name] = function () {};
  });
  function unwrap(raw) {
    for (let i = 0; i < 6; i++) {
      if (typeof raw === 'string') {
        try { raw = JSON.parse(raw); } catch (e) { return {}; }
      }
      if (!raw || typeof raw !== 'object' || !Object.prototype.hasOwnProperty.call(raw, 'response')) return raw;
      raw = raw.response;
    }
    return {};
  }
  function number(v) { return v == null || v === '' || !isFinite(Number(v)) ? null : Number(v); }
  function mockMode() {
    // 调试开关也不能让公网模拟发奖。
    if (location.protocol !== 'file:' && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') return null;
    const match = /[?&]adMock=(ok|closed|fail|unsupported)(?:&|$)/.exec(location.search);
    return match ? match[1] : null;
  }
  G.ads = {
    enabled: function () { return window.__GT_233 === true; },
    adFree: function () {
      return !!(window.__ArkSupport && typeof window.__ArkSupport.adFree === 'function' && window.__ArkSupport.adFree() === true);
    },
    cancel: function () { if (active) active(); },
    watch: function (scene) {
      if (active) return Promise.resolve({ success: false, technical: true, reason: 'busy' });
      return new Promise(function (resolve) {
        let settled = false, closeTimer = null, supportTimer = null, mockTimer = null;
        const finish = function (success, reason, technical) {
          if (settled) return;
          settled = true;
          clearTimeout(timer); clearTimeout(closeTimer); clearTimeout(supportTimer); clearTimeout(mockTimer);
          active = null;
          resolve({ success: success, technical: technical, reason: reason });
        };
        const timer = setTimeout(function () { finish(false, 'timeout', true); }, 120000);
        active = function () { finish(false, 'cancelled', true); };
        const mock = mockMode();
        if (mock) {
          mockTimer = setTimeout(function () {
            finish(mock === 'ok', mock === 'ok' ? 'rewarded' : mock === 'fail' ? 'failed' : mock, mock === 'fail' || mock === 'unsupported');
          }, 50);
          return;
        }
        const sdk = window.MetaH5Ad;
        if (!sdk || typeof sdk.isAdSupport !== 'function' || typeof sdk.showAd !== 'function') {
          finish(false, 'sdk_missing', true); return;
        }
        let supportDone = false;
        supportTimer = setTimeout(function () { finish(false, 'unsupported', true); }, 3000);
        try {
          sdk.isAdSupport(1, function (raw) {
            if (settled || supportDone) return;
            supportDone = true; clearTimeout(supportTimer);
            const support = unwrap(raw) || {};
            if (number(support.code) !== 0 || number(unwrap(support.data)) !== 1) {
              finish(false, 'unsupported', true); return;
            }
            try {
              sdk.showAd(1, function (event) {
                if (settled) return;
                const r = unwrap(event) || {}, data = unwrap(r.data);
                const code = number(r.code != null ? r.code : r.errCode);
                const value = data && typeof data === 'object'
                  ? (data.status != null ? data.status : data.rewardStatus != null ? data.rewardStatus : data.state)
                  : (data != null ? data : r.status != null ? r.status : r.rewardStatus != null ? r.rewardStatus : r.state);
                const status = number(value);
                // 爱奇艺转接层也可能仍在等上一条原生请求，不能当作技术故障送复活。
                if (window.__GT_IQIYI === true && r.message === 'busy') { finish(false, 'busy', true); return; }
                if (code !== null && code !== 0) { finish(false, 'failed', true); return; }
                if (status === 4) { finish(true, 'rewarded', false); return; }
                if (status === 1 && closeTimer === null) {
                  // 某些设备先关闭后完成；重复关闭不能延长宽限期。
                  closeTimer = setTimeout(function () { finish(false, 'closed', false); }, 3000);
                } else if (status === 2) finish(false, 'skipped', false);
                else if (status === -1) finish(false, 'failed', true);
                // 0 / 3 只是过程态，未知状态交由总超时兜底。
              });
            } catch (e) { finish(false, 'exception', true); }
          });
        } catch (e) { finish(false, 'exception', true); }
      });
    }
  };
})();
