"""
Scheme 2: Traditional Rocket Transportation Cost Analysis
Total Cost = Fixed Cost (constant launches) + Variable Cost (infrastructure time premium)
C_total(T) = N_total * c_flight + (N_total / (T * L_pad)) * C_pad_unit
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from plot_config import PALETTE, COLORS, setup_plot_style

# 设置绘图样式
setup_plot_style('paper')

# ===================== Physical Parameters =====================
g0 = 9.8  # m/s^2
I_sp = 350  # s, specific impulse (LOX/Methane)
v_e = I_sp * g0  # effective exhaust velocity, m/s

# Effective delta-v budget (multi-stage rocket with orbital mechanics optimization)
# Starship architecture: Stage 1 recoverable, Stage 2 performs TLI + lunar landing
# Reference: NASA studies, optimized Earth-Moon transport Δv ~ 7-8 km/s (equivalent single stage)
delta_v_eff = 7500  # m/s, equivalent single-stage delta-v

# Rocket structural parameters (Starship-class)
m_base = 125  # t, baseline payload capacity (Kennedy reference)
m_dry = 100   # t, rocket dry mass
kappa = m_dry / m_base  # structural coefficient

# ===================== Latitude-Corrected Weighted Average Payload =====================
m_pay_avg = 122.96  # t, global launch site weighted average (from latitude analysis)

# ===================== Mission Scale Parameters =====================
M_total = 1e8  # t, total transport mass (100 million tonnes)

# Total launch count (constant)
N_total = M_total / m_pay_avg
print(f"Total launches required: {N_total:,.0f}")

# ===================== Economic Parameters =====================
# Propellant parameters
P_fuel = 400  # USD/t, LOX/Methane price (industrial scale)
lambda_fuel = (1 + kappa) * (np.exp(delta_v_eff / v_e) - 1)
print(f"Propellant mass ratio lambda_fuel: {lambda_fuel:.2f}")

# Per-launch propellant cost
C_fuel_per_launch = lambda_fuel * m_pay_avg * P_fuel  # USD
print(f"Propellant cost per launch: ${C_fuel_per_launch/1e6:.2f}M")

# Rocket hardware parameters (2050 mature technology)
C_rocket_build = 500e6  # USD, rocket manufacturing cost ($500M, Starship-class)
N_life = 80  # reuse lifetime (flights)
C_ops = 3e6  # USD, ground operations per launch

# Per-launch hardware depreciation + ops cost
C_hw_per_launch = C_rocket_build / N_life + C_ops
print(f"Hardware cost per launch: ${C_hw_per_launch/1e6:.2f}M")

# Total per-launch cost
c_flight = C_fuel_per_launch + C_hw_per_launch
print(f"Total cost per launch: ${c_flight/1e6:.2f}M")

# ===================== Infrastructure Parameters =====================
L_pad = 52  # launches/year per pad (weekly cadence)
C_pad_unit = 1e9  # USD, heavy-lift launch pad construction cost ($1B)

# ===================== Cost Functions =====================
def total_cost(T_years):
    """Calculate total cost for given project duration T"""
    C_fixed = N_total * c_flight
    N_pad = np.ceil(N_total / (T_years * L_pad))
    C_infra = N_pad * C_pad_unit
    return C_fixed, C_infra, C_fixed + C_infra

def fleet_size(T_years, t_cycle=14):
    """Calculate required fleet size"""
    f_max = 365 / t_cycle
    launch_rate = N_total / T_years
    return np.ceil(launch_rate / f_max)

# ===================== Compute Results =====================
T_range = np.arange(10, 201, 1)

results = []
for T in T_range:
    C_fixed, C_infra, C_total = total_cost(T)
    S_fleet = fleet_size(T)
    N_pad = np.ceil(N_total / (T * L_pad))
    results.append({
        'T': T,
        'C_fixed': C_fixed,
        'C_infra': C_infra,
        'C_total': C_total,
        'N_pad': N_pad,
        'S_fleet': S_fleet
    })

# Convert to arrays
T_arr = np.array([r['T'] for r in results])
C_fixed_arr = np.array([r['C_fixed'] for r in results]) / 1e12
C_infra_arr = np.array([r['C_infra'] for r in results]) / 1e12
C_total_arr = np.array([r['C_total'] for r in results]) / 1e12
N_pad_arr = np.array([r['N_pad'] for r in results])
S_fleet_arr = np.array([r['S_fleet'] for r in results])
launch_rate_arr = N_total / T_arr
unit_cost_arr = C_total_arr * 1e12 / M_total

# ===================== Plotting =====================
fig, axes = plt.subplots(2, 3, figsize=(18, 11))
fig.suptitle('Scheme 2: Rocket Transportation Cost-Duration Analysis', 
             fontsize=26, fontweight='bold', y=0.98)

# 配色
c_total_color = PALETTE['rose']           # 总成本 - 玫瑰红
c_fixed_color = PALETTE['purple_light']   # 固定成本 - 淡紫
c_infra_color = PALETTE['coral']          # 基建成本 - 珊瑚
c_launch_color = PALETTE['coral_light']   # 发射频率 - 浅珊瑚
c_pad_color = PALETTE['lavender']         # 发射工位 - 薰衣草
c_fleet_color = PALETTE['gray_purple']    # 船队 - 灰紫
c_unit_color = PALETTE['peach_light']     # 单位成本 - 浅桃

# Plot 1: Total Cost vs Duration - 带面积填充和关键点标注
ax1 = axes[0, 0]
ax1.fill_between(T_arr, C_fixed_arr[0], C_total_arr, 
                 alpha=0.4, color=c_infra_color, label='Infrastructure Premium', zorder=1)
ax1.fill_between(T_arr, 0, C_fixed_arr[0], 
                 alpha=0.4, color=c_fixed_color, label='Fixed Operating Cost', zorder=1)
ax1.plot(T_arr, C_total_arr, color=c_total_color, linewidth=3, label='Total Cost', zorder=3)
ax1.axhline(y=C_fixed_arr[0], color=COLORS['dark'], linestyle='--', 
            linewidth=2, alpha=0.7, zorder=2)
# 标注关键点
for T_key in [20, 50, 100, 200]:
    idx = T_key - 10
    ax1.scatter([T_key], [C_total_arr[idx]], color=c_total_color, s=80, zorder=4, edgecolor='white', linewidth=1.5)
    ax1.annotate(f'{C_total_arr[idx]:.2f}T', (T_key, C_total_arr[idx]), 
                 textcoords='offset points', xytext=(0, 12), ha='center', fontsize=14, fontweight='bold')
ax1.set_xlabel('Project Duration $T$ (years)')
ax1.set_ylabel('Total Cost (Trillion USD)')
ax1.set_title('(a) Total Cost vs Duration', fontweight='bold')
ax1.legend(loc='upper right', framealpha=0.95, fontsize=14)
ax1.set_xlim(10, 200)
ax1.set_ylim(7.5, 10.5)

# Plot 2: Cost Breakdown (堆叠条形图)
ax2 = axes[0, 1]
T_bars = [20, 50, 75, 100, 150, 200]
bar_width = 15
fixed_vals = [C_fixed_arr[t-10] for t in T_bars]
infra_vals = [C_infra_arr[t-10] for t in T_bars]
x_pos = np.arange(len(T_bars)) * 35 + 20

bars1 = ax2.bar(x_pos, fixed_vals, bar_width, label='Fixed Operating Cost', 
                color=c_fixed_color, edgecolor='white', linewidth=1.5)
bars2 = ax2.bar(x_pos, infra_vals, bar_width, bottom=fixed_vals, label='Infrastructure Cost', 
                color=c_infra_color, edgecolor='white', linewidth=1.5)
# 在条形上方标注总成本
for i, (x, f, inf) in enumerate(zip(x_pos, fixed_vals, infra_vals)):
    total = f + inf
    ax2.text(x, total + 0.08, f'{total:.2f}', ha='center', va='bottom', fontsize=14, fontweight='bold')
ax2.set_xlabel('Project Duration $T$ (years)')
ax2.set_ylabel('Cost (Trillion USD)')
ax2.set_title('(b) Cost Structure Breakdown', fontweight='bold')
ax2.set_xticks(x_pos)
ax2.set_xticklabels(T_bars)
ax2.legend(loc='upper right', framealpha=0.95)
ax2.set_ylim(6, 10.5)

# Plot 3: Annual Launch Rate vs Duration - 带梯度填充
ax3 = axes[0, 2]
# 创建梯度填充效果
for i in range(len(T_arr)-1):
    alpha = 0.15 + 0.25 * (1 - i/len(T_arr))
    ax3.fill_between(T_arr[i:i+2], 0, launch_rate_arr[i:i+2] / 1000, 
                     alpha=alpha, color=c_launch_color, linewidth=0)
ax3.plot(T_arr, launch_rate_arr / 1000, color=PALETTE['coral'], linewidth=3)
# 添加阈值线
ax3.axhline(y=10, color=COLORS['dark'], linestyle=':', linewidth=2, 
            alpha=0.7, label='10,000 launches/yr')
ax3.axhline(y=5, color=COLORS['dark'], linestyle=':', linewidth=1.5, 
            alpha=0.5, label='5,000 launches/yr')
# 标注关键点
for T_key in [20, 50, 100]:
    idx = T_key - 10
    rate = launch_rate_arr[idx] / 1000
    ax3.scatter([T_key], [rate], color=PALETTE['coral'], s=80, zorder=4, edgecolor='white', linewidth=1.5)
ax3.set_xlabel('Project Duration $T$ (years)')
ax3.set_ylabel('Annual Launch Rate (thousands/yr)')
ax3.set_title('(c) Annual Launch Frequency', fontweight='bold')
ax3.legend(loc='upper right', framealpha=0.95)
ax3.set_xlim(10, 200)
ax3.set_ylim(0, 45)

# Plot 4: Launch Pads Required - 阶梯图
ax4 = axes[1, 0]
ax4.fill_between(T_arr, 0, N_pad_arr, step='mid', alpha=0.4, color=c_pad_color)
ax4.step(T_arr, N_pad_arr, where='mid', color=PALETTE['lavender'], linewidth=3, 
         label='Required Pads')
# 标注几个关键点
key_T = [20, 50, 100, 150]
for T_key in key_T:
    idx = T_key - 10
    ax4.scatter([T_key], [N_pad_arr[idx]], color=PALETTE['purple_light'], s=100, 
                zorder=4, edgecolor='white', linewidth=2)
    ax4.annotate(f'{int(N_pad_arr[idx])}', (T_key, N_pad_arr[idx]), 
                 textcoords='offset points', xytext=(8, 5), ha='left', fontsize=14, fontweight='bold')
ax4.set_xlabel('Project Duration $T$ (years)')
ax4.set_ylabel('Number of Launch Pads')
ax4.set_title('(d) Required Launch Infrastructure', fontweight='bold')
ax4.set_xlim(10, 200)
ax4.set_ylim(0, 850)

# Plot 5: Fleet Size - 带区域标注
ax5 = axes[1, 1]
ax5.fill_between(T_arr, 0, S_fleet_arr, alpha=0.4, color=c_fleet_color)
ax5.plot(T_arr, S_fleet_arr, color=PALETTE['gray_purple'], linewidth=3)
# 添加水平区域标注
ax5.axhspan(0, 500, alpha=0.1, color=PALETTE['purple_light'], label='Feasible (<500)')
ax5.axhspan(500, 1500, alpha=0.1, color=PALETTE['coral_light'], label='Challenging')
ax5.axhspan(1500, 3500, alpha=0.1, color=PALETTE['rose'], label='Extreme (>1500)')
# 标注关键点
for T_key in [20, 50, 100]:
    idx = T_key - 10
    ax5.scatter([T_key], [S_fleet_arr[idx]], color=PALETTE['gray_purple'], s=80, 
                zorder=4, edgecolor='white', linewidth=1.5)
ax5.set_xlabel('Project Duration $T$ (years)')
ax5.set_ylabel('Active Fleet Size (vehicles)')
ax5.set_title('(e) Required Rocket Fleet', fontweight='bold')
ax5.legend(loc='upper right', framealpha=0.95, fontsize=14)
ax5.set_xlim(10, 200)
ax5.set_ylim(0, 3200)

# Plot 6: Unit Cost - 双Y轴对比
ax6 = axes[1, 2]
ax6.fill_between(T_arr, 0, unit_cost_arr, alpha=0.4, color=c_unit_color)
ax6.plot(T_arr, unit_cost_arr, color=PALETTE['peach_light'], linewidth=3, label='Unit Cost')
# 添加方案一对比线
C1_unit = 28140  # USD/tonne (Scheme 1)
ax6.axhline(y=C1_unit, color=PALETTE['purple_light'], linestyle='--', linewidth=2.5, 
            label=f'Scheme 1: ${C1_unit/1000:.1f}k/t')
# 标注成本差距区域
ax6.fill_between(T_arr, C1_unit, unit_cost_arr, 
                 where=(unit_cost_arr > C1_unit), alpha=0.25, color=PALETTE['coral'],
                 label='Cost Premium vs Elevator')
ax6.set_xlabel('Project Duration $T$ (years)')
ax6.set_ylabel('Unit Transport Cost (USD/tonne)')
ax6.set_title('(f) Per-Tonne Transport Cost', fontweight='bold')
ax6.legend(loc='upper right', framealpha=0.95, fontsize=14)
ax6.set_xlim(10, 200)
ax6.set_ylim(20000, 120000)

# Adjust layout
plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig('scheme2_results/cost_vs_duration.png', dpi=200, bbox_inches='tight', 
            facecolor='white', edgecolor='none')
plt.savefig('scheme2_results/cost_vs_duration.pdf', bbox_inches='tight',
            facecolor='white', edgecolor='none')
plt.close()
print("\nFigures saved.")

# ===================== Output Summary =====================
print("\n" + "="*75)
print("SCHEME 2: KEY PARAMETERS SUMMARY")
print("="*75)
print(f"Total transport mass:        {M_total/1e6:.0f} million tonnes")
print(f"Weighted avg payload:        {m_pay_avg:.2f} t/launch")
print(f"Total launches required:     {N_total:,.0f}")
print(f"Cost per launch:             ${c_flight/1e6:.2f}M")
print(f"Fixed operating cost:        ${N_total * c_flight / 1e12:.2f} Trillion USD")

print("\n" + "="*75)
print("COST AND RESOURCE REQUIREMENTS BY DURATION")
print("="*75)
print(f"{'Duration':<12} {'Total Cost':<16} {'Infra Cost':<16} {'Pads':<10} {'Fleet':<10} {'Launches/yr':<12}")
print(f"{'(years)':<12} {'(Trillion $)':<16} {'(Trillion $)':<16} {'(count)':<10} {'(count)':<10} {'(count)':<12}")
print("-"*75)

key_durations = [10, 20, 30, 50, 75, 100, 150, 200]
for T in key_durations:
    C_fixed, C_infra, C_total = total_cost(T)
    S = fleet_size(T)
    N_p = np.ceil(N_total / (T * L_pad))
    L_rate = N_total / T
    print(f"{T:<12} {C_total/1e12:<16.3f} {C_infra/1e12:<16.3f} {N_p:<10.0f} {S:<10.0f} {L_rate:<12,.0f}")

# ===================== Comparison with Scheme 1 =====================
print("\n" + "="*75)
print("SCHEME COMPARISON: SPACE ELEVATOR vs ROCKETS")
print("="*75)

C1_total = 2.81e12
T1_mission = 207

_, _, C2_at_T1 = total_cost(T1_mission)
C2_min = N_total * c_flight

print(f"Scheme 1 (Elevator):  ${C1_total/1e12:.2f}T over {T1_mission} years")
print(f"Scheme 2 (T={T1_mission}yr):   ${C2_at_T1/1e12:.2f}T")
print(f"Scheme 2 (T->inf):    ${C2_min/1e12:.2f}T (theoretical minimum)")
print(f"\nCost ratio (Scheme 2 / Scheme 1): {C2_at_T1/C1_total:.2f}x")

# ===================== Save Data =====================
import csv
with open('scheme2_results/cost_data.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['Duration(yr)', 'Fixed($B)', 'Infra($B)', 'Total($B)', 'Pads', 'Fleet', 'Launches/yr'])
    for r in results:
        writer.writerow([
            r['T'], 
            r['C_fixed']/1e9, 
            r['C_infra']/1e9, 
            r['C_total']/1e9,
            r['N_pad'],
            r['S_fleet'],
            N_total / r['T']
        ])

print("\nData saved to scheme2_results/cost_data.csv")
print("Figures saved to scheme2_results/cost_vs_duration.png/pdf")
