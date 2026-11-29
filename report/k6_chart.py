"""k6 p95 chart of the report (Figure 7.3) from evidence/phase06/perf/k6_results.json (host Python with matplotlib).

    python report/k6_chart.py
"""
import json
import os

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
runs = json.load(open(os.path.join(ROOT, 'evidence/phase06/perf/k6_results.json'), encoding='utf-8-sig'))
INK, MUTED, BAR, GRID = '#0b0b0b', '#52514e', '#2a78d6', '#e4e3df'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': GRID, 'xtick.color': MUTED, 'ytick.color': MUTED})
fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
for ax, users, limit in [(axes[0], 1, 500), (axes[1], 5, 1000)]:
    rs = [r for r in runs if r['users'] == users]
    x = range(len(rs))
    bars = ax.bar(x, [r['p95_ms'] for r in rs], width=0.5, color=BAR)
    for bar, r in zip(bars, rs):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + limit * 0.02,
                f"{r['p95_ms']} ms\n{r['per_second']} req/s, {r['failures_pct']}% failed", ha='center', va='bottom', fontsize=8, color=INK)
    ax.axhline(limit, color=MUTED, linestyle='--', linewidth=1)
    ax.text(len(rs) - 0.55, limit * 1.02, f'RC-03 limit {limit} ms', ha='right', va='bottom', fontsize=8, color=MUTED)
    ax.set_xticks(list(x), [r['run'] for r in rs])
    ax.set_ylim(0, limit * 1.18)
    ax.set_title(f'{users} user{"s" if users > 1 else ""}: p95 of PATCH /api/units/{{id}}/', fontsize=10, loc='left')
    ax.set_ylabel('p95 (ms)')
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', color=GRID)
    ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(os.path.join(ROOT, 'report/figures/k6_p95.png'), dpi=200, facecolor='white')
print('wrote report/figures/k6_p95.png')
