// 仅替换绘制帧。保留旧图集作为剧情时钟，兼容章节里按原帧数安排的台词和镜头。
'use strict';
(function (G) {
  const cycles = new Set(['idle','walk','run','run_away','talk','umbrella_open','dodge']);
  const variants = /^(idle|walk|talk|run|jump|point|land|thrust|ready|guard|attack|sit|bow|wave|hit|cry|shout)_(angry|happy|deadpan|sad|smug|shout|determined|normal|shock|open_eyes|open|cry)$/;
  // 独立分镜与战斗共用角色选择。带文字牌、双人合成或独立道具的演出仍按原片图层渲染。
  const actions={
    scooter_nosepick:'sit',sit_shocked:'sit',sit_cry_wallet:'sit',cower:'kneel',crouch:'kneel',duck:'kneel',
    needle:'throw',throw_kunai:'throw',shoot:'throw',charge:'run',charge_angry:'run',leap:'jump',super_punch:'punch',
    run_katana:'run',skid:'dodge',shove:'punch',stand_guard:'guard',regen:'ready',stand:'idle',
    crumple:'kneel',crumble:'kneel',laugh:'cheer',hiss:'shout',drink:'think',fan:'wave',smoke:'idle',
    open_eyes:'idle',draw:'ready',otaku_cheer:'cheer',headbutt:'punch',sit_rail:'sit',ready_low:'guard',
    sit_dark:'sit',kneel_hurt:'kneel',smoke_sit:'sit',crouch_sad:'kneel',idle_cold_smile:'idle',
    sit_afro:'idle_afro',point_afro:'idle_afro',hit_afro:'idle_afro',draw_afro:'idle_afro',
    stab_down:'attack',attack_air:'attack',attack_bind:'attack',thrust_glow:'thrust',attack_glow:'attack',
    run_glow:'run',ready_glow:'ready',guard_brace:'guard',kick_tilt:'kick',idle_dark:'idle',ready_dark:'ready',
    jump_sword:'jump',kneel_reach:'kneel',lock:'guard',bladelock:'guard',walk_love:'walk',point_sky:'point',
    frozen:'idle',stalk_nobush:'idle',lie_wave:'lie',kneel_bokuto_sad:'kneel',kneel_bokuto_angry:'kneel',
    umbrella_sad:'umbrella_open',hit_frozen:'hit',walk_sad:'walk',laugh_noha:'cheer',idle_cry:'cry',
    lie_dead:'lie',stop:'guard',dangle:'fly',shock_hurt:'hit',idle_bokuto:'idle',flee:'run'
  };
  function replacement(atlas,cid,action){
    let key=action.startsWith(cid+'_')?action.slice(cid.length+1):action;
    if(key==='battle_idle')key='idle';
    if(key==='aim'&&cid==='kagura')key='umbrella_shoot';
    if(!atlas.has(key))key=actions[key]||key.replace(variants,'$1');
    if(!atlas.has(key))key=key.replace(/_loop$/,'');
    return atlas.has(key)?(atlas.m.aliases[key]||key):null;
  }
  function type(a) {
    const id='cast_'+(a.anim==='kneel_sil_redeyes'?'grunt__s08':a.cid);
    return G.D.chars[id] ? id : null;
  }
  G.cast = {
    tip(a) {
      const clip=G.D.chars.cast_kagura.animations.umbrella_shoot;
      const f=Math.min(clip.frames-1,Math.floor(a.frameIndex()*clip.frames/a.a.frames));
      const point=clip.tips[f];
      return {offset:point[0],z:point[1]};
    },
    sheet(cid) {return G.atlas(G.D.chars['cast_'+cid]?'cast_'+cid:cid);},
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
        name=replacement(atlas,a.cid,name);
        if (name) {
          const clip=atlas.anim(name);
          let f=frame;
          if (name==='dodge' && a.state==='evade') f=Math.min(clip.frames-1,Math.floor(a.stateT*clip.fps));
          else if (cycles.has(name) && a.frozen==null) f=Math.floor(a.animT*clip.fps*a.animSpeed)%clip.frames;
          else if ((a.state==='attack'||a.diving) && a.atk && a.frozen==null && name!=='umbrella_shoot' && clip.frames>=6) f=Math.min(frame,clip.frames-1);
          else if (clip.frames!==a.a.frames) f=Math.floor(frame*clip.frames/a.a.frames);
          atlas.draw(g,name,f,x,y,opts);
          return;
        }
        // 稀有剧情姿态（如带字牌、特写道具）由原片图集提供。
        opts.scale*=Math.min(1.55,G.D.chars[id].height/Math.max(26,a.atlas.py-9));
      }
      a.atlasFor(a.anim).draw(g,a.anim,frame,x,y,opts);
    },
  };
})(window.G);
