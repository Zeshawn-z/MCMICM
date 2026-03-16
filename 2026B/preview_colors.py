# -*- coding: utf-8 -*-
"""
配色方案预览脚本
展示所有主题色和语义配色映射
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import sys
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import PALETTE, COLORS, setup_plot_style

setup_plot_style('paper')

fig, axes = plt.subplots(1, 2, figsize=(12, 6))

# ========== 左图: 主题色板 ==========
ax = axes[0]
colors_list = list(PALETTE.items())
n = len(colors_list)

for i, (name, hex_color) in enumerate(colors_list):
    rect = mpatches.FancyBboxPatch((0.1, n - i - 0.9), 0.3, 0.8, 
                                    boxstyle="round,pad=0.02",
                                    facecolor=hex_color, edgecolor='black', linewidth=1)
    ax.add_patch(rect)
    ax.text(0.45, n - i - 0.5, f"{name}", fontsize=11, va='center', fontweight='bold')
    ax.text(0.75, n - i - 0.5, f"{hex_color}", fontsize=10, va='center', 
            family='monospace', color='#555555')

ax.set_xlim(0, 1)
ax.set_ylim(0, n)
ax.axis('off')
ax.set_title('PALETTE (主题色板)', fontsize=14, fontweight='bold', pad=15)

# ========== 右图: 语义配色映射 ==========
ax = axes[1]

# 分组显示
groups = [
    ('方案配色', [('scheme1 / elevator', 'scheme1'), ('scheme2 / rocket', 'scheme2'), 
                  ('scheme3 / hybrid', 'scheme3')]),
    ('敏感度', [('positive (成本↑)', 'positive'), ('negative (成本↓)', 'negative')]),
    ('可靠性状态', [('operational', 'operational'), ('degraded', 'degraded'), ('failed', 'failed')]),
    ('辅助色', [('accent', 'accent'), ('neutral', 'neutral'), ('light', 'light')]),
]

y = 0.95
for group_name, items in groups:
    ax.text(0.05, y, group_name, fontsize=11, fontweight='bold', va='top')
    y -= 0.06
    
    for label, key in items:
        hex_color = COLORS[key]
        rect = mpatches.FancyBboxPatch((0.05, y - 0.04), 0.15, 0.05,
                                        boxstyle="round,pad=0.01",
                                        facecolor=hex_color, edgecolor='black', linewidth=0.5)
        ax.add_patch(rect)
        ax.text(0.23, y - 0.015, f"{label}", fontsize=9, va='center')
        ax.text(0.7, y - 0.015, f"{hex_color}", fontsize=8, va='center', 
                family='monospace', color='#777777')
        y -= 0.065
    
    y -= 0.03

ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis('off')
ax.set_title('COLORS (语义映射)', fontsize=14, fontweight='bold', pad=15)

plt.suptitle('MCM/ICM 2026B 统一配色方案', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('h:/Projects/MCMICM/2026B/color_palette_preview.png', 
            bbox_inches='tight', facecolor='white', dpi=200)
print("配色预览已保存: h:/Projects/MCMICM/2026B/color_palette_preview.png")
plt.close()

# 输出所有颜色代码供参考
print("\n" + "="*60)
print("统一配色方案 - 颜色代码参考")
print("="*60)
print("\n【主题色板 PALETTE】")
for name, hex_color in PALETTE.items():
    print(f"  {name:15} = '{hex_color}'")

print("\n【语义配色 COLORS】")
for name, hex_color in COLORS.items():
    print(f"  {name:15} = '{hex_color}'")
