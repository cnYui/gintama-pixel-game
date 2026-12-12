export const poses=["gintoki_kid:sit gintoki_kid:sit_sleep gintoki_kid:eat katsura_kid:sit_read katsura_kid:sit_laugh takasugi_kid:sit_angry shouyou:offer shouyou:kneel_bound takasugi__young:kneel_bound_angry katsura:kneel_bound_sad gintoki_kid:shoulder_bokuto takasugi_kid:run_bokuto_up","gintoki:soot_daze hijikata:idle_afro shigeshige:sit_blink shigeshige:sit_haircut gintoki:barber_hold okita:nap kagura:sukonbu_sit kagura:parasol_walk kamui:walk_umbrella hinowa:sit_cushion takasugi:sit_rail_norail hasegawa:box_cry","ito:kneel_smile toshi:figure yamazaki:badminton okada_nizo:benizakura housen:shock_hurt umibozu:umbrella_open kondo:stalk otae:eat_dango katsura_short:bomb shinpachi__apron:waiter otsu:sing tama:mop"].map(r=>r.split(" "));
const heights=[
 33,33,33,33,33,33,53,44,41,43,39,39,
 55,56,42,42,52,37,38,57,58,43,42,41,
 43,52,49,52,57,58,49,48,52,49,48,49];
const feet=[
 .62,.62,.5,.5,.5,.5,.43,.5,.5,.5,.57,.54,
 .5,.5,.5,.5,.44,.5,.5,.38,.43,.5,.47,.5,
 .52,.39,.36,.28,.53,.35,.5,.46,.36,.42,.5,.34];
export function storyFrames({load,cut,save,ids}){
 const scenes={},reviews=[],pals=[];
 poses.forEach((group,n)=>{
  const art=load('act-'+n+'.png');
  const approved=n===0?null:load('scene'+n+'.png');
  group.forEach((key,k)=>{
   const [cid,name]=key.split(':'),i=ids.indexOf(cid);
   const j=n*12+k,row=Math.floor(k/6),x=k%6*362;
   const source=['gintoki','kagura','shinpachi__apron'].includes(cid)?approved:art;
   const f=cut(source,i,[x,row*362,x+362,row*362+362],heights[j],feet[j]);
   (scenes[cid]??={})[name]=f;
   if(!(k%6)){reviews.push([]);pals.push([])}
   reviews.at(-1).push(f);pals.at(-1).push(i);
  });
 });
 save('story-pixels.png',reviews,pals);
 return scenes;
}
// 相同服装与姿势共享底图，带道具的复杂演出继续使用分镜原帧。
export const variants={
 gintoki_kid:{eat_shock:'eat',sit_crushed:'sit_sleep',idle_bokuto:'shoulder_bokuto',guard_bokuto:'guard',attack_bokuto:'attack',kneel_reach:'kneel',reach:'wave'},
 katsura_kid:{sit:'sit_read',sit_shock:'sit_read'},
 takasugi_kid:{sit:'sit_angry',sit_shock:'sit_angry',jump_bokuto_up:'run_bokuto_up',hit_frozen:'hit'},
 shouyou:{kneel_bound_cry:'kneel_bound',idle_bound:'idle',idle_bound_smile:'idle',walk_bound:'walk'},
 takasugi__young:{kneel_bound_shout:'kneel_bound_angry'},
 katsura:{kneel_bound_shock:'kneel_bound_sad'},
 gintoki:{soot_cough:'soot_daze',soot_wail:'soot_daze',soot_shout:'soot_daze',barber_snip:'barber_hold',barber_sleepy:'barber_hold',barber_shock:'barber_hold'},
 hijikata:{shock_afro:'idle_afro'},
 shigeshige:{sit_haircut_shock:'sit_haircut'},
 kagura:{umbrella_shoot_aim:'umbrella_shoot',ready_aim:'umbrella_shoot',poke:'thrust',crouch:'kneel'},
 hinowa:{sit:'sit_cushion',sit_talk:'sit_cushion'},
 takasugi:{sit_rail_norail_smug:'sit_rail_norail'},
 okada_nizo:{ready_evil:'benizakura',shadow_walk:'walk',shadow_idle:'idle',attack_evil:'attack',guard_evil:'guard',thrust_evil:'thrust'},

 toshi:{idle_gloom:'idle'},yamazaki:{idle_dead:'idle'},
 shiroyasha:{battle_idle_angry:'idle',battle_idle_sad:'idle',battle_idle_shock:'idle'}
};
