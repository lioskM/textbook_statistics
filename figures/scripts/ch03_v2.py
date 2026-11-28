"""第二稿 第3章 図生成スクリプト (第3章のほかの図は ch04.py が出力する ch04_dice_clt, ch04_sampling_dist)

生成される図:
  - ch03_normal_95.pdf : 正規分布で, 平均から左右に標準偏差2つ分の範囲を塗った図 (約95%)
                         第一稿の ch04_normal_ranges (±1σ, ±2σ, ±3σ) から ±2σ だけを残し, 目盛りは μ だけにした

実行:
  uv run python figures/scripts/ch03_v2.py
出力:
  figures/output/ch03_normal_95.pdf, .png
"""
from math import erf, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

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


# 平均から左右に標準偏差2つ分に入る割合 (本文は「約95%」)
inside = erf(2 / sqrt(2))
print(f'±2σ に入る割合: {inside:.4f}')
assert 0.95 < inside < 0.96

x = np.linspace(-4, 4, 1200)
y = np.exp(-(x ** 2) / 2) / np.sqrt(2 * np.pi)
fig, ax = plt.subplots(figsize=(6.0, 2.8))
mask = np.abs(x) <= 2
ax.fill_between(x[mask], 0, y[mask], color=BLUE, alpha=0.45, linewidth=0)
ax.plot(x, y, color='#222222', linewidth=1.2)
for sign in (-1, 1):
    ax.axvline(sign * 2, color='#333333', linestyle='--', linewidth=0.8)
ax.text(0, 0.17, '約95%', ha='center', va='center')
# 目盛りに σ を書かない. 3.4 の読者は σ を元の値の散らばりとして持っているので,
# μ±2σ と書くと「平均の約95%が μ±2σ に入る」と読まれる. 標準偏差2つ分は矢印と言葉で示す
for sign in (-1, 1):
    ax.annotate('', xy=(sign * 2, 0.06), xytext=(0, 0.06),
                arrowprops={'arrowstyle': '<->', 'color': '#333333', 'linewidth': 0.8,
                            'shrinkA': 0, 'shrinkB': 0})
    ax.text(sign * 1.0, 0.075, '標準偏差2つ分', ha='center', va='bottom', fontsize=9)
ax.set_xticks([0])
ax.set_xticklabels([r'$\mu$'])
ax.set_yticks([])
ax.set_xlim(-4, 4)
ax.set_ylim(0, 0.43)
ax.grid(False)
fig.tight_layout()
save(fig, 'ch03_normal_95')
