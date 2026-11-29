"""Figures for the defect analysis of Phase 07 (docs/ci-defects-quality-gates.md): the Pareto chart of the confirmed
defects and the fishbone (Ishikawa) diagrams of the root-cause analyses.

    python scripts/defect_charts.py evidence/phase07/figures

Input: evidence/phase07/defects.json (the triage table: one entry per triaged item, written by hand from the
reproductions; only items with "classification": "confirmed defect" are counted). Output: pareto.png and
fishbone_<id>.png. Requires matplotlib (host Python).
"""

import json
import os
import sys

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
INK, MUTED, SURFACE, BAR, GRID = '#0b0b0b', '#52514e', '#fcfcfb', '#2a78d6', '#e4e3df'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.edgecolor': GRID})


def pareto(defects, out):
    confirmed = [d for d in defects if d['classification'] == 'confirmed defect']
    counts = {}
    for d in confirmed:
        counts.setdefault(d['category'], []).append(d['id'])
    rows = sorted(counts.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    total = len(confirmed)
    cum, cums = 0, []
    for _, ids in rows:
        cum += len(ids)
        cums.append(100.0 * cum / total)
    labels = [c for c, _ in rows]
    x = range(len(rows))
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 6), sharex=True, gridspec_kw={'height_ratios': [3, 2], 'hspace': 0.12})
    fig.patch.set_facecolor(SURFACE)
    for ax in (top, bottom):
        ax.set_facecolor(SURFACE)
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    bars = top.bar(x, [len(ids) for _, ids in rows], width=0.55, color=BAR)
    for b, (_, ids) in zip(bars, rows):
        top.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08, f"{len(ids)}  ({', '.join(ids)})",
                 ha='center', va='bottom', fontsize=8.5, color=INK)
    top.set_ylabel('Confirmed defects')
    top.set_ylim(0, max(len(ids) for _, ids in rows) + 1.2)
    top.set_yticks(range(0, max(len(ids) for _, ids in rows) + 2))
    top.set_title(f'Pareto of the {total} confirmed defects by category (Phase 07 triage, 2026-11-29)', loc='left', fontsize=11)
    bottom.plot(list(x), cums, color=BAR, linewidth=2, marker='o', markersize=8)
    for i, c in zip(x, cums):
        bottom.text(i, c + 6, f'{c:.1f}%', ha='center', fontsize=9, color=INK)
    bottom.axhline(80, color=MUTED, linewidth=1, linestyle='--')
    bottom.text(len(rows) - 0.55, 82, '80%', color=MUTED, fontsize=8.5, ha='right')
    bottom.set_ylim(0, 115)
    bottom.set_ylabel('Cumulative %')
    bottom.set_xticks(list(x), labels)
    fig.savefig(os.path.join(out, 'pareto.png'), dpi=150, bbox_inches='tight', facecolor=SURFACE)
    plt.close(fig)
    return rows, cums


def fishbone(rca, out):
    """Ishikawa diagram: the effect on the right, six cause categories on alternating sides of the spine."""
    fig, ax = plt.subplots(figsize=(17, 6.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    ax.set_xlim(0, 17)
    ax.set_ylim(0, 6.2)
    ax.axis('off')
    ax.annotate('', xy=(13.9, 3.1), xytext=(0.6, 3.1), arrowprops=dict(arrowstyle='-|>', color=INK, linewidth=2))
    ax.text(14.05, 3.1, rca['effect'], va='center', ha='left', fontsize=9.5, wrap=True,
            bbox=dict(boxstyle='square,pad=0.5', facecolor='#cde2fb', edgecolor=BAR))
    cats = list(rca['causes'].items())
    xs = [4.4, 8.9, 13.4]
    for i, (cat, causes) in enumerate(cats):
        up = i % 2 == 0
        x0 = xs[i // 2]
        y_end = 5.7 if up else 0.5
        ax.plot([x0 - 1.0, x0], [y_end, 3.1], color=MUTED, linewidth=1.5)
        ax.text(x0 - 1.0, y_end + (0.15 if up else -0.15), cat.upper(), ha='center', va='bottom' if up else 'top',
                fontsize=9, fontweight='bold', color=INK)
        for j, cause in enumerate(causes):
            t = (j + 1) / (len(causes) + 1)
            yy = y_end + (3.1 - y_end) * t
            xx = (x0 - 1.0) + 1.0 * t
            ax.plot([xx - 0.25, xx], [yy, yy], color=MUTED, linewidth=1)
            ax.text(xx - 0.3, yy, cause, ha='right', va='center', fontsize=7.6, color=INK)
    ax.set_title(f"Fishbone diagram: {rca['id']} ({rca['title']})", loc='left', fontsize=11)
    path = os.path.join(out, f"fishbone_{rca['id'].lower().replace('-', '')}.png")
    fig.savefig(path, dpi=150, bbox_inches='tight', facecolor=SURFACE)
    plt.close(fig)
    return path


def main(out):
    os.makedirs(out, exist_ok=True)
    data = json.load(open(os.path.join(ROOT, 'evidence', 'phase07', 'defects.json'), encoding='utf-8'))
    rows, cums = pareto(data['triage'], out)
    for (cat, ids), c in zip(rows, cums):
        print(f'{cat}: {len(ids)} ({", ".join(ids)}), cumulative {c:.1f}%')
    for rca in data['rca']:
        print('wrote', fishbone(rca, out))


if __name__ == '__main__':
    main(sys.argv[1])
