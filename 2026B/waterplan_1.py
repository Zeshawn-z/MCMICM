import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import os
import sys

# 导入统一配色配置
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

os.makedirs('question3_results', exist_ok=True)

# --- 参数设置 ---
W_carry = 40 + 0.3 * 3
W_agri_else = 2.9
W_moonwater = 5
date_limit = 365

# 定义beta值范围
beta_values = [0.01, 0.02, 0.03, 0.04, 0.05] + [0.06 + i * 0.05 for i in range(5)]  # 0.02, 0.03, 0.04, 0.05, 0.01, 0.06, 0.11, 0.16, 0.21, 0.26

# 存储绘图数据
dates = []
all_W_values = {beta: [] for beta in beta_values}
all_C_values = {beta: [] for beta in beta_values}

# --- 对每个beta值进行模拟 ---
for beta in beta_values:
    W_elevator = 21 * 2.9 * beta
    C_recycler = 2.9 * 0.5 / ((beta) ** 1.5)
    C_mw_dig_pure = (2.9 / 3) * 10 * 30
    C_elevator = W_elevator * 10 * 28.1
    C_emergency = 36.8*3
    # 初始值
    W = W_carry
    C = 300 * 40.9
    
    dates_temp = []
    W_values_temp = []
    C_values_temp = []
    
    # --- 模拟循环 ---
    for date in range(date_limit + 1):
        dates_temp.append(date)
        W_values_temp.append(W)
        C_values_temp.append(C)
        
        # 下一天的数据计算
        # 逻辑分支 1: Moonwater (假设在第3天挖掘)
        if date == 3:
            delta_W = -(W_agri_else) * beta + W_moonwater
            delta_C = C_mw_dig_pure + C_recycler
        
        # 逻辑分支 2: Supply water (从21天开始，每21天到达一次)
        elif date >= 21 and (date - 21) % 21 == 0:
            delta_W = -(W_agri_else) * beta + W_elevator
            delta_C = C_elevator + C_recycler
            
        # 逻辑分支 3: 无特殊情况 (Normal recycling)
        else:
            delta_W = -(W_agri_else) * beta
            delta_C = C_emergency + C_recycler
            
        # 更新状态变量
        W += delta_W
        C += delta_C
    
    # 存储每个beta的W值和C值
    all_W_values[beta] = W_values_temp
    all_C_values[beta] = C_values_temp
    
    # 只在第一个beta循环时保存dates
    if beta == beta_values[0]:
        dates = dates_temp

# --- 合并两个图到一张图 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={'width_ratios': [1.8, 1]})

# 使用更有区分度的颜色（保持主题风格但增大差异）
from matplotlib.colors import LinearSegmentedColormap
# 手动定义10个有区分度的颜色：深紫→紫→蓝紫→灰紫→暖灰→桃→浅珊瑚→珊瑚→玫瑰→深玫瑰
distinct_colors = [
    '#4A4063',  # 深紫
    '#7B76A8',  # 中紫
    '#6A5F8E',  # 蓝紫（加深）
    '#8E7BA3',  # 灰紫（加深）
    '#A68B7C',  # 棕灰过渡
    '#C9876E',  # 暖棕
    '#E8967A',  # 桃橙
    '#F8B2A2',  # 浅珊瑚 (coral_light)
    '#F1837A',  # 珊瑚 (coral)
    '#D64D5F',  # 深玫瑰
]
colors = distinct_colors

# ===== 左图：Water Amount =====
for i, beta in enumerate(beta_values):
    ax1.plot(dates, all_W_values[beta], color=colors[i], linewidth=2)

# 添加水量阈值线（使用蓝绿色系，与曲线区分）
THRESHOLD_COLORS = {
    'optimal': '#2E8B57',   # 海绿色
    'normal': '#4682B4',    # 钢蓝色
    'critical': '#DC143C',  # 深红色
}
ax1.axhline(y=47.9, color=THRESHOLD_COLORS['optimal'], linestyle='--', linewidth=2)
ax1.axhline(y=42.9, color=THRESHOLD_COLORS['normal'], linestyle='--', linewidth=2)
ax1.axhline(y=37, color=THRESHOLD_COLORS['critical'], linestyle='--', linewidth=2)

# 阈值线标注（放在图内左侧）
ax1.annotate('Optimal', xy=(10, 47.9), fontsize=16, color=THRESHOLD_COLORS['optimal'], 
             va='bottom', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.85))
ax1.annotate('Normal', xy=(10, 42.9), fontsize=16, color=THRESHOLD_COLORS['normal'], 
             va='bottom', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.85))
ax1.annotate('Critical', xy=(10, 37), fontsize=16, color=THRESHOLD_COLORS['critical'], 
             va='bottom', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.2', facecolor='white', edgecolor='none', alpha=0.85))

# 在图外右侧标注β图例，均匀分布，并用引导线连接曲线末端
end_values_W = [(beta, all_W_values[beta][-1], colors[i]) for i, beta in enumerate(beta_values)]
end_values_W_sorted = sorted(end_values_W, key=lambda x: x[1], reverse=True)  # 从高到低

# 计算均匀分布的y位置
y_max = max(v[1] for v in end_values_W_sorted) + 2
y_min = min(v[1] for v in end_values_W_sorted) - 2
n_labels = len(end_values_W_sorted)
y_positions = [y_max - i * (y_max - y_min) / (n_labels - 1) for i in range(n_labels)]

# 标签x位置
label_x = 385
for idx, (beta, y_end, color) in enumerate(end_values_W_sorted):
    y_label = y_positions[idx]
    # 手动画引导线：曲线末端 → 斜线到折点 → 水平到标签左侧
    ax1.plot([365, 372, label_x - 2], [y_end, y_label, y_label], 
             color=color, lw=1, alpha=0.7, clip_on=False)
    # 标签
    ax1.text(label_x, y_label, f'β={beta:.2f}', fontsize=16, color=color, 
             fontweight='bold', va='center', ha='left',
             bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85),
             clip_on=False)

ax1.set_xlabel('Date (days)')
ax1.set_ylabel('Water Amount $W$ (×10⁴ tons)')
ax1.set_title('(a) Water Amount $W$ vs Date', fontweight='bold')
ax1.set_xlim([0, 365])
ax1.grid(True, linestyle='--', alpha=0.3)

# ===== 右图：Total Cost =====
for i, beta in enumerate(beta_values):
    ax2.plot(dates, all_C_values[beta], color=colors[i], linewidth=2)

# 在曲线末尾右侧标注图例，均匀分布，用引导线连接
end_values_C = [(beta, all_C_values[beta][-1], colors[i]) for i, beta in enumerate(beta_values)]
end_values_C_sorted = sorted(end_values_C, key=lambda x: x[1], reverse=True)  # 按实际成本从高到低排序

# 0.01单独放在最高位置，其余均匀分布
first_item = end_values_C_sorted[0]  # β=0.01，成本最高
rest_items = end_values_C_sorted[1:]  # 其余β值

y_first = first_item[1]  # 0.01的实际成本值
y_second = rest_items[0][1]  # 0.02的实际成本值
# 上界：略大于0.02的成本
y_upper = y_second * 1.1 
# 下界：略大于0的位置 (例如 0.02成本的 5%)
y_lower = y_second * 0.05

# 计算均匀分布的y位置（除0.01外）
n_rest = len(rest_items)
y_positions_rest = [y_upper - i * (y_upper - y_lower) / (n_rest - 1) for i in range(n_rest)]

# 标签x位置 (增加距离)
label_x_c = 390

# 先画0.01的标签（在实际位置）
beta, y_end, color = first_item
ax2.plot([365, 372, label_x_c - 2], [y_end, y_end, y_end], 
         color=color, lw=1, alpha=0.7, clip_on=False)
ax2.text(label_x_c, y_end, f'β={beta:.2f}', fontsize=16, color=color, 
         fontweight='bold', va='center', ha='left',
         bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85),
         clip_on=False)

# 画其余标签（均匀分布）
for idx, (beta, y_end, color) in enumerate(rest_items):
    y_label = y_positions_rest[idx]
    # 手动画引导线：曲线末端 → 斜线到折点 → 水平到标签左侧
    ax2.plot([365, 372, label_x_c - 2], [y_end, y_label, y_label], 
             color=color, lw=1, alpha=0.7, clip_on=False)
    # 标签
    ax2.text(label_x_c, y_label, f'β={beta:.2f}', fontsize=16, color=color, 
             fontweight='bold', va='center', ha='left',
             bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85),
             clip_on=False)

ax2.set_xlabel('Date (days)')
ax2.set_ylabel('Total Cost $C$ (Million USD)')
ax2.set_title('(b) Total Cost $C$ vs Date', fontweight='bold')
ax2.set_xlim([0, 365])
ax2.grid(True, linestyle='--', alpha=0.3)

fig.tight_layout()
plt.subplots_adjust(right=0.92, wspace=0.4)  # 增加右侧留白
plt.savefig('question3_results/water_cost_vs_date_beta.png', bbox_inches='tight', facecolor='white', dpi=200)
plt.savefig('question3_results/water_cost_vs_date_beta.pdf', bbox_inches='tight')
plt.close()
print("Saved: question3_results/water_cost_vs_date_beta.png/pdf")