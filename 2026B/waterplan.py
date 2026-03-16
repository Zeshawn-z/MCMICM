import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')
import numpy as np
import pandas as pd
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
W_human = 0.3
W_moonwater = 5
date_limit = 365

# 定义beta值范围
#beta_values = [0.01, 0.02, 0.03, 0.04, 0.05] + [0.06 + i * 0.05 for i in range(5)]  # 0.02, 0.03, 0.04, 0.05, 0.01, 0.06, 0.11, 0.16, 0.21, 0.26
beta_values = [0.04]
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
    
    # 设置随机种子保证可重现性，并随机选取一年内的一个事故日
    np.random.seed(26)
    emergency_day = np.random.randint(0, date_limit + 1)
    emergency_recorded = False

    # --- 模拟循环 ---
    for date in range(date_limit + 1):
        # 添加噪声（同时作用于水量和成本）
        noise_W = np.random.normal(0, 0.3)
        noise_C = np.random.normal(0, 0.8)

        dates_temp.append(date)
        W_values_temp.append(W)
        C_values_temp.append(C)

        # 事故逻辑：事故当天（day0）和次日（day1）特殊处理，后三天恢复正常
        if date == emergency_day:
            # day0: 突发事故导致水量立即减少一个单位水日消耗量
            delta_W = -W_agri_else
            delta_C = C_recycler
            emergency_recorded = True

        elif date == emergency_day + 1:
            # day1: 人为补救带来一定补充水量
            delta_W = W_human
            delta_C = C_recycler + C_emergency

        else:
            # 下一天的数据计算
            # 逻辑分支 1: Moonwater (假设在第3天挖掘)
            if date == 3:
                delta_W = -(W_agri_else) * beta + W_moonwater
                delta_C = C_mw_dig_pure

            # 逻辑分支 2: Supply water (从21天开始，每21天到达一次)
            elif date >= 21 and (date - 21) % 21 == 0:
                delta_W = -(W_agri_else) * beta + W_elevator
                delta_C = C_elevator

            # 逻辑分支 3: 无特殊情况 (Normal recycling)
            else:
                delta_W = -(W_agri_else) * beta
                delta_C = C_recycler

        # 将噪声同时加到水量和成本上
        delta_W += noise_W
        delta_C += noise_C

        # 更新状态变量
        W += delta_W
        C += delta_C
    
    # 存储每个beta的W值和C值
    all_W_values[beta] = W_values_temp
    all_C_values[beta] = C_values_temp
    
    # 只在第一个beta循环时保存dates
    if beta == beta_values[0]:
        dates = dates_temp

    # --- 将仿真结果保存为 CSV（每个 beta 的水量和成本） ---
    try:
        # 构造字典，每个键对应一列
        data = {'date': dates}
        for beta in beta_values:
            # 使用可识别的列名
            col_w = f'W_beta_{beta}'
            col_c = f'C_beta_{beta}'
            data[col_w] = all_W_values[beta]
            data[col_c] = all_C_values[beta]

        df_out = pd.DataFrame(data)
        csv_path = os.path.join(os.getcwd(), 'water_cost.csv')
        df_out.to_csv(csv_path, index=False, float_format='%.6f')
        print(f'仿真结果已保存为 CSV：{csv_path}')
    except Exception as e:
        print('保存 CSV 时出错：', e)

# --- 成本和水量在一个图里（双Y轴） ---
fig, ax1 = plt.subplots(figsize=(14, 5.5))

# 对成本数据进行平滑处理（移动平均，窗口=7天）
def smooth_data(data, window=7):
    """移动平均平滑"""
    kernel = np.ones(window) / window
    # 只对中间部分平滑，保持边界
    smoothed = np.convolve(data, kernel, mode='same')
    # 边界处理
    half_w = window // 2
    smoothed[:half_w] = data[:half_w]
    smoothed[-half_w:] = data[-half_w:]
    return smoothed

# 使用主题配色（加深版本）
# COLORS['dark'] = '#4A4063' 是深紫色
color_water = "#8982D4"         # 深紫色 - 水量
color_cost = PALETTE['rose']           # 玫瑰红 - 成本
color_optimal = PALETTE['lavender']    # 薰衣草紫 - Optimal
color_normal = PALETTE['coral_light']  # 浅珊瑚 - Normal
color_critical = PALETTE['coral']      # 珊瑚色 - Critical
color_emergency = PALETTE['rose']      # 玫瑰红 - Emergency

# 绘制水量 W（左Y轴）
ax1.set_xlabel('Date (days)')
ax1.set_ylabel('Water Amount $W$ (×10⁴ tons)', color=color_water)

for i, beta in enumerate(beta_values):
    # 水量曲线
    ax1.plot(dates, all_W_values[beta], color=color_water, linewidth=2.5, 
             label=f'Water (β = {beta:.2f})', zorder=3)

# 添加水量阈值线（更深的颜色）
ax1.axhline(y=47.9, color=color_optimal, linestyle='--', linewidth=2, label='Optimal: 47.9')
ax1.axhline(y=42.9, color=color_normal, linestyle='--', linewidth=2, label='Normal: 42.9')
ax1.axhline(y=37, color=color_critical, linestyle='--', linewidth=2, label='Critical: 37')

ax1.tick_params(axis='y', labelcolor=color_water)
ax1.set_ylim([35, 50])
ax1.grid(True, linestyle='--', alpha=0.3)

# 创建第二个Y轴，绘制成本 C
ax2 = ax1.twinx()
ax2.set_ylabel('Total Cost $C$ (Million USD)', color=color_cost)

for i, beta in enumerate(beta_values):
    # 平滑成本曲线
    C_smoothed = smooth_data(all_C_values[beta], window=5)
    ax2.plot(dates, C_smoothed, color=color_cost, linewidth=2.5, 
             linestyle='-', label=f'Cost (β = {beta:.2f})', zorder=2)

ax2.tick_params(axis='y', labelcolor=color_cost)

# 设置标题
ax1.set_title('Water Amount and Total Cost vs Date (β = 0.04)', fontsize=22, fontweight='bold', pad=10)
 
# 标注事故发生日
try:
    ax1.axvline(x=emergency_day, color=color_emergency, linestyle='-.', linewidth=2.5, label='Emergency')
    # 标注文字放在图外或不重叠位置
    ax1.annotate('Emergency', xy=(emergency_day, 36), xytext=(emergency_day+20, 36.5),
                 color=color_emergency, fontsize=14, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=color_emergency, lw=1.5))
except NameError:
    pass

# 图例放在图外右侧
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
fig.legend(lines1 + lines2, labels1 + labels2, loc='center right', 
           bbox_to_anchor=(1.1, 0.5), framealpha=0.95, fontsize=14)

plt.tight_layout()
plt.subplots_adjust(right=0.86)  # 为右侧图例留出空间
plt.savefig('question3_results/water_cost_simulation.png', bbox_inches='tight', facecolor='white', dpi=200)
plt.savefig('question3_results/water_cost_simulation.pdf', bbox_inches='tight')
plt.close()
print("Saved: question3_results/water_cost_simulation.png/pdf")