# 路人（男女各四种）和黑帮打手。
from .kit import who, edit, P_, head_part

SWORD = dict(kind='katana', col='#3a3446', dark='#1e1a26', hilt='#c8a034')

# ---------------------------------------------------------------- 男路人：发髻 / 短发
TOPKNOT = '''
.......kkkk.......
......kKKKKk......
.....kkkKKkkk.....
...kkKKSSSSSSkk...
..kKKSSSSSSSSSKk..
.kKKSSSSSSSSSSSKk.
.kKKsssssssssssKk.
.kKKssbbssssbbssk.
.kKKssswessssswek.
.kKKdssssssssssSk.
..kKdssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
'''
TOPKNOT_M = edit(TOPKNOT, r10='..kKdssKKKKKKsKk..', r11='...k.dKsssmmsKd...')
SHORT = '''
.......kkkkkk.....
.....kkKKKKKKkk...
...kKKKKhhKKKKKk..
..kKKhKKKKKKKKKKk.
.kKKKKKKKKKKKKKKk.
.kKKKKKKKKKKKKKKKk
.kKKKssKsssKssKsKk
.kKKssbbsssssbbsk.
.kKKssswessssswek.
.kKKdsssssssssssk.
..kKdssssssssssk..
...k.ddsssmmssd...
.....dddsssssd....
.......ddddsd.....
'''
BANDED = edit(SHORT, r5='.kHHHHHHHHHHHHHHHk')

MEN = [
    # head, 发色 (k K h), 肤色 (s d), 和服 (j q), 腰带, 裤
    (TOPKNOT, ('#201c28', '#403a4a', '#605a6a'), ('#f6c49a', '#d8946c'), ('#8e6446', '#68462f'), '#343a60', '#68462f'),
    (SHORT, ('#543222', '#966038', '#b4805a'), ('#f6c49a', '#d8946c'), ('#466eaa', '#304e82'), '#dcc896', '#30466e'),
    (TOPKNOT_M, ('#80808e', '#d6d6de', '#eeeef4'), ('#f0bc9c', '#c8907c'), ('#48684e', '#324c38'), '#785436', '#324c38'),
    (BANDED, ('#1c1a26', '#3a3442', '#585064'), ('#eab088', '#c48460'), ('#ec843c', '#c46028'), '#3c3446', '#383242'),
]
for v, (head, (k, K, h), (s, d), (j, q), obi, pants) in enumerate(MEN):
    pal = P_(k=k, K=K, h=h, s=s, S=s, d=d, e='#281c24', b=k, j=j, q=q, N=obi, H='#f4f4f8')
    torso = '''
qjjWjjjj
qjjjWjjj
qjjjjWjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
qjjjjjjj
qjjjjjjj
qjjjjjjj
''' if v != 3 else '''
qjjNNjjj
qjjNNjjj
qjjNNjjj
qjjNNjjj
qNNNNNNN
qjjNNjjj
qjjNNjjj
qjjNNjjj
qjjNNjjj
'''
    pal['W'] = '#f0ece4'
    cid = 'townsman' if v == 0 else 'townsman__v%d' % v
    who(cid, 175 if v != 2 else 165, head, pal, torso, j, pants, '#3a2418', skin=s, shoe_h=1,
        coat=dict(len=3 if v != 3 else 2, col=j, flare=1, line=1))

# ---------------------------------------------------------------- 女路人：盘发 + 发饰
WOMAN = '''
.......kkkkk......
......kKKhKKk.RR..
.....kkKKKKKkkR...
...kkKKKKKKKKKkG..
..kKKKKhhKKKKKKKk.
.kKKhKKKKKKKKKKKk.
.kKKKKsssssssssKk.
.kKKsssbbsssbbssk.
.kKKsswwessswwesk.
.kKKdsswessssweSk.
..kKdssssssssssk..
...k.ddssssmssd...
.....dddsssssd....
.......ddddsd.....
'''
WOMEN = [
    (('#201c2c', '#3e3850', '#5c5470'), ('#fbdcc4', '#d8a890'), ('#485ca0', '#324078'), '#ecc45a', ('#ec3c46', '#aa2432')),
    (('#4e3022', '#8c5a3c', '#a87858'), ('#fbdabe', '#d6a68a'), ('#885aaa', '#643e82'), '#faa0be', ('#fadc5a', '#c8a032')),
    (('#1e1c2a', '#3c384c', '#5a5468'), ('#fcdec8', '#daac96'), ('#d64652', '#a02c3c'), '#f6ecce', ('#ff96be', '#dc5a8c')),
    (('#7c7a8c', '#ceccd6', '#e8e6ee'), ('#f2ceb0', '#c89c88'), ('#847060', '#625044'), '#463c4e', ('#8c6eaa', '#644c82')),
]
for v, ((k, K, h), (s, d), (j, q), obi, (R, r)) in enumerate(WOMEN):
    pal = P_(k=k, K=K, h=h, s=s, S=s, d=d, e='#2c1c2c', b=k, j=j, q=q, N=obi, R=R, G='#e8c040', r=r, m='#c03848')
    cid = 'townswoman' if v == 0 else 'townswoman__v%d' % v
    who(cid, 163 if v != 3 else 155, WOMAN, pal, '''
qjjjWjjj
qjjjjWjj
qjjjjjjj
qNNNNNNN
qNNNRNNN
qNNNNNNN
qjjjjjjj
qjjjjjjj
'''.replace('W', 'N'), j, j, '#f4f2ee', skin=s, shoe_h=1, coat=dict(len=5, col=j, flare=0, line=1))

# ---------------------------------------------------------------- 黑帮打手：墨镜 + 西装
YK = edit(SHORT, r7='.kKKssggggsggggsk.', r8='.kKKsgGggggGggggk.', r9='.kKKdsggssssggssk.')
YAKUZA = [
    # 发色, 西装 (j q), 衬衫, 领带, 裤
    (('#1e1c28', '#2e2838', '#463e4e'), ('#3a384a', '#262432'), '#ececf0', '#ce2834', '#2c2a38'),
    (('#543222', '#74462c', '#966038'), ('#e0dee4', '#b0aebe'), '#282434', '#e6be3c', '#bebcc8'),
    (('#1e1c28', '#2c2836', '#403a4a'), ('#603c6e', '#462854'), '#ececf0', '#282434', '#3c2848'),
]
for i, ((k, K, h), (j, q), shirt, tie, pants) in enumerate(YAKUZA):
    pal = P_(k=k, K=K, h=h, e='#1c1c2a', b=k, g='#1c1c2a', G='#828cbe', j=j, q=q, W=shirt, R=tie, N=q)
    who('_yakuza%d' % i, 178, YK, pal, '''
qjWWRWjj
qjjWRWjj
qjjWRWjj
qjjjRjjj
qjjjRjjj
qjjjjjjj
qjjjjjjj
qNNNNNNN
qjjjjjjj
''', j, pants, '#18141e', coat=dict(len=3, col=j, flare=1, open=(1, 1)), shoe_h=1)
