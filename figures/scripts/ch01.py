"""第二稿 第1章 図生成スクリプト

生成される図:
  - ch01_dice20.pdf : まともなサイコロを20回振ったときの, 1の目が出る回数ごとの確率 (二項分布 n=20, p=1/6)
                      6回以上の棒を灰色にする

実行:
  uv run python figures/scripts/ch01.py
出力:
  figures/output/ch01_dice20.pdf, .png
"""
from math import comb
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
OUTDIR = SCRIPT_DIR.parent / 'output'
OUTDIR.mkdir(exist_ok=True)

plt.style.use(str(SCRIPT_DIR / 'textbook.mplstyle'))
BLUE = '#4C7CA8'
GRAY = '#9A9A9A'


def save(fig, name: str) -> None:
    fig.savefig(OUTDIR / f'{name}.pdf')
    fig.savefig(OUTDIR / f'{name}.png')
    plt.close(fig)
    print(f'saved: {name}')


n, p = 20, 1 / 6
k = np.arange(n + 1)
prob = np.array([comb(n, i) * p ** i * (1 - p) ** (n - i) for i in k])
p6 = prob[6:].sum()
p10 = prob[10:].sum()
# 本文の数 (6回以上は1割ほど, 10回以上はおよそ1700分の1) と照合する
print(f'6回以上: {p6:.4f} / 10回以上: {p10:.6f} (1/{1 / p10:.0f})')
assert 0.09 < p6 < 0.11
assert 1500 < 1 / p10 < 1900

fig, ax = plt.subplots(figsize=(6.0, 2.8))
colors = [BLUE if i < 6 else GRAY for i in k]
ax.bar(k, prob, color=colors, width=0.8, edgecolor='white', linewidth=0.5)
ax.set_xticks(range(0, n + 1, 2))
ax.set_xlim(-0.8, n + 0.8)
ax.set_xlabel('1の目が出た回数')
ax.set_ylabel('確率')
fig.tight_layout()
save(fig, 'ch01_dice20')
