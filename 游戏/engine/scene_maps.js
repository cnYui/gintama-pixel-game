// 探索空间：连续地面、楼梯、可选房间与独立遮挡层，保留原剧情的投影坐标。
'use strict';
(function () {
  const G = window.G, A = window.SCENE_MAP_ASSETS || {};
  G.D.sceneMaps = A;
  const box = (x0, y0, x1, y1) => ({ x0, y0, x1, y1 });
  const sprite = (key, x, y, depth) => ({ type: 'image', image: A[key], x, y, depth });
  const officeProps = () => [sprite('office_desk', 158, 102, 149), sprite('sofa_left', 52, 114, 166),
    sprite('sofa_right', 258, 114, 166), sprite('office_table', 148, 142, 169), sprite('plant', 352, 125, 165)];
  const officeObstacles = [box(54, 143, 129, 167), box(260, 143, 334, 167), box(148, 153, 240, 170), box(160, 119, 244, 151)];
  const room = (name, asset, o = {}) => Object.assign({ name, asset, zones: [box(8, 141, 376, 209)],
    spawn: [196, 193], exit: { x: 196, y: 207, r: 23 }, props: [], obstacles: [] }, o);
  const officeRoom = () => room('万事屋', 'office_base', {
    zones: [box(8, 128, 376, 209)], props: officeProps(), obstacles: officeObstacles,
    spawn: [339, 189], exit: { x: 339, y: 207, r: 24 },
  });
  const profiles = {
    street: (def) => ({ name: '歌舞伎町', sky: '#658fb2', asset: 'street_day', camera: true,
      zones: [box(def.x0 || 0, 152, def.x1, 210), box(334, 140, 375, 163),
        { points: [[376, 166], [395, 166], [447, 78], [430, 78]], kind: 'stairs' }, box(294, 76, 439, 94)],
      props: [sprite('balcony_rail', 294, 69, 94), sprite('flowers', 463, 128, 166), sprite('plant', 827, 128, 166),
        ...Array.from({ length: 12 }, (_, i) => {
          const u = i / 11; return sprite('stair_post', 394 + 51 * u, 144 - 80 * u, 167 - 80 * u);
        })],
      obstacles: [box(463, 150, 487, 166), box(827, 150, 851, 166)],
      portals: [{ id: 'bar', x: 355, y: 142, r: 16, name: '酒馆', room: room('登势酒馆', 'bar_room', {
        obstacles: [box(140, 141, 373, 145), ...[177, 235, 293, 351].map((x) => box(x - 2, 146, x + 18, 168))],
      }) }, { id: 'upstairs', x: 419, y: 77, r: 14, name: '万事屋', room: officeRoom() }],
    }),
    office: () => ({ name: '万事屋', asset: 'office_base', replace: true, office: true,
      zones: [box(8, 128, 376, 210)], props: officeProps(), obstacles: officeObstacles,
      portals: [{ id: 'hall', x: 338, y: 130, r: 15, name: '后廊', room: room('后廊', 'back_room') }],
    }),
    restaurant: () => ({ name: '家庭餐厅', asset: 'restaurant_floor',
      zones: [box(8, 164, 376, 210), box(14, 151, 65, 168)],
      props: [sprite('flowers', 356, 137, 176)], obstacles: [box(356, 158, 378, 176)],
      portals: [{ id: 'kitchen', x: 38, y: 152, r: 19, name: '厨房', room: room('厨房后间', 'kitchen_room') }],
    }),
    dojo_gate: () => ({ name: '志村道场', asset: 'gate_floor',
      zones: [box(8, 166, 376, 210), box(143, 138, 241, 172)],
      props: [sprite('plant', 101, 133, 171), sprite('flowers', 265, 133, 171)],
      obstacles: [box(101, 155, 125, 172), box(265, 155, 289, 172)], portals: [],
    }),
    dojo: () => ({ name: '志村道场', asset: 'dojo_floor',
      zones: [box(8, 142, 376, 210)], props: [sprite('plant', 15, 108, 148)],
      obstacles: [box(15, 133, 39, 149)],
      portals: [{ id: 'garden', x: 346, y: 143, r: 18, name: '后院', room: room('道场后院', 'garden_room', {
        zones: [box(52, 102, 331, 209)], spawn: [196, 195],
      }) }],
    }),
  };

  function contains(z, x, y) {
    if (!z.points) return x >= z.x0 && x <= z.x1 && y >= z.y0 && y <= z.y1;
    let inside = false;
    for (let i = 0, j = z.points.length - 1; i < z.points.length; j = i++) {
      const [xi, yi] = z.points[i], [xj, yj] = z.points[j];
      if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }
  const space = (st) => st.spatial && (st.spatial.room || st.spatial.map);
  const active = (W, a) => !!(W.stage && W.stage.spatial && W.free && !W.combat && !a.runner);
  function canStand(st, x, y) {
    const s = space(st);
    return s.zones.some((z) => contains(z, x, y)) && !(s.obstacles || []).some((ob) =>
      x > ob.x0 && x < ob.x1 && y > ob.y0 && y < ob.y1);
  }
  const followers = (W) => W.stage.actors.filter((a) => {
    if (a === W.player || a.remove || !a.visible) return false;
    if (a.team === 'ally') return true;
    let f = a.follow;
    for (let i = 0; f && i < W.stage.actors.length; i++, f = f.follow) if (f === W.player) return true;
    return false;
  });
  const paint = (g, key, x, y) => { const im = G.image(A[key]); if (G.ready(im)) g.drawImage(im, Math.round(x), Math.round(y)); };

  G.spatial = {
    create(def) {
      let key = def.bg;
      if (key === 'street_night' || key === 'street_dusk') key = 'street';
      if (key === 'office_night') key = 'office';
      if (!profiles[key]) return null;
      const map = profiles[key](def);
      if (def.bg === 'street_night') { map.asset = 'street_night'; map.sky = '#202d4c'; }
      if (def.bg === 'street_dusk') { map.asset = 'street_dusk'; map.sky = '#b47e89'; }
      if (def.bg === 'office_night') map.night = true;
      return { map, room: null, portal: null, cooldown: 0, held: 0, carry: [], back: null, trail: new Map() };
    },
    active, contains, canStand,
    actorScale(a) {
      const W = G.world;
      if (!W || !W.free || W.combat || !W.stage || !W.stage.spatial) return 1;
      return G.clamp(0.92 + (a.y - 128) * 0.0024, 0.92, 1.1);
    },
    visible(st, a) { return !st.spatial || !st.spatial.room || a === G.world.player || st.spatial.carry.includes(a); },
    move(W, a, dx, dy) {
      if (!active(W, a)) return false;
      const st = W.stage;
      // 将大步拆开，楼梯和障碍的窄边界不能被跨过。
      const n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 2));
      for (let i = 0; i < n; i++) {
        const sx = dx / n, sy = dy / n;
        if (canStand(st, a.x + sx, a.y + sy)) { a.x += sx; a.y += sy; }
        else if (canStand(st, a.x + sx, a.y)) a.x += sx;
        else if (canStand(st, a.x, a.y + sy)) a.y += sy;
      }
      return true;
    },
    follow(W, a, dt) {
      if (!active(W, a) || !a.follow || a.hold || !W.free) return false;
      const f = a.follow, sp = W.stage.spatial;
      let path = sp.trail.get(a);
      if (!path) { path = [{ x: a.x, y: a.y }, { x: f.x, y: f.y }]; sp.trail.set(a, path); }
      const end = path[path.length - 1];
      if (Math.hypot(end.x - f.x, end.y - f.y) >= 3) path.push({ x: f.x, y: f.y });
      let distance = Math.hypot(path[0].x - a.x, path[0].y - a.y);
      for (let i = 1; i < path.length; i++) distance += Math.hypot(path[i].x - path[i - 1].x, path[i].y - path[i - 1].y);
      if (distance > 26) {
        while (path.length > 1 && Math.hypot(path[0].x - a.x, path[0].y - a.y) < 2) path.shift();
        const dx = path[0].x - a.x, dy = path[0].y - a.y, d = Math.hypot(dx, dy);
        const k = Math.min(d, f.speed * 1.1 * dt) / Math.max(d, .001);
        this.move(W, a, dx * k, dy * k);
        if (Math.abs(dx) > .5) a.facing = dx > 0 ? 1 : -1;
        a.state = 'walk'; a.play('walk');
      } else { a.state = 'idle'; a.play(a.idleAnim); }
      return true;
    },
    update(W, dt) {
      const st = W.stage, sp = st.spatial, p = W.player;
      if (!sp || !p) return;
      sp.cooldown = Math.max(0, sp.cooldown - dt);
      sp.portal = null;
      if (!active(W, p) || G.S.busy || p.z > 0) { sp.held = 0; return; }
      if (sp.room) {
        const e = sp.room.exit;
        if (Math.abs(p.x - e.x) < e.r && p.y > e.y - 12) sp.portal = { exit: true, x: e.x, y: e.y, name: '返回' };
      } else {
        sp.portal = sp.map.portals.find((e) => Math.abs(p.x - e.x) < e.r && Math.abs(p.y - e.y) < 14) || null;
      }
      const e = sp.portal, dir = e && e.exit ? 'down' : 'up';
      const atEdge = e && (e.exit ? p.y >= e.y - 2 : p.y <= e.y + 2);
      // 房间出口除了按住 ↓，也可以按确认键 / 点一下屏幕：触屏设备上方向键
      // 偶尔会被按钮吃掉，只认按住 ↓ 会让玩家以为“出不去”。
      const confirmExit = !!(e && e.exit && G.input.hit('ok'));
      if (atEdge && !sp.cooldown && (G.input.isDown(dir) || confirmExit)) {
        if (confirmExit) G.input.consume('ok');
        sp.held += dt;
        if (confirmExit || sp.held >= .12) { if (e.exit) this.leave(W); else this.enter(W, e); }
      } else sp.held = 0;
    },
    enter(W, portal) {
      const st = W.stage, sp = st.spatial, p = W.player;
      sp.carry = followers(W);
      sp.back = [p, ...sp.carry].map((a) => ({ a, x: a.x, y: a.y, facing: a.facing }));
      sp.room = portal.room;
      [p, ...sp.carry].forEach((a, i) => {
        a.x = sp.room.spawn[0] + (i ? (i % 2 ? -18 : 18) : 0); a.y = sp.room.spawn[1] + Math.min(i * 3, 8);
        a.state = 'idle'; a.z = 0; a.play(a.idleAnim);
      });
      sp.portal = null; sp.held = 0; sp.cooldown = .4; sp.trail.clear();
      W.near = null; st.camY = 0;
      G.fx.clear(); G.audio.sfx('door', .35);
      G.fadeAlpha = .7; G.fade(0, .18);
    },
    leave(W) {
      const sp = W.stage.spatial;
      for (const v of sp.back) { v.a.x = v.x; v.a.y = v.y + (v.a === W.player ? 4 : 0); v.a.facing = v.facing; v.a.play(v.a.idleAnim); }
      sp.room = null; sp.portal = null; sp.back = null; sp.carry = []; sp.held = 0; sp.cooldown = .4; sp.trail.clear();
      G.fx.clear(); W.snapCamera(); G.audio.sfx('door', .35);
      G.fadeAlpha = .7; G.fade(0, .18);
    },
    cameraY(W) {
      const st = W.stage, sp = st.spatial;
      if (!sp || sp.room || !sp.map.camera || !W.free || W.combat || G.S.busy || W.player.runner) return 0;
      return G.clamp(W.player.y - 126, -34, 0);
    },
    draw(g, st, camX, camY, t) {
      const sp = st.spatial, s = space(st);
      g.fillStyle = s.sky || '#3d3038'; g.fillRect(0, 0, G.W, G.H);
      if (sp.room) { paint(g, s.asset, 0, 0); return; }
      if (!s.replace && st.bg) {
        for (const L of st.bg.layers) {
          const k = L.type === 'static' && /sky/.test(L.image || '') ? 0 : L.k == null ? 1 : Math.min(1, L.k);
          g.save(); g.translate(0, -Math.round(camY * k)); st.bg.layer(g, L, camX, t, st); g.restore();
        }
      }
      paint(g, s.asset, -camX, -camY);
      if (s.office && st.door > .01) {
        const o = st.office, src = o.door[Math.round(st.door * (o.door.length - 1))];
        g.save(); g.beginPath(); g.rect(316 - camX, 88 - camY, 47, 68); g.clip();
        g.drawImage(G.image(src), -camX, -camY); g.restore();
      }
      if (s.night) { g.fillStyle = 'rgba(25,31,66,.33)'; g.fillRect(0, 0, G.W, G.H); }
    },
    props(st) { return space(st).props || []; },
    drawPortal(g, st, camX, camY) {
      const sp = st.spatial;
      if (!G.world.free || G.S.busy || G.world.combat || G.ui.dlg || G.ui.menu) return;
      const e = sp.portal;
      if (!e) return;
      const label = `${e.exit ? 'S / ↓ / E' : 'W / ↑'} ${e.name}`, w = G.f12.width(label) + 12;
      const x = G.clamp(Math.round(e.x - camX), w / 2 + 4, G.W - w / 2 - 4);
      const y = Math.max(30, Math.round(e.y - camY - 48));
      G.box(g, Math.round(x - w / 2), y, w, 17, { fill: 'rgba(20,24,32,.9)', border: '#c8a56c' });
      G.f12.draw(g, label, x, y + 2, '#f5d99c', { align: 'center' });
    },
  };
})();
