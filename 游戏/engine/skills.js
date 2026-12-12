// 角色招式由战斗循环驱动，伤害和剧情锁血都走 world.hit。
'use strict';
(function (G) {
  const kits = {
    kagura: { name: '伞射', delay: 0.16, color: '#dfacff' },
    gintoki: { name: '突进', delay: 1.65, color: '#8de9ff' },
    shiroyasha: { name: '突进', delay: 1.65, color: '#8de9ff' },
    shinpachi: { name: '吐槽', delay: 2.2, color: '#ffdd78' },
  };
  const kick = { anim: 'dropkick', fps: 23, active: [2, 7], reach: [-4, 23], dmg: 17, kb: 155, heavy: true, sfx: 'punch' };
  const dash = { anim: 'thrust', fps: 21, active: [1, 5], reach: [-3, 34], dmg: 18, kb: 135, sfx: 'slash_big', heavy: true };
  const shout = { anim: 'shout', fps: 25, active: [2, 4], reach: [-52, 52], dmg: 12, kb: 135, sfx: 'punch', area: true };
  const bullet = { kind: 'bullet', speed: 290, dmg: 5, kb: 36, life: 0.91 };
  const neutral = p => p.state === 'idle' || p.state === 'walk';
  const teamIds = ['gintoki', 'kagura', 'shinpachi'];
  function reset(p) {
    p.specialCd = p.dodgeCd = p.reload = 0;
    p.rounds = 6;
    p.diving = false;
  }
  function select(W, next) {
    const prev = W.player;
    if (prev === next) return;
    prev.team = 'ally';
    next.team = 'player';
    W.player = next;
    for (const a of [prev, next]) {
      a.focus = null;
      a.cool = 0.45;
      a.atk = null;
      a.buffer = a.air = a.diving = false;
      a.z = a.vz = a.vx = 0;
      if (a.hp > 0) { a.state = 'idle'; a.play(a.idleAnim, { restart: true }); }
    }
  }
  function rotate(W) {
    const prev = W.player, party = W.party;
    if (!neutral(prev) || W.swapCd > 0 || party.length < 2) return;
    for (let i = 1; i < party.length; i++) {
      const a = party[(party.indexOf(prev) + i) % party.length];
      if (a.hp <= 0 || a.remove || a.script || !a.visible || a.state === 'hurt') continue;
      select(W, a);
      W.swapCd = 0.6;
      a.invuln = Math.max(a.invuln, 0.22);
      G.fx.spark(a.x, a.y - 27, kits[a.cid].color, 6);
      G.audio.sfx('pop', 0.55);
      return;
    }
  }
  function fire(W, p) {
    p.rounds--;
    p.reload = p.rounds ? 0.72 : 1.25;
    p.specialCd = kits.kagura.delay;
    if (p.rounds === 3) G.fx.word('哒哒哒!', p.x, p.y - 55, 0.38);
    p.state = 'volley'; p.stateT = 0;
    p.play('umbrella_shoot', {restart:true});
    // 图集第 1、3、5、7 帧是伞尖亮起的帧。弹道起点和判定分开，贴身敌人也可命中。
    p.animT = 1 / p.a.fps;
    W.shoot(p, bullet, {offset: 26, z: 25});
  }
  G.skills = {
    kits, kick,
    begin(W, lead, allies) {
      W.party = [lead, ...allies.filter(a => teamIds.includes(a.cid))];
      W.swapCd = 0;
      W.party.forEach(reset);
    },
    restore(W, lead) {
      if (W.player !== lead) {
        if (lead.hp <= 0) lead.hp = Math.ceil(lead.maxHp * 0.6);
        select(W, lead);
      }
      W.party = [];
      if (['volley', 'evade'].includes(lead.state)) { lead.state = 'idle'; lead.play(lead.idleAnim); }
    },
    tick(W, dt) {
      for (const a of W.party || []) {
        a.specialCd = Math.max(0, a.specialCd - dt);
        a.dodgeCd = Math.max(0, a.dodgeCd - dt);
        if (a.rounds < 6 && (a.reload -= dt) <= 0) {
          a.rounds = 6;
          if (a === W.player) G.audio.sfx('blip', 0.32, 1.4);
        }
      }
      W.swapCd = Math.max(0, W.swapCd - dt);
      if (W.free && W.party && G.input.hit('swap')) rotate(W);
    },
    ground(W, p, mx, my) {
      const I = G.input, kit = kits[p.cid];
      if (I.hit('dodge') && !p.dodgeCd) {
        p.dodgeCd = 0.92; p.state = 'evade'; p.stateT = 0; p.invuln = Math.max(p.invuln, 0.18);
        p.dx = mx || (my ? 0 : -p.facing); p.dy = my;
        p.play('run', {restart:true, speed:1.75});
        G.fx.dust(p.x, p.y, 5); G.audio.sfx('whoosh', 0.45);
        return true;
      }
      if (I.isDown('guard') || !kit || p.specialCd || !(I.hit('skill') || (p.cid === 'kagura' && I.isDown('skill')))) return false;
      if (p.cid === 'kagura') {
        if (!p.rounds) return false;
        fire(W, p);
      } else {
        p.specialCd = kit.delay;
        W.startAttack(p, p.cid === 'shinpachi' ? shout : dash);
        G.fx.dust(p.x, p.y, 4);
      }
      return true;
    },
    motion(W, p, dt, mx, my) {
      if (!W.free || !W.combat) { p.state = 'idle'; p.play(p.idleAnim); return; }
      if (p.state === 'evade') {
        const v = 205 * dt / Math.hypot(p.dx, p.dy);
        W.move(p, p.dx * v, p.dy * v * 0.65);
        if (p.stateT >= 0.22) { p.state = 'idle'; p.play(p.idleAnim); }
        return;
      }
      if (mx) p.facing = mx;
      W.move(p, mx * 30 * dt, my * 36 * dt);
      if (p.stateT >= 0.1 && (!G.input.isDown('skill') || !p.rounds || G.input.isDown('guard'))) {
        p.state = 'idle'; p.play(p.idleAnim);
      } else if (!p.specialCd && p.rounds && G.input.isDown('skill')) fire(W, p);
    },
    attack(W, p, dt) {
      if (p.atk === dash && p.stateT <= 0.21) W.move(p, p.facing * 196 * dt, 0);
      if (p.atk === shout && p.stateT >= 0.08 && !p.fired.has('voice')) {
        p.fired.add('voice');
        G.fx.word('喂!!', p.x, p.y - 55);
        G.audio.sfx('impact', 0.48);
        for (const s of W.shots) {
          if (s.side !== 'enemy' || Math.abs(p.x-s.x)>54 || Math.abs(p.y-s.y)>16) continue;
          s.dead = true;
          G.fx.spark(s.x, s.y - s.z, '#ffe38b', 6);
        }
        W.shots = W.shots.filter(s => !s.dead);
      }
    },
    dive(p) {
      p.air = p.diving = true; p.atk = kick; p.vz = -84; p.hitList.clear();
      p.play('dropkick', {restart:true, speed:kick.fps / p.atlas.anim('dropkick').fps});
      G.audio.sfx('whoosh', 0.6);
    },
    perfect(p) {
      if (p.team !== 'player' || p.stateT > 0.16) return false;
      p.rounds = 6; p.specialCd = p.dodgeCd = 0; p.invuln = 0.23;
      G.fx.spark(p.x, p.y - 24, '#97f9ff', 10);
      G.fx.text('完美格挡', p.x, p.y - 57, {vy:-15, life:0.6, color:'#b9ffff'});
      return true;
    },
    hud(g, W, p) {
      if (!W.combat) return;
      const kit = kits[p.cid];
      const slots = [];
      if (kit) slots.push(['U '+kit.name, p.cid === 'kagura' ? p.rounds / 6 : 1 - p.specialCd / kit.delay, kit.color]);
      slots.push(['I 闪身', 1 - p.dodgeCd / 0.92, '#8beaca']);
      if (W.party && W.party.length > 1) slots.push(['Q 换人', 1 - W.swapCd / 0.6, '#ffd36b']);
      slots.forEach(([label,fill,color],i) => {
        const x = 192 - slots.length*24 + i*48;
        G.box(g,x,30,46,18,{fill:'rgba(14,16,28,0.86)'});
        G.f12.draw(g,label,x+23,31,fill>0?color:'#9d9cad',{align:'center'});
        g.fillStyle = color;
        for(let j=0;j<6;j++) if (fill*6 >= j+1) g.fillRect(x+3+7*j,44,5,2);
      });
    },
  };
})(window.G);
