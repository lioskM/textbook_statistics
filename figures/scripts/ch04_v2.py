"""第二稿 第4章 図生成スクリプト

生成される図:
  - ch04_views_ci.pdf : 邦画80本の視聴回数のヒストグラム (図2.2 と同じ描き方) に,
                        邦画全体の平均視聴回数の95%信頼区間を帯で重ねた図

(第4章のほかの図は TikZ: figures/tikz/ch04_*.tex. 100本の信頼区間の図は ch05.py)

実行:
  uv run python figures/scripts/ch04_v2.py
出力:
  figures/output/ch04_views_ci.pdf, .png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from ch03_data import load_movies

SCRIPT_DIR = Path(__file__).resolve().parent
OUTDIR = SCRIPT_DIR.parent / 'output'
OUTDIR.mkdir(exist_ok=True)

plt.style.use(str(SCRIPT_DIR / 'textbook.mplstyle'))
BLUE = '#4C7CA8'


def save(fig, name: str) -> None:
    fig.savefig(OUTDIR / f'{name}.pdf')
    fig.savefig(OUTDIR / f'{name}.png')
    plt.close(fig)
    print(f'saved: {name}')


# ============================================================
# 図: 80本のヒストグラムに, 邦画全体の平均視聴回数の95%信頼区間を重ねる
# ============================================================
df = load_movies()
views_man = df['views_30d'] / 1e4
n = len(views_man)
mean = views_man.mean()
median = views_man.median()
u = views_man.std(ddof=1)
se = u / np.sqrt(n)
lo, hi = mean - 1.96 * se, mean + 1.96 * se
# 本文の数 (平均209.4, 中央値107.1, 標準誤差26.9, 区間156.7〜262.1) と照合する
print(f'n={n} 平均={mean:.1f} 中央値={median:.1f} u={u:.1f} SE={se:.1f} 区間={lo:.1f}〜{hi:.1f}')
assert n == 80
assert round(mean, 1) == 209.4 and round(median, 1) == 107.1
assert round(se, 1) == 26.9
# 本文は SE を 26.9 に丸めてから 1.96 を掛けている (156.7〜262.1). 帯の両端はその数にそろえる
lo_text, hi_text = 209.4 - 1.96 * 26.9, 209.4 + 1.96 * 26.9
assert abs(lo - lo_text) < 0.2 and abs(hi - hi_text) < 0.2

fig, ax = plt.subplots(figsize=(6.0, 2.8))
ax.hist(views_man, bins=12, color=BLUE, edgecolor='white', linewidth=0.5)
# 帯は棒の上に半透明で重ねる (白黒でも棒と帯が見分けられるように)
ax.axvspan(lo_text, hi_text, color='black', alpha=0.25, linewidth=0, label='95%信頼区間')
ax.axvline(mean, color='black', linestyle='--', linewidth=1.0, label='平均')
ax.axvline(median, color='black', linestyle=':', linewidth=1.2, label='中央値')
ax.legend(frameon=False)
ax.set_xlabel('視聴回数 (万回)')
ax.set_ylabel('作品数')
fig.tight_layout()
save(fig, 'ch04_views_ci')
