// 以脚下的地面为原点约束手脚。让肘、膝沿固定方向弯曲，不用伸长前臂去够目标。
export function chain(root,target,length,bend,plant=false){
 const dx=target[0]-root[0],dy=target[1]-root[1],limit=2*length;
 const d=Math.max(.001,Math.hypot(dx,dy)),k=Math.min(1,limit/d);
 const end=plant?[root[0]+Math.sign(dx)*Math.min(Math.abs(dx),Math.sqrt(Math.max(0,limit**2-dy**2))),target[1]]
                :[root[0]+dx*k,root[1]+dy*k];
 const vx=end[0]-root[0],vy=end[1]-root[1],span=Math.hypot(vx,vy);
 const h=bend*Math.sqrt(Math.max(0,length**2-span**2/4));
 const middle=[root[0]+vx/2+(span?vy/span:1)*h,root[1]+vy/2-(span?vx/span:0)*h];
 return [root,middle,end];
}
export const layerOrder=['farArm','farLeg','nearLeg','torso','nearArm','head'];
export const attackRanges={attack:[3,4],slash_up:[1,3],thrust:[1,3],punch:[2,4],kick:[2,4],dropkick:[2,7]};
export function dimensions(height,neck,hip,wrist,shoulder){
 return {height,neck,hip,shoulder,wrist,
   arm:Math.max(5.25,(wrist-neck-3)*.54+.8),leg:Math.hypot(58-hip,height<42?6:8)/2+.1};
}
// 输入帧是手画的独立姿势时，仅记录贴图、脚点和可用挂点。不要虚构被外衣挡住的肘膝。
export function register(id,sheet,map,config,poses){
 const clips={};
 for(const [name,clip] of Object.entries(map)){
   const range=attackRanges[name];
   clips[name]=sheet[clip.row].map((frame,n)=>{
     const bound=poses.get(frame);
     if (name==='umbrella_shoot') {
       const tip=bound.prop[1];
       (clip.tips??=[]).push([tip[0]-38,59-tip[1]]);
     }
     const contact=frame[58].some(c=>c>=0)&&!['jump','fly','dropkick'].includes(name);
     return {ms:Math.round(1000/clip.fps),ground:contact,
       ...(range?{strike:n>=range[0]&&n<=range[1]}:{}),
       ...(bound||{cel:true})};
   });
 }
 return {id,config,clips};
}
// 定春的尾巴和四足，伊丽莎白的蹼足、喙，红眼剪影的头和躯干分别绑定。
// 以像素为单位平移关节带动的局部贴图，重叠区先画远侧脚，保持轮廓实心。
export function specialRig(id,idle,blank){
 const frames=[],dog=id==='sadaharu',bird=id==='elizabeth';
 for(let n=0;n<8;n++){
   const bob=[0,0,-1,-1,-1,0,0,0][n],dest=blank();
   const tail=[0,-1,-2,-1,0,1,2,1][n],torso=dog?39:bird?32:43;
   const bones={spine:[[38,torso+8],[38,torso+bob],[dog?53:38,torso-12+bob]]};
   if(dog){
     bones.tail=[[24,32+bob],[12+tail,26+bob],[18+tail,18+bob]];
     for(const [key,x] of Object.entries({hindFar:29,hindNear:18,frontFar:53,frontNear:44}))
       bones[key]=[[x,40+bob],[x-1,49],[x,56]];
   }else if(bird){
     bones.beak=[[36,31+bob],[52,31+bob]];
     bones.feet=[[32,56],[44,56]];
   }else bones.eyes=[[37,32+bob],[44,32+bob]];
   for(let y=0;y<64;y++)for(let x=0;x<80;x++){
     if(idle[y][x]<0)continue;
     const tx=dog&&x<25&&y<32?Math.round(tail*Math.min(1,(32-y)/6)):0;
     const ty=y<torso+5?bob:0;
     dest[y+ty][x+tx]=idle[y][x];
     if(ty && y===torso+4)dest[y][x]=idle[y][x];
   }
   frames.push({dst:n===0?idle:dest,bones});
 }
 return frames;
}
