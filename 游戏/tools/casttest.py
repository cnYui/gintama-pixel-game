"""验收主图集、动作预览和游戏。可指定打包后的入口及截图目录。"""
from pathlib import Path
import json,sys,tempfile
from PIL import Image
from playwright.sync_api import sync_playwright
game=Path(__file__).resolve().parents[1]
cast=game/'assets/cast'
entry=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else game/'index.html'
out=Path(sys.argv[2]) if len(sys.argv)>2 else Path(tempfile.mkdtemp())
out.mkdir(parents=True,exist_ok=True)
data=json.loads((cast/'manifest.js').read_text(encoding='utf8').strip().split(',',1)[1][:-2])
# 用游戏的实际人物清单校对覆盖范围，跳过仅供分镜调用的附加图集。
base=json.loads((game/'data.js').read_text(encoding='utf8').split(' = ',1)[1].strip().rstrip(';'))['chars']
actors={k for k,v in base.items() if 'idle' in v['animations'] or k in ('grunt__s08','gintoki__hooded','gintoki__cloak')}
assert actors=={k.removeprefix('cast_') for k in data},actors.symmetric_difference(k.removeprefix('cast_') for k in data)
import math
art=game.parent/'美术/主要人物'
rig=json.loads((art/'joints.json').read_text(encoding='utf8'))['contract']
assert set(rig)==actors
fixed={'gintoki','shinpachi','kagura','gintoki__cloak','shinpachi__apron','sadaharu','elizabeth'}
assert {key for key,c in rig.items() if 'model' in c}==actors-fixed
for name,binding in rig.items():
    config,tracks=binding['config'],binding['clips']
    atlas=data['cast_'+name]
    assert tracks.keys()==atlas['animations'].keys()
    for action,frames in tracks.items():
        assert len(frames)==atlas['animations'][action]['frames']
        assert all(frame['ms']>0 for frame in frames)
        if action=='idle':
            assert all('spine' in frame for frame in frames),name
        if action not in ('walk','run','dodge','kick') or name in ('elizabeth','sadaharu'): continue
        for frame in frames:
            for side in ['near','far']:
                for key in ['Arm','Leg']:
                    root,mid,end=frame[side+key]
                    for d in [math.dist(root,mid),math.dist(mid,end)]:
                        assert abs(d-config[key.lower()])<.03,(name,action,d,key)
                if frame[side+'Contact']:assert frame[side+'Leg'][2][1]==55
            assert frame['nearContact'] or frame['farContact']
count=0
for k,v in data.items():
    im=Image.open(game/v['image']).convert('RGBA')
    assert all(t in v['animations'] for t in v['aliases'].values()),k
    x,y,w,h=v['face']
    assert 0<=x<x+w<=80 and 0<=y<y+h<=64 and im.crop((x,y,x+w,y+h)).getbbox(),k
    colors=im.getcolors(256)
    assert colors and len(colors)<=19 and {c[3] for n,c in colors}=={0,255},k
    for name,clip in v['animations'].items():
        y=clip['row']*64
        for i in range(clip['frames']):
            cel=im.crop((80*i,y,80*i+80,y+64))
            bb=cel.getbbox()
            assert bb and bb[0]>0 and bb[2]<80 and bb[3]<=64,(k,name,bb)
            if name in ['idle','walk','run','guard','umbrella_shoot']:
                assert bb[3]==59,(k,name,i,bb)
            count+=1
    # 人形角色的发型、眼睛、发饰跟随头部挂点做整数平移。抽查每一帧的非透明像素。
    binding=rig[v['name']]
    if 'model' in binding and k!='cast_grunt__s08':
        config=binding['config']
        hh=binding['model']['head']
        assert .35<=hh/v['height']<=.47 and config['neck']==58-v['height']+hh,k
        top=59-v['height']
        head=im.crop((0,top,80,top+hh-2))
        points=[(x,y,head.getpixel((x,y))) for x in range(80) for y in range(head.height) if head.getpixel((x,y))[3]]
        for action in ['walk','run','jump','dodge','hit','guard','punch','kick','attack','thrust','slash_up']:
            clip=v['animations'][action]
            for index,posture in enumerate(binding['clips'][action]):
                if posture.get('cel'): continue
                u,t=posture['spine'][2]
                x0=80*index+u-38
                y0=64*clip['row']+top+t-config['neck']
                assert all(im.getpixel((x0+x,y0+y))==pixel for x,y,pixel in points),(k,action,index)
    if k in ('cast_gintoki','cast_shinpachi'):
        # 头部以突进帧为准。检查常用动作头部轮廓，避免动作切换时再次放大。
        ceiling=25 if k=='cast_gintoki' else 23
        for action in ['idle','walk','run','dodge','jump','hit','thrust','attack','slash_up']:
            clip=v['animations'][action]
            for i,frame in enumerate(rig[v['name']]['clips'][action]):
                y=64*clip['row']
                cell=im.crop((80*i,y,80*i+80,y+64))
                top=cell.getbbox()[1]
                # 举刀时斜向伸出的刀尖也在头顶范围，统计至少 8 像素实心的列。
                width=sum(sum(cell.getpixel((x,t))[3]>0 for t in range(top,top+15))>=8 for x in range(80))
                assert ceiling-6<=width<=ceiling+1,(k,action,i,width)
    if k=='cast_kagura':
        assert im.crop((0,0,80,64)).tobytes()==Image.open(game.parent/'美术/神乐待机/compact.png').convert('RGBA').tobytes()
print('atlas OK',len(data),count)
with sync_playwright() as pw:
    b=pw.chromium.launch()
    p=b.new_page(viewport={'width':1152,'height':648})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('requestfailed',lambda req:errors.append(req.url) if req.resource_type in ['script','image'] else None)
    p.on('console',lambda m:errors.append(m.text) if m.type in ('warning','error') else None)
    p.goto((game.parent/'美术/主要人物/preview.html').as_uri())
    p.wait_for_function('Object.values(imgs).every(i=>i.naturalWidth>0)')
    p.click('#play')
    p.screenshot(path=out/'动作预览.png',full_page=True)
    p.select_option('#move','walk')
    p.click('#rig')
    assert p.evaluate('skeleton && actor==="cast_kagura"')
    p.locator('#screen').screenshot(path=out/'骨骼预览.png')
    p.click('#next');p.click('#flip')
    p.select_option('#move','walk')
    p.locator('#list button').nth(1).click()
    assert p.evaluate("actor==='cast_gintoki' && dir===-1 && !playing")
    p.fill('#filter','定春')
    assert p.locator('#list button:visible').count()==1
    p.locator('#list button:visible').click()
    p.select_option('#move','bite')
    assert p.evaluate("actor==='cast_sadaharu' && keys.length===names.length")
    p.goto(entry.as_uri())
    p.wait_for_function("window.G && G.scene && G.scene.name==='title'",timeout=60000)
    assert p.evaluate("Object.entries(G.D.chars).filter(([k])=>k.startsWith('cast_')&&G.ready(G.atlas(k).img)).length") == len(data)
    # 每一套都经过引擎的实际选择逻辑，不能只通过加载测试。
    assert p.evaluate("""() => {
      const c=document.createElement('canvas'); c.width=120;c.height=88;
      const g=c.getContext('2d');
      for(const key of Object.keys(G.D.chars).filter(k=>k.startsWith('cast_'))){
        const id=key.slice(5), a=new G.Actor(id,60,74,{anim:id==='grunt__s08'?'kneel_sil_redeyes':'idle'});
        const atlas=G.atlas(key),old=atlas.draw;
        let seen=false;
        atlas.draw=function(...args){seen=true;return old.apply(this,args)};
        try { G.cast.draw(a,g,60,74,{}); } finally {atlas.draw=old}
        if(!seen || !G.cast.portrait(g,id,2,2,36,34))throw new Error(key);
      }
      return true;
    }""")
    def key(k):
        p.keyboard.down(k);p.wait_for_timeout(75);p.keyboard.up(k)
    key('ArrowDown');key('ArrowDown');key('Enter');p.wait_for_function('G.ui.menu')
    key('Enter');p.wait_for_function('G.world.combat')
    p.evaluate('''() => {
      window.W=G.world;
      for(const a of W.stage.actors) if(a!==W.player)a.script=()=>{};
    }''')
    assert p.evaluate("""() => {
        const k=W.player, m=G.D.chars.cast_kagura.animations.umbrella_shoot;
        return m.tips.every(([x,z],i)=>x>0 && z>0 && x<42 && z<59);
    }""")
    p.keyboard.down('u')
    p.wait_for_function('G.world.player.rounds<=4')
    p.screenshot(path=out/'伞射.png')
    p.keyboard.up('u')
    p.wait_for_function("W.player.state==='idle'")
    assert p.evaluate('''() => {
      const a=W.player,e=W.enemies()[0]; W.shots=[]; e.x=a.x+42;
      a.facing=1; a.invuln=0; a.state='guard'; a.stateT=.08;
      W.shoot(e,{kind:'bullet',speed:250,kb:5,dmg:6},{dir:-1});
      for(let i=0;i<6;i++) W.updateShots(1/60);
      return a.hp===a.maxHp && a.rounds===6 && W.shots[0]?.side==='good' && W.shots[0].dir===1;
    }''')
    p.evaluate('''() => {
      window.fakeButtons=Array.from({length:17},()=>({pressed:false}));
      Object.defineProperty(navigator,'getGamepads',{value:()=>[{mapping:'standard',buttons:fakeButtons,axes:[0,0]}]});
      fakeButtons[3].pressed=true;
    }''')
    p.wait_for_function("W.player.rounds<6",timeout=5000)
    p.evaluate("fakeButtons[3].pressed=false")
    print('browser',entry.name,'loaded, draw, parry, simulated controller OK',errors)
    assert not errors,errors
    b.close()
