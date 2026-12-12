"""无存档新开三连战，测试按键、换人、重试及探索。可传截图目录。"""
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from touchtest import Fingers

out = Path(sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp())
out.mkdir(exist_ok=True, parents=True)
errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    page=b.new_page(viewport={'width':844,'height':390},has_touch=True)
    page.on('pageerror',lambda err: errors.append(str(err)))
    page.on('console',lambda m: errors.append(m.text) if m.type in ('error','warning') else None)
    page.set_default_timeout(8000)
    ev,wait=page.evaluate,page.wait_for_function
    def shot(name):
        page.screenshot(path=out/(name+'.png'))
    def key(k):
        page.keyboard.down(k)
        page.wait_for_timeout(70)
        page.keyboard.up(k)
    page.goto((Path(__file__).resolve().parents[1]/'index.html').as_uri()+'?touch=1')
    wait("window.G && G.scene?.name==='title'",timeout=50000)
    key('ArrowDown');key('ArrowDown');key('Enter')
    wait('G.ui.menu')
    shot('menu')
    key('Enter')
    wait('G.world.combat')
    ev('''() => {
      window.W=G.world;
      window.trace=[];
      const orig=W.shoot;
      W.shoot=function(a,s,o){if(a===this.player)trace.push([a.cid,a.facing]);return orig.call(this,a,s,o)};
      for(const a of W.stage.actors) if(a!==W.player) a.script=()=>{};
    }''')
    f=Fingers(page.context,page)
    def center(sel):
        r=page.locator(sel).bounding_box()
        return (int(r['x']+r['width']/2),int(r['y']+r['height']/2))
    f.down(1,*center('.tc-u'))
    wait('trace.length>=2')
    shot('volley')
    f.up(1)
    wait('W.player.state==="idle"')
    wait('W.enemies()[0].hp < 60')
    assert ev("W.allies().every(a=>a.hp===a.maxHp)")
    n=ev('trace.length')
    page.wait_for_timeout(210)
    assert ev('trace.length')==n
    wait('W.player.rounds===6')
    page.keyboard.down('ArrowLeft')
    page.keyboard.down('u')
    wait('W.player.rounds===0')
    assert ev('trace.slice(-6).every(r=>r[1]===-1)')
    page.keyboard.up('u'); page.keyboard.up('ArrowLeft')
    wait("W.player.state==='idle'")
    f.tap(*center('.tc-i'))
    wait("W.player.dodgeCd>0")
    wait("W.player.state==='idle'")
    key('k');wait('W.player.z>12');key('u')
    wait('W.player.diving')
    shot('kick')
    wait("W.player.state==='idle'")
    ev("W.allies().forEach(a=>a.script=null)")
    f.tap(*center('.tc-q'))
    wait("W.player.cid==='gintoki'")
    key('u')
    wait("W.player.specialCd>0")
    wait("W.swapCd===0 && W.player.state==='idle'")
    key('q')
    wait("W.player.cid==='shinpachi'")
    key('u')
    wait("W.player.specialCd>0")
    shot('shout')
    print('touch / hold / reverse / evade / kick / swap / dash / shout OK',flush=True)
    ev("W.ko(W.player,{facing:1})")
    wait("G.ui.menu")
    assert '新八' in ev('G.ui.menu.title')
    key('Enter')
    wait('W.free && W.combat')
    assert ev("W.player.cid==='kagura' && W.player.rounds===6 && W.allies().length===2")
    print('retry OK',flush=True)
    # 真实按键打完三轮，按最近敌人的纵深对齐。
    for i in range(900):
        s=ev('''() => {
          const p=W.player,e=W.enemies().sort((a,b)=>Math.abs(a.x-p.x)-Math.abs(b.x-p.x))[0];
          return [G.ui.menu?.title, W.combat&&W.free&&!!e, e?.x-p.x,e?.y-p.y,p.facing,p.rounds];
        }''')
        menu,active,dx,dy,face,n=s
        if menu: break
        keys=[]
        if active:
            if dx*face<0 or abs(dx)>200: keys.append('a' if dx<0 else 'd')
            if abs(dy)>3:keys.append('w' if dy<0 else 's')
            if n and abs(dx)>23:keys.append('u')
            elif abs(dx)<36 and i%2:keys.append('j')
        for k in 'adwsuj':
            (page.keyboard.down if k in keys else page.keyboard.up)(k)
        page.wait_for_timeout(65)
    for k in 'adwsuj': page.keyboard.up(k)
    shot('result')
    assert menu=='三连战过关', (s,errors)
    assert ev('G.save.list().length===0')
    key('Escape');wait('G.scene.name==="title"')
    print('three waves and return OK',flush=True)
    ev('''() => {G.setScene(G.worldScene);const p=W.player=new G.Actor('gintoki',385,164,{team:'player'});
      W.setStage(G.STAGES.street,{player:p});W.free=true;}''')
    ev("for(let i=0;i<80;i++)W.move(W.player,.6,-1)")
    assert ev("W.player.y<=85")
    ev("W.move(W.player,-14,-7)")
    page.keyboard.down('ArrowUp');wait('!!W.stage.spatial.room');page.keyboard.up('ArrowUp')
    page.keyboard.down('ArrowDown');wait('!W.stage.spatial.room');page.keyboard.up('ArrowDown')
    ev("W.move(W.player,14,5);for(let i=0;i<86;i++)W.move(W.player,-.6,1)")
    assert ev("W.player.y>155")
    ev("W.setStage(G.STAGES.office,{player:W.player,x:144,y:150})")
    shot('furniture')
    assert ev("G.spatial.props(W.stage).some(o=>o.depth>W.player.y)")
    print('stairs / room / foreground OK',errors,flush=True)
    assert not errors, errors
    b.close()
