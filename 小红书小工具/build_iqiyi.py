r"""把银魂打成爱奇艺「互动小应用」的 zip（解包后 < 20 MB，文件数 ≤ 500）。

用法：python build_iqiyi.py --media <上一版爱奇艺包.zip> --out <输出.zip>
  --media  只从里面取已经压好的音频和开场视频（assets/audio、assets/video/*.mp4），代码和图片全部来自当前仓库。

相对仓库源码改了什么（2026-11-27 首版沿用下来，加上被驳回后改的第 5 条）：
  1. 竖屏容器整体转 90°（rotate_patch），接爱奇艺 JSSDK 请求横屏（web_extras/iq_orient.js）
  2. 存档只用 localStorage（去掉小红书 Storage API）
  3. 台词 / 界面里不出现“游戏”两个字；不带 webm；三个带全角标点的素材改英文名
  4. 图片以 data URI 打进少量 pack/pNN.js；广告接口转接到爱奇艺
  5. 台词里不出现货币单位（审核理由：作品中不得出现“现金符号”）
"""
import argparse
import base64
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
GAME = HERE.parent / '游戏'
sys.path.insert(0, str(HERE))
import rotate_patch  # noqa: E402

IQ_SDK = 'https://static-d.iqiyi.com/webplatform/jssdk/iqiyi.js'
IQ_FILES = {'.html', '.css', '.js', '.webp', '.png', '.jpeg', '.jpg', '.svg', '.gif', '.mp3', '.m4a', '.wav', '.mp4', '.woff',
            '.woff2', '.json', '.txt', '.xml'}
RENAMES = {'assets/props/s13/sfx_啪！.png': 'assets/props/s13/sfx_pop.png',
           'assets/props/s13/sfx_阿呆～.png': 'assets/props/s13/sfx_adai.png',
           'assets/props/s13/sfx_高杉——！！.png': 'assets/props/s13/sfx_takasugi.png'}
PATH_PART = re.compile(r'[a-zA-Z0-9~_.㐀-䶿一-鿿-]+')
# 只删字、不添新字（游戏用点阵字库，新字要重建字库）
MONEY = {
    'story/chapter1.js': [('在沙发缝里摸到了 120 日元！', '在沙发缝里摸到了钱！'), ('里面装着 5000 日元！', '里面装着私房钱！'),
                          ('兜里只剩 120 日元……', '兜里只剩一点钱……'), ('巧克力芭菲，800 日元。', '巧克力芭菲。'),
                          ('我身上只有 120 日元。', '我身上只有一点钱。')],
    'story/chapter2.js': [('一百二十日元哦。', '一百二十哦。'), ('巧克力芭菲，800 日元。', '巧克力芭菲。'),
                          ("'借款是五十万日元'", "'借款是五十万'"), ('借款　五十万日元', '借款　五十万')],
}


def read(p):
    return p.read_text(encoding='utf-8-sig')


def one(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new, 1)


def strip_xhs_save(text):
    text = re.sub(r'^//(?:.|\n)*?(?=\'use strict\';)', '', text, count=1)
    text = re.sub(r'^  const (?:MIN_CLIENT|TIMEOUT) = .*\n|^  let useXhs = .*\n', '', text, flags=re.M)
    text = re.sub(r'^  const mini = .*?^  // 存档坏了', '  // 存档坏了', text, flags=re.M | re.S)
    text = re.sub(r'^  // 客户端版本：.*?^  // 真的写', '  // 真的写', text, flags=re.M | re.S)
    text = re.sub(r'^  // 启动时读一次.*\n', '  // 启动时读取存档。\n', text, flags=re.M)
    text = re.sub(r'^      const m = mini\(\);.*?^      if \(probeLs\(\)\)', '      const lists = [];\n      if (probeLs())', text,
                  flags=re.M | re.S)
    text = re.sub(r'^    if \(useXhs\) .*\n', '', text, flags=re.M)
    text = text.replace('(useXhs || probeLs())', 'probeLs()').replace("useXhs ? 'xhs' : ", '')
    assert not re.search(r'\bxhs\b|\buseXhs\b|\bmini\(|\bsettle\(', text)
    return text


def image_refs(data):
    refs = set()

    def walk(o):
        if isinstance(o, str):
            if o.startswith('assets/') and o.lower().endswith('.png'):
                refs.add(o)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, dict):
            for v in o.values():
                walk(v)
    walk(data)
    for p in [GAME / 'main.js'] + sorted((GAME / 'engine').glob('*.js')) + sorted((GAME / 'story').glob('*.js')):
        refs.update(m.group(1) for m in re.finditer(r"['\"](assets/[^'\"$]+\.png)['\"]", read(p)))
    maps = read(GAME / 'assets' / 'maps' / 'manifest.js')
    actors = read(GAME / 'assets' / 'cast' / 'manifest.js').strip()
    walk(json.loads(actors.removeprefix('Object.assign(window.GAME_DATA.chars,').removesuffix(');')))
    walk(json.loads(maps[maps.index('=') + 1:].strip().rstrip(';')))
    return refs


def source_files(media):
    files = {}
    html = read(GAME / 'index.html')
    html = one(html, '<meta charset="utf-8">', '<meta charset="utf-8">\n<link rel="icon" href="data:,">')
    html = one(html, '<script src="data.js"></script>',
               f'<script async src="{IQ_SDK}"></script>\n<script src="iq_orient.js"></script>\n'
               '<script>window.__GT_IQIYI = true;</script>\n<script src="iq_ad.js"></script>\n<script src="data.js"></script>')
    files['index.html'] = html.encode('utf8')
    files['assets/cast/manifest.js'] = (GAME / 'assets/cast/manifest.js').read_bytes()
    files['iq_orient.js'] = (HERE / 'web_extras' / 'iq_orient.js').read_bytes()
    files['iq_ad.js'] = (HERE / 'web_extras' / 'iq_ad.js').read_bytes()
    for name in ['main.js'] + [f'engine/{p.name}' for p in sorted((GAME / 'engine').glob('*.js'))] + \
            [f'story/{p.name}' for p in sorted((GAME / 'story').glob('*.js'))]:
        text = read(GAME / name)
        for old, new in MONEY.get(name, []):
            text = one(text, old, new)
        if name == 'engine/script.js':
            text = text.replace('G.world.player?.cid', '(G.world.player && G.world.player.cid)')
        if name == 'engine/save.js':
            text = strip_xhs_save(text)
        if name == 'engine/ads.js':
            # 仅改爱奇艺产物，其他平台继续使用原适配层和平台开关。
            text = text.replace('window.MetaH5Ad', 'window.IqRewardAd').replace('__GT_233', '__GT_IQIYI')
        files[name] = text.encode('utf8')
    raw = read(GAME / 'data.js')
    data = json.loads(raw[len('window.GAME_DATA = '):].strip().rstrip(';'))
    data['audio']['music'].pop('title_song', None)          # 标题曲是商业歌曲翻弹，爱奇艺包不带（和上一版一样）
    # 第六章已移除小钢珠转轮小节，打包时同步剔除对应背景与贴图
    if 'bg' in data:
        data['bg'].pop('daily_v2', None)
        dp = data['bg'].get('daily_props')
        if isinstance(dp, dict):
            for k in ('tag2', 'reel_red', 'reel_blur', 'reel_unlit', 'stamp', 'stool'):
                dp.pop(k, None)
    raw = 'window.GAME_DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    files['data.js'] = raw.encode('utf8')
    files['assets/maps/manifest.js'] = (GAME / 'assets' / 'maps' / 'manifest.js').read_bytes()
    for ref in sorted(image_refs(data)):
        files[ref] = (GAME / ref).read_bytes()
    with zipfile.ZipFile(media) as z:
        for n in z.namelist():
            if n.startswith(('assets/audio/', 'assets/video/')) and n.endswith(('.mp3', '.mp4')):
                files[n] = z.read(n)
    wanted = set(re.findall(r'"(assets/(?:audio|video)/[^"]+\.(?:mp3|mp4))"', raw))
    assert wanted <= set(files), sorted(wanted - set(files))[:8]
    return files


def rotate(files):
    selected = ['index.html', 'engine/core.js', 'engine/touch.js']
    with TemporaryDirectory(dir=HERE) as folder:
        root = Path(folder)
        for name in selected:
            (root / name).parent.mkdir(exist_ok=True)
            (root / name).write_bytes(files[name])
        rotate_patch.apply(str(root), web=False)
        for name in selected:
            files[name] = (root / name).read_bytes()
    html = files['index.html'].decode('utf8').replace('calc(env(safe-area-inset-top, 0px) + 24px)', 'env(safe-area-inset-top, 0px)')
    files['index.html'] = html.encode('utf8')


def compliance(files):
    for src, dst in RENAMES.items():
        assert src in files and dst not in files
        files[dst] = files.pop(src)
    refs = dict.fromkeys(RENAMES, 0)
    for name in tuple(files):
        if not name.endswith(('.js', '.html')):
            continue
        text = files[name].decode('utf8')
        for src, dst in RENAMES.items():
            refs[src] += text.count(src)
            text = text.replace(src, dst)
        text = text.replace(' · 游戏版', '').replace('～ 游 戏 版 ～', '～ 像 素 剧 场 ～')
        text = text.replace('继续游戏', '继续').replace('打游戏', '玩掌机')
        text = text.replace('小游戏', '小挑战').replace('游戏', '剧场')
        if name == 'data.js':
            text = re.sub(r',"webm":"assets/video/[^"]+"', '', text)
        if name == 'engine/script.js':
            text = one(text, """v.webm && el.canPlayType('video/webm; codecs="vp9, opus"') ? v.webm : v.src""", 'v.src')
        files[name] = text.encode('utf8')
    assert all(refs.values()), refs
    # data.js 里只有字库的字形表（上一版审核没点它），不算台词
    left = [n for n, b in files.items() if n.endswith('.js') and n != 'data.js' and re.search('日元|円|￥|¥', b.decode('utf8'))]
    assert not left, ('还有货币单位', left)


def embed_images(files):
    from io import BytesIO
    from PIL import Image
    prefix, suffix = b'window.PACK=window.PACK||{};Object.assign(window.PACK,', b');\n'
    manifest, scripts = {}, []
    size = len(prefix) + len(suffix) + 2

    def flush():
        nonlocal size
        name = f'pack/p{len(scripts):02d}.js'
        files[name] = prefix + json.dumps(manifest, ensure_ascii=False, separators=(',', ':')).encode('utf8') + suffix
        assert len(files[name]) <= 400_000
        scripts.append(name)
        manifest.clear()
        size = len(prefix) + len(suffix) + 2

    for name in sorted(n for n in files if n.endswith('.png')):
        raw = files.pop(name)
        mime = 'png'
        if name.startswith('assets/cast/'):
            out = BytesIO()
            Image.open(BytesIO(raw)).save(out, format='WEBP', lossless=True, method=6)
            if len(out.getvalue()) < len(raw):
                raw, mime = out.getvalue(), 'webp'
        uri = 'data:image/' + mime + ';base64,' + base64.b64encode(raw).decode('ascii')
        entry = len(json.dumps(name, ensure_ascii=False).encode('utf8')) + len(uri) + 4
        if size + entry > 400_000:
            flush()
        manifest[name] = uri
        size += entry
    if manifest:
        flush()
    core = files['engine/core.js'].decode('utf8')
    if 'window.PACK[src]' not in core:
        core = one(core, 'im.src = src;', 'im.src = (window.PACK && window.PACK[src]) || src;')
    files['engine/core.js'] = core.encode('utf8')
    html = files['index.html'].decode('utf8')
    tags = ''.join(f'<script src="{n}"></script>\n' for n in scripts)
    files['index.html'] = one(html, '<script src="data.js"></script>', tags + '<script src="data.js"></script>').encode('utf8')
    return len(scripts)


def strip_comments(files, esbuild):
    assert Path(esbuild).is_file(), ('找不到 esbuild，请用 --esbuild 指定', esbuild)

    def minify(text, loader='js'):
        result = subprocess.run([str(esbuild), '--minify-whitespace', '--target=es2017',
                                 '--charset=utf8', '--legal-comments=none', f'--loader={loader}'],
                                input=text.encode('utf8'), capture_output=True, check=True)
        return result.stdout.decode('utf8')

    for name in tuple(files):
        if name == 'data.js' or name.startswith('pack/'):
            continue          # 由 JSON 生成，本来没有注释
        if name.endswith('.js'):
            files[name] = minify(files[name].decode('utf8')).encode('utf8')
        elif name.endswith('.html'):
            text = re.sub(r'<!--.*?-->', '', files[name].decode('utf8'), flags=re.S)
            text = re.sub(r'(<script\b[^>]*>)(.*?)(</script>)',
                          lambda m: m[1] + minify(m[2]) + m[3] if m[2].strip() else m[0], text, flags=re.S)
            text = re.sub(r'(<style\b[^>]*>)(.*?)(</style>)',
                          lambda m: m[1] + minify(m[2], 'css') + m[3], text, flags=re.S)
            files[name] = text.encode('utf8')


def assert_compliance(files):
    # 只查 233 平台的名字；数据和图片里偶然出现的数字串不算。
    forbidden = re.compile('(?i:metah5ad)|233乐园|233xyx|__GT_233|口袋方舟|游戏|日元|美元|现金|円|￥|¥')
    for name, blob in files.items():
        if not name.endswith(('.js', '.html')):
            continue
        text = blob.decode('utf8')
        if name == 'data.js':
            # 仅字形表获豁免，其他数据中的显示文案和资源引用仍然要检查。
            data = json.loads(text.split('=', 1)[1].strip().rstrip(';'))
            for font in data['font'].values():
                font.pop('glyphs')
            strings = []

            def collect(value):
                if isinstance(value, str):
                    strings.append(value)
                elif isinstance(value, dict):
                    for key, child in value.items():
                        strings.append(key)
                        collect(child)
                elif isinstance(value, list):
                    for child in value:
                        collect(child)
            collect(data)
            text = '\n'.join(strings)
        match = forbidden.search(text)
        assert not match, ('产物含禁用字样', name, match.group() if match else '',
                           text[max(0, match.start() - 30):match.end() + 30] if match else '')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--media', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--esbuild', default=shutil.which('esbuild') or
                    r'D:\CodeWorkSpace\rusty-lake-promo\233-listing\_ark\bin\esbuild.exe')
    a = ap.parse_args()
    files = source_files(a.media)
    rotate(files)
    compliance(files)
    packs = embed_images(files)
    strip_comments(files, a.esbuild)
    assert_compliance(files)
    unpacked = sum(map(len, files.values()))
    assert len(files) <= 500 and unpacked < 20_000_000, (len(files), unpacked)
    assert all(Path(n).suffix in IQ_FILES and all(PATH_PART.fullmatch(p) for p in n.split('/')) for n in files)
    html = files['index.html'].decode('utf8')
    assert all(s in files or s == IQ_SDK for s in re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', html))
    assert html.index('src="iq_ad.js"') < html.index('src="engine/core.js"') < html.index('src="engine/ads.js"')
    assert 'window.__GT_IQIYI=true' in html
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(files, key=lambda n: (n != 'index.html', n)):
            z.writestr(zipfile.ZipInfo(n), files[n], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    blob = out.read_bytes()
    print(f'{out}  文件 {len(files)}（图片包 {packs}）  解包 {unpacked:,}  zip {len(blob):,}  sha256 {hashlib.sha256(blob).hexdigest()}')


if __name__ == '__main__':
    main()
