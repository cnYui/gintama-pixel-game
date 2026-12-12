import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {groups} from './extras.mjs';
process.chdir(import.meta.dirname);
const db=JSON.parse(readFileSync('../../游戏/data.js','utf8').trim().replace(/^[^{]+/,'').replace(/;$/,'')).chars;
import {poses} from './story.mjs';
for(const [n,g] of [...groups,...poses].entries()){
 const rows=[];
 for(const key of g){
  const [id,action]=key.split(':');
  const def=action?[...Object.keys(db).filter(k=>k.startsWith(id+'__s')),id].map(k=>db[k]).find(v=>v.animations[action]):db[id];
  if(!def)throw Error(key);
  const {animations:m,image,cell:[w,h]}=def;
  const row=(m[action]??m.idle??m[id==='gintoki__cloak'?'idle_cloak':'idle_hood']??Object.values(m)[0]).row;
  rows.push('(','../../游戏/'+image,'-crop',w+'x'+h+'+0+'+(h*row),'+repage','-trim','+repage','-scale','180x174','-gravity','Center','-background','#628393','-extent','200x200',')');
 }
 execFileSync('magick',['-respect-parentheses','(',...rows.slice(0,6*16),'+append',')','(',...rows.slice(6*16),'+append',')','-append','ref-'+n+'.png']);
}
