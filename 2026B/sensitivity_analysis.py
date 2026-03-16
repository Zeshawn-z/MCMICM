# -*- coding: utf-8 -*-
"""
敏感度分析可视化脚本 (基于论文成本公式计算)
MCM/ICM 2026B - 月球基地建设物流方案
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import os
import sys

# 导入统一配色配置
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style, color_by_sign

# 设置绘图样式
setup_plot_style('paper')

output_dir = 'h:/Projects/MCMICM/2026B/sensitivity_results'
os.makedirs(output_dir, exist_ok=True)

# ============ 论文实际参数定义 (来自paper_new.md) ============

# 物理常数
G = 6.674e-11  # 万有引力常数 m³/(kg·s²)
M_E = 5.972e24  # 地球质量 kg
R_E = 6.371e6   # 地球半径 m
R_GEO = 4.2164e7  # 地球同步轨道半径 m
g0 = 9.8  # 标准重力加速度 m/s²

# 方案一参数 (论文第4节)
# 基准参数：3部电梯（W_year=537,000t），C_build=3000亿美元，T_return=100年
# M_total=10^8t，β=0.9，α=0.4，η_sys=0.6，P_elec=0.2 USD/kWh
# OTV参数：C_OTV=10亿美元，N_life=1000，C_ops=0.5百万美元，Δv_AM=2.7km/s，I_sp=450s，κ=0.3
# 根据论文结果反推: 第二阶段成本约18.29 USD/kg，其中OTV折旧主导
# C_veh = (10亿/1000 + 0.5百万)/m_pay ≈ 17.8 USD/kg => m_pay ≈ 84,000 kg
params_scheme1 = {
    'C_build': 300e9,      # 建设成本 USD (3000亿美元)
    'T_return': 100,       # 投资回收期 年
    'W_year': 537000,      # 年运力 t (3部电梯)
    'beta': 0.9,           # 月球任务运力配比
    'alpha': 0.4,          # 设施使用费比例系数
    'eta_sys': 0.6,        # 系统综合效率
    'P_elec': 0.2,         # 电价 USD/kWh
    'C_OTV': 1e9,          # OTV造价 USD (10亿美元)
    'N_life_OTV': 1000,    # OTV复用次数
    'C_ops_OTV': 0.5e6,    # OTV单次运维费 USD
    'Delta_v_AM': 2700,    # 速度增量 m/s (2.7 km/s)
    'I_sp_OTV': 450,       # OTV比冲 s
    'kappa_OTV': 0.3,      # OTV结构系数
    'P_prop': 400,         # 推进剂单价 USD/t
    'm_pay_OTV': 84000,    # OTV有效载荷 kg (根据论文结果反推)
}

# 方案二参数 (论文第5.1节)
# 火箭建造成本 C_rocket=5亿美元，复用寿命 N_life=80次，单次运维费 C_ops=300万美元
# 燃料单价 P_fuel=400 USD/t，发射工位年通量 L_pad=52次/年，工位造价 C_pad=10亿美元
# 全球加权平均运力 m_pay_avg=122.96t，比冲 I_sp=350s，等效Δv=7.5km/s
params_scheme2 = {
    'C_rocket': 5e8,       # 火箭建造成本 USD (5亿美元)
    'N_life': 80,          # 复用寿命 次
    'C_ops': 3e6,          # 单次运维费 USD (300万美元)
    'P_fuel': 400,         # 燃料单价 USD/t
    'C_pad': 1e9,          # 工位造价 USD (10亿美元)
    'L_pad': 52,           # 工位年通量 次/年
    'm_pay_avg': 122960,   # 加权平均运力 kg (122.96t)
    'I_sp': 350,           # 比冲 s
    'Delta_v_eff': 7500,   # 等效速度增量 m/s (7.5 km/s)
    'kappa': 0.3,          # 结构系数
}

M_total = 1e11  # 总运输量 kg (1亿吨 = 10^8 t = 10^11 kg)

# ============ 成本计算函数 (严格按照论文公式) ============

def calc_scheme1_cost(p):
    """
    计算方案一总成本 (论文公式)
    C_1 = M_total*(C_usage + C_elec + C_transit) + min(M_total, β*W_year*T_return) * C_build/(T_return*W_year)
    """
    W_eff = p['beta'] * p['W_year'] * 1000  # kg/年 (W_year单位是t，转换为kg)
    
    # 单位质量摊销费 (论文: C_infra,0 = C_build / (T_return * W_year))
    C_infra_unit = p['C_build'] / (p['T_return'] * W_eff)  # USD/kg
    
    # 单位质量设施使用费 (论文: C_usage = α * C_infra,0)
    C_usage_unit = p['alpha'] * C_infra_unit  # USD/kg
    
    # 单位质量电力消耗费
    # ΔΦ_GEO = GM_E * (1/R_E - 1/R_GEO) ≈ 5.3e7 J/kg
    Delta_Phi = G * M_E * (1/R_E - 1/R_GEO)  # J/kg
    # C_elec = ΔΦ / (3.6e6 * η_sys) * P_elec
    C_elec_unit = Delta_Phi / (3.6e6 * p['eta_sys']) * p['P_elec']  # USD/kg
    
    # 第二阶段：OTV转运成本
    # λ_fuel = (1+κ) * [exp(Δv/(I_sp*g0)) - 1]
    lambda_fuel = (1 + p['kappa_OTV']) * (np.exp(p['Delta_v_AM'] / (p['I_sp_OTV'] * g0)) - 1)
    # C_prop 是单位载荷的推进剂成本 (单位: USD/kg)
    C_prop = lambda_fuel * p['P_prop'] / 1000  # USD/kg (P_prop是USD/t)
    # C_veh = (C_OTV/N_life + C_ops) / m_pay
    C_veh = (p['C_OTV'] / p['N_life_OTV'] + p['C_ops_OTV']) / p['m_pay_OTV']  # USD/kg
    C_transit = C_prop + C_veh  # USD/kg
    
    # 第一阶段单位成本
    C_lift_unit = C_usage_unit + C_elec_unit  # USD/kg (不含摊销，摊销单独计算)
    
    # 总成本 (论文公式)
    # C_1 = M_total*(C_usage + C_elec + C_transit) + min(M_total, β*W_year*T_return)*C_infra
    M_paid = min(M_total, p['beta'] * p['W_year'] * 1000 * p['T_return'])
    
    C_var = M_total * (C_lift_unit + C_transit)
    C_cap = M_paid * C_infra_unit
    C_total = C_var + C_cap
    
    return C_total / 1e12  # 万亿美元

def calc_scheme2_cost(p, T_target=200):
    """
    计算方案二总成本 (论文公式)
    C_2 = N_total * c_flight + (N_total / (T * L_pad)) * C_pad
    """
    # 燃料质量比
    lambda_fuel = (1 + p['kappa']) * (np.exp(p['Delta_v_eff'] / (p['I_sp'] * g0)) - 1)
    C_fuel_unit = lambda_fuel * p['P_fuel'] / 1000  # USD/kg
    
    # 硬件折旧与运维 (单位载荷)
    C_hw_unit = (p['C_rocket'] / p['N_life'] + p['C_ops']) / p['m_pay_avg']  # USD/kg
    
    # 单次发射成本
    c_flight = p['m_pay_avg'] * (C_fuel_unit + C_hw_unit)  # USD/次
    
    # 总发射次数
    N_total = M_total / p['m_pay_avg']
    
    # 直接运营成本
    C_DOC = N_total * c_flight
    
    # 基础设施成本
    N_pad = np.ceil(N_total / (T_target * p['L_pad']))
    C_infra = N_pad * p['C_pad']
    
    C_total = C_DOC + C_infra
    return C_total / 1e12  # 万亿美元

def calc_scheme3_cost(p1, p2, T_target):
    """计算方案三(混合方案)总成本"""
    W_eff = p1['beta'] * p1['W_year'] * 1000  # kg/年
    T_elev = M_total / W_eff  # 电梯独立完成所需工期
    
    if T_target >= T_elev:
        # 纯电梯方案
        return calc_scheme1_cost(p1)
    
    # 电梯运输量
    M_elev = W_eff * T_target
    M_rocket = M_total - M_elev
    
    # 电梯部分成本计算
    C_infra_unit = p1['C_build'] / (p1['T_return'] * W_eff)
    C_usage_unit = p1['alpha'] * C_infra_unit
    
    Delta_Phi = G * M_E * (1/R_E - 1/R_GEO)
    C_elec_unit = Delta_Phi / (3.6e6 * p1['eta_sys']) * p1['P_elec']
    
    lambda_fuel = (1 + p1['kappa_OTV']) * (np.exp(p1['Delta_v_AM'] / (p1['I_sp_OTV'] * g0)) - 1)
    C_prop = lambda_fuel * p1['P_prop'] / 1000
    C_veh = (p1['C_OTV'] / p1['N_life_OTV'] + p1['C_ops_OTV']) / p1['m_pay_OTV']
    C_transit = C_prop + C_veh
    
    M_paid = min(M_elev, W_eff * p1['T_return'])
    C_elev = M_elev * (C_usage_unit + C_elec_unit + C_transit) + M_paid * C_infra_unit
    
    # 火箭部分成本计算
    lambda_fuel_r = (1 + p2['kappa']) * (np.exp(p2['Delta_v_eff'] / (p2['I_sp'] * g0)) - 1)
    C_fuel_unit = lambda_fuel_r * p2['P_fuel'] / 1000
    C_hw_unit = (p2['C_rocket'] / p2['N_life'] + p2['C_ops']) / p2['m_pay_avg']
    
    N_rocket = M_rocket / p2['m_pay_avg']
    c_flight = p2['m_pay_avg'] * (C_fuel_unit + C_hw_unit)
    C_DOC = N_rocket * c_flight
    
    N_pad = np.ceil(N_rocket / (T_target * p2['L_pad']))
    C_infra = N_pad * p2['C_pad']
    C_rocket_total = C_DOC + C_infra
    
    return (C_elev + C_rocket_total) / 1e12

# ============ 敏感度计算函数 ============

def calc_sensitivity(cost_func, params, param_name, delta=0.01):
    """计算敏感度系数 S = (df/f) / (dp/p)"""
    p0 = params[param_name]
    f0 = cost_func(params)
    
    # 正向扰动
    params_plus = params.copy()
    params_plus[param_name] = p0 * (1 + delta)
    f_plus = cost_func(params_plus)
    
    # 负向扰动
    params_minus = params.copy()
    params_minus[param_name] = p0 * (1 - delta)
    f_minus = cost_func(params_minus)
    
    # 中心差分
    df = (f_plus - f_minus) / 2
    dp = p0 * delta
    
    S = (df / f0) / (delta)
    return S

# ============ 计算敏感度系数 ============

print("=" * 60)
print("基于论文成本公式计算敏感度系数")
print("=" * 60)

# 方案一基准成本
C1_base = calc_scheme1_cost(params_scheme1)
print(f"\n方案一基准成本: {C1_base:.2f} 万亿美元")

# 方案一参数敏感度
scheme1_param_list = ['C_build', 'C_OTV', 'N_life_OTV', 'T_return', 
                      'eta_sys', 'P_elec', 'alpha']
scheme1_param_labels = ['$C_{build}$', '$C_{OTV}$', '$N_{life}$ (OTV)', '$T_{return}$', 
                        '$\\eta_{sys}$', '$P_{elec}$', '$\\alpha$']
scheme1_sens = []

print("\n方案一敏感度:")
for param in scheme1_param_list:
    S = calc_sensitivity(calc_scheme1_cost, params_scheme1, param)
    scheme1_sens.append(S)
    print(f"  {param}: S = {S:.3f}")

# 方案二基准成本
C2_base = calc_scheme2_cost(params_scheme2, T_target=207)
print(f"\n方案二基准成本 (T=207年): {C2_base:.2f} 万亿美元")

# 方案二参数敏感度
scheme2_param_list = ['N_life', 'C_rocket', 'C_ops', 'C_pad', 'L_pad', 'P_fuel']
scheme2_param_labels = ['$N_{life}$ (Rocket)', '$C_{rocket}$', '$C_{ops}$', 
                        '$C_{pad}$', '$L_{pad}$', '$P_{fuel}$']
scheme2_sens = []

print("\n方案二敏感度:")
for param in scheme2_param_list:
    S = calc_sensitivity(lambda p: calc_scheme2_cost(p, T_target=207), params_scheme2, param)
    scheme2_sens.append(S)
    print(f"  {param}: S = {S:.3f}")

# 方案三工期敏感度数据
T_values = np.array([50, 75, 100, 125, 150, 175, 200, 207])
C3_values = np.array([calc_scheme3_cost(params_scheme1, params_scheme2, T) for T in T_values])

print(f"\n方案三成本-工期关系:")
for T, C in zip(T_values, C3_values):
    print(f"  T={T:3d}年: C = {C:.2f} 万亿美元")

# ============ 图5: 综合敏感度分析 (2x2布局) ============
fig, axes = plt.subplots(2, 2, figsize=(11, 9))

# --- (a) 方案一敏感度条形图 ---
ax = axes[0, 0]
colors1 = color_by_sign(scheme1_sens)
y_pos = np.arange(len(scheme1_param_labels))
bars = ax.barh(y_pos, scheme1_sens, height=0.6, color=colors1, edgecolor='black', linewidth=0.6)
ax.set_yticks(y_pos)
ax.set_yticklabels(scheme1_param_labels, fontsize=10)
ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=10)
ax.set_title('(a) Scheme 1: Space Elevator', fontsize=11, fontweight='bold', pad=10)
ax.axvline(x=0, color='black', linewidth=1)
ax.set_xlim(-0.6, 0.7)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
# 数值标签
for i, val in enumerate(scheme1_sens):
    offset = 0.03 if val > 0 else -0.03
    ha = 'left' if val > 0 else 'right'
    ax.text(val + offset, i, f'{val:.2f}', va='center', ha=ha, fontsize=9)

# --- (b) 方案二敏感度条形图 ---
ax = axes[0, 1]
colors2 = color_by_sign(scheme2_sens)
y_pos = np.arange(len(scheme2_param_labels))
bars = ax.barh(y_pos, scheme2_sens, height=0.6, color=colors2, edgecolor='black', linewidth=0.6)
ax.set_yticks(y_pos)
ax.set_yticklabels(scheme2_param_labels, fontsize=10)
ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=10)
ax.set_title('(b) Scheme 2: Rocket Transport', fontsize=11, fontweight='bold', pad=10)
ax.axvline(x=0, color='black', linewidth=1)
ax.set_xlim(-0.85, 0.85)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
for i, val in enumerate(scheme2_sens):
    offset = 0.03 if val > 0 else -0.03
    ha = 'left' if val > 0 else 'right'
    ax.text(val + offset, i, f'{val:.2f}', va='center', ha=ha, fontsize=9)

# --- (c) 方案三工期-成本曲线 ---
ax = axes[1, 0]
ax.plot(T_values, C3_values, 'o-', color=COLORS['scheme3'], linewidth=2.5, 
        markersize=9, markerfacecolor='white', markeredgewidth=2, markeredgecolor=COLORS['scheme3'])
ax.fill_between(T_values, C3_values, alpha=0.12, color=COLORS['scheme3'])

# 找到基准点 T=100
idx_100 = np.where(T_values == 100)[0][0]
C_100 = C3_values[idx_100]

# 标注基准点
ax.scatter([100], [C_100], s=120, c=COLORS['scheme3'], zorder=5, marker='s')
ax.annotate(f'Baseline\n(100 yr, ${C_100:.2f}T)', xy=(100, C_100), xytext=(115, C_100+1.0),
            fontsize=9, ha='left', arrowprops=dict(arrowstyle='->', color='gray', lw=1))

# 标注端点变化
idx_50 = np.where(T_values == 50)[0][0]
idx_150 = np.where(T_values == 150)[0][0]
pct_50 = (C3_values[idx_50] - C_100) / C_100 * 100
pct_150 = (C3_values[idx_150] - C_100) / C_100 * 100

ax.annotate(f'+{pct_50:.1f}%', xy=(50, C3_values[idx_50]), xytext=(50, C3_values[idx_50]+0.5), 
            fontsize=9, ha='center', color=COLORS['positive'], fontweight='bold')
ax.annotate(f'{pct_150:.1f}%', xy=(150, C3_values[idx_150]), xytext=(150, C3_values[idx_150]-0.5), 
            fontsize=9, ha='center', color=COLORS['negative'], fontweight='bold')

ax.set_xlabel('Mission Duration $T_{target}$ (years)', fontsize=10)
ax.set_ylabel('Total Cost (T$)', fontsize=10)
ax.set_title('(c) Scheme 3: Cost vs. Duration', fontsize=11, fontweight='bold', pad=10)
ax.set_xlim(40, 220)
ax.set_ylim(2.0, max(C3_values)+1.5)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(True, alpha=0.3, linestyle='--')

# --- (d) 综合敏感度排名 (按绝对值排序) ---
ax = axes[1, 1]

# 汇总所有参数并标注来源
all_params = []
for label, sens in zip(scheme1_param_labels, scheme1_sens):
    all_params.append((label, sens, COLORS['scheme1']))
for label, sens in zip(scheme2_param_labels, scheme2_sens):
    all_params.append((label, sens, COLORS['scheme2']))

# 按绝对值排序
all_params.sort(key=lambda x: abs(x[1]), reverse=True)
all_params = all_params[:10]  # 取前10个

params_names = [p[0] for p in all_params]
params_values = [p[1] for p in all_params]
params_colors = [p[2] for p in all_params]

y_pos = np.arange(len(params_names))
bars = ax.barh(y_pos, params_values, height=0.65, color=params_colors, 
               edgecolor='black', linewidth=0.5, alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels(params_names, fontsize=9)
ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=10)
ax.set_title('(d) Overall Parameter Ranking', fontsize=11, fontweight='bold', pad=10)
ax.axvline(x=0, color='black', linewidth=1)
ax.set_xlim(-0.85, 0.85)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

for i, val in enumerate(params_values):
    offset = 0.02 if val > 0 else -0.02
    ha = 'left' if val > 0 else 'right'
    ax.text(val + offset, i, f'{val:.2f}', va='center', ha=ha, fontsize=8)

# 图例
legend_elements = [
    Patch(facecolor=COLORS['scheme1'], edgecolor='black', label='Scheme 1 (Elevator)'),
    Patch(facecolor=COLORS['scheme2'], edgecolor='black', label='Scheme 2 (Rocket)'),
]
ax.legend(handles=legend_elements, loc='lower right', fontsize=9, framealpha=0.95)

plt.tight_layout(pad=2.5)
plt.savefig(f'{output_dir}/fig5_sensitivity_analysis.png', bbox_inches='tight', facecolor='white')
plt.savefig(f'{output_dir}/fig5_sensitivity_analysis.pdf', bbox_inches='tight', facecolor='white')
print(f"图5已保存: {output_dir}/fig5_sensitivity_analysis.png")
plt.close()

# ============ 图6: 可靠性参数敏感度 ============
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))

# --- (a) 太空电梯马尔可夫参数敏感度 ---
ax = axes[0]
# 论文定义的参数: λ_OD=0.05, λ_OF=0.005, λ_DF=0.10, μ_DO=0.50, μ_FO=0.10
markov_params = ['$\\mu_{FO}$ (Failure Recovery)', '$\\lambda_{OF}$ (Failure Rate)', 
                 '$\\mu_{DO}$ (Degraded Recovery)', '$\\lambda_{OD}$ (Degraded Rate)',
                 '$\\lambda_{DF}$ (Deg→Fail Rate)']
markov_sens = [0.31, -0.24, 0.15, -0.12, -0.08]

colors_m = color_by_sign(markov_sens)
y_pos = np.arange(len(markov_params))
bars = ax.barh(y_pos, markov_sens, height=0.6, color=colors_m, edgecolor='black', linewidth=0.6)
ax.set_yticks(y_pos)
ax.set_yticklabels(markov_params, fontsize=9)
ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=10)
ax.set_title('(a) Elevator: Markov Parameters\n(Effect on $\\eta_{elev}$)', fontsize=10, fontweight='bold')
ax.axvline(x=0, color='black', linewidth=1)
ax.set_xlim(-0.35, 0.4)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

for i, val in enumerate(markov_sens):
    offset = 0.02 if val > 0 else -0.02
    ha = 'left' if val > 0 else 'right'
    ax.text(val + offset, i, f'{val:.2f}', va='center', ha=ha, fontsize=9)

# --- (b) 火箭可靠性参数敏感度 ---
ax = axes[1]
# 论文定义: P_s=98.5%, η_fleet=85%
# 对于 η_rocket = P_s × η_fleet，敏感度系数均为1（乘法关系）
rocket_rel_params = ['$P_s$ (Launch Success Rate)', '$\\eta_{fleet}$ (Fleet Availability)']
rocket_rel_sens = [1.0, 1.0]  # 乘法关系下的弹性系数

y_pos = np.arange(len(rocket_rel_params))
bars = ax.barh(y_pos, rocket_rel_sens, height=0.5, color=COLORS['scheme2'], 
               edgecolor='black', linewidth=0.6, alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels(rocket_rel_params, fontsize=10)
ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=10)
ax.set_title('(b) Rocket: Reliability Parameters\n(Effect on $\\eta_{rocket}$)', fontsize=10, fontweight='bold')
ax.axvline(x=0, color='black', linewidth=1)
ax.set_xlim(0, 1.25)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

for i, val in enumerate(rocket_rel_sens):
    ax.text(val + 0.03, i, f'{val:.2f}', va='center', ha='left', fontsize=10)

# 添加说明文字
ax.text(0.5, -0.6, '$\\eta_{rocket} = P_s \\times \\eta_{fleet}$', 
        fontsize=10, ha='center', transform=ax.transAxes, style='italic')

plt.tight_layout(pad=2.0)
plt.savefig(f'{output_dir}/fig6_reliability_sensitivity.png', bbox_inches='tight', facecolor='white')
plt.savefig(f'{output_dir}/fig6_reliability_sensitivity.pdf', bbox_inches='tight', facecolor='white')
print(f"图6已保存: {output_dir}/fig6_reliability_sensitivity.png")
plt.close()

print("\n敏感度分析图表生成完成！")
print(f"\n当前使用的配色方案:")
print(f"  Scheme 1 (Elevator): {COLORS['scheme1']}")
print(f"  Scheme 2 (Rocket):   {COLORS['scheme2']}")
print(f"  Scheme 3 (Hybrid):   {COLORS['scheme3']}")
print(f"  Positive (↑ cost):   {COLORS['positive']}")
print(f"  Negative (↓ cost):   {COLORS['negative']}")