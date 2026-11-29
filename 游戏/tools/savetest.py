# -*- coding: utf-8 -*-
"""存档功能验证：无头 Chromium + 真键盘 / 真鼠标，不改游戏代码。

用法：python savetest.py [--quick]      截图存到 tools/_playtest/（文件名 save_*.png）
  默认：从标题真的打通序章（战斗用 playtest 的自动打法），确认“通关 → 自动存档”；--quick 跳过这一段，直接往 localStorage 里写存档。

检查的事（对应 engine/save.js、main.js 标题页、engine/ui.js 的存档提示）：
  1. 没有存档：标题菜单和原来一模一样（3 项），localStorage 里没有东西
  2. 打通序章：写入 {cleared:[0]}，弹过“进度已保存”；之后刷新页面，标题第一项 = 继续游戏（第一章），回车直接进第一章，不是序章
  3. 选择章节页：通关的章节前面带 ★，光标停在“继续”的那一章；清除存档要二次确认（取消 / Esc 都不删），确认后删掉
  4. 触屏 / 鼠标点击：3 项和 4 项两种排版下，点中的就是画的那一项
  5. 只增不减：已通关到第十章，再通关第三章，“继续”还是第十一章；全通关后显示“重温终章”
  6. 坏存档（不是 JSON / 章节号越界 / 版本不认识）不会让标题崩，按“没有”处理
  7. 浏览器禁止写 localStorage：不抛错，这一次游玩内存里有效，提示条换成“不能保存”
  8. 小红书容器的 Storage JS API（假的 window.xhs.miniTool）：9.46.0 起优先用它并镜像到 localStorage；旧客户端 / 没有版本号退回 localStorage；
     报错时兜底；桥不回应时不卡标题；两处取并集（迁移）、清除存档两处一起清；localStorage 被禁时只靠它也能存
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
import time

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import playtest  # noqa: E402  复用自动打序章的路线

GAME = playtest.GAME
OUT = playtest.OUT
KEY = "gintama_save_v1"
QUICK = "--quick" in sys.argv

results, errors = [], []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ((" —— " + str(detail)) if detail and not ok else ""), flush=True)


def title_items(page):
    return page.evaluate("() => G.scene.items.map(x => x.label)")


def raw_save(page):
    return page.evaluate("(k) => localStorage.getItem(k)", KEY)


def set_save(page, cleared):
    page.evaluate("([k, c]) => localStorage.setItem(k, JSON.stringify({ v: 1, cleared: c, at: Date.now() }))", [KEY, cleared])


def boot(page, url):
    # 大量独立素材由 boot 显式等待；避免把浏览器默认的 load 超时当成存档失败。
    page.goto(url, wait_until="domcontentloaded", timeout=120000)
    page.wait_for_function("() => window.G && G.scene && G.scene.name === 'title' && G.f12", timeout=60000)
    time.sleep(0.5)


def key(page, k, hold=0.05, gap=0.12):
    page.keyboard.down(k)
    time.sleep(hold)
    page.keyboard.up(k)
    time.sleep(gap)


def shot(page, name):
    page.screenshot(path=os.path.join(OUT, f"save_{name}.png"))


def tap_game(page, gx, gy):
    """按“游戏画面坐标”点一下（和手机上点屏幕一样走 pointerdown）。"""
    r = page.evaluate("() => { const b = G.screen.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }")
    page.mouse.click(r[0] + gx / 384 * r[2], r[1] + gy / 216 * r[3])
    time.sleep(0.25)


def tap_main(page, index):
    """按当前横排几何点击两次，不依赖菜单项数量或存档长标签。"""
    x = page.evaluate("i => { const r = G.scene.mainLayout()[i]; return r.x + r.w / 2; }", index)
    tap_game(page, x, 192)
    check("主菜单第一次点击只选中", page.evaluate("i => G.scene.mode === 'main' && G.scene.idx === i", index))
    tap_game(page, x, 192)


def main():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=GAME))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"

    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = b.new_context(viewport={"width": 1152, "height": 648})
        page = ctx.new_page()
        page.on("console", lambda m: errors.append(f"[{m.type}] {m.text}") if m.type == "error" and "favicon" not in m.text else None)
        page.on("pageerror", lambda e: errors.append(f"[pageerror] {e}"))

        # ---------------------------------------------------------- 1. 没有存档
        boot(page, url)
        check("1 没存档时菜单还是原来的 3 项", title_items(page) == ["从序章开始", "选择章节", "操作说明"], title_items(page))
        check("1 没存档时 localStorage 里没有存档", raw_save(page) is None, raw_save(page))
        check("1 存档可用", page.evaluate("() => G.save.persistent") is True)
        shot(page, "01_title_nosave")
        tap_main(page, 1)
        check("1 点第 2 项 = 选择章节", page.evaluate("() => G.scene.mode") == "chapters", page.evaluate("() => G.scene.mode"))
        key(page, "Escape")

        # ---------------------------------------------------------- 2. 打通序章 → 自动存档
        if QUICK:
            set_save(page, [0])
        else:
            boot(page, url)                    # 重新载入：上面点过菜单，光标不在第一项了
            page.evaluate("""() => { window.__notes = []; const o = G.ui.notifySave;
                G.ui.notifySave = function (ok) { window.__notes.push(ok); return o.call(this, ok); }; }""")
            T = playtest.Tester(page)
            T.key("Enter")                    # 没存档：第一项 = 从序章开始
            playtest.route_prologue(T)
            s = raw_save(page)
            check("2 打通序章后写入存档 cleared=[0]", s is not None and json.loads(s).get("cleared") == [0], s)
            check("2 弹过一次“进度已保存”", page.evaluate("() => window.__notes") == [True], page.evaluate("() => window.__notes"))
        # 刷新 = 关掉再打开
        boot(page, url)
        check("2 刷新后第一项是“继续游戏（第一章）”", title_items(page)[0] == "继续游戏（第一章）", title_items(page))
        check("2 有存档时多出 1 项（共 4 项）", len(title_items(page)) == 4)
        check("2 默认选中“继续游戏”", page.evaluate("() => G.scene.idx") == 0)
        shot(page, "02_title_continue")
        tap_main(page, 3)
        check("4 点第 4 项 = 操作说明", page.evaluate("() => G.scene.mode") == "help", page.evaluate("() => G.scene.mode"))
        key(page, "Enter")
        check("4 帮助页按键返回", page.evaluate("() => G.scene.mode") == "main")
        tap_main(page, 0)
        page.wait_for_function("() => G.scene.name === 'world'", timeout=15000)
        time.sleep(0.5)
        check("2 点“继续游戏”进的是第一章而不是序章", page.evaluate("() => G.lastChapter") == 1, page.evaluate("() => G.lastChapter"))
        # 游戏里弹一下存档提示截图（盖在篇章卡 / 黑幕上面）
        page.evaluate("() => G.ui.notifySave(true)")
        time.sleep(0.4)
        shot(page, "03_badge_ok")
        page.evaluate("() => G.ui.notifySave(false)")
        time.sleep(0.4)
        shot(page, "04_badge_fail")
        # 中途回标题：这一章没通关，存档不变
        before = raw_save(page)
        page.evaluate("() => G.goTitle()")
        time.sleep(0.5)
        check("2 中途回标题不会多存一章", json.loads(raw_save(page))["cleared"] == json.loads(before)["cleared"] == [0], raw_save(page))

        # ---------------------------------------------------------- 3. 选择章节页 / 清除存档
        set_save(page, [0, 1, 2])
        boot(page, url)
        check("3 通关到第二章（序章、第一章、第二章）→ 继续第三章", title_items(page)[0] == "继续游戏（第三章）", title_items(page))
        key(page, "ArrowDown"); key(page, "ArrowDown"); key(page, "Enter")      # 选择章节
        st = page.evaluate("() => ({ mode: G.scene.mode, idx: G.scene.idx, rows: G.scene.chapterRows().map(r => r.label) })")
        check("3 进入选择章节", st["mode"] == "chapters")
        check("3 光标停在“继续”的那一章（第三章 = 第 4 行）", st["idx"] == 3, st["idx"])
        check("3 通关的章节带 ★，没通关的不带", [r.startswith("★ ") for r in st["rows"][:5]] == [True, True, True, False, False], st["rows"][:5])
        check("3 末尾是“清除存档”“返回”", st["rows"][-2:] == ["清除存档", "返回"], st["rows"][-2:])
        shot(page, "05_chapters_stars")
        # 取消
        page.evaluate("() => { G.scene.idx = G.CHAPTERS.length - 1; }")
        key(page, "ArrowDown"); key(page, "Enter")
        check("3 选“清除存档”→ 先弹确认，默认停在“取消”", page.evaluate("() => [G.scene.mode, G.scene.idx]") == ["wipe", 0], page.evaluate("() => [G.scene.mode, G.scene.idx]"))
        shot(page, "06_wipe_confirm")
        key(page, "Enter")
        check("3 确认框选“取消”不删存档", page.evaluate("() => G.scene.mode") == "chapters" and raw_save(page) is not None)
        key(page, "Enter")                                                       # 再进确认框
        key(page, "Escape")
        check("3 确认框按 Esc 也不删存档", page.evaluate("() => G.scene.mode") == "chapters" and raw_save(page) is not None)
        key(page, "Enter"); key(page, "ArrowDown"); key(page, "Enter")           # 确认清除
        check("3 确认清除后存档没了", raw_save(page) is None, raw_save(page))
        check("3 清除后回标题主菜单、菜单变回 3 项", page.evaluate("() => G.scene.mode") == "main" and len(title_items(page)) == 3, title_items(page))
        # 点“返回”那一行也能回主菜单（触屏）
        set_save(page, [0]); boot(page, url)
        key(page, "ArrowDown"); key(page, "ArrowDown"); key(page, "Enter")
        page.evaluate("() => { G.scene.idx = G.CHAPTERS.length + 1; }")        # 滚到最后：返回
        key(page, "Enter")
        check("3 选“返回”回到主菜单且光标在“选择章节”", page.evaluate("() => [G.scene.mode, G.scene.items[G.scene.idx].act]") == ["main", "chapters"])

        # ---------------------------------------------------------- 5. 只增不减 / 全通关
        set_save(page, list(range(10)))
        boot(page, url)
        check("5 通关到第九章（序章 + 第一到第九章）→ 继续第十章", title_items(page)[0] == "继续游戏（第十章）", title_items(page))
        r = page.evaluate("async () => { const ok = await G.save.markCleared(2); return [ok, G.save.next(), G.save.list().length]; }")
        check("5 重玩前面的章节不会把进度冲回去", r == [True, 10, 10], r)
        r = page.evaluate("async () => { await G.save.markCleared(10); return G.save.next(); }")
        check("5 通关一章后“继续”前进一章", r == 11, r)
        set_save(page, list(range(15)))
        boot(page, url)
        check("5 全通关显示“重温终章（已通关）”", title_items(page)[0] == "重温终章（已通关）", title_items(page))
        key(page, "Enter")
        page.wait_for_function("() => G.scene.name === 'world'", timeout=15000)
        check("5 点它进的是终章", page.evaluate("() => G.lastChapter") == 14, page.evaluate("() => G.lastChapter"))

        # ---------------------------------------------------------- 6. 坏存档
        for label, raw in [("不是 JSON", "{bad"), ("版本不认识", json.dumps({"v": 9, "cleared": [0, 1]})),
                           ("章节号越界 / 类型不对", json.dumps({"v": 1, "cleared": [99, -1, "a", 1.5, None]})),
                           ("cleared 不是数组", json.dumps({"v": 1, "cleared": "oops"})), ("空字符串", "")]:
            page.evaluate("([k, v]) => localStorage.setItem(k, v)", [KEY, raw])
            boot(page, url)
            check(f"6 坏存档（{label}）当作没有，标题 3 项", title_items(page) == ["从序章开始", "选择章节", "操作说明"], title_items(page))
        page.evaluate("([k, v]) => localStorage.setItem(k, v)", [KEY, json.dumps({"v": 1, "cleared": [99, 2, 2, "x", 0]})])
        boot(page, url)
        check("6 好坏混合的存档：只认合法的章节号并去重", page.evaluate("() => G.save.list()") == [0, 2], page.evaluate("() => G.save.list()"))
        page.evaluate("([k]) => localStorage.removeItem(k)", [KEY])

        # ---------------------------------------------------------- 4b. 触屏模式（?touch=1）点击
        boot(page, url + "?touch=1")
        set_save(page, [0, 1]); boot(page, url + "?touch=1")
        check("4 触屏：标题 4 项", len(title_items(page)) == 4)
        tap_main(page, 2)
        check("4 触屏：点第 3 项 = 选择章节", page.evaluate("() => G.scene.mode") == "chapters", page.evaluate("() => G.scene.mode"))
        shot(page, "07_touch_chapters")
        ctx.close()

        # ---------------------------------------------------------- 7. 浏览器禁止写 localStorage
        ctx2 = b.new_context(viewport={"width": 1152, "height": 648})
        ctx2.add_init_script("Storage.prototype.setItem = function () { throw new DOMException('quota', 'QuotaExceededError'); };")
        p2 = ctx2.new_page()
        p2.on("console", lambda m: errors.append(f"[blocked:{m.type}] {m.text}") if m.type == "error" else None)
        p2.on("pageerror", lambda e: errors.append(f"[blocked:pageerror] {e}"))
        boot(p2, url)
        check("7 写不了时 persistent=false 且标题正常", p2.evaluate("() => G.save.persistent") is False and len(title_items(p2)) == 3)
        r = p2.evaluate("async () => { const ok = await G.save.markCleared(0); return [ok, G.save.has(), G.save.next(), G.save.persistent, G.save.backend]; }")
        check("7 写不了时 markCleared 返回 false、backend=memory，但这次游玩内存里有效", r == [False, True, 1, False, "memory"], r)
        p2.evaluate("() => { G.scene.refresh(); G.ui.notifySave(false); }")
        time.sleep(0.4)
        shot(p2, "08_blocked_title_badge")
        check("7 内存里的存档让标题出现“继续游戏”", title_items(p2)[0] == "继续游戏（第一章）", title_items(p2))
        p2.evaluate("() => G.save.wipe()")
        check("7 清除后回到没有存档", p2.evaluate("() => G.save.has()") is False)
        ctx2.close()

        # ---------------------------------------------------------- 8. 小红书容器的 Storage JS API（用假的 window.xhs.miniTool 模拟）
        # 官方文档：容器不保证 localStorage 可靠，客户端 9.46.0（buildVersion 9460xxx）起推荐用 setStorage / getStorage
        store = {}                                   # 假“端上存储”：放在 Python 里，刷新页面也还在

        def xhs_ctx(build=None, async_build=None, mode="ok", block_ls=False):
            """mode: ok = 正常；reject = setStorage 报错；hang = getStorage / setStorage 永远不回应"""
            c = b.new_context(viewport={"width": 1152, "height": 648})
            c.expose_function("__xhs_set", lambda k, d: store.__setitem__(k, d))
            c.expose_function("__xhs_get", lambda k: store.get(k))
            c.expose_function("__xhs_remove", lambda k: store.pop(k, None))
            js = """(() => {
              const mode = %s, build = %s, abuild = %s;
              const never = () => new Promise(() => {});
              const mt = {
                setStorage: ({ key, data }) => mode === 'hang' ? never() : mode === 'reject' ? Promise.reject({ errMsg: 'setStorage:fail' }) : window.__xhs_set(key, data).then(() => ({ errMsg: 'setStorage:ok' })),
                getStorage: ({ key }) => mode === 'hang' ? never() : window.__xhs_get(key).then((d) => ({ errMsg: 'getStorage:ok', data: d === undefined ? null : d })),
                removeStorage: ({ key }) => window.__xhs_remove(key).then(() => ({ errMsg: 'removeStorage:ok' })),
              };
              if (abuild != null) mt.getLaunchOptions = () => Promise.resolve({ miniToolEnv: { buildVersion: abuild } });
              window.xhs = { miniTool: mt };
              if (build != null) window.xhs.launchOptions = { miniToolEnv: { buildVersion: build } };
            })();""" % (json.dumps(mode), json.dumps(build), json.dumps(async_build))
            c.add_init_script(js)
            if block_ls:
                c.add_init_script("Storage.prototype.setItem = function () { throw new DOMException('quota', 'QuotaExceededError'); };")
            return c

        def key_of(d): return json.loads(d)["cleared"] if d else None

        # 8a. 同步注入的 launchOptions，9.46.2 → 用 Storage JS API，同时镜像到 localStorage
        store.clear()
        c = xhs_ctx(build=9462004); pg = c.new_page(); pg.on("pageerror", lambda e: errors.append(f"[xhs:pageerror] {e}")); boot(pg, url)
        check("8a 9.46.2 → backend=xhs", pg.evaluate("() => G.save.backend") == "xhs", pg.evaluate("() => G.save.backend"))
        r = pg.evaluate("async () => [await G.save.markCleared(0), await G.save.markCleared(1)]")
        check("8a 写入成功", r == [True, True], r)
        check("8a 端上存储里有 [0,1]", key_of(store.get(KEY)) == [0, 1], store.get(KEY))
        check("8a localStorage 里有一份镜像", key_of(raw_save(pg)) == [0, 1], raw_save(pg))
        boot(pg, url)
        check("8a 刷新后标题“继续游戏（第二章）”", title_items(pg)[0] == "继续游戏（第二章）", title_items(pg))
        c.close()
        # 8b. 只有异步的 getLaunchOptions
        store.clear()
        c = xhs_ctx(async_build=9470001); pg = c.new_page(); boot(pg, url)
        check("8b 异步 getLaunchOptions 9.47 → backend=xhs", pg.evaluate("() => G.save.backend") == "xhs", pg.evaluate("() => G.save.backend"))
        c.close()
        # 8c. 旧客户端（< 9.46.0）→ 不用 Storage JS API，退回 localStorage
        store.clear()
        c = xhs_ctx(build=9450003); pg = c.new_page(); boot(pg, url)
        pg.evaluate("async () => { await G.save.markCleared(0); }")
        check("8c 9.45 → backend=localStorage，端上存储没被碰", pg.evaluate("() => G.save.backend") == "localStorage" and not store, [pg.evaluate("() => G.save.backend"), store])
        c.close()
        # 8d. 拿不到版本号 → 按不支持处理
        c = xhs_ctx(); pg = c.new_page(); boot(pg, url)
        check("8d 没有版本号 → backend=localStorage", pg.evaluate("() => G.save.backend") == "localStorage", pg.evaluate("() => G.save.backend"))
        c.close()
        # 8e. setStorage 报错：localStorage 兜底，仍算存上了
        store.clear()
        c = xhs_ctx(build=9462004, mode="reject"); pg = c.new_page(); boot(pg, url)
        r = pg.evaluate("async () => [await G.save.markCleared(3), G.save.persistent]")
        check("8e setStorage 报错时 localStorage 兜底，写入结果 true", r == [True, True] and key_of(raw_save(pg)) == [3], [r, raw_save(pg)])
        c.close()
        # 8f. 桥不回应：标题照样出来（有超时），不会卡死；写入返回 false 不挡剧情
        store.clear()
        c = xhs_ctx(build=9462004, mode="hang", block_ls=True); pg = c.new_page()
        t0 = time.time(); boot(pg, url); dt = time.time() - t0
        check("8f 桥不回应时标题仍在 12 秒内出现", dt < 12, f"{dt:.1f}s")
        t0 = time.time(); r = pg.evaluate("async () => await G.save.markCleared(0)"); dt = time.time() - t0
        check("8f 写入超时后返回 false（约 3 秒），内存里仍记着", r is False and pg.evaluate("() => G.save.has()") is True and dt < 6, [r, f"{dt:.1f}s"])
        c.close()
        # 8g. 并集 / 迁移：localStorage 里是 [0,1]（老进度），端上是 [2] → 读出 [0,1,2]；清除存档两处一起清
        store.clear()
        store[KEY] = json.dumps({"v": 1, "cleared": [2], "at": 1})
        c = xhs_ctx(build=9462004); pg = c.new_page(); boot(pg, url)
        set_save(pg, [0, 1]); boot(pg, url)
        check("8g 两处取并集", pg.evaluate("() => G.save.list()") == [0, 1, 2], pg.evaluate("() => G.save.list()"))
        pg.evaluate("async () => { await G.save.markCleared(3); }")
        check("8g 下一次写入把并集写回端上存储（迁移）", key_of(store.get(KEY)) == [0, 1, 2, 3], store.get(KEY))
        pg.evaluate("async () => { await G.save.wipe(); }")
        check("8g 清除存档两处一起清", KEY not in store and raw_save(pg) is None, [store, raw_save(pg)])
        boot(pg, url)
        check("8g 清除后刷新仍是空的", title_items(pg) == ["从序章开始", "选择章节", "操作说明"], title_items(pg))
        c.close()
        # 8h. localStorage 被禁、只有 Storage JS API 可用：照样能存、刷新后还在
        store.clear()
        c = xhs_ctx(build=9462004, block_ls=True); pg = c.new_page(); boot(pg, url)
        r = pg.evaluate("async () => [await G.save.markCleared(4), G.save.persistent, G.save.backend]")
        check("8h localStorage 禁用时只靠 Storage JS API 也算存上了", r == [True, True, "xhs"], r)
        boot(pg, url)
        check("8h 刷新后“继续游戏（第五章）”", title_items(pg)[0] == "继续游戏（第五章）", title_items(pg))
        c.close()
        b.close()

    srv.shutdown()
    bad = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(bad)} / {len(results)} 项通过；页面报错 {len(errors)} 条")
    for e in errors[:20]:
        print("  ", e)
    sys.exit(1 if bad or errors else 0)


if __name__ == "__main__":
    main()
