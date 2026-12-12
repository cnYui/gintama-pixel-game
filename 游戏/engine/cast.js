// 仅替换绘制帧。保留旧图集作为剧情时钟，兼容章节里按原帧数安排的台词和镜头。
'use strict';
(function (G) {
  const cycles = new Set(['idle','walk','run','run_away','talk','umbrella_open','dodge']);
  const variants = /^(idle|walk|talk|run|jump|point|land|thrust|ready|guard|attack|sit|bow|wave|hit|cry|shout)_(angry|happy|deadpan|sad|smug|shout|determined|normal|shock|open_eyes|open|cry)$/;
  const skins = {toshi:'hijikata'};
  function type(a) {
    const id='cast_'+(skins[a.cid] || a.cid);
    return G.D.chars[id] && !a.ride ? id : null;
  }
  G.cast = {
    height(a) {
      const id=type(a);
      return id ? G.D.chars[id].height : a.atlas.py-4;
    },
    draw(a,g,x,y,opts) {
      const id=type(a), frame=a.frameIndex();
      let name=a.state==='evade'?'dodge':a.anim;
      if (id) {
        const atlas=G.atlas(id);
        if (name==='battle_idle') name='idle';
        if (name==='aim' && a.cid==='kagura') name='umbrella_shoot';
        if (!atlas.has(name)) name=name.replace(variants,'$1');
        if (atlas.has(name)) {
          const clip=atlas.anim(name);
          let f=frame;
          if (name==='dodge') f=Math.min(clip.frames-1,Math.floor(a.stateT*clip.fps));
          else if (cycles.has(name) && a.frozen==null) f=Math.floor(a.animT*clip.fps*a.animSpeed)%clip.frames;
          else if (clip.frames!==a.a.frames) f=Math.floor(frame*clip.frames/a.a.frames);
          atlas.draw(g,name,f,x,y,opts);
          return;
        }
        // 稀有剧情姿态（如骑车、特写道具）由原片图集提供。
        opts.scale*=Math.min(1.55,G.D.chars[id].height/Math.max(26,a.atlas.py-9));
      }
      a.atlasFor(a.anim).draw(g,a.anim,frame,x,y,opts);
    },
  };
})(window.G);
