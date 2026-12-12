// 每行参数按模型稿从左至右排列。保留万事屋定稿和非人形体型。
// 每项为全身宽度、从头顶到衣领的高度、腕关节所在行、髋部所在行、近肩横坐标。
const sheets=[
 [
  null,null,[25,21,44,45,32],[24,20,44,45,32],[23,19,44,45,32],[23,19,45,48,33],
  [27,19,44,46,32],[23,19,44,46,32],[24,21,44,46,32],[25,20,45,47,33],[26,20,44,45,32],[29,20,44,45,32]
 ],
 [
  [22,18,45,45,32],[22,18,45,45,32],[22,18,45,45,32],[29,20,45,46,32],[22,19,45,46,32],[24,20,45,46,32],
  [25,18,45,45,32],[25,18,45,45,32],[25,18,45,45,32],[25,18,45,45,32],[23,19,45,46,32],[24,20,44,46,32]
 ],
 [
  [22,19,45,46,33],[23,19,45,48,33],[26,20,45,46,32],[25,21,45,45,32],[28,18,45,46,33],null,
  [23,19,45,45,32],[25,20,45,46,32],[25,21,45,46,32],[27,20,45,46,32],[26,20,45,47,32],[28,20,45,47,32]
 ],
 [
  [28,20,44,46,32],[28,20,44,46,32],[31,24,43,45,31],[25,22,44,45,32],[28,22,45,49,33],[19,16,47,48,34],
  [20,16,47,48,34],[22,16,47,48,34],[20,16,47,48,34],[26,19,44,46,32],[30,20,46,49,32],null
 ],
 [
  [22,19,45,46,33],[22,19,45,46,33],[22,19,45,46,33],[23,19,45,46,33],[23,23,45,46,33],[24,20,48,49,33],
  [23,21,45,48,33],[23,21,45,48,33],[23,21,45,48,33],[23,20,46,48,33],null,null
 ]
];
const offsets=[0,13,25,37,49];
export const models=new Map();
export function dressCast({ids,heights,originals,neck,shoulder,hand,hip,load,cut}){
 for(const [n,profiles] of sheets.entries()){
  const src=load('model-'+n+'.png');
  if(src.w!==2172||src.h!==724)throw Error('模型稿尺寸 '+n);
  for(const [k,profile] of profiles.entries()){
   if(!profile)continue;
   const i=offsets[n]+k,id=ids[i],h=heights[i],x=k%6*362,y=Math.floor(k/6)*362;
   const [w,head,wrist,pelvis,sx]=profile;
   // 由鞋底而非外接框定中心，以免长发、披风、鞘等不对称轮廓引起身体偏移。
   const bounds=[x,y,x+362,y+362];
   const frame=cut(src,i,bounds,h,.5,59,w);
   const sole=frame.slice(56,59).flatMap(line=>line.flatMap((c,j)=>c<0?[]:[j]));
   if(!sole.length)throw Error('未找到脚底 '+id);
   const dx=38-Math.round((Math.min(...sole)+Math.max(...sole))/2);
   originals[i]=frame.map(line=>line.map((_,j)=>line[j-dx]??-1));
   neck[i]=59-h+head-1;hand[i]=wrist;hip[i]=pelvis;shoulder[i]=sx;
   models.set(id,{sheet:n,cell:k,head,dx});
  }
 }
}
