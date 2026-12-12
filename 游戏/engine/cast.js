// 仅替换绘制帧。保留旧图集作为剧情时钟，兼容章节里按原帧数安排的台词和镜头。
'use strict';
(function (G) {
  const cycles = new Set(['idle','walk','run','run_away','talk','umbrella_open','dodge']);
  const variants = /^(idle|walk|talk|run|jump|point|land|thrust|ready|guard|attack|sit|bow|wave|hit|cry|shout)_(angry|happy|deadpan|sad|smug|shout|determined|normal|shock|open_eyes|open|cry)$/;
  function type(a) {
    const id='cast_'+(a.anim==='kneel_sil_redeyes'?'grunt__s08':a.cid);
    return G.D.chars[id] && !a.ride ? id : null;
  }
  G.cast = {
    // 首页与各比例封面共用同一个待机帧。神乐保持原比例，另两人按她的头宽排版。
    drawTitle(g,id,im,c,f) {
      const [cw,ch]=c.cell,[px,py]=c.pivot, sx=f*cw, sy=c.animations.idle.row*ch;
      if (id==='kagura') {
        g.drawImage(im,sx,sy,cw,ch,-2*px,-2*py,2*cw,2*ch);
        return;
      }
      const neck=36, scale=id==='gintoki'?1.5:1.625;
      const top=-2*c.height, split=top+Math.round((neck-(py-c.height))*scale);
      const w=Math.round(cw*scale),h=Math.round(neck*scale);
      g.drawImage(im,sx,sy+neck,cw,py-neck,-2*px,split,2*cw,-split);
      g.drawImage(im,sx,sy+py,cw,ch-py,-2*px,0,2*cw,2*(ch-py));
      g.drawImage(im,sx,sy,cw,neck,-Math.round(px*scale),split-h,w,h);
    },
    // 从同一张首帧取脸，避免在对话和战斗 HUD 里缩回旧版比例。
    portrait(g,cid,x,y,w,h) {
      const id='cast_'+cid, meta=G.D.chars[id];
      if (!meta || !meta.face) return false;
      const at=G.atlas(id);
      if (!G.ready(at.img)) return false;
      const [sx,sy,sw,sh]=meta.face,scale=Math.min(w/sw,h/sh);
      const dw=Math.round(sw*scale),dh=Math.round(sh*scale);
      g.drawImage(at.img,sx,sy,sw,sh,x+Math.round((w-dw)/2),y+h-dh,dw,dh);
      return true;
    },
    height(a) {
      const id=type(a);
      return id ? G.D.chars[id].height : a.atlas.py-4;
    },
    draw(a,g,x,y,opts) {
      const id=type(a), frame=a.frameIndex();
      let name=a.state==='evade'?'dodge':a.anim;
      if (id) {
        const atlas=G.atlas(id);
        if (name.startsWith(a.cid+'_')) name=name.slice(a.cid.length+1);
        if (name==='battle_idle') name='idle';
        if (name==='aim' && a.cid==='kagura') name='umbrella_shoot';
        if (!atlas.has(name)) name=name.replace(variants,'$1');
        if (atlas.m.aliases && atlas.m.aliases[name]) name=atlas.m.aliases[name];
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
