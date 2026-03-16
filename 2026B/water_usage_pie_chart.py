# -*- coding: utf-8 -*-
"""
月球基地用水类别饼状图
MCM/ICM 2026B - 月球基地建设物流方案
"""

import matplotlib.pyplot as plt
import numpy as np
from plot_config import PALETTE, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

# 用水数据
categories = [
    'Laundry',
    'Toilet Flushing',

    'Hand Hygiene',
    'Oral Hygiene',
    'Shower',


    'Drinking & Food Rehydration',

    'Dish Washing',

    'Medical & Payload'
]

# 单人日需求 (kg/人/天)
values = [11.87,  0.50, 4.08, 0.37, 2.72,2.50, 5.41, 2.00]

# 配色方案 - 使用统一配色
colors = [
    PALETTE['purple_light'],   # 淡紫色
    PALETTE['lavender'],       # 薰衣草紫
    PALETTE['gray_purple'],    # 灰紫色
    PALETTE['warm_gray'],      # 暖灰色
    PALETTE['peach_light'],    # 浅桃色
    PALETTE['coral_light'],    # 浅珊瑚色
    PALETTE['coral'],          # 珊瑚色
    PALETTE['rose'],           # 玫瑰红
]

# 计算百分比
total = sum(values)
percentages = [v / total * 100 for v in values]

# 地球 vs 月球对比数据
comparison_categories = ['Hydration', 'Hygiene', 'Laundry', 'Sanitation', 'Total']
earth_values = [7.5, 80, 55, 45, 200]
earth_errors = [2.5, 20, 15, 15, 52.5]
moon_values = [4.5, 7.17, 17.28, 0.5, 29.45]

# 创建图形 - 左饼图，右柱状图
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(20, 10), gridspec_kw={'width_ratios': [1, 1.3]})

# 绘制饼图 - 不使用自动标签，无间隙
wedges, texts = ax.pie(
    values,
    labels=None,
    colors=colors,
    startangle=90,
    wedgeprops=dict(linewidth=0.8, edgecolor='white'),
)

# 手动添加标签
# 小区域用引线标注在外部，大区域直接标注在扇区内
# 需要引线标注的类别（区域太小放不下字）
leader_categories = [ 'Toilet Flushing', 'Oral Hygiene', 'Medical & Payload']

for i, (wedge, cat, val, pct) in enumerate(zip(wedges, categories, values, percentages)):
    # 计算扇区中心角度
    ang = (wedge.theta2 - wedge.theta1) / 2. + wedge.theta1
    ang_rad = np.deg2rad(ang)
    
    if cat in leader_categories:
        # 小区域：用引线标注在外部
        x1 = 0.95 * np.cos(ang_rad)
        y1 = 0.95 * np.sin(ang_rad)
        x2 = 1.15 * np.cos(ang_rad)
        y2 = 1.15 * np.sin(ang_rad)
        sign = 1 if x2 > 0 else -1
        x3 = x2 + sign * 0.2
        y3 = y2
        
        ax.plot([x1, x2], [y1, y2], color='#666666', lw=2.0)
        ax.plot([x2, x3], [y2, y3], color='#666666', lw=2.0)
        
        ha = 'left' if x3 > 0 else 'right'
        x_text = x3 + sign * 0.03
        
        label_text = f'{cat}\n{val:.2f} kg'
        ax.text(x_text, y3, label_text,
                ha=ha, va='center',
                fontsize=24, color='#333333')
    else:
        # 大区域：直接在扇区内标注
        x = 0.72 * np.cos(ang_rad)
        y = 0.72 * np.sin(ang_rad)
        
        short_names = {
            'Hand Hygiene': 'Hand\nHygiene',
            'Shower': 'Shower',
            'Laundry': 'Laundry',
            'Dish Washing': 'Dish\nWashing',
            'Drinking & Food Rehydration': 'Drinking &\nFood Rehy.',
        }
        short_name = short_names.get(cat, cat)
        text_color = '#333333'
        
        label_text = f'{short_name}\n{val:.2f} kg'
        ax.text(x, y, label_text,
                ha='center', va='center',
                fontsize=20, fontweight='bold', color=text_color)

# 添加中心标注
centre_circle = plt.Circle((0, 0), 0.45, fc='white', linewidth=2.0, edgecolor='#DDDDDD')
ax.add_patch(centre_circle)
ax.text(0, 0.08, f'Total', ha='center', va='center', fontsize=26, fontweight='bold', color='#333333')
ax.text(0, -0.15, f'{total:.2f} kg/p/d', ha='center', va='center', fontsize=24, fontweight='bold', color='#555555')

# 设置标题
ax.set_title('Daily Water Requirements per Person\nfor Lunar Base (100,000 Population)', 
             fontsize=36, fontweight='bold', pad=20)

# 确保饼图是圆形
ax.set_aspect('equal')

# ==================== 右侧柱状图 ====================
x = np.arange(len(comparison_categories))
width = 0.35

# 绘制柱状图
bars_earth = ax2.bar(x - width/2, earth_values, width, label='Earth', 
                     color=PALETTE['purple_light'], edgecolor='white', linewidth=0.8,
                     yerr=earth_errors, capsize=8, error_kw={'elinewidth': 0.7, 'capthick': 0.7})
bars_moon = ax2.bar(x + width/2, moon_values, width, label='Moon Colony',
                    color=PALETTE['coral'], edgecolor='white', linewidth=0.8)

# 添加数值标签
for bar in bars_earth:
    height = bar.get_height()
    ax2.annotate(f'{height:.1f}',
                 xy=(bar.get_x() + bar.get_width() / 2, height),
                 xytext=(0, 2),
                 textcoords="offset points",
                 ha='center', va='bottom', fontsize=24, fontweight='bold')

for bar in bars_moon:
    height = bar.get_height()
    ax2.annotate(f'{height:.1f}',
                 xy=(bar.get_x() + bar.get_width() / 2, height),
                 xytext=(0, 3),
                 textcoords="offset points",
                 ha='center', va='bottom', fontsize=24, fontweight='bold')

# 设置柱状图样式
ax2.set_xlabel('Water Usage Category', fontsize=30, fontweight='bold')
ax2.set_ylabel('Daily Water Consumption (kg/person/day)', fontsize=30, fontweight='bold')
ax2.set_title('Earth vs. Moon Colony\nDaily Water Usage Comparison', 
              fontsize=40, fontweight='bold', pad=20)
ax2.set_xticks(x)
ax2.set_xticklabels(comparison_categories, fontsize=26)
ax2.legend(fontsize=28, loc='upper left')
ax2.set_ylim(0, 270)
ax2.spines['top'].set_visible(False)
ax2.spines['right'].set_visible(False)
ax2.grid(axis='y', alpha=0.3, linestyle='--')
ax2.tick_params(axis='y', labelsize=24)

# 调整布局
plt.tight_layout()

# 保存图片
plt.savefig('images/water_usage_pie_chart.png', dpi=300, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
plt.savefig('images/water_usage_pie_chart.pdf', bbox_inches='tight',
            facecolor='white', edgecolor='none')

print("图表已保存至 images/water_usage_pie_chart.png 和 .pdf")
