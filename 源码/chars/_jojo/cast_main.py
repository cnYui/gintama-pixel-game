# 12 个主要人物（2026-11-29 初稿，用户确认过的造型）：万事屋、真选组、攘夷志士、阿妙 / 月咏 / 神威。
from .kit import who, edit, P_, head_part, torso_part, uniform_torso, chain, HEIGHT

SWORD = dict(kind='katana', col='#3a3446', dark='#1e1a26', hilt='#c8a034')
BOKUTO = dict(kind='bokuto', col='#c89458', dark='#8a5c30', hilt='#3a2a22')

# ================================================================ 坂田银时
GIN_PAL = P_(W='#f2f4fa', V='#c8cde2', v='#9096b6', e='#a8302e', b='#2a2038',
             k='#2a2632', K='#3e3a4c', j='#f4f4f8', q='#b8bcd0', B='#3c6cd4', N='#28305c')
GIN_HEAD = '''
......vVVv.vVVv...
....vVWWWWvWWWWVv.
...vWWWWWWWWWWWWWv
..vWWVVWWWWWWVVWWv
.vWWWWWVWWWWWWWVWv
.vVWWWWWWVVWWWWWWv
vWWWVVWWWWWWWVVWWv
vWVWWWWsWWWsWWsWv.
.vWWVsbbbbssbbbbv.
.vWVVsswesssweSWv.
..vWVdssssssssSv..
...vvddssssmmsd...
.....dddsssssd....
.......ddddsd.....
'''
GIN_TORSO = '''
qkkkBjjj
qkkkBjjj
qkkkkBjj
qkkkkBjj
qkkkkBjj
qNNNNNNN
qjjjBkkj
qjjjBkkj
qjjjBkkj
'''
who('gintoki', 177, GIN_HEAD, GIN_PAL, GIN_TORSO, '#2a2632', '#2a2632', '#1c1824', sleeveF='#f4f4f8', cuffF='#3c6cd4',
    coat=dict(len=4, col='#f4f4f8', flare=1, open=(0, 2), trim='#3c6cd4'), boot=('#1c1824', 3), sheath=BOKUTO)

# ---------------------------------------------------------------- 白夜叉（攘夷时代的银时）：白头带、白羽织、深色铠甲
SHIRO_HEAD = edit(GIN_HEAD, r6='vHHHHHHHHHHHHHHHHv', r7='vWVWWWWsWWWsWWsWv.')
who('shiroyasha', 177, SHIRO_HEAD, P_(**dict(GIN_PAL, H='#ffffff', j='#eceef4', q='#aab0c4', M='#4a5268', N='#8a2a30')), '''
qjMMMMjj
qjMMMMMj
qjMMMMMj
qjjMMMjj
qjjMMMjj
qNNNNNNN
qMMMMMMj
qjMMMMjj
qjjMMjjj
''', '#eceef4', '#3a3a4c', '#2a2632', cuff='#aab0c4', coat=dict(len=5, col='#eceef4', flare=1, open=(0, 2)),
    boot=('#3a3446', 4), sheath=SWORD,
    back=head_part('''
....HHHH
..HHHH..
HHH.....
HH......
H.......
''', -5, 6))

# ================================================================ 志村新八
SHIN_PAL = P_(K='#2c2a3c', k='#16121e', h='#3e3a56', g='#b8bed2', e='#2e2a40',
              j='#f4f4f0', q='#c0c4d0', L='#4a7cd0', H='#90b4de', n='#6a8cba', A='#e8688a', a='#b04466', O='#f4f2ea', Z='#925c3c',
              Y='#f2c83c', y='#b08820', R='#d83a3a')
SHIN_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKhhKKKKk..
..kKKKKKKKKKhKKKk.
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKk.
.kKKKKKkKKKKKkKKk.
.kKKKsggggsggggsk.
.kKKsgwegsgwegsk..
.kKKdsssssssssSk..
..kKddssssssssd...
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
who('shinpachi', 168, SHIN_HEAD, SHIN_PAL, '''
qLjjjjLj
qjLjjLjj
qjjLLjjj
qjjjjjjj
qjjjjjjj
qHHHHHHH
qHHHnHHH
qHHHnHHH
''', '#f4f4f0', '#90b4de', '#f2f2f2', cuff='#4a7cd0', skirt=dict(len=4, col='#90b4de', flare=1, pleat=2), shoe_h=1,
    sheath=BOKUTO, expr={'glint': 'glint'},
    torsos={'apron': dict(torso='''
qLjjjjLj
qjZjjZjj
qjZZZZjj
qjZZZZjj
qjZZZZjj
qZZZZZZH
qHZZZZHH
qHZZZZHH
'''), 'happi': dict(torso='''
qAAOOAAA
qAAOOAAA
qAAAOAAA
qAAAOAAA
qAAAOAAA
qaaaaaaa
qHHHnHHH
qHHHnHHH
''', sleeve='#e8688a', sleeveF='#e8688a')})

# ================================================================ 神乐
KAG_PAL = P_(O='#f46a2c', o='#c84a1e', R='#8c2e16', F='#ff9c5c', n='#2a2436', G='#f0c040', p='#a070d0',
             e='#2f62e0', j='#d42a30', q='#94181e', Y='#f4c430', W='#f4f2ee')
KAG_HEAD = '''
.nnn.oooooooo.nnn.
nGnnoOOOOOOOOonGnn
nnGnOOFFOOOOOOnnGn
nnnoOOOOOOOFFOOnnn
.nnOOOOOOOOOOOOOnn
.poOOFOOOOOOFOOOo.
.pOOoOOOoOOOoOOoOo
.oOOOsObbsssbbOsO.
.oOOsswwessswwesO.
.oOOdswwessswwesO.
..oOdsssssssssSo..
...o.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
'''
who('kagura', 155, KAG_HEAD, KAG_PAL, '''
qjYYjjjj
qjjjYjjj
qjjjjYjj
qjjjjjYj
qWWWWWWW
qjjjjjjj
qjjjjjjj
''', '#d42a30', '#2a2632', '#1c1824', cuff='#f4c430', coat=dict(len=2, col='#d42a30', flare=1, trim='#f4c430', open=(1, 1)),
    sheath=dict(kind='umbrella'), umb=('#b49ad8', '#7a5ca8'))


# ================================================================ 真选组
def shinsen(cid, cm, head, pal, **kw):
    p = dict(j='#28242f', q='#16121c', G='#d8b04a', C='#f4f2ee')
    p.update(pal)
    kw.setdefault('sheath', SWORD)
    return who(cid, cm, head, P_(**p), uniform_torso(HEIGHT[cm][0]), '#28242f', '#24202a', '#18141e', cuff='#d8b04a',
               coat=dict(len=3, col='#28242f', flare=1, open=(1, 2), trim='#d8b04a'), boot=('#18141e', 4), **kw)


KONDO_PAL = dict(K='#4c3628', k='#24160e', h='#6e5240', e='#2a2020', D='#b08a72', b='#24160e')
KONDO_HEAD = '''
......kkkkkk......
....kkKkKKkKkk....
...kKKKKKKKKKKk...
..kKKhKKKKKhKKKk..
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKk.
.kKKKsssssssssssk.
.kKKsbbbbssbbbbs..
.kKdsswessssweSs..
.kKdssssssssssSs..
..kddsssssssssd...
...DdsDsDmmmDsD...
....DDDDDDDDDD....
......DDDDDD......
'''
shinsen('kondo', 184, KONDO_HEAD, KONDO_PAL)

# ---------------------------------------------------------------- 土方十四郎（叼烟：烟雾由原模块的特效画）
HIJI_PAL = dict(K='#262a3e', k='#12121e', h='#465074', e='#2c3c78', b='#12121e', c='#f4f0e8', r='#ff5c2c',
                A='#2a2630', a='#16121c', U='#4a4456')
HIJI_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKKKKKKk..
..kKKKKKhKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKsKKKKKKsKKk
.kKKKsssKKKKKssKk.
.kKKsbbbsKKsbbbsk.
.kKKssewsKsseweSk.
..kKdsssssssssSk..
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
# 爆炸头 + 满脸黑灰（第四章蛋黄酱 / 爆炸梗）
AFRO = '''
.......aaaa..aaaa.......
....aaaAAAAaaAAAAaaa....
..aaAAUAAAAAAAAUAAAAaa..
.aAAAAAAAUAAAAAAAAUAAAa.
aAAUAAAAAAAAAUAAAAAAAAAa
aAAAAAAUAAAAAAAAAAUAAAAa
aAAAAAAAAAAAUAAAAAAAAUAa
aAUAAAAAAAAAAAAAAAAAAAAa
.aAAAAAAdddddddddddAAAa.
.aAAAAAdbbbddddbbbdAAAa.
..aAAAddwwedddwwedddAa..
...aaaddddddddddddddaa..
.....a.dddddmmmmddd.....
........dddddddddd......
..........ddddd.........
'''
shinsen('hijikata', 177, HIJI_HEAD, HIJI_PAL, heads={'afro': (AFRO, (12, 14))},
        over_head=lambda cv, B, P, ctx: None if P.get('expr') in ('sleep', 'shock', 'afro') or P.get('lie') else (
            cv.put(ctx['hx0'] + 13, ctx['hy0'] + 11, B.pal['c']), cv.put(ctx['hx0'] + 14, ctx['hy0'] + 11, B.pal['c']),
            cv.put(ctx['hx0'] + 15, ctx['hy0'] + 11, B.pal['r'])),
        head_extra=lambda cv, x, y, pal: (cv.put(x + 13, y + 11, pal['c']), cv.put(x + 14, y + 11, pal['c']),
                                          cv.put(x + 15, y + 11, pal['r'])) if cv.w < 24 else None)

# ---------------------------------------------------------------- 冲田总悟（红眼罩）
OKITA_PAL = dict(K='#c89c64', k='#6e4c28', L='#e8c890', h='#a07a48', e='#b02a2a', b='#6e4c28', R='#d8343c', X='#8a1c28')
OKITA_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKLLKKKKKKk..
..kKKKKKKKKKLLKKk.
.kKKKKKKKKKKKKKKKk
.khKKKKKKKKKKKKKKk
.khKKKKsKKKKsKKsKk
.khKKsbbbsssbbbsk.
.khKsswwessswwesSk
.kKKdswwessswwesk.
..kKdssssssssssk..
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
OKITA_MASK = edit(OKITA_HEAD, r7='.khKXXXXXXXXXXXXk.', r8='.khXRRwwwRRRwwwRXk', r9='.kKXRRwbwRRRwbwRk.',
                  r10='..kKXXXXXXXXXXXk..')
shinsen('okita', 170, OKITA_HEAD, OKITA_PAL, heads={'mask': OKITA_MASK})

# ================================================================ 桂小太郎
KATS_PAL = P_(K='#262438', k='#100e1a', h='#46426a', e='#3a2a2a', b='#100e1a',
              H='#eeeef4', j='#94b4d8', q='#c4c8d8', L='#3c5c90', N='#2a3a68')
KATS_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKKKKKKk..
..kKKKKKKKhhKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKsbbbsssbbbKk
.kKKKsswessssweKk.
.kKKKdswessssweKk.
.kKKKddsssssssKKk.
.kKKk.ddsssmmsKk..
.kKk...ddssssdk...
..k......dddd.....
'''
KATS_HAIR = '''
kKK..
kKKk.
kKKk.
kKKk.
kKKk.
kKKk.
kKKk.
kKKk.
.kKk.
..k..
'''
who('katsura', 175, KATS_HEAD, KATS_PAL, '''
qHLjjjLH
qHjLjLjH
qHjjLjjH
qHjjjjjH
qHjjjjjH
qHNNNNNH
qHjjjjjH
qHjjjjjH
qHjjjjjH
''', '#eeeef4', '#4a5a84', '#f0f0f0', shoe_h=1, coat=dict(len=4, col='#eeeef4', flare=1, open=(-1, 2)),
    back=head_part(KATS_HAIR, 0, 10), sheath=SWORD)

# ================================================================ 高杉晋助
TAKA_PAL = P_(K='#2e2846', k='#120e20', h='#504870', e='#2a8a74', b='#120e20', W='#eeeae4', V='#bcb8c4',
              j='#5c3a8e', q='#3a2260', G='#f0c040', N='#1e1a2a', R='#a03040')
TAKA_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKhKKKKKk..
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKWk
.kKKKKKsKKKsKKKWKk
.kKKKsbbbsVWWWWKk.
.kKKssewsWWWVWWk..
.kKKdsssssssssSk..
..kKdssssssssssk..
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
TAKA_TORSO = '''
qNjjjjjj
qjNjjjjj
qjjNjGGj
qjjjNjGj
qjjjjjjj
qRRRRRRR
qjGGjjjj
qjjGjjjj
'''
TAKA_KW = dict(shoe_h=1, coat=dict(len=6, col='#5c3a8e', flare=1, line=1),
               pat_arm=lambda k, i, n: '#f0c040' if (k * 3 + i * 2) % 13 == 6 else None, sheath=SWORD)
who('takasugi', 170, TAKA_HEAD, TAKA_PAL, TAKA_TORSO, '#5c3a8e', '#5c3a8e', '#2a2432', **TAKA_KW)
# 攘夷时代：还没缠绷带，两只眼睛都在
TAKA_YOUNG_HEAD = edit(TAKA_HEAD, r5='.kKKKKKKKKKKKKKKKk', r6='.kKKKKKsKKKsKKKsKk', r7='.kKKKsbbbsssbbbsk.',
                       r8='.kKKssewsssseweSk.')
who('takasugi__young', 170, TAKA_YOUNG_HEAD, TAKA_PAL, TAKA_TORSO, '#5c3a8e', '#5c3a8e', '#2a2432', **TAKA_KW)

# ================================================================ 坂本辰马
SAKA_PAL = P_(K='#4a3022', k='#1e120c', h='#6e4c38', g='#24222e', G='#8ea0c4', b='#1e120c', t='#ffffff',
              j='#9a2232', q='#5c1220', I='#2a2632', N='#4a3426')
SAKA_HEAD = '''
....kk.kkk.kk.....
..kkKKkKKKkKKkk...
.kKKKKKKKKKKKKKk..
kKKhKKKKKhKKKKKKk.
kKKKKKKKKKKKKKKKKk
kKKKKKKKKKKKKKKKKk
.kKKKKsKKKsKKKsKKk
.kKKKsgggsgsgggsk.
.kKKssgGgsssgGgsk.
.kKKdsssssssssSk..
..kKdssssssssss...
...k.ddsttttssd...
.....dddssssd.....
.......ddddd......
'''
who('sakamoto', 183, SAKA_HEAD, SAKA_PAL, '''
qjjIIIjj
qjjIIIjj
qjjjIIjj
qjjjIIjj
qjjjIIjj
qjjjIIjj
qjNNNNNj
qjjjIIjj
qjjjIIjj
qjjjIIjj
''', '#9a2232', '#2a2632', '#1e1a24', boot=('#1e1a24', 4), coat=dict(len=5, col='#9a2232', flare=1, open=(0, 2)), sheath=SWORD)

# ================================================================ 志村妙
OTAE_PAL = P_(K='#5c3626', k='#26140e', h='#7e5040', e='#5a3020', b='#26140e',
              j='#f08c9a', q='#c05a70', F='#fff0b4', N='#34487c', n='#5aa070')
OTAE_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKKKKKKk..
..kKKKKKKhKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKsKKKsKKsKKk
.kKKKsbbbsssbbbsk.
.kKKsswwessswwesk.
.kKKdswwessswwesk.
..kKdssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
'''
who('otae', 163, OTAE_HEAD, OTAE_PAL, '''
qjFjjjjj
qjjjjjFj
qjjjFjjj
qNNNNNNN
qnnnnnnn
qNNNNNNN
qjjFjjjj
qjjjjjFj
''', '#f08c9a', '#f08c9a', '#f4f2ee', shoe_h=1, coat=dict(len=5, col='#f08c9a', flare=0, line=1, dots=(-2, '#fff0b4')),
    pat_arm=lambda k, i, n: '#fff0b4' if (k * 3 + i) % 7 == 2 else None, back=head_part('''
..kk.
.kKKk
kKKKk
kKKk.
kKK..
.kK..
..k..
''', -3, 0))

# ================================================================ 月咏
TSUKU_PAL = P_(K='#e8d48c', k='#8a6c2a', h='#fff0b8', L='#c4a858', e='#7a4aa8', b='#3a2418', x='#d07878',
               G='#d8dce8', g='#8c94ac', j='#2a2634', q='#141018', N='#6a3a92', P='#a07ad0')
TSUKU_HEAD = '''
.....GkkkkkkG.....
.....kgKKKKKgk....
...kKKKhKKKKKKKk..
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kLKKKKKKKKKKKKKKk
.kLKKKsKKKsKKKKsKk
.kLKKsbbbsssbbbsk.
.kLKsswxessswwesk.
.kKKdswwesssxwesk.
..kKdssssssxsssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
'''
who('tsukuyo', 168, TSUKU_HEAD, TSUKU_PAL, '''
qjjPjjjj
qjjjPjjj
qjjjjPjj
qjjjjjPj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#2a2634', '#3a3446', '#1c1824', cuff='#a07ad0', coat=dict(len=2, col='#2a2634', flare=1, trim='#a07ad0'),
    boot=('#1c1824', 4))

# ================================================================ 神威（平时眯眼笑，认真起来才睁眼）
KAMUI_PAL = P_(O='#ec7458', o='#b84a36', F='#ff9c7c', b='#4a1e14', e='#3a6ae0',
               j='#2c3458', q='#181c34', W='#d8d8e4', N='#4a2a3a')
KAMUI_HEAD = '''
...........oo.....
.......oooo.o.....
.....ooOOOOoo.....
...oOOOOFFOOOOOo..
..oOOOOOOOOOFOOOo.
.oOOOOOOOOOOOOOOOo
.oOOOOOOOOOOOOOOOo
.oOOOOoOOOoOOOoOOo
.oOOOsssssssssssO.
.oOOssbsssssbsssO.
.oOOdbsbsssbsbssO.
..oOdssssssssso...
...o.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
KAMUI_OPEN = edit(KAMUI_HEAD, r9='.oOOsbbbssssbbbsO.', r10='.oOOdswesssswessO.')
KAMUI_EVIL = edit(KAMUI_OPEN, r12='...o.ddssmmmmsd...')
who('kamui', 168, KAMUI_HEAD, KAMUI_PAL, '''
qjWWjjjj
qjjjWjjj
qjjjjWjj
qjjjjWjj
qjjjjWjj
qNNNNNNN
qjjjjWjj
qjjjjWjj
''', '#2c3458', '#2a2a3c', '#1c1824', chin=14, cuff='#d8d8e4', coat=dict(len=2, col='#2c3458', flare=0, open=(1, 1)),
    back=head_part('''
.oO
oOo
.oO
oOo
.oO
oOo
.oO
oOo
.oO
..o
''', 0, 9, when=lambda P: P.get('torso') != 'nobraid' and not P.get('lie')),
    heads={'open_eyes': (KAMUI_OPEN, (9, 14)), 'evil': (KAMUI_EVIL, (9, 14))},
    expr={'angry': 'normal', 'determined': 'normal', 'cool': 'normal', 'blink': 'normal', 'sleep': 'normal'},
    sheath=dict(kind='umbrella'), umb=('#8a5ab8', '#52346e'))
