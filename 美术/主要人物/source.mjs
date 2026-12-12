// 取样和图集导出遵循 80×64、鞋底行 58、Alpha 128 及每人 18 色的约定。
import {groups, sizes, widths, colors} from './extras.mjs';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
process.chdir(import.meta.dirname);
export const ids='gintoki shinpachi kondo hijikata okita otae katsura takasugi sakamoto tsukuyo kamui shiroyasha kagura _yakuza0 _yakuza1 _yakuza2 naraku amanto_cat amanto_pig s08_grunt0 s08_grunt1 s08_grunt2 s08_grunt3 harusame oboro'.split(' ');
export const heights=[52,49,53,52,50,48,52,50,53,49,50,52,46,47,47,48,50,48,50,48,48,48,48,50,52];
const common='12111a 242331 393542 565060 fff8ee ffd5af e89f77 a7624e 572c28';
const accents=[
 'e3e8ff b6c4e7 8592b0 406b9f 548ee0 663248 b34650 975831 d99655',
 'd9e2f6 9daad2 354b6b 5476a0 7696c3 263451 91c6ef 955831 d99655',
 ...Array(3).fill('bcc5db 3f2d25 784f37 a07150 d1a06a e4ba81 84531c d4a034 f6d47a'),
 'edabaf f58398 c55377 f2d1ce 633529 975535 2a6b79 58a4ae fed78a',
 'd7d8ee 99a9c0 8eabc8 527ea6 24304b 425476 343749 bd7337 edbc63',
 'dedbef 9395a9 352040 503360 75428a b77236 eab452 8f2535 c73543',
 '36221e 59362b 79523b 49211e 77242e a92d35 dc5245 946742 feb768',
 'ffdf95 d8b973 a07b45 532f5a 7e5296 b47bcb 9f1f44 671e31 f6b849',
 '9d3c36 d95848 fc8157 ffa574 253352 394973 58698f a1a7c9 d8dbea',
 'e3e8ff b6c4e7 8592b0 406b9f 24304b 425476 548ee0 975831 d99655'];
const suit='dcdbeb a09aa9 625043 89523a c09569 701e27 c63125 b78338 f3c04e';
accents.push(null,suit,suit,'342238 523459 754879 8b5391 dfdafa 928dad 594358 8b5d45 d8b07f',
  '683834 922b38 5c492e 956732 bc8b48 e6af66 f6d791 767689 cdc8c3',
  '4d2f54 783a72 e38d36 f5b050 a45828 863c26 f5cf63 b93530 547431',
  '623a32 814e39 da8b50 f98593 f9a5ac fbced0 983839 b35c67 a4979c',
  ...Array(4).fill(suit),'224b3a 407748 639c56 91bb62 ef5536 db3944 fbc351 32374d 465376',
  'd9d9ea a9a9c1 88899d 55526b 28202b 342b35 842932 b55245 f5f4f1');
export const magick=(...args)=>execFileSync('magick',args,{maxBuffer:32000000});
export function load(file){
 const [w,h]=magick('identify','-format','%w %h',file).toString().split(' ').map(Number);
 const raw=magick(file,'-alpha','on','-depth','8','rgba:-');
 return {w,h,raw};
}
export const blank=()=>Array.from({length:64},()=>Array(80).fill(-1));
// 近藤藏身的树丛需要绿，保留真选组制服金边。
accents[2]='bcc5db 3f2d25 784f37 a07150 356234 71a844 84531c d4a034 f6d47a';
ids.push(...groups.flat());
heights.push(...sizes);
accents.push(...colors);
const palettes=ids.map((id,i)=>(i===12?JSON.parse(readFileSync('../神乐待机/spec.json')).colors:(common+' '+accents[i]).split(' ')).map(c=>Buffer.from(c,'hex')));
export function save(name,rows,pals) {
 const w=rows[0].length*80,h=rows.length*64,data=Buffer.alloc(w*h*4);
 rows.forEach((row,i)=>row.forEach((frame,j)=>frame.forEach((line,y)=>line.forEach((v,x)=>{
   if(v<0)return;
   const off=4*((i*64+y)*w+j*80+x);
   palettes[typeof pals==='number'?pals:pals[i][j]][v].copy(data,off);data[off+3]=255;
 }))));
 execFileSync('magick',['-size',w+'x'+h,'-depth','8','rgba:-','PNG32:'+name],{input:data});
}
export function cut(src,i,[l,t,r,b],height,foot=.5,base=59,width=0){
 const {w,raw}=src;
 let x0=r,x1=l,y0=b,y1=t;
 for(let y=t;y<b;y++)for(let x=l;x<r;x++)if(raw[4*(y*w+x)+3]>=128){
  x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);
 }
 if(x0>=x1)throw Error('空帧 '+ids[i]);
 const cw=width||Math.round((x1-x0+1)*height/(y1-y0+1)),xOffset=38-Math.round(cw*foot);
 const dst=blank(),pal=palettes[i];
 for(let y=0;y<height;y++)for(let x=0;x<cw;x++){
  const sx=x0+Math.floor((x+.5)*(x1-x0+1)/cw),sy=y0+Math.floor((y+.5)*(y1-y0+1)/height);
  const pos=4*(sy*w+sx);
  if(raw[pos+3]<128)continue;
  const d=c=>(raw[pos]-c[0])**2+(raw[pos+1]-c[1])**2+(raw[pos+2]-c[2])**2;
  const xx=x+xOffset,yy=y+base-height;
  if(xx<0||xx>=80||yy<0||yy>=64)throw Error([ids[i],xx,yy]);
  dst[yy][xx]=pal.reduce((a,c,j)=>d(c)<d(pal[a])?j:a,0);
 }
 return dst;
}
export function cast(){
 const sheets=['first.png','second.png'].map(load);
 const normal=[],chibi=[];
 const bounds=[[0,392,743,1080,1420,1775,2172],[0,402,753,1088,1427,1755,2172]];
 for(let i=0;i<12;i++){
  const row=Math.floor(i/6),k=i%6,src=sheets[row],x=bounds[row];
  normal.push(cut(src,i,[x[k],0,x[k+1],370],55));
  chibi.push(cut(src,i,[x[k],370,x[k+1],724],heights[i],.5,59,[31,27,29,30,28,28,29,29,32,30,28,33][i]));
 }
 const original=load('../神乐待机/compact.png');
 const frame=blank();
 for(let n=0;n<5120;n++)if(original.raw[n*4+3])frame[Math.floor(n/80)][n%80]=palettes[12].findIndex(c=>c.equals(original.raw.subarray(4*n,4*n+3)));
 chibi.push(frame);
 const foes=load('foes.png');
 for(let j=0;j<12;j++){
  const i=j+13, x=j%6*362, y=Math.floor(j/6)*362;
  chibi.push(cut(foes,i,[x,y,x+362,y+362],heights[i],.5,59,[29,29,29,36,29,31,30,30,30,30,29,31][j]));
 }
 const baseRows=[],newRows=[],indices=[];
 for(let n=0;n<3;n++){
  const pro=load('pro'+n+'.png'),mini=load('extra'+n+'.png');
  for(let row=0;row<2;row++){
   const line=[],base=[],pals=[];
   for(let col=0;col<6;col++){
    const j=n*12+row*6+col,i=25+j,x=col*362,y=row*362;
    const border=n===1?380:362;
    base.push(cut(pro,i,[x,row?border:0,x+362,row?724:border],j===35?48:55));
    const frame=cut(mini,i,[x,y,x+362,y+362],sizes[j],.5,59,widths[j]);
    line.push(frame);pals.push(i);chibi.push(frame);
   }
   baseRows.push(base);newRows.push(line);indices.push(pals);
  }
 }
 save('pro-pixels.png',baseRows,indices);
 save('extras-idle.png',newRows,indices);
 save('normal.png',[normal], [normal.map((_,i)=>i)]);
 save('idle.png',[chibi], [chibi.map((_,i)=>i)]);
 return chibi;
}
export function umbrella(){
 const src=load('umbrella.png');
 const moves=[[0,0,565,493,46,.29],[565,0,1000,493,45,.48],[1000,0,1536,493,53,.5],
 [0,495,520,1024,54,.5],[520,495,990,1024,46,.30],[990,495,1536,1024,35,.5,55]];
 const imgs=moves.map(([l,t,r,b,h,f,y])=>cut(src,12,[l,t,r,b],h,f,y));
 save('umbrella-cels.png',[imgs],12);
 return imgs;
}
export function pets(){
 const src=load('pets.png');
 const poses=[[],[]];
 for(let j=0;j<12;j++){
  const col=j%6,row=Math.floor(j/6),x=col*362,y=row*362;
  const h=[49,49,49,45,42,53,49,49,40,45,53,43][j];
  const w=[34,34,34,34,36,52,61,61,66,59,52,65][j];
  poses[row].push(cut(src,59+row,[x,y,x+362,y+362],h,j===5?.32:.5,59,w));
 }
 save('pets-pixels.png',poses,poses.map((a,i)=>a.map(()=>59+i)));
 return poses;
}
if(process.argv[1]?.endsWith('source.mjs')){cast();umbrella();pets()}
