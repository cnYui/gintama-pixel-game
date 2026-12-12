// 标准手柄不覆盖键盘和触摸状态。菜单与战斗切换时，先松开按键再重新触发。
'use strict';
(function (G) {
  const input=G.input;
  let prev=[], mode='', muted=new Set();
  input.pad={};
  G.pollPad=()=>{
    if(!navigator.getGamepads)return;
    let pad;
    try { pad=Array.from(navigator.getGamepads()).find(x=>x && x.mapping==='standard'); }
    catch (ignored) { return; }
    const active={};
    if(!pad || document.hidden) { input.pad=active; prev=[]; return; }
    const fight=G.world && G.world.combat && G.world.free && !G.ui.blocking();
    const context=fight?'battle':G.ui.blocking()?'ui':(G.scene && G.scene.name);
    const down=pad.buttons.map(b=>b.pressed);
    if(mode!==context) {
      muted=new Set(prev.map((held,i)=>held?i:-1).filter(i=>i>=0));
      mode=context;
    }
    prev=down.slice();
    for(const i of muted) {if(!down[i]) muted.delete(i);else down[i]=false;}
    const [x=0,y=0]=pad.axes;
    const actions=[fight?'jump':'ok',fight?'dodge':'pause','attack','skill','swap','guard','guard','skill','back','pause',null,null,'up','down','left','right'];
    if(Math.hypot(x,y)>.18) {
      if(Math.abs(x)>.28)down[x>0?15:14]=true;
      if(Math.abs(y)>.28)down[y>0?13:12]=true;
    }
    actions.forEach((a,i)=>{
      if(!a || !down[i])return;
      active[a]=true;
      if(!input.pad[a]){input.hits[a]=true;G.audio.unlock();}
    });
    input.pad=active;
  };
})(window.G);
