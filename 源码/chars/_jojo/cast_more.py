# 其余主要配角。头一律 18 格宽左右、下巴在第 13 行；身高差放在躯干和腿上。配色沿用原来各人模块里的角色色。
from .kit import who, edit, P_, head_part, torso_part, uniform_torso, cape, apron, HEIGHT

SWORD = dict(kind='katana', col='#3a3446', dark='#1e1a26', hilt='#c8a034')
BOKUTO = dict(kind='bokuto', col='#c89458', dark='#8a5c30', hilt='#3a2a22')


def ssg(cid, cm, head, pal, **kw):
    p = dict(j='#28242f', q='#16121c', G='#d8b04a', C='#f4f2ee')
    p.update(pal)
    kw.setdefault('sheath', SWORD)
    return who(cid, cm, head, P_(**p), uniform_torso(HEIGHT[cm][0]), '#28242f', '#24202a', '#18141e', cuff='#d8b04a',
               coat=dict(len=3, col='#28242f', flare=1, open=(1, 2), trim='#d8b04a'), boot=('#18141e', 4), **kw)


# ================================================================ 真选组其他人
# 伊东鸭太郎：浅棕色整齐头发、黑框眼镜、白色长外套
who('ito', 180, '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKLLLKKKKKk..
..kKKLLKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKssssssKKKk
.kKKKssssssssssKk.
.kKKsggggssggggsk.
.kKKdgwegggggwegk.
..kKdggggssggggs..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
''', P_(K='#b8956a', k='#6a4e30', L='#d8bc90', g='#221c2c', e='#3a3050', j='#eceef6', q='#b0b4c8', N='#28242f',
        G='#d8b04a', C='#f4f2ee'), '''
qjjCCNjj
qjNCCNjj
qjNCGNjj
qjNNGNjj
qjjNGNjj
qjjNGNjj
qjjNGNjj
qGGGGGGG
qjjNNNjj
''', '#eceef6', '#24202a', '#18141e', cuff='#d8b04a', coat=dict(len=6, col='#eceef6', flare=1, open=(-1, 2)),
    boot=('#18141e', 4), sheath=SWORD, expr={'glint': 'glint'})

# 山崎退：大众脸、深棕短发
ssg('yamazaki', 170, '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKhhKKKk..
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKssKKssKssKKk
.kKKKsbbbsssbbbsk.
.kKKssweessssweek.
.kKKdsssssssssssk.
..kKdssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
''', dict(K='#4a362a', k='#231610', h='#6a5242', e='#231610', b='#231610'))

# 托西（土方的宅男人格）：同样的发型，眼神软下来、不叼烟
TOSHI_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKKKKKKk..
..kKKKKKhKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKsKKKKKKsKKk
.kKKKsssKKKKKssKk.
.kKKsssssKKsssssk.
.kKKsbbbsKKsbbbsk.
..kKswwessssswwek.
...kddssssmmmssd..
.....dddsssssd....
.......ddddsd.....
'''
TOSHI_DOWN = '''
..................
..................
..................
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKKKKKKKKk..
..kKKKKKhKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
..kKKKKKKKKKKKKKk.
...kkdsss2ssss2k..
.......ddd2sd.2...
'''
ssg('toshi', 177, TOSHI_HEAD, dict(K='#262a3e', k='#12121e', h='#465074', e='#4a6ab8', b='#12121e'),
    heads={'down': TOSHI_DOWN})

# 伊东派叛变队士（四种发型色，白头带红记号）
GRUNT_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKhKKKKKKk..
..kKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kHHHHHHHHHHHRRHHk
.kKKKKsssssssssKKk
.kKKKsbbbsssbbbsk.
.kKKsswwessswwesk.
.kKKdssssssssssSk.
..kKdssssssssssk..
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
for i, (K, k, h) in enumerate((('#3a3646', '#1c1826', '#605a6e'), ('#68483a', '#3a261c', '#966e54'),
                               ('#563234', '#2c161a', '#7e5454'), ('#686874', '#3c3c48', '#9696a0'))):
    ssg('s08_grunt%d' % i, 175, GRUNT_HEAD, dict(K=K, k=k, h=h, e='#281e2c', b='#281e2c', R='#d62c38', H='#f4f4fa'))

# ================================================================ 攘夷时代的小孩和短发桂
KSHORT_HEAD = '''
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
..kKk.ddsssmmsk...
.....dddsssssd....
.......ddddsd.....
'''
KPAL = P_(K='#262438', k='#100e1a', h='#46426a', e='#6a4028', b='#100e1a', H='#eeeef4', j='#94b4d8', q='#c4c8d8',
          L='#3c5c90', N='#2a3a68')
who('katsura_short', 175, KSHORT_HEAD, KPAL, '''
qHLjjjLH
qHjLjLjH
qHjjLjjH
qHjjjjjH
qHjjjjjH
qHNNNNNH
qHjjjjjH
qHjjjjjH
qHjjjjjH
''', '#eeeef4', '#4a5a84', '#2a2432', shoe_h=1, coat=dict(len=4, col='#eeeef4', flare=1, open=(-1, 2)), sheath=SWORD)

who('katsura_kid', 130, KSHORT_HEAD, dict(KPAL, j='#b4d0ee', q='#7c9cc8'), '''
qjLjjjLj
qjjLjLjj
qjjjLjjj
qNNNNNNN
qNNNNNNN
qNNNNNNN
''', '#b4d0ee', '#2a3a68', '#1c1824', shoe_h=1, skirt=dict(len=3, col='#2a3a68', flare=1, pleat=2),
    back=head_part('''
...kkk......
..kKKKk.....
.kKKhKKk....
.kKKKKKKk...
kKKk........
kKKk........
kKKk........
kKKk........
.kKk........
.kKk........
..kk........
''', -3, -3), sheath=BOKUTO)

who('takasugi_kid', 130, '''
.....k.kkkk.......
...kkKkKKKKkkk....
..kKKKKKhKKKKKk...
..kKKhKKKKKKKKKk..
.kKKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKsKKKsKKsKk.
.kKKKsbbbsssbbbsk.
.kKKsswwessswwesk.
.kKKdswwessswwesk.
..kKdssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
''', P_(K='#4a3478', k='#1e1238', h='#6e52a0', e='#2a8a74', b='#1e1238', j='#8a5cac', q='#5a3a78', N='#787888',
        G='#a0a0b0'), '''
qjjNjjjj
qjjjNjjj
qjjjjNjj
qNNNNNNN
qGGGGGGG
qGGGGGGG
''', '#8a5cac', '#6a6a7a', '#1c1824', shoe_h=1, skirt=dict(len=3, col='#787888', flare=1, pleat=2), sheath=BOKUTO)

who('gintoki_kid', 130, '''
......vVVv.vVVv...
....vVWWWWvWWWWVv.
...vWWWWWWWWWWWWWv
..vWWVVWWWWWWVVWWv
.vWWWWWVWWWWWWWVWv
.vVWWWWWWVVWWWWWWv
vWWWVVWWWWWWWVVWWv
vWVWWWWsWWWsWWsWv.
.vWWVsbbbsssbbbsv.
.vWVssweessswweWv.
..vWdsweessssweSv.
...vvddssssmmsd...
.....dddsssssd....
.......ddddsd.....
''', P_(W='#f2f4fa', V='#c8cde2', v='#9096b6', e='#a8302e', b='#2a2038', j='#e6dcc4', q='#b4a488', N='#8a6c48'), '''
qjjNjjjj
qjjjNjjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
''', '#e6dcc4', '#d8b090', '#6a4a30', shoe_h=1, sleeve_len=4, skirt=dict(len=3, col='#e6dcc4', flare=1),
    bare=dict(top=0, skin='#e4ac84'), sheath=SWORD)

# ================================================================ 松阳 / 虚 / 胧
SHOU_HEAD = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKLLKKKKKKk..
..kKKLLKKKKKLLKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKsKKKsKKsKKk
.kKKKssssssssssKk.
.kKKssbbssssssbbk.
.kKKsbssbssssbssb.
.kKKddssssssssSKk.
.kKKk.ddsssmmsKk..
.kKk...ddssssdKk..
.kk......ddddkk...
'''
SHOU_OPEN = edit(SHOU_HEAD, r7='.kKKKsbbbsssbbbKk.', r8='.kKKsswwessswwesk.', r9='.kKKsswwessswwesk.')
SHOU_PAL = P_(K='#dcc490', k='#8a6c40', L='#f4e4b8', e='#6a8a5a', b='#5a4028', j='#c4dcb0', q='#8cac80',
              C='#f6eed8', N='#56607a', n='#6c7892')
SHOU_LONG = '''
kKKk..
kKKKk.
kKKKk.
kKLKk.
kKKKk.
kKKKk.
.kKKk.
.kKKk.
..kk..
'''
who('shouyou', 180, SHOU_HEAD, SHOU_PAL, '''
qjjCCjjj
qjjCCjjj
qjjjCCjj
qjjjCCjj
qjjjCCjj
qNNNNNNN
qjjjCCjj
qnnnCCnn
qnnnNNnn
''', '#c4dcb0', '#6c7892', '#2a2024', coat=dict(len=4, col='#c4dcb0', flare=1, open=(0, 2)), shoe_h=1,
    back=head_part(SHOU_LONG, -1, 10), sheath=dict(kind='katana', col='#42323e', dark='#241a24', hilt='#cecce0'),
    heads={'angry': edit(SHOU_OPEN, r7='.kKKKsssssssssssk.', r8='.kKKsbbwessswbbek.'),
           'determined': SHOU_OPEN, 'shock': edit(SHOU_OPEN, r12='.kKk...ddsmmsdKk..'),
           'shout': edit(SHOU_OPEN, r11='.kKKk.dds3333sKk..', r12='.kKk...dd33ssdKk..')},
    expr={'normal': 'normal', 'smile': 'normal', 'happy': 'normal'})

def _utsuro_glow(d):
    """发光的眼睛：过场剪影按这两种红认眼睛"""
    rows = d.heads_art['normal'].split(chr(10))
    rows[9] = rows[9].replace('wee', 'HGG')
    d.heads_art['glow'] = chr(10).join(rows)


who('utsuro', 180, '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKLKKKKKKk..
..kKKKLKKKKKKKKKk.
.kKKKKKKKKKKKLKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKsKKKsKKsKk
.kKKKssKKsssssssk.
.kKKssbbbsssbbbsk.
.kKKssweessssweek.
.kKKddssssssssSKk.
.kKKk.ddsssmmsKk..
.kKk...ddssssdKk..
.kk......ddddkk...
''', P_(K='#54486a', k='#221a34', L='#726690', s='#f2dccc', d='#caa89c', e='#d8202c', b='#221a34',
        j='#2c2838', q='#16121e', R='#a01c2c', N='#46405a', G='#ff323e', H='#ffbebe'), '''
qjjRjjjj
qjjRRjjj
qjjjRjjj
qjjjRjjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#2c2838', '#26222e', '#141018', skin='#f2dccc', coat=dict(len=6, col='#2c2838', flare=1, line=1), shoe_h=1,
    back=head_part('''
kKKk..
kKKKk.
kKKKk.
kKLKk.
kKKKk.
kKKKk.
kKKKk.
.kKKk.
.kKKk.
..kk..
''', -1, 10), sheath=SWORD,
    heads={'smile': edit('''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKLKKKKKKk..
..kKKKLKKKKKKKKKk.
.kKKKKKKKKKKKLKKKk
.kKKKKKKKKKKKKKKKk
.kKKKKKKsKKKsKKsKk
.kKKKssKKsssssssk.
.kKKssbssssssbssk.
.kKKsbsbssssbsbsk.
.kKKddsssssssmSKk.
.kKKk.ddsmmmmsKk..
.kKk...ddssssdKk..
.kk......ddddkk...
''')}, expr={'evil': 'smile'},
    on_apply=_utsuro_glow)

who('oboro', 178, '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKLLKKKKKk..
..kKKKLLKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKKKKKKKKKKKKKk
.kKKKsKKKsKKKsKKKk
.kKKKssKsssKssKsk.
.kKKssbbbsssbbbsk.
.kKKsswxessswxesk.
..kKddddssssdddk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
''', P_(K='#c8c6d6', k='#7a7692', L='#eeecf6', s='#f2d4c0', d='#c49c94', e='#6a4a90', x='#9a70c0', b='#3a3050',
        j='#2e2a38', q='#18141e', G='#8c8a9c', N='#46424e'), '''
qjGjjjGj
qjjGjGjj
qjjjGjjj
qjGGGGGj
qjGjjjGj
qjGGGGGj
qNNNNNNN
qjjjjjjj
qjjjjjjj
''', '#2e2a38', '#26222e', '#141018', skin='#f2d4c0', boot=('#141018', 4), coat=dict(len=3, col='#2e2a38', flare=1),
    sheath=SWORD, expr={'cool': 'normal'})

# ================================================================ 反派 / 杀手
NIZO = '''
.......kkkkkk.....
.....kkGgGGgGkk...
...kGGgGGGgGGGGk..
..kGgGGGgGGGGgGGk.
.kGGGGgGGGGgGGGGgk
.kGgGsssssssssssGk
.kGGsssssssssssssk
.kGsssbbbsssbbbsk.
.kGssssssssssssssk
.kGdsbbbbsssbbbbk.
..kddssssssssssd..
...k.dmtttttmsd...
.....dddsssssd....
.......ddddsd.....
'''
NIZO_OPEN = edit(NIZO, r9='.kGdsswwessswwesk.')
who('okada_nizo', 183, NIZO, P_(G='#c8bcb8', g='#948884', k='#4a3c3c', e='#a0202c', b='#3a2420', t='#f4f0e8',
                                j='#403a4e', q='#241e30', N='#6a6478'), '''
qjjNjjjj
qjjjNjjj
qjjjjNjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#403a4e', '#2a2634', '#141018', coat=dict(len=5, col='#403a4e', flare=1, line=1), shoe_h=1,
    sheath=dict(kind='katana', col='#6a1c2a', dark='#3c0e18', hilt='#2c2438'),
    heads={'open_eyes': NIZO_OPEN, 'evil': NIZO_OPEN})

who('naraku', 178, '''
...........kk...........
.........kkYYkk.........
.......kkYYyYYYkk.......
.....kkYYyYYYyYYYkk.....
...kkYYYYYyYYYYYyYYkk...
.kkYyYYYyYYYYyYYYYYYYkk.
kYYYYYyYYYYYYYYYyYYYYYYk
.kkkkkkkkkkkkkkkkkkkkkk.
.....kAAAAAAAAAAAAk.....
.....kAAAAAAAAAAAAk.....
.....kAsssssssssssk.....
......ddsssmmmssd.......
.......dddsssssd........
.........ddddsd.........
''', P_(Y='#d8bc78', y='#9a7c44', k='#3a2a22', A='#221e2c', s='#d4b4a0', d='#a88478', j='#2a2838', q='#161420',
        R='#943a48', B='#4a5484'), '''
qjBBjjjj
qjBjBjjj
qjjjjBjj
qjjjjjjj
qjjjjjjj
qRRRRRRR
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#2a2838', '#242232', '#141018', hax=12, skin='#d4b4a0', coat=dict(len=5, col='#2a2838', flare=1, line=1),
    boot=('#141018', 4), sheath=SWORD)

# ================================================================ 天人
who('amanto_cat', 168, '''
...kk.........kk..
..kPPk.......kPPk.
..kOPPkkkkkkkPPOk.
..kOOOOrOOOrOOOOk.
.kOOOOOrOOOrOOOOOk
.kOOOOOOOOOOOOOOOk
.kOOOOOOOOOOOOOOOk
.kOOOObbbOOObbbOk.
.kOOOOweOOOOOweOk.
WkOOOOweOWWWOweOkW
.kOOOOOWWWnWWWOOk.
W..kOOOWWmmmWWOk.W
....kkOOWWWWOOk...
......kkkkkkk.....
''', P_(O='#f09c48', r='#b86028', P='#f8a8b0', W='#fff4e4', n='#8a3038', e='#2a3a10', w='#c8e848', b='#6a3414',
        k='#4a2412', m='#8a3038', j='#4c3068', q='#2c1a40', N='#e88830'), '''
qjjNjjjj
qjjjNjjj
qjjjjNjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#4c3068', '#34244a', '#d8843c', hand='#f09c48', coat=dict(len=4, col='#4c3068', flare=1, line=1), shoe_h=1,
    sheath=dict(kind='katana', col='#6a2430', dark='#3c121c', hilt='#c8a034'))

who('amanto_pig', 180, '''
..................
..kkk.....kk.kkk..
.kPPPk..kkkkkPPPk.
.kPPPPkkPPPPPPPPk.
.kkPPPPPPPPPPPPkk.
.kPPLLPPPPPPPPPPPk
.kPLPPPPPPPPPPPPPk
.kPPPbbPPPPPPbbPPk
.kPPPPPbePPPebPPPk
.kPrPPPPnnnnnnPPk.
.kPPPPPnnkPnkPnPk.
..kPPPPnnnnnnnnPk.
...kPPPPmmmmmPPk..
.....kkkkkkkkkk...
''', P_(P='#f4a4ac', L='#fcd0d4', r='#e07884', n='#f8bcc0', e='#2a1418', b='#6a2a34', k='#5a2430', m='#8a3038',
        j='#6a4a36', q='#42281c', G='#c8ccd8', R='#a03038', N='#3a2418'), '''
qGGjjjjj
qjGGjjjj
qjjGGjjj
qjjjGGjj
qRRRRRRR
qjNjNjNj
qNNNNNNN
qjjjjjjj
qjjjjjjj
''', '#6a4a36', '#2c2430', '#1c1820', hand='#f4a4ac', boot=('#1c1820', 4), shoulder=1,
    sheath=dict(kind='katana', col='#4a4048', dark='#2a2430', hilt='#8a8a96'))

who('harusame', 183, '''
......rr..rr..rr..
......rRrkRRkkRr..
.....kkRRRRRRRkk..
...kkGGGGGGGGGGGk.
..kGGLLGGGGGGGGGGk
.kGGLGGGGGGgGGGGGk
.kGGGGGGGgGGGGGgGk
.kGGGbbbGGGGbbbGk.
.kGGGyeyGGGGyeyGk.
.kGgGGGGGGGGGGGGk.
.kGGGGGGGGGGGGkGk.
.kgtktktktktktktk.
..kgtgtgtgtgtgtk..
.....kkkkkkkkk....
''', P_(G='#78b868', L='#a8e090', g='#4c8448', r='#a8241c', R='#f05040', y='#f0e040', e='#201808', b='#1c3a1c',
        k='#14301a', t='#ffffff', j='#2c3a64', q='#182044', S='#78b868', C='#c8ccd8', N='#c83040'), '''
qCCjjjjj
qjCjjNjj
qjjjjNjj
qjjjjjjj
qjjjjjjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#2c3a64', '#222844', '#141420', hand='#78b868', boot=('#141420', 4), shoulder=1,
    sheath=dict(kind='katana', col='#5a4430', dark='#32241a', hilt='#8a8a96'))

# ================================================================ 吉原
who('housen', 215, '''
.......kkkkkk.....
.....kkWWWWWWkk...
...kWWWWWWWWWWWk..
..kWWVWWWWWWWVWWk.
.kWWVsssssssssVWWk
.kWVsssssssssssVWk
.kWVsVVVVssVVVVsk.
.kWVsbbbbssbbbbsk.
.kWVsswwessswwesk.
.kWVdssssdssssssk.
.kWVdVVVVVVVVVVVk.
.kWWVWWWmmmmWWWVk.
..kVWWWWWWWWWWVk..
...kkVVWWWWVVkk...
''', P_(W='#f2f2f6', V='#c0c0d0', k='#6a6a84', s='#ecd0c0', d='#c09c94', e='#4a78c0', b='#50505c', j='#302c3e',
        q='#1a1826', R='#7a2434', r='#561826', G='#a8a078'), '''
qjjRRjjjjj
qjjRRRjjjj
qjjjRRjjjj
qjjjRRjjjj
qjjjRRRjjj
qjjjRRRjjj
qjjjRRRjjj
qGGGGGGGGG
qjjjRRRjjj
qjjjRRRjjj
qjjjRRRjjj
qjjjRRRjjj
qjjjRRRjjj
''', '#302c3e', '#282434', '#141018', arm_w=4, leg_w=4, shoulder=1, skin='#ecd0c0',
    coat=dict(len=8, col='#302c3e', flare=2, open=(0, 2)), boot=('#141018', 5),
    back=[head_part('''
kWWk..
kWWWk.
kWVWk.
kWWWk.
kWWWk.
kWVWk.
.kWWk.
.kWWk.
..kk..
''', -2, 9), cape('#242032', '#14101e', hem=3, spread=4)],
    sheath=dict(kind='umbrella'), umb=('#682e46', '#40182a'), weapon_len=19,
    heads={'peace': edit('''
.......kkkkkk.....
.....kkWWWWWWkk...
...kWWWWWWWWWWWk..
..kWWVWWWWWWWVWWk.
.kWWVsssssssssVWWk
.kWVsssssssssssVWk
.kWVsVVVVssVVVVsk.
.kWVsssssssssssssk
.kWVssbbsssssbbsk.
.kWVdbssbdssbssbk.
.kWVdVVVVVVVVVVVk.
.kWWVWWmWWWWmWWVk.
..kVWWWWmmmmWWVk..
...kkVVWWWWVVkk...
''')})

HINO_HEAD = '''
..GG....kkkkkk....GG..
.GyyG.kkKKKKKKkk.GyyG.
..RGGkKKKKKKKKKKkGGR..
....kKGGGGGGGGGGKk....
...kKKKKKLLKKKKKKKk...
..kKPKKKKKKKKKKKPKKk..
..kPPPKsKKKsKKsKPPPk..
..kKPKsbbbsssbbbsPk...
..kKKsswwessswwesKk...
..kKKdswwessswwesKk...
..kKKdssssssssssKKk...
..kKKkddsssmmssdKKk...
..kkKk.dddsssssdkkk...
.........ddddsd.......
'''
who('hinowa', 160, HINO_HEAD, P_(K='#342c4c', k='#161024', L='#58507a', P='#f4a0c0', G='#e8b838', y='#fff098',
                                 R='#c82838', e='#4a2838', b='#241830', m='#b8283c', s='#fbe4d8', d='#d8b0a8', j='#d42c38',
                                 q='#8e1828', Y='#f4c840', W='#f6f2ec'), '''
qjjWYjjj
qjjjWYjj
qjjjjWYj
qYYYYYYY
qYyYYyYY
qjjjjjjj
qjYjjjYj
qjjjjjjj
''', '#d42c38', '#a81c2a', '#6a1020', hax=11, skin='#fbe4d8', shoe_h=1,
    coat=dict(len=7, col='#d42c38', flare=1, dots=(-1, '#f4c840'), trim='#f4c840'),
    heads={'smile': edit(HINO_HEAD, r8='..kKKssbssssssbssKk...', r9='..kKKdbsbssssbsbsKk...')},
    expr={'happy': 'smile'})

who('seita', 130, '''
.........k........
.....kkkKkkkk.....
...kkKKKKKKKKkk...
..kKKKhKKKKKKKKk..
.kKKhKKKKKKhKKKKk.
.kKKKKKKKKKKKKKKk.
.kKKKssKKsssKsKKk.
.kKKssbbbsssbbbsk.
.kKKsswwessswwesk.
.kKKdswwessswwesk.
..kddssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
''', P_(K='#4e3a40', k='#241620', h='#74585e', e='#6a4020', b='#241620', j='#ecc860', q='#b08c34', B='#40508a'), '''
qjjjjjjj
qjjjjjjj
qBBBBBBB
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#ecc860', '#a8884c', '#5a3a28', shoe_h=1, sleeve_len=4)

# ================================================================ 歌舞伎町的熟人
who('hasegawa', 177, '''
.......kkkkkk.....
.....kkKKkKKKkk...
...kKKhKKKKKhKKk..
..kKKKKKhKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKssKKssssKsKKk
.kKKssssssssssssk.
.kKKgggggsggggggk.
.kKKgGgggggGgggk..
.kKKdgggsssgggsSk.
..kDdsssssssssDk..
...D.dDsDmmmDsD...
.....dDdsDsDsd....
.......ddDdsd.....
''', P_(K='#6a5650', k='#34241e', h='#8e766c', g='#181420', G='#7c8cb8', D='#b8907a', b='#34241e',
        j='#d8c498', q='#a4885c', N='#7a5a34', P='#8a6a48'), '''
qjjNjjjj
qjjjNjjj
qjPjjNjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjPPjj
qjjjjjjj
qjjjjjjj
''', '#d8c498', '#6a5644', '#4a2e1c', coat=dict(len=4, col='#d8c498', flare=1, line=1), shoe_h=1, sleeve_len=5)

OTOSE_HEAD = '''
.....kkkk.........
....kGGGGk........
....kGLLGkkkk.....
...kkGGGGGGGGkk...
..kGGGLLGGGGGGGk..
.kGGLLGGGGGGGGGGk.
.kGGGGGsssssssGGk.
.kGGGsbbbsssbbbsk.
.kGGsssbesssssbek.
.kGGdssdsssssdsdk.
..kGdssssssssssk..
...k.ddsssmmmsd...
.....dddsssssd....
.......ddddsd.....
'''


def _cig(expr_skip, dx, dy):
    def fn(cv, B, P, ctx):
        if P.get('expr') in expr_skip or P.get('lie'):
            return
        x, y = ctx['hx0'] + dx, ctx['hy0'] + dy
        cv.put(x, y, B.pal['c'])
        cv.put(x + 1, y, B.pal['c'])
        cv.put(x + 2, y, B.pal['r'])
    return fn


who('otose', 155, OTOSE_HEAD, P_(G='#c4c4d4', L='#eaeaf4', k='#6a6a80', s='#f6d0b6', d='#cc9c88', b='#4a3c4c',
                                 e='#2a2030', R='#b8404c', m='#b8404c', c='#f4f0e8', r='#e86a3a', j='#68487c', q='#42285a',
                                 O='#d0b478', o='#9c8048', W='#f0ecf4'), '''
qjWjjjjj
qjjWjjjj
qjjjWjjj
qOOOOOOO
qooooooo
qOOOOOOO
qjjjjjjj
''', '#68487c', '#523668', '#e8e4ec', skin='#f6d0b6', coat=dict(len=4, col='#68487c', flare=0, line=1), shoe_h=1,
    over_head=_cig(('sleep', 'shock', 'shout', 'cry', 'exhale', 'hurt'), 13, 11))

who('catherine', 160, '''
...kk.........kk..
..kPPk.......kPPk.
..kVPPkkkkkkkPPVk.
..kVVVVLVVVVVVVVk.
.kVVLLVVVVVVVVVVVk
.kVVVVVVVVVVVVVVVk
.kVVVVsVVVsVVsVVVk
.kVVVsbbbsssbbbVk.
.kVVssyyessssyyek.
.kVVdssyesssssyek.
..kVdssssssssssk..
...k.ddssmmmmsd...
.....dddsssssd....
.......ddddsd.....
''', P_(V='#a89cc8', L='#ccc0e8', k='#544874', P='#f4a0b4', y='#f0d040', e='#2a2010', b='#3a2c54', R='#a83844', m='#a83844',
        j='#584872', q='#342850', W='#fafaff', w='#ffffff', C='#c83c50'), '''
qjjSSjjj
qjjWSWjj
qjWWWWWj
qCCCCCCC
qjWWWWWj
qjWWWWWj
qjWWWWWj
qjWWWWWj
''', '#584872', '#4a3c64', '#ece8f0', coat=dict(len=4, col='#584872', flare=0, open=None), shoe_h=1,
    front=apron('#f4f2fa', '#c8c4dc', length=4, top=1))

who('tama', 165, '''
.......kkkkkk.....
.....kkTTTTTTkk...
...kTTTLLLTTTTTk..
..kTTLTTTTTTTTTTk.
.kPTTTTTTTTTTTTTTk
PPPTTTTTTTTTTTTTTk
.kPTTTTTTTTTTTTTTk
.kTTkkkkkkkkkkkkk.
.kTTsswwessswwesk.
.kTTdswwessswwesk.
.kTTdssssssssssTk.
.kTTk.ddsssmssdk..
.kTk...ddsssdTk...
.kk......ddd.k....
''', P_(T='#6cd0a8', L='#b0f0d4', k='#26745c', P='#f4a0b8', e='#1c6a50', b='#1c4a38', s='#fbe6da', d='#d4b0a8',
        j='#3c8c5c', q='#235c3c', W='#fafafc', G='#e8c040'), '''
qjjWWjjj
qjWWWWjj
qjWWWWWj
qGGGGGGG
qjWWWWWj
qjWWWWWj
qjWWWWWj
qjWWWWWj
''', '#3c8c5c', '#2c6c46', '#ececf4', skin='#fbe6da', coat=dict(len=5, col='#3c8c5c', flare=1), shoe_h=1,
    back=head_part('''
kTTk..
kTTTk.
kTLTk.
kTTTk.
kTTTk.
.kTTk.
.kTTk.
..kk..
''', -1, 11), front=apron('#fafafc', '#c8d0d8', length=5, top=1))

who('otsu', 158, '''
.........kkkkkk.......
.......kkKKKKKKkk.....
.....kKKKKLLKKKKKk....
..PPkKKKLLKKKKKKKKkPP.
.PPPKKKKKKKKKKKKKKKPPP
.kKKkKKKKKKKKKKKKKkKKk
kKKkkKKsKKKsKKsKKkkKKk
kKKk.kKbbbsssbbbk.kKKk
kKKk.kswwessswwek.kKKk
kKK..kdwwessswwek..KKk
.kKk..kdssssssssk.kKk.
.kK....ddsssmmsd..Kk..
..k.....dddsssd...k...
..........ddddsd......
''', P_(K='#4c3860', k='#201430', L='#6e5688', P='#ff5ca0', e='#a02a80', b='#2a1840', j='#ff7cb0', q='#c84c84',
        W='#fcf6fc', N='#2c2440'), '''
qjjWWjjj
qjWjjWjj
qjjjjjjj
qNNNNNNN
qWjWjWjW
qjWjWjWj
qWWWWWWW
qWWWWWWW
''', '#ff7cb0', '#fcecf4', '#d83c80', hax=11, sleeve_len=3, skirt=dict(len=3, col='#ff7cb0', flare=2, pleat=2, trim='#fcf6fc'),
    boot=('#e04890', 4))

# ================================================================ 幕府和宇宙
SHIGE = '''
.......kkkkk......
......kKKKKKk.....
.....kkkKKkkkk....
...kkKKSSSSSSKKk..
..kKKSSSSSSSSSSKk.
.kKKSSSSSSSSSSSSKk
.kKKssssssssssssKk
.kKKsbbbbsssbbbbk.
.kKKssswessssswek.
.kKKdssssssssssSk.
..kKdssssssssssk..
...k.ddssmmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
SHIGE_CUT = '''
..................
..........k.......
.....kkkkkKkkkk...
...kkKKkSSSSSSkk..
..kKkSkSSSSkkSSSk.
.kKKkkSSSSSkkSSSSk
.kKkkKssssssssssKk
.kKKsssbbssssbbsk.
.kKKssswessssswek.
.kKKdss4ssssss4Sk.
..kKdssssssssssk..
...k.ddssmmmmsd...
.....dddsssssd....
.......ddddsd.....
'''
who('shigeshige', 175, SHIGE, P_(K='#3c3a50', k='#16141e', e='#2a2030', b='#16141e', j='#68a0e4', q='#4474bc',
                                 N='#3e425e', W='#fafafc'), '''
qjjWWjjj
qjjNWNjj
qjjNNNjj
qjjNNNjj
qjjNNNjj
qWWWWWWW
qjjjjjjj
qjjjjjjj
qjjjjjjj
''', '#68a0e4', '#5c90d8', '#dcdeec', shoulder=2, sleeve='#3e425e', skirt=dict(len=4, col='#68a0e4', flare=2, pleat=2),
    shoe_h=1, sheath=SWORD,
    heads={'haircut': SHIGE_CUT, 'haircut_shock': edit(SHIGE_CUT, r8='.kKKssswwsssswwsk.', r11='...k.dds3333ssd...',
                                                       r12='.....ddd33sssd....')},
    torsos={'bow': dict(torso='''
qjjjjjjj
qjjjjjjj
qjjNNNjj
qjjNNNjj
qjjNNNjj
qWWWWWWW
qjjjjjjj
qjjjjjjj
qjjjjjjj
''')}, expr={'cool': 'normal'})

UMI = '''
...........kk.....
..........k.......
.........k........
......kkkkkkk.....
....kksLsssssSkk..
...ksSSssssssssdk.
..kssssssssssssssk
.kHggggsssggggggk.
.kHgOOgkkkgOOOgkk.
.kHssbbbsssbbbssk.
.kHsssweessssweek.
..kHdsMMMMMMMMsk..
...kkdMMsmmmMMk...
.......ddddsd.....
'''
who('umibozu', 192, UMI, P_(k='#4a2c20', H='#7a5438', M='#6a4430', g='#3a2c24', O='#f4b830', G='#ffe080',
                            e='#3a5a90', b='#4a2c20', L='#fffaf0', j='#847058', q='#54443a', N='#5c4c3e', B='#3c2c24'), '''
qjjNjjjj
qjjNNjjj
qjjjNjjj
qjjjNjjj
qjjjNjjj
qjjjNjjj
qBBBBBBB
qjjjNjjj
qjjjNjjj
qjjjNjjj
''', '#847058', '#3e3a46', '#46322a', shoulder=1, coat=dict(len=6, col='#847058', flare=2, open=(1, 1)),
    boot=('#46322a', 5), back=cape('#6c5a48', '#42342c', hem=3, spread=4),
    sheath=dict(kind='umbrella'), umb=('#6a7a48', '#42502c'), weapon_len=15,
    heads={'goggles': edit(UMI, r7='.kHssssssssssssssk', r8='.kHssssssssssssskk', r9='.kHggggsssggggggk.',
                           r10='.kHgOGgkkkgOGOgkk.')})
