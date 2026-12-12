// 沿用第三部 export-cels 的阈值、脚点与色板映射，只导出 ImageGen 源图。
import {execFileSync} from 'node:child_process';
import {writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
process.chdir(import.meta.dirname);
const run=(...args)=>execFileSync('magick',args,{maxBuffer:24000000});
const colors='111512 1b2025 36313e 575064 f9f4e9 ffd1a4 eb996f 344f87 882519 d54927 ff7544 ffa064 76182a b51e31 ed4040 ffcd4d 572858 a65aad'.split(' ');
const palette=colors.map(c=>[...Buffer.from(c,'hex'),255]);
const records=[];
function exportFrame(file,id,start,end,height,cellH=64){
 const [width,h]=run('identify','-format','%w %h',file).toString().split(' ').map(Number);
 const pix=run(file,'-alpha','on','-depth','8','rgba:-');
 let l=width,t=h,r=0,b=0;
 for(let y=0;y<h;y++)for(let x=Math.floor(start*width);x<Math.floor(end*width);x++){
  if(pix[(y*width+x)*4+3]<128)continue;
  l=Math.min(l,x);t=Math.min(t,y);r=Math.max(r,x);b=Math.max(b,y);
 }
 const w=id==='side'?21:Math.round((r-l+1)*height/(b-t+1)), points=[];
 for(let y=0;y<height;y++)for(let x=0;x<w;x++){
   const i=4*((t+Math.floor((y+.5)*(b-t+1)/height))*width+l+Math.floor((x+.5)*(r-l+1)/w));
   if(pix[i+3]<128)continue;
   const dist=c=>(pix[i]-c[0])**2+(pix[i+1]-c[1])**2+(pix[i+2]-c[2])**2;
   points.push([x,y,palette.reduce((a,c)=>dist(a)<dist(c)?a:c)]);
 }
 const feet=points.filter(([,y])=>y>=height-4).map(([x])=>x);
 const dx=Math.round(38-(Math.min(...feet)+Math.max(...feet)+1)/2),dy=cellH-6-Math.max(...points.map(([,y])=>y));
 const dst=Buffer.alloc(80*cellH*4);
 for(const [x,y,c] of points)dst.set(c,4*((dy+y)*80+x+dx));
 execFileSync('magick',['-size','80x'+cellH,'-depth','8','rgba:-','PNG32:'+id+'.png'],{input:dst});
 records.push({file,id,sourceRect:[l,t,r,b],cell:[80,cellH],anchor:[38,cellH-5],height,width:w,dx,dy});
}
exportFrame('source.png','normal',0,.5,91,104);
exportFrame('source.png','compact',.5,1,46);
exportFrame('side-source.png','side',0,1,46);
writeFileSync('spec.json',JSON.stringify({alpha:128,colors,records},null,2));
const root=resolve('../../../../jojo');
const j=root+'/assets_and_archive/jojo3-chibi-redraw/03-侧面Q版/jotaro-idle.png';
const f=root+'/projects/jojo6-stone-ocean/art/characters/frames/jolyne-idle.png';
run(j,'compact.png','side.png',f,'+append','-background','#344642','-alpha','remove','-alpha','off','-scale','400%','compare.png');
run('../../游戏/assets/bg/dojo/base.png','-crop','320x100+32+102','+repage',
    'compact.png','-geometry','+45+13','-composite','side.png','-geometry','+194+13','-composite',
    '-scale','400%','stage.png');
run('compact.png','side.png','+append','-background','#344642','-alpha','remove','-alpha','off','-gravity','center','-extent','1280x74','native.png');
run('compare.png','stage.png','native.png','-append','review.png');
