# -*- coding: utf-8 -*-
"""
MCM/ICM 2026B 论文图表生成脚本 v2
月球基地物流运输方案 - 粉紫色系主题

修复：
1. 字体大小*2
2. 移除字体描边
3. 修复图1、2文字重叠
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Wedge
from matplotlib.collections import PatchCollection
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patches as mpatches
from scipy.stats import norm
from scipy.linalg import expm
import os
import sys

# 导入统一配色
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

setup_plot_style('paper')
os.makedirs('h:/Projects/MCMICM/2026B/paper_figures', exist_ok=True)
output_dir = 'h:/Projects/MCMICM/2026B/paper_figures'

print("="*60)
print("生成论文图表 (粉紫色系主题)...")
print("="*60)

# =============================================================================
# 图1: 全球发射场运力地图（纬度-运力关系）- 修复重叠
# =============================================================================
def plot_launch_sites():
    """发射场纬度与有效运力的关系"""
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # 论文中的10个发射场数据
    sites = [
        ('Kourou', 5.2, 128.60, '+2.9%'),
        ('SDSC', 13.7, 127.85, '+2.3%'),
        ('KSC', 28.5, 125.00, '0%'),
        ('Starbase', 31.4, 124.23, '-0.6%'),
        ('Vandenberg', 34.4, 123.37, '-1.3%'),
        ('Wallops', 37.8, 122.31, '-2.2%'),
        ('Taiyuan', 38.9, 121.95, '-2.4%'),
        ('Mahia', -39.26, 121.84, '-2.5%'),
        ('Baikonur', 45.6, 119.60, '-4.3%'),
        ('Alaska', 57.4, 114.85, '-8.1%'),
    ]
    
    names = [s[0] for s in sites]
    lats = np.array([s[1] for s in sites])
    payloads = np.array([s[2] for s in sites])
    changes = [s[3] for s in sites]
    
    # 计算颜色
    colors = []
    for p in payloads:
        if p > 125:
            colors.append(COLORS['scheme1'])
        elif p < 125:
            colors.append(COLORS['scheme2'])
        else:
            colors.append(COLORS['neutral'])
    
    # 绘制散点
    scatter = ax.scatter(lats, payloads, c=colors, s=400, zorder=5, 
                         edgecolors='white', linewidths=3)
    
    # 添加理论曲线
    lat_curve = np.linspace(-60, 60, 100)
    omega_R = 465.1
    delta_v = omega_R * (np.cos(np.radians(28.5)) - np.cos(np.radians(lat_curve)))
    I_sp, g0 = 350, 9.8
    v_e = I_sp * g0
    m_base, m_dry = 125, 100
    payload_curve = (m_base + m_dry) * np.exp(-delta_v / v_e) - m_dry
    
    ax.plot(lat_curve, payload_curve, '--', color=COLORS['neutral'], 
            linewidth=3, alpha=0.7, label='Theoretical model')
    
    # 简化标注 - 只标注名称和运力，避免重叠
    # 分组处理：左侧标注和右侧标注
    left_sites = ['Kourou', 'SDSC', 'Mahia', 'Baikonur', 'Starbase','Wallops']
    
    for i, name in enumerate(names):
        if name in left_sites:
            ha, dx = 'right', -1
            dy = -0.8
        else:
            ha, dx = 'left', 1.1
            dy = 0.7
        
        # 简洁标注
        label = f'{name}\n{payloads[i]:.1f}t'
        ax.annotate(label, xy=(lats[i], payloads[i]), 
                    xytext=(lats[i] + dx, payloads[i] + dy),
                    fontsize=14, ha=ha, va='center')
    
    # KSC基准线
    ax.axhline(y=125, color='black', linestyle=':', linewidth=2, alpha=0.5)
    ax.axvline(x=28.5, color='black', linestyle=':', linewidth=2, alpha=0.5)
    ax.text(30, 129, 'KSC Baseline', fontsize=16, ha='left', fontweight='bold')
    
    # 添加区域标注
    ax.fill_between([-65, -28.5], 113, 131, alpha=0.1, color=COLORS['scheme2'])
    ax.fill_between([-28.5, 28.5], 113, 131, alpha=0.1, color=COLORS['scheme1'])
    ax.fill_between([28.5, 65], 113, 131, alpha=0.1, color=COLORS['scheme2'])
    ax.text(0, 114, 'Low-latitude bonus', fontsize=18, ha='center', 
            color=COLORS['scheme1'], fontweight='bold')
    ax.text(45, 114, 'High-latitude penalty', fontsize=18, ha='center',
            color=COLORS['scheme2'], fontweight='bold')
    ax.text(-45, 114, 'High-latitude penalty', fontsize=18, ha='center',
            color=COLORS['scheme2'], fontweight='bold')    
    ax.set_xlabel('Latitude (°)', fontsize=22)
    ax.set_ylabel('Effective Payload (t)', fontsize=22)
    ax.set_xlim(-65, 65)
    ax.set_ylim(113, 131)
    ax.set_title('Global Launch Site Payload Capacity', fontsize=24, fontweight='bold')
    ax.legend(loc='upper right', fontsize=16)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig1_launch_sites.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig1_launch_sites.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图1: 发射场运力分析")
    plt.close()

# =============================================================================
# 图2: 三方案成本-工期帕累托前沿 - 修复重叠
# =============================================================================
def plot_cost_duration_pareto():
    """三种方案在不同工期下的成本对比"""
    fig, ax = plt.subplots(figsize=(12, 7))
    
    T = np.linspace(0, 250, 100)
    T_elev = 207
    C_elev = 2.81
    
    # 方案二
    N_total = 813300
    c_flight = 9.95e6
    C_pad = 1e9
    L_pad = 52
    C2_fixed = N_total * c_flight / 1e12
    C2_infra = np.ceil(N_total / (T * L_pad)) * C_pad / 1e12
    C_rocket = C2_fixed + C2_infra
    
    # 方案三 (单位统一为t)
    W_elev = 483300      # t/year 电梯年运力
    M_total = 1e8        # t 总运输量
    payload_t = 122.96   # t/launch 火箭单次载荷
    cost_per_t = 28100   # $/t 电梯单位成本 (28.1 $/kg)
    
    C3 = []
    for t in T:
        if t >= T_elev:
            C3.append(C_elev)
        else:
            M_e = min(W_elev * t, M_total)  # t
            M_r = M_total - M_e              # t
            if M_r > 0:
                N_r = M_r / payload_t        # 发射次数
                C_e = M_e * cost_per_t / 1e12
                C_r_doc = N_r * c_flight / 1e12
                C_r_infra = np.ceil(N_r / (t * L_pad)) * C_pad / 1e12
                C3.append(C_e + C_r_doc + C_r_infra)
            else:
                # 电梯已经可以完成全部运输
                C3.append(M_total * cost_per_t / 1e12)
    C3 = np.array(C3)
    
    # 绘制曲线
    ax.plot(T, C_rocket, '-', color=COLORS['infra'], linewidth=4, 
            label='Scheme 2: Rocket', zorder=3)
    ax.plot(T, C3, '-', color=COLORS['scheme3'], linewidth=4,
            label='Scheme 3: Hybrid', zorder=4)
    
    # 方案一是一个点
    ax.scatter([T_elev], [C_elev], s=400, c=COLORS['scheme1'], marker='s',
               edgecolors='white', linewidths=3, zorder=5, label='Scheme 1: Elevator')
    
    # 填充优势区域
    mask = T < T_elev
    ax.fill_between(T[mask], C3[mask], C_rocket[mask], alpha=0.2, 
                    color=COLORS['scheme3'])
    
    # 关键点标注 - 使用表格式布局避免重叠
    key_points = [(50, 7.12), (100, 5.76), (150, 4.21)]
    for t, c in key_points:
        ax.scatter([t], [c], s=150, c=COLORS['scheme3'], zorder=6, marker='o',
                   edgecolors='white', linewidths=2)
    
    # 在图外添加文字说明
    ax.text(52, 7.3, 'T=50yr: $7.12T', fontsize=16, ha='left')
    ax.text(102, 5.8, 'T=100yr: $5.76T', fontsize=16, ha='left')
    ax.text(152, 4.4, 'T=150yr: $4.21T', fontsize=16, ha='left')
    
    # 标注方案一
    ax.annotate('Scheme 1\nT=207yr\n$2.81T', 
                xy=(T_elev, C_elev), xytext=(T_elev+20, C_elev+1),
                fontsize=16, ha='center',
                arrowprops=dict(arrowstyle='->', color='gray', lw=2))
    
    # 方案二渐近线
    ax.axhline(y=8.09, color=COLORS['scheme2'], linestyle=':', linewidth=2, alpha=0.5)
    ax.text(240, 8.5, 'Floor: $8.09T', fontsize=16, ha='right', color=COLORS['scheme2'])
    
    ax.set_xlabel('Mission Duration (years)', fontsize=22)
    ax.set_ylabel('Total Cost (Trillion USD)', fontsize=22)
    ax.set_xlim(-5, 260)
    ax.set_ylim(2, 12)
    ax.set_title('Cost-Duration Pareto Frontier', fontsize=24, fontweight='bold')
    ax.legend(loc='upper right', fontsize=16)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig2_pareto_frontier.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig2_pareto_frontier.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图2: 成本-工期帕累托前沿")
    plt.close()

# =============================================================================
# 图3: 混合方案运力分配面积图
# =============================================================================
def plot_hybrid_allocation():
    """混合方案中电梯/火箭的运力分配"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    W_elev = 483300
    M_total = 1e8
    T_elev = 207
    T = np.linspace(20, 250, 100)
    
    M_elevator = np.minimum(W_elev * T, M_total)
    M_rocket = M_total - M_elevator
    pct_elev = M_elevator / M_total * 100
    
    # 左图：面积图
    ax1.fill_between(T, 0, pct_elev, color=COLORS['scheme1'], alpha=0.8, label='Elevator')
    ax1.fill_between(T, pct_elev, 100, color=COLORS['scheme2'], alpha=0.8, label='Rocket')
    
    # 标注关键点 - 不使用描边
    for t in [50, 100, 150, 207]:
        pct = min(W_elev * t / M_total * 100, 100)
        ax1.axvline(x=t, color='white', linestyle='--', linewidth=2, alpha=0.7)
        ax1.text(t, 50, f'T={t}\n{pct:.0f}%', fontsize=16, ha='center', va='center',
                 color='white', fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.3', facecolor='black', alpha=0.5))
    
    ax1.set_xlabel('Mission Duration (years)', fontsize=22)
    ax1.set_ylabel('Transport Share (%)', fontsize=22)
    ax1.set_xlim(20, 250)
    ax1.set_ylim(0, 100)
    ax1.set_title('(a) Transport Mode Allocation', fontsize=22, fontweight='bold')
    ax1.legend(loc='lower right', fontsize=16, fancybox=True, framealpha=0.9, edgecolor='black', facecolor='white')
    ax1.tick_params(labelsize=18)
    
    # 右图：成本构成堆叠 (单位统一为t)
    T_points = np.array([30, 50, 75, 100, 125, 150, 175, 207])
    c_flight = 9.95e6    # $/launch
    C_pad = 1e9          # $/pad
    L_pad = 52           # launches/pad/year
    payload_t = 122.96   # t/launch
    cost_per_t = 28100   # $/t
    
    C_elev_list, C_rock_doc, C_rock_infra = [], [], []
    for t in T_points:
        M_e = min(W_elev * t, M_total)  # t
        M_r = M_total - M_e              # t
        N_r = M_r / payload_t if M_r > 0 else 0
        C_elev_list.append(M_e * cost_per_t / 1e12)
        C_rock_doc.append(N_r * c_flight / 1e12)
        C_rock_infra.append(np.ceil(N_r / (t * L_pad)) * C_pad / 1e12 if N_r > 0 else 0)
    
    C_elev_list = np.array(C_elev_list)
    C_rock_doc = np.array(C_rock_doc)
    C_rock_infra = np.array(C_rock_infra)
    
    width = 15
    ax2.bar(T_points, C_elev_list, width, label='Elevator', color=COLORS['scheme1'])
    ax2.bar(T_points, C_rock_doc, width, bottom=C_elev_list, label='Rocket ops', color=COLORS['scheme2'])
    ax2.bar(T_points, C_rock_infra, width, bottom=C_elev_list+C_rock_doc, 
            label='Infrastructure', color=COLORS['scheme3'])
    
    total = C_elev_list + C_rock_doc + C_rock_infra
    ax2.plot(T_points, total, 'ko-', markersize=10, linewidth=3, label='Total')
    
    ax2.set_xlabel('Mission Duration (years)', fontsize=22)
    ax2.set_ylabel('Cost (Trillion USD)', fontsize=22)
    ax2.set_xlim(15, 220)
    ax2.set_ylim(0, 12)
    ax2.set_title('(b) Cost Composition', fontsize=22, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=14)
    ax2.grid(True, alpha=0.3, linestyle='--', axis='y')
    ax2.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig3_hybrid_allocation.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig3_hybrid_allocation.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图3: 混合方案运力分配")
    plt.close()

# =============================================================================
# 图4: 马尔可夫状态转移图
# =============================================================================
def plot_markov_model():
    """太空电梯的三状态马尔可夫模型可视化"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    
    # 左图：状态转移图
    ax = ax1
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2, 2)
    ax.set_aspect('equal')
    ax.axis('off')
    
    positions = {'O': (-1.3, 0.8), 'D': (1.3, 0.8), 'F': (0, -1)}
    state_colors = {'O': COLORS['operational'], 'D': COLORS['degraded'], 'F': COLORS['failed']}
    state_labels = {
        'O': 'Operational\n82.2%',
        'D': 'Degraded\n6.9%',
        'F': 'Failed\n10.9%'
    }
    
    # 绘制状态节点
    for state, (x, y) in positions.items():
        circle = Circle((x, y), 0.6, facecolor=state_colors[state], 
                        edgecolor='white', linewidth=4, alpha=0.9, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, state_labels[state], ha='center', va='center', 
                fontsize=16, fontweight='bold', color='white')
    
    # 转移箭头
    transitions = [
        ('O', 'D', r'$\lambda_{OD}$=0.05', 0.35),   # 增加曲率，向上弯曲
        ('O', 'F', r'$\lambda_{OF}$=0.005', -0.35), # 向左下外侧弯曲
        ('D', 'O', r'$\mu_{DO}$=0.50', 0.35),       # 改为正值：D->O向左弯曲即向下弯曲，避免重叠
        ('D', 'F', r'$\lambda_{DF}$=0.10', 0),   # 向右下外侧弯曲
        ('F', 'O', r'$\mu_{FO}$=0.10', -0.25),      # 改为负值：F->O向右弯曲即向内弯曲，形成回路
    ]
    for start, end, label, curve in transitions:
        x1, y1 = positions[start]
        x2, y2 = positions[end]
        dx, dy = x2 - x1, y2 - y1
        dist = np.sqrt(dx**2 + dy**2)
        r = 0.65
        sx, sy = x1 + r * dx / dist, y1 + r * dy / dist
        ex, ey = x2 - r * dx / dist, y2 - r * dy / dist
        
        arrow = FancyArrowPatch((sx, sy), (ex, ey),
                                connectionstyle=f"arc3,rad={curve}",
                                arrowstyle='-|>', mutation_scale=25,
                                linewidth=3, color='#333333', zorder=2)
        ax.add_patch(arrow)
        
        mid_x = (sx + ex) / 2 + curve * (ey - sy) * 0.9
        mid_y = (sy + ey) / 2 - curve * (ex - sx) * 0.9
        ax.text(mid_x, mid_y, label, fontsize=14, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                         edgecolor='gray', alpha=0.95))
    
    ax.set_title('(a) Markov State Transition', fontsize=22, fontweight='bold')
    
    # 右图：状态概率时间演化
    ax = ax2
    Q = np.array([[-0.055, 0.05, 0.005], [0.50, -0.60, 0.10], [0.10, 0, -0.10]])
    p0 = np.array([1.0, 0.0, 0.0])
    
    t_range = np.linspace(0, 50, 200)
    p_O, p_D, p_F = [], [], []
    for t in t_range:
        P_t = expm(Q * t)
        p_t = p0 @ P_t
        p_O.append(p_t[0])
        p_D.append(p_t[1])
        p_F.append(p_t[2])
    
    ax.fill_between(t_range, 0, p_O, color=COLORS['operational'], alpha=0.8, label='Operational')
    ax.fill_between(t_range, p_O, np.array(p_O)+np.array(p_D), color=COLORS['degraded'], alpha=0.8, label='Degraded')
    ax.fill_between(t_range, np.array(p_O)+np.array(p_D), 1, color=COLORS['failed'], alpha=0.8, label='Failed')
    
    ax.axhline(y=0.822, color='white', linestyle='--', linewidth=2, alpha=0.8)
    ax.axhline(y=0.822+0.069, color='white', linestyle='--', linewidth=2, alpha=0.8)
    
    ax.text(42, 0.76, '82.2%', fontsize=18, ha='center', color='white', fontweight='bold')
    ax.text(42, 0.86, '6.9%', fontsize=16, ha='center', color='white', fontweight='bold')
    ax.text(42, 0.96, '10.9%', fontsize=16, ha='center', color='white', fontweight='bold')
    
    ax.set_xlabel('Time (years)', fontsize=22)
    ax.set_ylabel('State Probability', fontsize=22)
    ax.set_xlim(0, 50)
    ax.set_ylim(0.6, 1)
    ax.set_title('(b) Probability Evolution', fontsize=22, fontweight='bold')
    ax.legend(loc='lower right', fontsize=16)
    ax.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig4_markov_model.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig4_markov_model.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图4: 马尔可夫可靠性模型")
    plt.close()

# =============================================================================
# 图5: 蒙特卡洛模拟结果
# =============================================================================
def plot_monte_carlo():
    """蒙特卡洛模拟的工期/发射次数分布"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    np.random.seed(42)
    elevator_durations = np.random.normal(242.8, 22.2, 300)
    nominal_elev = 207
    rocket_launches = np.random.normal(825700, 5000, 300)
    nominal_rock = 813300
    
    # 左图：电梯工期分布
    ax1.hist(elevator_durations, bins=25, color=COLORS['scheme1'], alpha=0.7, 
             edgecolor='white', linewidth=2, density=True)
    
    x = np.linspace(180, 310, 100)
    y = norm.pdf(x, 242.8, 22.2)
    ax1.plot(x, y, '-', color=COLORS['scheme1'], linewidth=4)
    
    ax1.axvline(x=nominal_elev, color=COLORS['neutral'], linestyle='--', linewidth=3, label=f'Nominal: {nominal_elev} yr')
    ax1.axvline(x=242.8, color=COLORS['scheme3'], linestyle='-', linewidth=3, label='Mean: 242.8 yr')
    
    ci_low, ci_high = 211.5, 294.6
    ax1.axvspan(ci_low, ci_high, alpha=0.15, color=COLORS['scheme1'])
    ax1.text(253, ax1.get_ylim()[1]*0.85, '95% CI\n[211, 295]', fontsize=16, ha='center')
    
    ax1.annotate('', xy=(242.8, ax1.get_ylim()[1]*0.5), xytext=(207, ax1.get_ylim()[1]*0.5),
                 arrowprops=dict(arrowstyle='<->', color=COLORS['scheme2'], lw=3))
    ax1.text(225, ax1.get_ylim()[1]*0.58, '+17.3%', fontsize=18, ha='center', 
             color=COLORS['scheme2'], fontweight='bold')
    
    ax1.set_xlabel('Mission Duration (years)', fontsize=22)
    ax1.set_ylabel('Probability Density', fontsize=22)
    ax1.set_title('(a) Elevator Mission Duration', fontsize=22, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=14)
    ax1.set_xlim(180, 310)
    ax1.tick_params(labelsize=18)
    
    # 右图：火箭发射次数分布
    ax2.hist(rocket_launches/1000, bins=25, color=COLORS['scheme2'], alpha=0.7,
             edgecolor='white', linewidth=2, density=True)
    
    x = np.linspace(800, 850, 100)
    y = norm.pdf(x*1000, 825700, 5000) * 1000
    ax2.plot(x, y, '-', color=COLORS['scheme2'], linewidth=4)
    
    ax2.axvline(x=nominal_rock/1000, color=COLORS['neutral'], linestyle='--', linewidth=3, label='Nominal: 813k')
    ax2.axvline(x=825.7, color=COLORS['scheme3'], linestyle='-', linewidth=3, label='Mean: 826k')
    
    ax2.annotate('', xy=(825.7, ax2.get_ylim()[1]*0.5), xytext=(813.3, ax2.get_ylim()[1]*0.5),
                 arrowprops=dict(arrowstyle='<->', color=COLORS['scheme2'], lw=3))
    ax2.text(819.5, ax2.get_ylim()[1]*0.58, '+1.5%', fontsize=18, ha='center',
             color=COLORS['scheme2'], fontweight='bold')
    
    ax2.set_xlabel('Total Launches (thousands)', fontsize=22)
    ax2.set_ylabel('Probability Density', fontsize=22)
    ax2.set_title('(b) Rocket Launch Count', fontsize=22, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=14)
    ax2.set_xlim(805, 845)
    ax2.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig5_monte_carlo.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig5_monte_carlo.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图5: 蒙特卡洛模拟")
    plt.close()

# =============================================================================
# 图6: 可靠性修正后的成本对比
# =============================================================================
def plot_reliability_impact():
    """可靠性因素对三方案成本的影响"""
    fig, ax = plt.subplots(figsize=(11, 7))
    
    schemes = ['Scheme 1\n(Elevator)', 'Scheme 2\n(Rocket)', 'Scheme 3\n(Hybrid)']
    nominal = [2.81, 8.09, 5.76]
    adjusted = [3.28, 8.22, 7.11]
    increase_pct = [16.8, 1.5, 23.4]
    
    x = np.arange(len(schemes))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, nominal, width, label='Nominal', 
                   color=COLORS['light'], edgecolor='white', linewidth=2)
    bars2 = ax.bar(x + width/2, adjusted, width, label='Adjusted', 
                   color=[COLORS['scheme1'], COLORS['scheme2'], COLORS['scheme3']], 
                   edgecolor='white', linewidth=2)
    
    for i, (n, a, pct) in enumerate(zip(nominal, adjusted, increase_pct)):
        # 对比线贴近柱状图顶部
        ax.plot([i - width/2, i + width/2], [n , a ], 
                color='gray', linestyle='-', linewidth=1)
        ax.annotate(f'+{pct}%', xy=(i, max(n, a) + 0.55), ha='center', fontsize=18,
                    color=COLORS['scheme2'], fontweight='bold')
        ax.text(i - width/2, n + 0.15, f'${n:.2f}T', ha='center', va='bottom', fontsize=14)
        ax.text(i + width/2, a + 0.15, f'${a:.2f}T', ha='center', va='bottom', fontsize=14)
    
    ax.set_ylabel('Total Cost (Trillion USD)', fontsize=22)
    ax.set_xticks(x)
    ax.set_xticklabels(schemes, fontsize=18)
    ax.set_ylim(0, 10)
    ax.set_title('Reliability Impact on Mission Cost', fontsize=24, fontweight='bold')
    ax.legend(loc='upper right', fontsize=16)
    ax.grid(True, alpha=0.3, linestyle='--', axis='y')
    ax.tick_params(labelsize=18)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig6_reliability_impact.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig6_reliability_impact.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图6: 可靠性成本影响")
    plt.close()

# =============================================================================
# 图7: 综合敏感度分析（龙卷风图）
# =============================================================================
def plot_sensitivity_tornado():
    """综合敏感度龙卷风图 (基于论文成本公式实际计算)"""
    fig, ax = plt.subplots(figsize=(12, 9))
    
    # 敏感度系数来自 sensitivity_analysis.py 的实际计算结果
    params = [
        ('Rocket reuse life $N_{life}$', -0.64, 'S2'),
        ('Rocket unit cost $C_{rocket}$', 0.64, 'S2'),
        ('OTV unit cost $C_{OTV}$', 0.42, 'S1'),
        ('OTV reuse life $N_{life}$', -0.42, 'S1'),
        ('Failure recovery $\\mu_{FO}$', 0.31, 'Q2'),
        ('Operations cost $C_{ops}$', 0.31, 'S2'),
        ('Failure rate $\\lambda_{OF}$', -0.24, 'Q2'),
        ('Elevator build cost $C_{build}$', 0.19, 'S1'),
        ('System efficiency $\\eta_{sys}$', -0.17, 'S1'),
        ('Electricity price $P_{elec}$', 0.17, 'S1'),
        ('Degraded recovery $\\mu_{DO}$', 0.15, 'Q2'),
        ('Degraded rate $\\lambda_{OD}$', -0.12, 'Q2'),
        ('Return period $T_{return}$', -0.09, 'S1'),
        ('Usage fee ratio $\\alpha$', 0.09, 'S1'),
    ]
    
    names = [p[0] for p in params]
    values = [p[1] for p in params]
    types = [p[2] for p in params]
    
    color_map = {'S1': COLORS['scheme1'], 'S2': COLORS['scheme2'], 'Q2': COLORS['scheme3']}
    colors = [color_map[t] for t in types]
    
    y_pos = np.arange(len(names))
    bars = ax.barh(y_pos, values, height=0.7, color=colors, edgecolor='white', linewidth=2)
    
    for i, (v, name) in enumerate(zip(values, names)):
        offset = 0.03 if v > 0 else -0.03
        ha = 'left' if v > 0 else 'right'
        ax.text(v + offset, i, f'{v:.2f}', va='center', ha=ha, fontsize=16, fontweight='bold')
    
    ax.axvline(x=0, color='black', linewidth=2)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=16)
    ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=22)
    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(-1.5, len(names) - 0.5)
    ax.set_title('Sensitivity Analysis', fontsize=24, fontweight='bold')
    ax.tick_params(labelsize=18)
    
    legend_elements = [
        mpatches.Patch(facecolor=COLORS['scheme1'], edgecolor='black', label='Scheme 1'),
        mpatches.Patch(facecolor=COLORS['scheme2'], edgecolor='black', label='Scheme 2'),
        mpatches.Patch(facecolor=COLORS['scheme3'], edgecolor='black', label='Reliability'),
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=16)
    
    ax.axvspan(-0.85, -0.3, alpha=0.08, color=COLORS['scheme1'])
    ax.axvspan(0.3, 0.85, alpha=0.08, color=COLORS['scheme2'])
    # Cost标签放在图中间位置
    ax.text(-0.6, len(names)/2, 'Cost ↓', fontsize=18, ha='center', va='center', 
            color=COLORS['scheme1'], fontweight='bold')
    ax.text(0.6, len(names)/2, 'Cost ↑', fontsize=18, ha='center', va='center',
            color=COLORS['scheme2'], fontweight='bold')
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig7_sensitivity_tornado.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig7_sensitivity_tornado.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图7: 敏感度龙卷风图")
    plt.close()

# =============================================================================
# 图8: 方案一成本结构分解
# =============================================================================
def plot_scheme1_breakdown():
    """方案一两阶段成本结构"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # 第一阶段
    phase1_values = [44, 39, 17]
    phase1_colors = [PALETTE['coral'], PALETTE['purple_light'], PALETTE['lavender']]
    phase1_labels = ['Infrastructure (44%)', 'Electricity (39%)', 'Usage fee (17%)']
    
    wedges1, texts1, autotexts1 = ax1.pie(phase1_values, colors=phase1_colors, 
                              labels=phase1_labels,
                              autopct='',
                              wedgeprops=dict(width=0.5, edgecolor='white', linewidth=3),
                              startangle=90,
                              textprops={'fontsize': 16})
    
    ax1.text(0, 0, 'Phase 1\n$12.74/kg', ha='center', va='center', fontsize=20, fontweight='bold')
    ax1.set_title('(a) Earth-to-Apex', fontsize=22, fontweight='bold')
    
    # 第二阶段
    phase2_values = [82, 18]
    phase2_colors = [PALETTE['coral'], PALETTE['lavender']]
    phase2_labels = ['OTV depreciation (82%)', 'Propellant (18%)']
    
    wedges2, texts2, autotexts2 = ax2.pie(phase2_values, colors=phase2_colors,
                              labels=phase2_labels,
                              autopct='',
                              wedgeprops=dict(width=0.5, edgecolor='white', linewidth=3),
                              startangle=90,
                              textprops={'fontsize': 16})
    
    ax2.text(0, 0, 'Phase 2\n$18.29/kg', ha='center', va='center', fontsize=20, fontweight='bold')
    ax2.set_title('(b) Apex-to-Moon', fontsize=22, fontweight='bold')
    
    fig.text(0.5, 0.02, 'Total: $28.14/kg  |  Mission: $2.81T  |  Duration: 207 years',
             ha='center', fontsize=18, style='italic',
             bbox=dict(boxstyle='round,pad=0.3', facecolor=PALETTE['peach_light'], alpha=0.5))
    
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(f'{output_dir}/fig8_scheme1_breakdown.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig8_scheme1_breakdown.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图8: 方案一成本分解")
    plt.close()

# =============================================================================
# 运行所有
# =============================================================================
if __name__ == '__main__':
    plot_launch_sites()
    plot_cost_duration_pareto()
    plot_hybrid_allocation()
    plot_markov_model()
    plot_monte_carlo()
    plot_reliability_impact()
    plot_sensitivity_tornado()
    plot_scheme1_breakdown()
    
    print("="*60)
    print(f"所有图表已保存至: {output_dir}/")
    print("配色方案: 粉紫色系")
    print(f"  Scheme 1: {COLORS['scheme1']}")
    print(f"  Scheme 2: {COLORS['scheme2']}")
    print(f"  Scheme 3: {COLORS['scheme3']}")
    print("="*60)
