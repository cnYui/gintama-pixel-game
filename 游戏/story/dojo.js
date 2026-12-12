// 独立三连战。复用剧情战斗的倒地重试流程，不进入章节通关与存档代码。
'use strict';
(function (G) {
  const roster = [
    ['kagura', '神乐', '按住 U 连射，空中 U 飞踢'],
    ['gintoki', '银时', 'U 突进，冲到对手面前'],
    ['shinpachi', '新八', 'U 吐槽，打飞身边的对手'],
  ];

  G.runDojo = async function (run) {
    let pick = 0;
    for (;;) {
      G.world.player = new G.Actor(roster[pick][0], 104, 174, {id:'player', team:'player'});
      await G.S.setStage({id:'practice', bg:'dojo', x0:0, x1:384, yMin:155, yMax:193}, {fade:false});
      pick = await G.ui.openMenu('万事屋三连战', [...roster.map(r => r[1] + '　' + r[2]), '回到标题'], {idx:pick, escIndex:3});
      if (G.runId !== run) return;
      if (pick === 3) { G.goTitle(); return; }
      const [cid, name, help] = roster[pick];
      const W = G.world;
      const p = W.player = new G.Actor(cid,104,174,{id:'player',name,team:'player',speed:76});
      const st = W.stage;
      st.actors = [p];
      for (const [id, label] of roster) {
        if (id === cid) continue;
        const a = st.add(new G.Actor(id,22 + 26 * (st.actors.length-1),155 + 10 * st.actors.length,{name:label}));
        if (id === 'kagura') { a.ranged = 80; a.allyMoves = [G.MOVES.E_GUN]; }
      }
      await G.S.fight({
        arena:[4,380], allies:roster.map(r=>r[0]).filter(id=>id!==cid), allyHp:80,
        waves:[
          [{cid:'_yakuza0',hp:60,y:174}],
          [{cid:'_yakuza1',hp:45,side:'left'}, {cid:'_yakuza2',hp:65,side:'right',moves:['E_HEAVY']}],
          [{cid:'kamui',name:'神威',hp:165,boss:true,speed:68,moves:['E_PUNCH','E_HEAVY']},
           {cid:'_yakuza1',hp:45,side:'left'}],
        ],
        onWave: async (S,i) => {
          G.ui.hints = [];
          S.hint(['1 / 3　' + help, '2 / 3　Q 换人　I 闪身', '3 / 3　对手出招时按 L 完美格挡'][i],3);
        },
      });
      if (G.runId !== run) return;
      const again = await G.ui.openMenu('三连战过关', ['再战 / 换人','回到标题'], {note:'用时 ' + W.fightT.toFixed(1) + ' 秒',escIndex:1});
      if (G.runId !== run) return;
      if (again) { G.goTitle(); return; }
    }
  };
})(window.G);
