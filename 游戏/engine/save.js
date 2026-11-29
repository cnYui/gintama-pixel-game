// 存档：章节级自动存档。只记“通关了哪几章”。
//
// 为什么存档点只做到章节：剧情是一整段 async 脚本，章节中途的台词位置、战斗状态、脚本坐标都活在闭包里，
// 没法原样还原；而每章开头本来就会清空 G.flags（“选择章节”已经证明章节之间不带状态），
// 所以以“通关一章”为存档点，不会改动任何剧情条件、战斗和脚本坐标。
//
// 存的是“最远通关到哪里”，只增不减：从序章重新开始、在“选择章节”里重玩前面的章节，都不会把进度冲掉。
// 想清空要在“选择章节”里点“清除存档”。
//
// 存在哪里（两处都写，读的时候取并集）：
//   1. 小红书小工具容器的 Storage JS API（window.xhs.miniTool.setStorage / getStorage，客户端 9.46.0 起）：
//      官方文档（miniapp-sandbox.xiaohongshu.com/minitool/doc §2.4）明确说容器不保证 localStorage 一直可用，推荐用它；
//   2. 浏览器的 localStorage：普通浏览器 / 公网版 / 低版本客户端用，也当作 1 的备份。
// 两处都写不进去时退到内存：这次游玩有效，关掉页面就没了，写入结果（G.save.persistent / markCleared 的返回值）会是 false，
// 界面据此提示。“并集”的代价：清除存档必须两处一起清（wipe 做了）。
//
// 读写 Storage JS API 是异步的，所以：界面读的是内存里的副本（list / has / next / done 都是同步的），
// 启动时 G.save.init() 把两处读进来（有超时，桥不回应也不会卡住标题）；写入排队串行执行，不挡剧情。
'use strict';
(function () {
  const G = window.G;
  const KEY = 'gintama_save_v1';
  const PROBE = KEY + '_probe';
  const MIN_CLIENT = 9460;       // Storage JS API 的最低客户端版本 9.46.0（buildVersion 末 3 位是编译序号，要忽略）
  const TIMEOUT = 3000;          // 桥没有回应就当失败，别让标题 / 存档提示一直等
  let cleared = [];              // 内存里的存档（章节号，升序去重）：界面同步读它
  let useXhs = false;            // 这个容器能不能用 Storage JS API
  let lsOk = null;               // localStorage 能不能真的写（null = 还没试）
  let ok = null;                 // 最近一次写入有没有真的落到存储里（null = 还没写过）
  let inited = null;
  let chain = Promise.resolve(); // 写入排队：保证后一次写的内容盖在前一次后面

  const total = () => (G.CHAPTERS ? G.CHAPTERS.length : 0);
  const mini = () => (window.xhs && window.xhs.miniTool) || null;

  // 调一个可能同步抛错、可能返回 Promise、可能永远不回应的调用：统一成 { v } 或 { fail: true }
  function settle(fn) {
    return new Promise((res) => {
      const t = setTimeout(() => res({ fail: true }), TIMEOUT);
      try {
        Promise.resolve(fn()).then((v) => { clearTimeout(t); res({ v }); }, () => { clearTimeout(t); res({ fail: true }); });
      } catch (e) { clearTimeout(t); res({ fail: true }); }
    });
  }

  // 存档坏了 / 版本不认识 / 章节号越界：一律当作“这一项没有”，不让它把标题画面弄崩
  function parse(raw) {
    const out = [];
    try {
      const o = JSON.parse(raw);
      if (o && o.v === 1 && Array.isArray(o.cleared)) {
        for (const i of o.cleared) if (Number.isInteger(i) && i >= 0 && i < total() && out.indexOf(i) < 0) out.push(i);
      }
    } catch (e) { /* 空的或者坏的：当作没有存档 */ }
    return out;
  }
  const merge = (...lists) => {
    const out = [];
    for (const l of lists) for (const i of l) if (out.indexOf(i) < 0) out.push(i);
    return out.sort((a, b) => a - b);
  };

  // 客户端版本：先看同步注入的 launchOptions，再异步问 getLaunchOptions；都拿不到就按“不支持”处理（官方文档 §3.6）
  const readBuild = (o) => Number(o && o.miniToolEnv && o.miniToolEnv.buildVersion) || 0;
  async function buildVersion() {
    const sync = readBuild(window.xhs && window.xhs.launchOptions);
    if (sync) return sync;
    const m = mini();
    if (!m || typeof m.getLaunchOptions !== 'function') return 0;
    const r = await settle(() => m.getLaunchOptions());
    return r.fail ? 0 : readBuild(r.v);
  }

  // 真的写一次再删掉：有的环境 localStorage 对象在，但一写就抛错（隐私模式、配额 0）
  function probeLs() {
    if (lsOk !== null) return lsOk;
    try { localStorage.setItem(PROBE, '1'); localStorage.removeItem(PROBE); lsOk = true; } catch (e) { lsOk = false; }
    return lsOk;
  }

  // 启动时读一次：Storage JS API 和 localStorage 各读一份，取并集（也顺带把低版本客户端时存在 localStorage 里的进度迁过来）
  function init() {
    if (inited) return inited;
    inited = (async () => {
      const m = mini();
      const bv = m ? await buildVersion() : 0;
      useXhs = !!m && Math.floor(bv / 1000) >= MIN_CLIENT && typeof m.setStorage === 'function' && typeof m.getStorage === 'function';
      const lists = [];
      if (useXhs) {
        const r = await settle(() => m.getStorage({ key: KEY }));
        if (!r.fail && r.v && typeof r.v.data === 'string') lists.push(parse(r.v.data));      // data === null：这个 key 还没写过
      }
      if (probeLs()) { try { lists.push(parse(localStorage.getItem(KEY))); } catch (e) { lsOk = false; } }
      cleared = merge(...lists);
    })();
    return inited;
  }

  // 把内存里的存档写出去（两处都写，有一处成功就算成功）
  async function persist() {
    const raw = JSON.stringify({ v: 1, cleared, at: Date.now() });
    let any = false;
    if (useXhs) { const r = await settle(() => mini().setStorage({ key: KEY, data: raw })); if (!r.fail) any = true; }
    if (probeLs()) { try { localStorage.setItem(KEY, raw); any = true; } catch (e) { lsOk = false; } }
    ok = any;
    return any;
  }
  async function erase() {
    let any = false;
    if (useXhs) { const r = await settle(() => mini().removeStorage({ key: KEY })); if (!r.fail) any = true; }
    if (probeLs()) { try { localStorage.removeItem(KEY); any = true; } catch (e) { lsOk = false; } }
    ok = any;
    return any;
  }
  // 排到队尾；某一次出了意外也不能让后面的写入全断
  const enqueue = (job) => (chain = chain.then(job, job));

  G.save = {
    init,
    // 现在能不能存：写过就看最近一次写入结果；没写过就看有没有可用的存储
    get persistent() { return ok === null ? (useXhs || probeLs()) : ok; },
    get backend() { return useXhs ? 'xhs' : probeLs() ? 'localStorage' : 'memory'; },
    list() { return cleared.slice(); },
    has() { return cleared.length > 0; },
    isCleared(i) { return cleared.indexOf(i) >= 0; },
    // 最远通关的那一章的下一章；全通关了就停在最后一章
    next() { return cleared.length ? Math.min(cleared[cleared.length - 1] + 1, total() - 1) : 0; },
    done() { return cleared.indexOf(total() - 1) >= 0; },
    // 通关第 i 章：内存马上记下（界面立刻能用），再排队写出去。返回 Promise<boolean>：true = 已经写进存储；false = 只在内存里（这次有效）
    markCleared(i) {
      cleared = merge(cleared, [i]);
      return enqueue(persist);
    },
    // 清空：内存马上清，存储里排队删
    wipe() {
      cleared = [];
      return enqueue(erase);
    },
  };
})();
