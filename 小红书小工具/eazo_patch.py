r"""Eazo 版的自适应补丁（build_minitool.py --eazo 在 rotate_patch.apply(web=True) 之后调用）。

和小红书版的区别：小红书版把容器一律当“手机竖屏”（G.touchDev 恒为 true、去掉全屏按钮）；
Eazo 版沿用公网版的设备识别（手机 / 平板 / 电脑）+ 陀螺仪横屏检测，再补三件事：
  1. 画面铺满：原来 core.js 只取整数倍放大，dpr=1 的窄窗口（Eazo 的手机预览、小笔记本）只能放 1 倍，画面缩在屏幕中间。
     改成倍数离整数很近就取整（最锐利），否则按小数铺满；画布真实分辨率仍是整数倍，由 CSS 缩到刚好铺满。
  2. iframe 里的窄竖屏当手机：Eazo 的“手机预览”是桌面浏览器里嵌的竖向 iframe（鼠标 + 窄竖屏，没有手机 UA），
     宽 ≤ 700 且明显竖长就转画面 + 显示屏幕按键；电脑上单独打开的窗口被拉窄不算（和公网版一致）。
     ?rot=0 / ?rot=1 / ?touch=0 / ?touch=1 仍然能强制。
  3. 全屏按钮：页面被嵌在不允许全屏的 iframe 里（document.fullscreenEnabled 为 false）时点了没反应，直接隐藏。

只改输出目录里的副本，原来的 游戏\ 目录不动。写法保持 ES2017（build_minitool.py 的兼容闸门会扫）。
"""
from rotate_patch import _edit


def apply(root):
    _edit(root, 'engine/core.js', [
        # 窄竖屏也算手机（见上面第 2 点）。必须放在 canRot 之前，canRot 要读最新的 touchDev。
        ("  G.canRot = rotParam === '1' ? true : rotParam === '0' ? false : G.touchDev;\n",
         "  // [Eazo 自适应] 嵌在 iframe 里的窄竖屏（Eazo 的手机预览框）按手机处理：转画面 + 屏幕按键。\n"
         "  // 只认 iframe：电脑上单独打开的窗口被拉窄不算手机（和公网版一致）。网址加 ?rot=0 可关\n"
         "  G.narrowPortrait = () => window.self !== window.top && innerWidth <= 700 && innerHeight > innerWidth * 1.15;\n"
         "  G.rotAuto = rotParam === null;\n"
         "  // touchInferred：只是看形状猜的手机（没有真触屏 / 陀螺仪）。orient.js 据此不弹“轻点屏幕授权陀螺仪”那层遮罩，预览里直接能玩\n"
         "  if (G.rotAuto && G.narrowPortrait() && !G.touchDev) { G.touchDev = true; G.touchInferred = true; }\n"
         "  G.canRot = rotParam === '1' ? true : rotParam === '0' ? false : G.touchDev;\n", 1),
        # 之后窗口被拉窄 / 拉宽：画面是否转 90° 跟着当前形状走，不用刷新
        ("    G.rot = G.canRot && fh > fw;\n",
         "    G.rot = (G.canRot || (G.rotAuto && G.narrowPortrait())) && fh > fw;\n", 1),
        # 铺满：倍数离整数很近（<6%）就取整；否则按小数。画布分辨率取整数倍（向上取整），CSS 缩到刚好铺满
        ("    const s = Math.max(1, Math.floor(Math.min((G.vw * dpr) / G.W, (G.vh * dpr) / G.H)));\n"
         "    G.scale = s;\n"
         "    G.screen.width = G.W * s;\n"
         "    G.screen.height = G.H * s;\n"
         "    G.screen.style.width = (G.W * s) / dpr + 'px';\n"
         "    G.screen.style.height = (G.H * s) / dpr + 'px';\n",
         "    // [Eazo 铺满] 见 eazo_patch.py：整数倍时用最近邻（最锐利），小数倍时让浏览器平滑缩小，像素边不会忽粗忽细\n"
         "    const fit = Math.min((G.vw * dpr) / G.W, (G.vh * dpr) / G.H);\n"
         "    const snap = Math.floor(fit);\n"
         "    const k = snap >= 1 && fit - snap < fit * 0.06 ? snap : fit;\n"
         "    const s = Math.max(1, Math.ceil(k));\n"
         "    G.scale = s;\n"
         "    G.screen.width = G.W * s;\n"
         "    G.screen.height = G.H * s;\n"
         "    G.screen.style.width = (G.W * k) / dpr + 'px';\n"
         "    G.screen.style.height = (G.H * k) / dpr + 'px';\n"
         "    G.screen.style.imageRendering = k === s ? 'pixelated' : 'auto';\n", 1),
    ])
    # orient.js 是 rotate_patch.apply(web=True) 刚拷进来的副本（web_extras/ 里的原文件不动）
    _edit(root, 'engine/orient.js', [
        ("  const touchy = !!G.touchDev;\n",
         "  const touchy = !!G.touchDev && !G.touchInferred;     // [Eazo] 只是看形状猜的手机：没有陀螺仪可读，不弹授权遮罩 / 文字提示\n", 1),
    ])
    _edit(root, 'engine/touch.js', [
        ("  if (!reqFs) el.full.style.display = 'none';\n",
         "  if (!reqFs || document.fullscreenEnabled === false) el.full.style.display = 'none';      // [Eazo] 嵌在不允许全屏的 iframe 里：按钮点了没反应，不如不显示\n", 1),
    ])
