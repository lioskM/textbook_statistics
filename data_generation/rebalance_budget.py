"""製作費の割り当てを入れ替える段.

generate_running_example.py が式で作った製作費は, 原作の有無とほぼ無関係になる
(製作費の低い40本に原作のある作品が19本, 高い40本に18本). 第6章は「製作費が交絡かも
しれない」を骨にしているので, 映画のデータでも交絡が働くところを見せられるように,
80個の製作費の値はそのままにして, どの映画にどの製作費がつくかだけを入れ替える.

視聴回数と原作の有無は動かさないので, 平均視聴回数, 原作のある映画とない映画の差
(120.4万回), その標準誤差・信頼区間・p値は変わらない. 製作費の値の集まりも同じなので,
製作費の中央値 (1.53億円) と分布も変わらない.

入れ替えは焼きなましで探す. 目標は次のとおり.
  - 製作費と視聴回数の相関係数を 0.3650 のまま保つ
  - 製作費の中央値で低い40本と高い40本に分けたとき, 原作のある作品が高い側に多い
  - 原作のある作品とない作品の平均視聴回数の差が, 低い側でも高い側でも残り,
    全体の差 (120.4万回) より小さく, 二つの層で大きくは違わない
  - 入れ替える本数はなるべく少なくする

乱数の種を固定してあるので, 同じ入力からは同じ割り当てが出る.
どの映画が入れ替わったかに意味はない.
"""
import math
import random
import statistics

SEED = 1
STEPS = 150000
R_TARGET = 0.3650
DIFF_LOW_TARGET = 96.0   # 製作費の低い40本での差の目標 (万回)
DIFF_HIGH_TARGET = 80.0  # 製作費の高い40本での差の目標 (万回)
SOURCE_HIGH_MIN = 23     # 高い40本に入る原作のある作品の本数の下限
SOURCE_HIGH_MAX = 26     # 同じく上限
CHANGE_PENALTY = 40.0    # 製作費が入れ替わる映画1本あたりの罰則


def rebalance_budget(budget, views_30d, has_source):
    """製作費の割り当てを入れ替えた list[int] を返す. 値の集まりは入力と同じ."""
    b0 = [int(x) for x in budget]
    v = [float(x) / 1e4 for x in views_30d]
    s = [bool(x) for x in has_source]
    n = len(b0)

    med = statistics.median(b0)
    mv = sum(v) / n
    mb = sum(b0) / n
    sv = sum((x - mv) ** 2 for x in v) ** 0.5
    sb = sum((x - mb) ** 2 for x in b0) ** 0.5

    def stats(b):
        r = sum((b[i] - mb) * (v[i] - mv) for i in range(n)) / (sb * sv)
        g = {}
        for i in range(n):
            k = (b[i] > med, s[i])
            g.setdefault(k, []).append(v[i])
        mean = {k: sum(x) / len(x) for k, x in g.items()}
        cnt = {k: len(x) for k, x in g.items()}
        return r, mean, cnt

    def cost(b):
        r, mean, cnt = stats(b)
        if len(cnt) < 4:
            return 1e9
        d_low = mean[(False, True)] - mean[(False, False)]
        d_high = mean[(True, True)] - mean[(True, False)]
        a = cnt[(True, True)]
        c = (d_low - DIFF_LOW_TARGET) ** 2 + (d_high - DIFF_HIGH_TARGET) ** 2 + 4e7 * (r - R_TARGET) ** 2
        c += 400 * max(0, SOURCE_HIGH_MIN - a) ** 2 + 400 * max(0, a - SOURCE_HIGH_MAX) ** 2
        c += CHANGE_PENALTY * sum(1 for i in range(n) if b[i] != b0[i])
        return c

    rng = random.Random(SEED)
    b = b0[:]
    cur = cost(b)
    best = (cur, b[:])
    for t in range(STEPS):
        temp = 300 * (1 - t / STEPS) ** 2 + 0.05
        i, j = rng.randrange(n), rng.randrange(n)
        if i == j or b[i] == b[j]:
            continue
        b[i], b[j] = b[j], b[i]
        c = cost(b)
        if c < cur or rng.random() < math.exp((cur - c) / temp):
            cur = c
            if c < best[0]:
                best = (c, b[:])
        else:
            b[i], b[j] = b[j], b[i]
    return best[1]
