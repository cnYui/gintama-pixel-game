import {dressCast,models} from './models.mjs';
import {chain,dimensions,layerOrder,register,specialRig} from './skeleton.mjs';
// 角色分片、骨点与动作帧。基准图和特殊动作均来自同目录生图稿。
import {storyFrames,variants} from './story.mjs';
import {titles,sizes} from './extras.mjs';
import {writeFileSync} from 'node:fs';
import {ids, heights, magick, save, load, blank, cut, cast, umbrella, pets} from './source.mjs';

const originals=cast(), parasol=umbrella(), pair=load('pair.png');
const scenes=storyFrames({load,cut,save,ids});
const animal=pets(),iCloak=ids.indexOf('gintoki__cloak');
const out='../../游戏/assets/cast/';
const records={}, contract={};
const neck=[35,35,34,34,35,35,34,34,34,34,34,34,33];
const shoulder=[32,33,32,32,32,33,33,33,32,33,34,32,33];
const hand=[48,48,47,47,47,48,47,47,47,47,47,47,45];
const hip=[48,49,47,47,47,50,48,49,48,49,47,48,47];
neck.push(...Array(12).fill(36));
shoulder.push(...Array(12).fill(31));
hand.push(...Array(12).fill(48));
hip.push(...Array(12).fill(48));
const blade=[0,1,2,3,4,6,7,11,16,19,20,21,22,24];
for(const [j,h] of sizes.entries()){
  const small=h<=40;
  neck.push(59-Math.round(h*.47));
  shoulder.push(small?34:32);hand.push(small?50:48);hip.push(small?50:48);
  if([6,7,8,9,10,12,13,18,19,20,21].includes(j))blade.push(j+25);
}
function dot(dst,x,y,c){
 x=Math.round(x);y=Math.round(y);
 if(y>=0&&y<64&&x>=0&&x<80) dst[y][x]=c;
}
function stroke(dst,a,b,c,k=1){
 const [x,y]=a,n=Math.ceil(Math.max(Math.abs(x-b[0]),Math.abs(y-b[1]),1));
 for(let j=0;j<=n;j++)for(let h=0;h<k;h++)for(let w=0;w<k;w++)
   dot(dst,x+(b[0]-x)*j/n+w-(k>>1),y+(b[1]-y)*j/n+h-(k>>1),c);
}
function overlay(dst,src,dx=0,dy=0){
 src.forEach((row,y)=>row.forEach((v,x)=>{if(v>=0)dot(dst,x+dx,y+dy,v)}));return dst;
}
function shift(src,x,y){return overlay(blank(),src,x,y)}
// 银时、新八使用确认的小头突进帧。裁掉下颌旁的衣领，脚点和人物总高不变。
// 把增加的长度给肩到腰的躯干，走跑、闪身、受击都绑定同一颗头。
function bindSmallHeads(){
 const specs=[
   {x:36,y:12,w:25,h:21,neck:27,trim:[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,9,12]},
   {x:36,y:15,w:23,h:19,neck:28,trim:[]}
 ];
 for(const [i,s] of specs.entries()){
   const model=pairFrames(i)[2],original=originals[i],out=blank();
   const left=38-Math.floor(s.w/2);
   for(let y=0;y<s.h;y++)for(let x=s.trim[y]||0;x<s.w;x++)
     out[59-heights[i]+y][left+x]=model[s.y+y][s.x+x];
   if(i===1)out[28][49]=-1; // 去掉突进帧右腕轮廓最上方的孤点。
   for(let y=s.neck+1;y<59;y++){
     const sy=y>=48?y:36+Math.floor((y-s.neck-1)*12/(47-s.neck));
     out[y]=original[sy].slice();
   }
   // 颈部在侧脸下方，防止步态转向时衣领和下巴之间露底。
   for(let x=36;x<=41;x++)if(out[s.neck][x]<0)out[s.neck][x]=x===36?0:6;
   originals[i]=out;
   neck[i]=s.neck;
   hand[i]=46;
 }
 // 围裙新八和摘帽银时也使用本体的头。斗篷高领和围裙保留各自配色。
 for(const [variant,base] of [['shinpachi__apron',1],['gintoki__cloak',0]]){
   const i=ids.indexOf(variant),src=originals[i],out=blank();
   const model=originals[base],bottom=neck[base];
   for(let y=0;y<=bottom;y++)for(let x=0;x<80;x++){
     const value=model[y][x];
     out[y][x]=base===0?({9:16,10:15,11:14,12:3,13:3,14:17,15:17}[value]??value):
                         ({9:9,10:10,11:1,12:13,13:14,14:14,15:10}[value]??value);
   }
   const old=neck[i]+1;
   for(let y=bottom+1;y<59;y++){
     const sy=y>=48?y:old+Math.floor((y-bottom-1)*(48-old)/(47-bottom));
     out[y]=src[sy].slice();
   }
   originals[i]=out;neck[i]=bottom;hand[i]=46;
 }
 dressCast({ids,heights,originals,neck,shoulder,hand,hip,load,cut});
 save('idle.png',[originals],[originals.map((_,j)=>j)]);
}
bindSmallHeads();
const bindings=ids.map((_,i)=>dimensions(heights[i],neck[i],hip[i],hand[i],shoulder[i]));
function pose(i,kind,phase=0){
 const src=originals[i], dst=blank(), k=i===12;
 const fast=kind==='run'||kind==='dodge',step=fast?8:5;
 const walk=fast||kind==='walk',jump=kind==='jump',hit=kind==='hit';
 const kick=kind==='kick', wind=kind==='wind', strike=kind==='punch'||kind==='drive'||kind==='upper';
 const lean=kick?-3:wind?-3:strike?(kind==='drive'?5:3):kind==='dodge'?[3,7,4][phase]:fast?3:hit?-4:kind==='bow'?4:0;
 const bob=kick?1:wind?2:kind==='dodge'?[2,4,2][phase]:walk?[0,1,0,-1,0,1,0,-1][phase]:kind==='sit'?6:kind==='down'?3:hit?2:0;
 const headX=lean,headY=bob+(kind==='dodge'?5:kind==='bow'?4:kind==='down'?2:0);
 const top=neck[i], sx=shoulder[i], h=hip[i],sleeve=i===0||i===12;
 const fist=hand[i], bones={};
 const armTop=top+3;
 const legLen=bindings[i].leg;
 bones.spine=[[38,h-2+bob],[38+lean*.6,armTop+bob],[38+headX,top+headY],[38+headX,Math.round((top+59-heights[i])/2)+headY]];
 const skin=i===18?13:i===23?11:5;
 function arm(side){
   const near=side<0;
   const start=[(near?sx:43)+lean*.6,armTop+bob];
   const len=bindings[i].arm;
   const swing=walk?(near?1:-1)*[1,.65,0,-.65,-1,-.65,0,.65][phase]*(fast?8:5):0;
   const dx=kind==='point'?(near?-2:12):wind?(near?6:-6):kick?(near?-7:5):strike?(near?-3:kind==='upper'?6:14):kind==='guard'?(near?9:4):kind==='shout'?(near?-7:6):
       kind==='wave'&&!near?6:kind==='dodge'?-9:jump?(near?-6:7):hit?(near?-6:5):swing+(near?-1:2);
   const up=kind==='guard'||kind==='ready'||kind==='wave'&&!near;
   const dy=(up?-1:1)*Math.max(0,Math.sqrt(Math.max(0,(2*len-.4)**2-dx*dx))-(up?4:0)-(fast&&dx>0?3:0));
   const aim=(strike||kind==='point')&&!near?(kind==='upper'?-12:kind==='drive'?0:-2):wind&&!near?-5:dy;
   const [,elbow,end]=chain(start,[start[0]+dx,start[1]+aim],len,-1);
   bones[near?'nearArm':'farArm']=[start,elbow,end];
   const c=i>=25?9:i>=13?([1,9,10,1,9,9,1,1,1,1,16,2][i-13]):k?13:[1,9,1,1,1,10,9,12,13,2,13,9][i], shade=i>=25?10:i>=13?c:k?12:[2,10,2,2,2,11,10,11,12,1,14,10][i];
   stroke(dst,start,elbow,0,6);stroke(dst,elbow,end,0,5);
   stroke(dst,start,elbow,c,4);stroke(dst,elbow,end,sleeve?skin:shade,3);
   const cuff=sleeve?elbow:[end[0]*.8+elbow[0]*.2,end[1]*.8+elbow[1]*.2];
   stroke(dst,[cuff[0]-1,cuff[1]],[cuff[0]+1,cuff[1]],k?15:i>=2&&i<=4?16:shade);
   stroke(dst,end,end,0,5);stroke(dst,end,end,skin,3);dot(dst,end[0]-1,end[1]+1,6);
 }
 function leg(side){
   const near=side<0, n=(phase+(near?4:0))%8;
   const start=[38+side*3,h-2+bob];
   const stride=walk?[1,.5,0,-.5,-1,-.5,0,.5][n]*step:kind==='down'?side*3:jump?side*4:side*2;
   const lift=walk?[0,0,0,0,0,3,5,2][n]*(fast?1.25:1):jump?(near?6:2):0;
   const planted=!jump&&!lift&&!(kick&&!near);
   const goal=kick&&!near?[60,h-4]:[38+side*3+stride+(strike&&!near?4:0),55-lift];
   const [,knee,end]=chain(start,goal,legLen,1,planted);
   bones[near?'nearLeg':'farLeg']=[start,knee,end];bones[near?'nearContact':'farContact']=planted;
   const trouser=i>=25?11:i>=13?(i===14?10:i===17?9:1):[1,11,1,1,1,10,13,11,9,1,13,13,2][i];
   stroke(dst,start,knee,0,7);stroke(dst,knee,end,0,6);
   stroke(dst,start,knee,near?trouser:1,5);stroke(dst,knee,end,near?trouser:1,4);
   if(k)stroke(dst,end,end,skin,2);
   // 鞋子保留各自原稿像素。
   for(let y=55;y<=58;y++)for(let x=near?27:38;x<(near?38:50);x++){
     if(src[y][x]>=0)dot(dst,end[0]+x-(near?33:43),end[1]+y-55,src[y][x]);
   }
 }
 const cloak=i===47||i===48;
 const fresh=models.has(ids[i]);
 // 束发、长发、围巾和刀鞘横跨原袖子区域，单独留在身体后方。
 const trailing=fresh&&[6,10,11,27,29,34,35,37,38,39,40,43,44,45,46].includes(i);
 const robe=fresh&&[5,6,7,8,9,11,26,32,35,36,37,38,39,41,46,55,56,57,58].includes(i);
 arm(1);
 leg(1);leg(-1);
 for(let y=top;y<(robe?55:h+5);y++)for(let x=18;x<56;x++){
   const val=src[y][x];
   const skirt=[26,29,32,35,36,37,38,39,41,46,47,48,55,56,57,58].includes(i)||[0,1,5,6,7,8,9,11].includes(i);
   if(robe&&y>=h+1){
     if(y<54&&val>=0&&x>=28&&x<=48)dot(dst,x+Math.round(lean*.25),y+bob,val);
     continue;
   }
   if(y>=h+(skirt?4:1)&&!(k&&x<29))continue;
   if(fresh&&!cloak&&y>=armTop-1&&y<=fist+2&&x<=sx+2){
     // 补齐肩线到腰带之间的躯干内侧。旧手腕随手臂贴图一起移走。
     const tx=x+lean*Math.max(0,(h-y)/(h-top));
     if(x>=sx){
       const fill=src[y][sx+3];
       dot(dst,tx,y+bob,x===sx?0:fill>=0&&fill!==5&&fill!==6?fill:1);
     }else if(trailing&&x<sx-2&&val>=0&&![5,6].includes(val)){
       dot(dst,tx,y+bob,val);
     }
     continue;
   }
   if(fresh&&!cloak&&x>=44&&y>=fist-3&&y<=fist+2&&x<50)continue;
   if(!cloak&&y>=armTop&&y<=fist+1&&((x>=sx-4&&x<=sx+2)||(x>=44&&x<48&&y>=fist-3))) {
     if((x>=sx&&x<=sx+2)||(i>=25&&x>=sx-4&&x<sx&&[37,38,39,40,43,44,45,46].includes(i)&&y>=fist-4&&val>=0))dot(dst,x+lean*.5,y+bob,src[y][sx+3]>=0?src[y][sx+3]:1);
     continue;
   }
   if(val>=0)dot(dst,x+lean*Math.max(0,(h-y)/(h-top)),y+bob,val);
 }
 if(!cloak||strike||kind==='wave')arm(-1);
 else bones.nearArm=chain([sx+lean*.6,armTop+bob],[sx+lean*.6-1,fist+bob],bindings[i].arm,-1);
 const paintHead=()=>{for(let y=0;y<=top;y++)for(let x=15;x<61;x++)if(src[y][x]>=0)dot(dst,x+headX,y+headY,src[y][x]);};
 if(!fresh)paintHead();
 if(strike && blade.includes(i)&&bones.farArm){
   const [x,y]=bones.farArm[2];
   const tip=kind==='upper'?[x+10,y-17]:[Math.min(77,x+19),y+(kind==='drive'?0:5)];
   bones.prop=[[x,y],tip];
   stroke(dst,[x+2,y],tip,0,3);stroke(dst,[x+2,y],tip,4,1);
 }
 if(fresh)paintHead();
 if(kind==='shout')stroke(dst,[44,top-2],[46,top-2],8,2);
 if(kind==='dodge'||fast)for(let j=0;j<3;j++)stroke(dst,[15+j,41+4*j],[23+j,41+4*j],k?17:3);
 return {dst,bones};
}
function pairFrames(i){
 const y=i*392;
 return [0,1,2,3].map((j)=>{
  const x=496*j;
  return cut(pair,i,[x,y,x+495,y+391],heights[i]-[0,4,5,1][j],[.55,.38,.32,.49][j]);
 });
}
function mascots(i,row,idle,breath){
 const [a,b,c,d,e,f]=animal[i-59],dog=i===60;
 const walk=dog?[a,idle,b,idle]:[a,idle,b,breath];
 const run=dog?[a,c,b,d]:[a,d,b,idle];
 const bark=dog?e:c, leap=dog?c:d, attack=dog?f:c;
 row('idle',[idle,breath],2);row('walk',walk,7);row('run',run,10);
 row('dodge',[b,leap,a]);row('guard',[idle]);row('ready',[breath,idle]);
 row('attack',[breath,attack,attack,idle]);row('slash_up',[bark,leap,attack,idle]);row('thrust',[b,leap,attack,idle]);
 row('jump',[leap]);row('land',[a,idle]);row('hit',[bark,b,idle]);row('fly',[leap]);
 row('shout',[idle,bark,bark,idle],7);row('wave',[a,b]);row('bow',[b]);
 row('sit',[e]);row('kneel',[e]);row('punch',[attack,idle]);
 if(dog){
   row('bite',[d,c,f,f,b,idle]);row('bite_loop',[f,shift(f,-1,1),f,b],8);
   row('bark',[idle,e,e,idle],6);
 }else{
   row('sad',[e]);row('sign',[idle,f,f,f],8);row('sign_loop',[f,shift(f,0,-1)],3);
 }
}
// 单独画随身道具。长谷川蹲进纸箱，箱沿挡在衣服前面。
function props(id,idle,breath,make,row) {
 const art=overlay(blank(),idle);
 const line=(x,y,u,v,c,w=1)=>stroke(art,[x,y],[u,v],c,w);
 const rect=(x,y,u,v,c)=>{for(let h=y;h<=v;h++)line(x,h,u,h,c)};
 if(id==='hasegawa'){
   const box=shift(idle,0,5);
   for(let y=0;y<64;y++)for(let x=0;x<80;x++)art[y][x]=y<56?box[y][x]:-1;
   rect(18,39,59,58,0);rect(19,40,58,57,10);rect(19,40,47,57,9);
   rect(18,41,59,44,0);rect(19,42,58,43,13);rect(30,44,34,57,13);
   rect(39,50,45,54,4);line(40,51,44,51,10);line(40,53,43,53,10);
   row('box',[art]);const sad=overlay(blank(),art);
   for(const x of [39,47])stroke(sad,[x,35],[x,39],4,2);
   row('box_cry',[art,sad],3);
 }
 if(id==='ito'){
   line(34,44,42,32,0,6);line(34,44,42,32,9,4);line(41,33,42,31,5,3);
   row('glasses_push',[idle,art,art,art,breath],7);
 }
 if(id==='otsu'){
   line(48,42,50,33,0,4);line(48,42,50,33,3,2);line(50,33,51,33,0,6);line(50,32,51,32,3,4);
   line(45,46,48,40,0,5);line(45,46,48,40,5,3);
   row('sing',[art,shift(art,0,-1),art,breath],6);
 }
 if(id==='tama'){
   line(49,25,57,55,0,4);line(49,25,57,55,16,2);line(50,53,64,53,0,4);
   for(let j=50;j<=64;j+=2){line(j,54,j-1,58,0,3);line(j,54,j-1,57,4,1)}
   line(45,46,53,40,0,5);line(45,46,53,40,5,3);
   row('mop',[art,shift(art,0,-1)],3);
   const blast=make('punch');stroke(blast,[43,39],[68,39],0,5);stroke(blast,[44,39],[68,39],16,2);
   stroke(blast,[68,34],[68,44],0,5);stroke(blast,[68,34],[68,44],9,3);
   for(let j=34;j<=44;j+=2)stroke(blast,[69,j],[73,j],4,1);
   row('mop_shoot',[art,blast,blast,blast,art]);
 }
 if(id==='yamazaki'){
   line(43,41,49,38,0,7);line(43,41,49,38,5,5);
   line(45,36,51,36,0,6);line(45,36,51,36,12,4);line(46,35,50,35,15,2);
   row('anpan',[idle,art,art,breath],4);
 }
 if(id==='gintoki__hooded')row('hood_off',[idle,make('bow'),originals[iCloak],originals[iCloak]],6);
}

const review=[], keyFrames=[];
for(let i=0;i<ids.length;i++){
 const id=ids[i], idle=originals[i], sheet=[],map={},rig=new Map();
 const make=(k,f=0)=>{const p=pose(i,k,f);rig.set(p.dst,p.bones);return p.dst};
 const row=(name,frames,fps=12)=>{
   map[name]={row:sheet.length,frames:frames.length,fps,kind:'loop'};
   sheet.push(frames);
 };
 const breath=idle.map((r,y)=>y<hip[i]?idle[Math.max(0,y-1)]:r);
 if(i===59||i===60) mascots(i,row,idle,breath);
 else if(id==='grunt__s08') {
  row('idle',[idle,breath],2);row('kneel_sil_redeyes',[idle,breath],3);
 } else {
 row('idle',[idle,breath],2);
 const cycle=k=>Array.from({length:8},(_,j)=>make(k,j));
 row('walk',cycle('walk'),12);
 row('run',cycle('run'),16);
 row('dodge',[make('down'),make('dodge',0),make('dodge',1),make('dodge',2),make('down')],22);
 const [rise,fall,drive,guard]=i===12?[parasol[3],parasol[4],parasol[0],parasol[2]]:i<2?pairFrames(i):
    [make('upper'),make('punch'),make('drive'),make('guard')];
 const wind=make('wind'),brace=make('ready'),low=make('down');
 row('guard',[guard]);row('ready',[guard,brace,breath]);
 row('attack',[wind,brace,rise,fall,drive,fall,guard,idle]);
 row('slash_up',[low,fall,rise,rise,brace,wind,guard,idle]);
 row('thrust',[wind,drive,drive,fall,drive,fall,guard,idle]);
 row('jump',[make('jump')]);row('land',[make('down'),make('down'),idle]);
 row('hit',[make('hit'),make('hit'),make('down')]);row('fly',[make('hit'),make('jump')]);
 row('shout',[low,wind,make('shout'),make('wave'),make('shout'),breath]);
 row('wave',[make('wave'),make('shout')]);row('bow',[make('bow')]);
 row('sit',[make('sit')]);row('kneel',[make('down')]);
 row('punch',[guard,wind,make('punch'),make('drive'),make('punch'),brace,idle]);
 row('kick',[make('guard'),low,make('kick'),make('kick'),make('kick'),low,make('guard'),idle],18);
 row('point',[idle,brace,make('point'),make('point')],10);
 row('talk',[idle,make('ready'),breath,make('wave')],4);
 row('cheer',[low,make('wave'),make('shout'),make('wave'),idle],9);
 row('think',[idle,guard,brace,guard],3);
 row('throw',[wind,brace,make('upper'),make('point'),make('drive'),idle],16);
 row('flinch',[make('hit'),low,brace,idle],12);
 // 倒地取收身姿势，按像素转为横卧并落在鞋底基线。
 const fallen=blank();
 for(let y=0;y<64;y++)for(let x=0;x<80;x++)if(low[y][x]>=0)dot(fallen,Math.round(38+y-(59-heights[i]/2)),x,low[y][x]);
 const bottom=fallen.findLastIndex(line=>line.some(v=>v>=0));
 const lie=shift(fallen,0,58-bottom);
 row('lie',[lie]);row('sleep',[lie,shift(lie,0,-1)],2);

 if(i===12){
   row('umbrella_shoot',[parasol[0],parasol[0],parasol[1],parasol[0],parasol[1],parasol[0],parasol[1],parasol[0]]);
   row('umbrella_open',[parasol[2]]);
   row('dropkick',[make('jump'),make('jump'),...Array(6).fill(parasol[5])]);
 }
 if(i>=25)props(id,idle,breath,make,row);
 }
 // 分镜专用动作保留逐个角色的服装、表情和道具。已有动作占用原行。
 for(const [name,frame] of Object.entries(scenes[id]??{})){
   const walking=['parasol_walk','walk_umbrella','run_bokuto_up'].includes(name);
   const frames=[frame];
   if(walking){
     for(let j=1;j<8;j++){
       const legs=sheet[map[name==='run_bokuto_up'?'run':'walk'].row][j];
       const bob=[0,1,0,-1,0,1,0,-1][j];
       const step=shift(frame,0,bob);
       for(let y=51+bob;y<64;y++)step[y]=legs[y];
       frames.push(step);
     }
   }else{
     const second=frame.map((r,y)=>y<47?frame[Math.max(0,y-1)]:r);
     frames.push(second);
   }
   if(map[name]){
     sheet[map[name].row]=frames;Object.assign(map[name],{frames:frames.length,fps:3});
   }else row(name,frames,walking?12:3);
 }
 if(i===59||i===60||id==='grunt__s08'){
   const sequence=specialRig(id,idle,blank);
   sequence.forEach(p=>rig.set(p.dst,p.bones));
   sheet[0]=sequence.map(p=>p.dst);
   Object.assign(map.idle,{frames:8,fps:6});
   if(id==='grunt__s08'){sheet[1]=sheet[0];Object.assign(map.kneel_sil_redeyes,{frames:8,fps:6})}
 }else{
   // 保留用户选定的待机原画，骨点按实际静止手脚标定。
   for(const [n,frame] of [idle,breath].entries()){
     const b={spine:[[38,hip[i]-2],[38,neck[i]+3+n],[38,neck[i]+n],[38,Math.round((neck[i]+59-heights[i])/2)+n]]};
     for(const [side,x] of [['near',shoulder[i]],['far',43]]){
       b[side+'Arm']=chain([x,neck[i]+3+n],[x+(side==='near'?-1:2),hand[i]+n],bindings[i].arm,-1);
       b[side+'Leg']=chain([side==='near'?35:41,hip[i]-2],[side==='near'?33:43,55],bindings[i].leg,1,true);
       b[side+'Contact']=true;
     }
     rig.set(frame,b);
   }
 }
 // 原画姿势按帧标定手、脚和伞尖。出招挂点由同一份骨架导出给战斗引擎。
 if(i===12){
   const keypoints=[
    [[38,46],[38,36],[39,24],[37,39],[42,37],[48,34],[64,34],[33,56],[44,56]],
    [[36,46],[34,37],[32,25],[33,39],[37,38],[42,35],[59,35],[31,56],[44,56]],
    [[38,47],[38,37],[38,27],[36,40],[39,40],[43,36],[41,6],[34,56],[43,56]],
    [[37,46],[36,34],[38,22],[37,34],[34,33],[30,29],[24,5],[29,56],[46,56]],
    [[36,46],[40,34],[41,22],[39,36],[43,40],[49,43],[65,54],[30,56],[43,56]],
    [[37,46],[32,40],[31,32],[31,39],[27,41],[22,43],null,[53,52],[53,45]]
   ];
   parasol.forEach((frame,n)=>{
     const [pelvis,chest,head,shoulder,elbow,hand,tip,ankle,other]=keypoints[n];
     rig.set(frame,{spine:[pelvis,chest,head],nearArm:[shoulder,elbow,hand],
       nearLeg:[pelvis,n===5?[43,52]:[ankle[0]+1,50],ankle],
       farLeg:[pelvis,n===5?[43,45]:[other[0]+1,51],other],
       nearContact:n!==5,farContact:n!==5,...(tip?{prop:[hand,tip]}:{})});
   });
 }
 const file='assets/cast/'+id+'.png';
 save(out+id+'.png',sheet.map(a=>a.concat(Array(8-a.length).fill(blank()))),i);
 // 对话取大头和领口，定春单取右侧，避免把尾巴带入头像框。
 const faceH=(models.has(id)||i<2||id==='shinpachi__apron'||id==='gintoki__cloak')?neck[i]-(59-heights[i])+3:Math.ceil(heights[i]*.56)+2;
 const faceTop=59-heights[i];
 const cols=idle.slice(faceTop,faceTop+faceH).flatMap(r=>r.map((v,x)=>v>=0?x:-1)).filter(x=>x>=0);
 const left=id==='sadaharu'?37:Math.min(...cols);
 const face=[left,faceTop,Math.max(...cols)-left+1,faceH];
 records['cast_'+id]={face,name:id,title:titles[i-25],height:heights[i],cell:[80,64],pivot:[38,59],image:file,animations:map,
   aliases:{talk:'idle',shock:'hit',think:'idle',point:'wave',arms_crossed:'idle',run_away:'run',cheer:'shout',cry:'hit',shoulder:'idle'}};
 const alias=records['cast_'+id].aliases;
 if(i>=25){
   const extraAliases={
    otose:{smoke:'idle'},shinpachi__apron:{waiter:'idle',waiter_walk:'walk',otaku_cheer:'shout'},
    gintoki__hooded:{idle_hood:'idle',walk_hood:'walk',run_hood:'run'},
    gintoki__cloak:{idle_cloak:'idle',walk_cloak:'walk',idle_cloak_smug:'idle',idle_cloak_shock:'hit'},
    hinowa:{sit_talk:'sit',sit_cushion:'sit',smile:'idle'},shouyou:{smile:'idle',walk_smile_nosword:'walk',smile_nosword:'idle'},
    umibozu:{stop:'guard',stop_normal:'guard',stop_angry:'guard'},seita:{push:'punch',push_still:'guard'},
    ito:{idle_cold:'idle',kneel_sleep:'kneel'},toshi:{beg:'kneel'},
    hasegawa:{depressed:'kneel',cheer_sit:'sit',frozen_sit:'sit',shock_sit:'sit',blank_sit:'sit'},
    elizabeth:{shock_loop:'hit',cry:'sad',hit_loop:'hit',attack_loop:'attack',kick:'jump',thrust_loop:'thrust'},
    sadaharu:{talk:'bark',idle_hurt:'idle',hit_loop:'hit',shock_loop:'hit',kick:'bite',eat_loop:'bite_loop'},
    grunt__s08:{talk:'idle'}
   };
   if(id==='grunt__s08')records['cast_'+id].aliases={};
   else Object.assign(alias,{gossip:'idle',cheer_crowd:'shout',flee:'run',kick:'punch',idle_smile:'idle',idle_talk:'idle'},extraAliases[id]);
 }
 Object.assign(records['cast_'+id].aliases,variants[id]??{});
 for(const key of Object.keys(map))delete records['cast_'+id].aliases[key];
 contract[id]=register(id,sheet,map,bindings[i],rig);
 if(models.has(id))contract[id].model=models.get(id);
 const sample=(n,f=0)=>sheet[map[n]?.row]?.[f]??idle;
 review.push([idle,sample('walk'),sample('walk',2),sample('walk',4),sample('dodge',1),sample('guard'),sample('attack',1),sample('attack',3),sample('thrust',1),sample('jump'),sample('hit')]);
 if([0,1,12].includes(i))keyFrames.push(review.at(-1));
}
save('roster.png',review,review.map((a,i)=>a.map(()=>i)));
const lineup=Array.from({length:8},(_,r)=>Array.from({length:8},(_,j)=>originals[r*8+j]??blank()));
save('lineup.png',lineup,lineup.map((a,r)=>a.map((_,j)=>r*8+j)));
magick('lineup.png','-background','#405653','-alpha','remove','-scale','200%','lineup-check.png');
save('party.png',keyFrames,keyFrames.map((a,i)=>a.map(()=>[0,1,12][i])));
magick('party.png','-background','#405653','-alpha','remove','-scale','200%','party-check.png');
const skeleton=JSON.stringify({pivot:[38,59],layers:layerOrder,contract},(_,v)=>typeof v==='number'?Math.round(v*100)/100:v);
writeFileSync('joints.json',skeleton);
writeFileSync('joints.js','window.CAST_RIG='+skeleton+';');
writeFileSync(out+'manifest.js','Object.assign(window.GAME_DATA.chars,'+JSON.stringify(records)+');\n');
