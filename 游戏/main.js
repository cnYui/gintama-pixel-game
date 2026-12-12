// 启动：载入资源 → 标题画面（从序章开始 / 选择章节 / 操作说明）→ 章节流程；暂停菜单；回标题；章末
'use strict';
(function () {
  const G = window.G;
  G.runId = 0;

  // 章节表：end / next 是这一章打完、后面还没有章节时，章末画面上的两行字
  G.CHAPTERS = [
    { key: 'prologue', title: '序章　白夜叉', run: (S) => G.STORY.prologue(S), end: '序章　完', next: '下一章：万事屋阿银' },
    { key: 'ch1', title: '第一章　万事屋阿银', run: (S) => G.STORY.chapter1(S), end: '第一章　完', next: '下一章：新八登场' },
    { key: 'ch2', title: '第二章　新八登场', run: (S) => G.STORY.chapter2(S), end: '第二章　完', next: '下一章：神乐与定春' },
    { key: 'ch3', title: '第三章　神乐与定春', run: (S) => G.STORY.chapter3(S), end: '第三章　完', next: '下一章：真选组' },
    { key: 'ch4', title: '第四章　真选组', run: (S) => G.STORY.chapter4(S), end: '第四章　完', next: '下一章：桂与伊丽莎白' },
    { key: 'ch5', title: '第五章　桂与伊丽莎白', run: (S) => G.STORY.chapter5(S), end: '第五章　完', next: '下一章：日常' },
    { key: 'ch6', title: '第六章　日常', run: (S) => G.STORY.chapter6(S), end: '第六章　完', next: '下一章：红樱篇' },
    { key: 'ch7', title: '第七章　红樱篇', run: (S) => G.STORY.chapter7(S), end: '第七章　完', next: '下一章：真选组动乱篇' },
    { key: 'ch8', title: '第八章　真选组动乱篇', run: (S) => G.STORY.chapter8(S), end: '第八章　完', next: '下一章：吉原炎上篇' },
    { key: 'ch9', title: '第九章　吉原炎上篇', run: (S) => G.STORY.chapter9(S), end: '第九章　完', next: '下一章：将军暗杀篇' },
    { key: 'ch10', title: '第十章　将军暗杀篇', run: (S) => G.STORY.chapter10(S), end: '第十章　完', next: '下一章：松阳老师' },
    { key: 'ch11', title: '第十一章　松阳老师', run: (S) => G.STORY.chapter11(S), end: '第十一章　完', next: '下一章：洛阳决战·离别' },
    { key: 'ch12', title: '第十二章　洛阳决战·离别', run: (S) => G.STORY.chapter12(S), end: '第十二章　完', next: '下一章：银之魂篇' },
    { key: 'ch13', title: '第十三章　银之魂篇', run: (S) => G.STORY.chapter13(S), end: '第十三章　完', next: '下一章：终章　两年后' },
    { key: 'ch14', title: '终章　两年后', run: (S) => G.STORY.chapter14(S), end: '终章　完', next: '全剧终　感谢游玩！' },
  ];
  const HELP = [
    ['移动', '← → ↑ ↓ / W A S D'],
    ['对话 / 调查', 'Enter / 空格 / E（靠近人或东西）'],
    ['推进对话', 'Enter / 空格 / J'],
    ['攻击', 'J / Z（连按三连击）'],
    ['跳跃', 'K / X（空中按 J = 跳斩）'],
    ['防御', '按住 L / C（挡住正面的攻击）'],
    ['招式 / 换人', 'U 出招　I 闪身　Q 换人'],
    ['暂停', 'Esc'],
  ];
  // 手机 / 平板（屏幕上有按键）时的操作说明：按键名字和屏幕上的按钮一致
  const HELP_TOUCH = [
    ['移动', '左下角的方向盘（按住滑动）'],
    ['对话 / 调查', 'E（靠近人或东西）'],
    ['推进对话', '点一下屏幕任意处'],
    ['攻击', 'J（连点三连击）'],
    ['跳跃', 'K（空中点 J = 跳斩）'],
    ['防御', '按住 L（挡住正面的攻击）'],
    ['招式 / 换人', 'U 出招　I 闪身　Q 换人'],
    ['暂停', '右上角的暂停钮'],
  ];
  const touchOn = () => !!(G.touch && G.touch.on);
  const helpLines = () => (touchOn() ? HELP_TOUCH : HELP);

  // ---------------------------------------------------------------- 游戏中
  G.worldScene = {
    name: 'world',
    get frozen() { return !!G.ui.menu; },
    update(dt) {
      if (G.ui.menu) { G.ui.update(dt); return; }
      if (G.input.hit('pause') && !G.ui.chapter) { G.input.consume('pause'); openPause(); return; }
      G.world.update(dt);
      G.ui.update(dt);
    },
    draw(g) { G.world.draw(g); G.ui.draw(g); },
  };
  async function openPause() {
    let idx = 0;
    for (;;) {
      // 手机 / 平板上多一项“按键大小”（小 / 中 / 大，点一下换一档，记在这台设备里）
      const items = [['继续游戏', 'resume'], ['操作说明', 'help']];
      if (touchOn()) items.push([`按键大小：${G.touch.sizeName()}`, 'size']);
      items.push(['回到标题', 'title']);
      const r = await G.ui.openMenu('暂停', items.map((x) => x[0]), { escIndex: 0, idx });
      const act = items[r][1];
      idx = r;
      if (act === 'help') { await G.ui.openMenu('操作说明', helpLines().map(([a, b]) => `${a}：${b}`), { escIndex: 0 }); continue; }
      if (act === 'size') { G.touch.cycleSize(); continue; }
      if (act === 'title') G.goTitle();
      return;
    }
  }

  function resetWorld() {
    G.timers = []; G.waiters = [];
    G.S.busy = false;
    G.ui.reset(); G.fx.clear();
    G.world.stage = null; G.world.player = null; G.world.combat = false; G.world.free = false;
    G.world.party = []; G.world.anims = []; G.world.ticks = []; G.world.shots = []; G.world.zoom = null;
    G.fadeAlpha = 0; G.flashAlpha = 0; G.hitStop = 0; G.impactT = 0; G.screenFilter = null;
  }

  G.playFrom = async function (idx) {
    const my = ++G.runId;
    G.flags = {};
    resetWorld();
    G.setScene(G.worldScene);
    for (let i = idx; i < G.CHAPTERS.length; i++) {
      G.world.free = false;      // 章节切换（标题卡、过场）期间不交操作
      G.lastChapter = i;
      await G.CHAPTERS[i].run(G.S);
      if (my !== G.runId) return;      // 中途回了标题：这一章不算通关，也就不存档
      // 打通一章自动存档（G.flags 马上要清空，章节之间本来就不带状态，所以存档点不影响任何剧情条件）
      G.save.markCleared(i).then((ok) => G.ui.notifySave(ok));      // 存储是异步的：不等它，剧情照常往下走，写完了再弹提示
      G.flags = {};
    }
    if (my !== G.runId) return;
    G.world.stage = null;
    G.ui.reset();
    G.fadeAlpha = 0;
    G.setScene(endScene);
  };

  G.goTitle = function () {
    G.runId++;
    resetWorld();
    G.setScene(titleScene);
  };

  // ---------------------------------------------------------------- 章末
  const endScene = {
    name: 'end',
    t: 0,
    enter() { this.t = 0; G.audio.music('ending', 1.0); },
    update(dt) {
      this.t += dt;
      if (this.t > 1.5 && (G.input.okHit() || G.input.hit('pause'))) { G.input.consumeOk(); G.goTitle(); }
    },
    draw(g) {
      const ch = G.CHAPTERS[G.lastChapter == null ? G.CHAPTERS.length - 1 : G.lastChapter];
      g.fillStyle = '#0b0a12'; g.fillRect(0, 0, G.W, G.H);
      const a = Math.min(1, this.t / 1.0);
      g.globalAlpha = a;
      G.f16.draw(g, ch.end, G.W / 2, 74, '#ffe9a8', { align: 'center', outline: '#2a1a10' });
      G.f12.draw(g, ch.next, G.W / 2, 104, '#cfc8dc', { align: 'center' });
      if (G.save.persistent) G.f12.draw(g, '进度已保存', G.W / 2, 126, '#9ad8a0', { align: 'center' });
      G.f12.draw(g, '原作：空知英秋《银魂》｜本作为同人像素致敬作品', G.W / 2, 150, '#8a8498', { align: 'center' });
      if (this.t > 1.5 && Math.floor(G.realTime * 2) % 2 === 0) G.f12.draw(g, touchOn() ? '点一下屏幕回到标题' : '按 Enter 回到标题', G.W / 2, 178, '#fff', { align: 'center' });
      g.globalAlpha = 1;
    },
  };

  // ---------------------------------------------------------------- 标题
  // 章节标签：“第五章　桂与伊丽莎白” → “第五章”
  const chapterTag = (i) => G.CHAPTERS[i].title.split('　')[0];
  // 独立于 data.js：打包器可直接发现这些路径，人物重画也不影响标题素材。
  const TITLE_A = {
    logo_main: 'assets/ui/title_a/logo_main.png',
    logo_sub: 'assets/ui/title_a/logo_sub.png',
    logo_en: 'assets/ui/title_a/logo_en.png',
    emblem: 'assets/ui/title_a/emblem.png',
    env: 'assets/ui/title_a/env.png',
  };
  const titlePalette = ['0a0c1e', '10162e', '182142', '222e58', '2e3e70', '40548c'].map(hex => {
    const n = parseInt(hex, 16);
    return (0xff000000 | (n & 255) << 16 | (n & 0xff00) | n >>> 16) >>> 0;
  });
  let titleRays;
  function drawTitleRays(g, t) {
    if (!titleRays) {
      const canvas = document.createElement('canvas'); canvas.width = G.W; canvas.height = G.H;
      const ctx = canvas.getContext('2d'), pixels = ctx.createImageData(G.W, G.H);
      const bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
      titleRays = { canvas, ctx, pixels, colors: new Uint32Array(pixels.data.buffer), angles: [], base: [], light: [] };
      // 距离、光晕、抖动不随帧变化；只重算光带，保留原型逐像素的配色。
      for (let y = 0; y < G.H; y++) for (let x = 0; x < G.W; x++) {
        const i = y * G.W + x, r = Math.hypot(x - 192, y - 84);
        titleRays.angles[i] = Math.atan2(y - 84, x - 192);
        titleRays.base[i] = .9 + y / G.H * .9 + 2.4 * Math.exp(-r / 45) + bayer[(y & 3) * 4 + (x & 3)] / 16 - .5;
        titleRays.light[i] = 1.6 * Math.max(0, 1 - r / 250);
      }
    }
    const b = titleRays;
    for (let i = 0; i < b.colors.length; i++) {
      const band = G.mod(Math.floor((b.angles[i] + t * .12) / (Math.PI / 10)), 2);
      b.colors[i] = titlePalette[G.clamp(Math.floor(b.base[i] + (band === 0 ? b.light[i] : 0)), 0, 5)];
    }
    b.ctx.putImageData(b.pixels, 0, 0); g.drawImage(b.canvas, 0, 0);
  }
  function titleImage(g, name, x, y, scale = 1, alpha = 1, centered = false) {
    const im = G.image(TITLE_A[name]);
    if (!G.ready(im)) return false;
    g.save(); g.imageSmoothingEnabled = false; g.globalAlpha *= alpha;
    g.drawImage(im, Math.round(x - (centered ? im.width * scale / 2 : 0)), Math.round(y), im.width * scale, im.height * scale);
    g.restore(); return true;
  }
  function titleActor(g, id, animation, x, y, t, flip = false) {
    const c = G.D.chars['cast_' + id] || G.D.chars[id];
    if (!c) return;
    const a = c.animations[animation] || c.animations.idle, im = G.image(c.image);
    if (!a || !G.ready(im)) return;
    const [cw, ch] = c.cell, [px, py] = c.pivot, f = Math.floor(t * (a.fps || 6)) % a.frames;
    g.save(); g.imageSmoothingEnabled = false; g.translate(x, y); if (flip) g.scale(-1, 1);
    if (c === G.D.chars['cast_'+id] && animation === 'idle') G.cast.drawTitle(g,id,im,c,f);
    else g.drawImage(im, f * cw, a.row * ch, cw, ch, -px * 2, -py * 2, cw * 2, ch * 2);
    g.restore();
  }
  const titleScene = {
    name: 'title',
    idx: 0, t: 0, mode: 'main', petals: [],
    // 存档快照：进标题 / 清除存档时读一次，不要每帧去读 localStorage
    cleared: [], hasSave: false, nextCh: 0, allDone: false, items: [],
    enter() {
      this.t = 0; this.mode = 'main'; this.idx = 0; this.tapSelected = -1;
      this.refresh();
      // 标题音乐：用户提供的 title_song（assets/audio/user/），没有就用原工程的 title
      G.audio.music(G.D.audio.music.title_song ? 'title_song' : 'title', 0.8);
      this.petals = Array.from({ length: 26 }, () => ({ x: G.rand(0, G.W), y: G.rand(-G.H, G.H), v: G.rand(10, 22), s: G.rand(0, 6) }));
    },
    refresh() {
      this.cleared = G.save.list(); this.hasSave = this.cleared.length > 0; this.nextCh = G.save.next(); this.allDone = G.save.done();
      // 有存档时多一项“继续游戏”，放第一项（默认选中）；没有存档时菜单和原来一样
      this.items = [];
      if (this.hasSave) this.items.push({ act: 'continue', label: this.allDone ? `重温${chapterTag(this.nextCh)}（已通关）` : `继续游戏（${chapterTag(this.nextCh)}）` });
      this.items.push({ act: 'new', label: '从序章开始' }, { act: 'chapters', label: '选择章节' }, { act: 'dojo', label: '万事屋三连战' }, { act: 'help', label: '操作说明' });
    },
    // “选择章节”页的行：每章一行（通关过的前面带 ★），有存档时再多一行“清除存档”，最后是“返回”
    chapterRows() {
      const r = G.CHAPTERS.map((c, i) => ({ act: 'play', i, label: (this.cleared.indexOf(i) >= 0 ? '★ ' : '') + c.title }));
      if (this.hasSave) r.push({ act: 'wipe', label: '清除存档' });
      r.push({ act: 'back', label: '返回' });
      return r;
    },
    options() {
      if (this.mode === 'chapters') return this.chapterRows().map((r) => r.label);
      if (this.mode === 'wipe') return ['取消', '清除存档'];
      return this.items.map((r) => r.label);
    },
    focusMain(act) { this.idx = Math.max(0, this.items.findIndex((x) => x.act === act)); },
    // 短名、字宽和命中范围共用布局，避免存档新增菜单项后点击错位。
    mainLayout() {
      const rows = this.items.map(item => {
        const label = item.act === 'continue' ? (this.allDone ? '重温' : '继续游戏') : item.label;
        return { label, hint: label === item.label ? '' : item.label, w: G.f12.width(label) };
      });
      const sum = rows.reduce((n, row) => n + row.w, 0);
      const gap = G.clamp(Math.floor((360 - sum) / Math.max(1, rows.length - 1)), 12, 26);
      let x = Math.round((G.W - sum - gap * (rows.length - 1)) / 2);
      return rows.map(row => {
        // 小红书旧 WebView 只保证 ES2017，避免使用对象展开语法。
        const item = Object.assign({}, row, { x, x0: x - Math.min(17, Math.floor(gap / 2)), x1: x + row.w + Math.min(8, Math.floor(gap / 2)), y0: 185, y1: 201 });
        x += row.w + gap; return item;
      });
    },
    // 点在第几项上（画面坐标），点空了返回 -1：几何要和 draw 里画的一致
    tapRow(t) {
      const opts = this.options();
      if (this.mode === 'chapters') {
        const N = 10, start = G.clamp(this.idx - 4, 0, Math.max(0, opts.length - N));
        const k = Math.floor((t.y - 40) / 15);
        return t.x >= 72 && t.x <= 312 && k >= 0 && k < Math.min(N, opts.length - start) ? start + k : -1;
      }
      if (this.mode === 'wipe') {
        const k = Math.floor((t.y - 112) / 17);
        return t.x >= 72 && t.x <= 312 && k >= 0 && k < opts.length ? k : -1;
      }
      return this.mainLayout().findIndex(row => t.x >= row.x0 && t.x < row.x1 && t.y >= row.y0 && t.y < row.y1);
    },
    update(dt) {
      this.t += dt;
      for (const p of this.petals) { p.y += p.v * dt; p.x += Math.sin(this.t * 1.3 + p.s) * 8 * dt; if (p.y > G.H + 4) { p.y = -4; p.x = G.rand(0, G.W); } }
      const I = G.input;
      if (this.mode === 'help') {
        if (I.okHit() || I.hit('pause') || I.hit('back')) { I.consumeOk(); I.consume('pause'); this.mode = 'main'; G.audio.sfx('pop', 0.5); }
        return;
      }
      const opts = this.options();
      if (I.tap) {
        const row = this.tapRow(I.tap);
        // 主菜单首次点按只选中（包括默认项），第二次同项才确认；空白解除确认。
        if (this.mode === 'main') {
          if (row < 0 || this.tapSelected !== row) I.consumeOk();
          this.tapSelected = row;
        } else if (row < 0) I.consumeOk();
        if (row >= 0) this.idx = row;
      }
      if (I.hit('up') || (this.mode === 'main' && I.hit('left'))) { this.idx = (this.idx + opts.length - 1) % opts.length; this.tapSelected = -1; G.audio.sfx('blip', 0.5, 1.4); }
      if (I.hit('down') || (this.mode === 'main' && I.hit('right'))) { this.idx = (this.idx + 1) % opts.length; this.tapSelected = -1; G.audio.sfx('blip', 0.5, 1.4); }
      if (this.mode === 'chapters' && (I.hit('pause') || I.hit('back'))) { I.consume('pause'); this.mode = 'main'; this.focusMain('chapters'); G.audio.sfx('pop', 0.5); return; }
      if (this.mode === 'wipe' && (I.hit('pause') || I.hit('back'))) { I.consume('pause'); this.mode = 'chapters'; this.idx = G.CHAPTERS.length; G.audio.sfx('pop', 0.5); return; }
      if (!I.okHit()) return;
      I.consumeOk();
      if (this.mode === 'main') {
        this.tapSelected = -1;
        G.audio.sfx('title_hit', 0.6);
        const act = this.items[this.idx].act;
        if (act === 'continue') { G.audio.stopMusic(0.6); G.playFrom(this.nextCh); }
        else if (act === 'dojo') {
          const run = ++G.runId;
          resetWorld(); G.flags = {}; G.setScene(G.worldScene);
          G.runDojo(run);
        }
        else if (act === 'new') { G.audio.stopMusic(0.6); G.playFrom(0); }
        else if (act === 'chapters') { this.mode = 'chapters'; this.idx = this.hasSave ? this.nextCh : 0; }   // 光标直接停在“继续”的那一章
        else this.mode = 'help';
        return;
      }
      if (this.mode === 'wipe') {      // 清除存档要再确认一次，默认停在“取消”
        if (this.idx === 1) { G.save.wipe(); this.refresh(); this.mode = 'main'; this.idx = 0; G.audio.sfx('pop', 0.6); }
        else { this.mode = 'chapters'; this.idx = G.CHAPTERS.length; G.audio.sfx('pop', 0.5); }
        return;
      }
      const row = this.chapterRows()[this.idx];
      if (row.act === 'wipe') { this.mode = 'wipe'; this.idx = 0; G.audio.sfx('pop', 0.5); return; }
      if (row.act === 'back') { this.mode = 'main'; this.focusMain('chapters'); G.audio.sfx('pop', 0.5); return; }
      G.audio.sfx('title_hit', 0.6);
      G.audio.stopMusic(0.6);
      G.playFrom(row.i);
    },
    draw(g) {
      if (this.mode === 'main') { this.drawMain(g); return; }
      const bg = G.image(G.D.bg.title.image);
      g.drawImage(bg, 0, 0);
      g.fillStyle = 'rgba(10,8,24,0.30)'; g.fillRect(0, 0, G.W, G.H);
      for (const p of this.petals) { g.fillStyle = (p.s | 0) % 2 ? '#ffc4d8' : '#ff9ec0'; g.fillRect(Math.round(p.x), Math.round(p.y), 2, 1); }
      if (this.mode === 'wipe') {
        g.fillStyle = 'rgba(10,8,24,0.55)'; g.fillRect(0, 0, G.W, G.H);
        G.box(g, 72, 62, 240, 96, { fill: 'rgba(14,12,26,0.92)', border: '#ffd34a' });
        G.f16.draw(g, '清除存档？', G.W / 2, 70, '#ffe9a8', { align: 'center', outline: '#1a1020' });
        G.f12.draw(g, '已通关的章节记录会被删除，不能恢复', G.W / 2, 92, '#cfc8dc', { align: 'center' });
        this.options().forEach((m, i) => {
          const sel = i === this.idx, y = 114 + i * 17;
          if (sel) { g.fillStyle = 'rgba(255,211,74,0.18)'; g.fillRect(78, y - 3, 228, 16); }
          G.f12.draw(g, (sel ? '► ' : '') + m + (sel ? ' ◄' : ''), G.W / 2, y, sel ? '#ffe14a' : '#e8e2f0', { align: 'center', outline: '#14101c' });
        });
        return;
      }
      if (this.mode === 'chapters') {      // 章节多了放不下：单独一页，一次显示 10 行，跟着光标滚
        const opts = this.options(), N = 10, start = G.clamp(this.idx - 4, 0, Math.max(0, opts.length - N));
        g.fillStyle = 'rgba(10,8,24,0.45)'; g.fillRect(0, 0, G.W, G.H);
        G.f16.draw(g, '选择章节', G.W / 2, 12, '#ffe9a8', { align: 'center', outline: '#1a1020' });
        G.box(g, 72, 36, 240, N * 15 + 10, { fill: 'rgba(14,12,26,0.78)', border: '#ffd34a' });
        opts.slice(start, start + N).forEach((m, k) => {
          const i = start + k, sel = i === this.idx, y = 42 + k * 15;
          if (sel) { g.fillStyle = 'rgba(255,211,74,0.18)'; g.fillRect(78, y - 2, 228, 15); }
          G.f12.draw(g, (sel ? '► ' : '') + m + (sel ? ' ◄' : ''), G.W / 2, y, sel ? '#ffe14a' : '#e8e2f0', { align: 'center', outline: '#14101c' });
        });
        if (start > 0) G.f12.draw(g, '▲', G.W / 2, 27, '#ffd34a', { align: 'center' });
        if (start + N < opts.length) G.f12.draw(g, '▼', G.W / 2, 36 + N * 15 + 9, '#ffd34a', { align: 'center' });
        G.f12.draw(g, '原作：空知英秋《银魂》｜同人像素致敬作品', G.W / 2, 204, 'rgba(255,255,255,0.7)', { align: 'center', outline: 'rgba(0,0,0,0.6)' });
        return;
      }
      const logo = G.image(G.D.ui.logo), rib = G.image(G.D.ui.ribbon);
      const bob = Math.round(Math.sin(this.t * 1.6) * 1.5);
      g.drawImage(logo, Math.round((G.W - logo.width) / 2), 10 + bob);
      g.drawImage(rib, Math.round((G.W - rib.width) / 2), 104);
      if (this.items.length <= 4) G.f12.draw(g, '～ 游 戏 版 ～', G.W / 2, 124, '#fff2c8', { align: 'center', outline: '#2a1420' });
      if (this.mode === 'help') {
        G.box(g, 46, 40, 292, 150, { border: '#ffd34a' });
        G.f16.draw(g, '操作说明', G.W / 2, 48, '#ffe9a8', { align: 'center', outline: '#1a1020' });
        helpLines().forEach(([a, b], i) => {
          G.f12.draw(g, a, 64, 68 + i * 13, '#ffd34a');
          G.f12.draw(g, b, 140, 68 + i * 13, '#fff');
        });
        G.f12.draw(g, touchOn() ? '点一下屏幕返回' : '按 Enter 返回', G.W / 2, 176, '#9a93a8', { align: 'center' });
        return;
      }
    },
    drawMain(g) {
      drawTitleRays(g, this.t);
      titleImage(g, 'env', 0, 0, 1, .4);
      for (const p of this.petals) { g.fillStyle = (p.s | 0) % 2 ? '#ffc4d8' : '#ff9ec0'; g.fillRect(Math.round(p.x), Math.round(p.y), 2, 1); }
      titleActor(g, 'kagura', 'idle', 130, 177, this.t);
      titleActor(g, 'shinpachi', 'idle', 254, 177, this.t, true);
      titleActor(g, 'gintoki', 'idle', 192, 179, this.t);
      if (['logo_main', 'logo_sub', 'logo_en'].every(name => G.ready(G.image(TITLE_A[name])))) {
        titleImage(g, 'logo_sub', 192, 6, 1, 1, true);
        titleImage(g, 'logo_main', 192, 18, 1, 1, true);
        titleImage(g, 'logo_en', 192, 70, 1, 1, true);
        const half = G.image(TITLE_A.logo_main).width / 2;
        titleImage(g, 'emblem', 192 - half - 20 - 15, 30, 2);
        titleImage(g, 'emblem', 192 + half + 20 - 15, 30, 2);
      } else {
        // 新图缺失时保留旧标题，加载失败也能操作横排菜单。
        const logo = G.image(G.D.ui.logo), rib = G.image(G.D.ui.ribbon);
        if (G.ready(logo)) g.drawImage(logo, Math.round((G.W - logo.width) / 2), 10);
        else G.f16.draw(g, '银魂', 192, 22, '#fff', { align: 'center' });
        if (G.ready(rib)) g.drawImage(rib, Math.round((G.W - rib.width) / 2), 104);
        G.f12.draw(g, '～ 游 戏 版 ～', 192, 124, '#fff2c8', { align: 'center', outline: '#2a1420' });
      }
      const rows = this.mainLayout(), selected = rows[this.idx];
      if (selected.hint) G.f12.draw(g, selected.hint, 192, 170, '#c8d2ec', { align: 'center', outline: '#0a0818' });
      g.fillStyle = '#080a18'; g.fillRect(0, 184, G.W, 18);
      g.fillStyle = '#a8b8e0'; g.fillRect(0, 184, G.W, 1); g.fillRect(0, 201, G.W, 1);
      rows.forEach((row, i) => {
        const on = i === this.idx;
        if (on) {
          titleImage(g, 'emblem', row.x - 17, 186);
          g.fillStyle = '#e8eeff'; g.fillRect(row.x, 199, row.w, 1);
        }
        G.f12.draw(g, row.label, row.x, 187, on ? '#ffffff' : '#9aa8cc', { outline: '#0a0818' });
      });
      G.f12.draw(g, '原作：空知英秋《银魂》｜同人像素致敬作品', 192, 203, 'rgba(200,210,236,0.75)', { align: 'center' });
    },
  };

  // ---------------------------------------------------------------- 启动
  function collectImages(o, out) {
    if (typeof o === 'string') { if (/\.png$/i.test(o)) out.add(o); return out; }
    if (Array.isArray(o)) { for (const v of o) collectImages(v, out); return out; }
    if (o && typeof o === 'object') for (const k in o) collectImages(o[k], out);
    return out;
  }
  (async function boot() {
    const loading = document.getElementById('loading');
    if (!G.D || !G.D.chars) { loading.textContent = '缺少 data.js：先运行 tools/build_assets.py'; return; }
    const saveReady = G.save.init();      // 读存档和载入图片同时进行（存档读取有超时，不会卡住标题）
    const srcs = [...collectImages(G.D, new Set())];
    srcs.push(...Object.values(TITLE_A));
    if (window.SCENE_MAP_ASSETS) srcs.push(...Object.values(window.SCENE_MAP_ASSETS));
    await G.preload(srcs, (d, n) => { loading.textContent = `载入中…… ${d} / ${n}`; });
    G.initFonts();
    await G.preload([G.D.font['12'].image, G.D.font['16'].image]);
    await saveReady;
    loading.remove();
    G.setScene(titleScene);
    G.start();
    // 浏览器要求先有一次按键 / 点击才能出声：第一次按键后补放标题音乐
    // 手机上手指“抬起来”（pointerup / touchend / click）才算数，按下去不算，所以一直试到放出声为止
    const kick = () => {
      const el = G.audio.el;
      if (!el || !el.paused) { if (el) ['keydown', 'pointerdown', 'pointerup', 'touchend', 'click'].forEach((n) => removeEventListener(n, kick, true)); return; }
      el.play().catch(() => {});
    };
    ['keydown', 'pointerdown', 'pointerup', 'touchend', 'click'].forEach((n) => addEventListener(n, kick, true));
  })();
})();
