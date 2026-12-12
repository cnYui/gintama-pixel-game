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
count=0
for k,v in data.items():
    im=Image.open(game/v['image']).convert('RGBA')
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
    p.click('#next');p.click('#flip')
    p.select_option('#move','walk')
    p.locator('#list button').nth(1).click()
    assert p.evaluate("actor==='cast_gintoki' && dir===-1 && !playing")
    p.goto(entry.as_uri())
    p.wait_for_function("window.G && G.scene && G.scene.name==='title'",timeout=60000)
    assert p.evaluate("Object.entries(G.D.chars).filter(([k])=>k.startsWith('cast_')&&G.ready(G.atlas(k).img)).length") == len(data)
    def key(k):
        p.keyboard.down(k);p.wait_for_timeout(75);p.keyboard.up(k)
    key('ArrowDown');key('ArrowDown');key('Enter');p.wait_for_function('G.ui.menu')
    key('Enter');p.wait_for_function('G.world.combat')
    p.evaluate('''() => {
      window.W=G.world;
      for(const a of W.stage.actors) if(a!==W.player)a.script=()=>{};
    }''')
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
