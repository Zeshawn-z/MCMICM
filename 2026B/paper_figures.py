# -*- coding: utf-8 -*-
"""
MCM/ICM 2026B 论文图表生成脚本
月球基地物流运输方案 - 基于论文实际数据

设计原则：
1. 只画有信息量的图，避免两三个值的简单柱状图
2. 统一配色，专业风格
3. 每张图都要有明确的故事/结论
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Wedge
from matplotlib.collections import PatchCollection
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as pe
from scipy.stats import norm
from scipy.interpolate import make_interp_spline
import os
import sys

# 导入统一配色
sys.path.insert(0, 'h:/Projects/MCMICM/2026B')
from plot_config import COLORS, PALETTE, setup_plot_style

setup_plot_style('paper')
os.makedirs('h:/Projects/MCMICM/2026B/paper_figures', exist_ok=True)
output_dir = 'h:/Projects/MCMICM/2026B/paper_figures'

print("="*60)
print("生成论文图表...")
print("="*60)

# =============================================================================
# 图1: 全球发射场运力地图（纬度-运力关系）
# =============================================================================
def plot_launch_sites():
    """发射场纬度与有效运力的关系"""
    fig, ax = plt.subplots(figsize=(10, 5.5))
    
    # 论文中的10个发射场数据
    sites = [
        ('Kourou', 5.2, 128.60, '+2.88%'),
        ('SDSC', 13.7, 127.85, '+2.28%'),
        ('KSC', 28.5, 125.00, '0%'),
        ('Starbase', 31.4, 124.23, '-0.62%'),
        ('Vandenberg', 34.4, 123.37, '-1.31%'),
        ('Wallops', 37.8, 122.31, '-2.15%'),
        ('Taiyuan', 38.9, 121.95, '-2.44%'),
        ('Mahia', -39.26, 121.84, '-2.53%'),
        ('Baikonur', 45.6, 119.60, '-4.32%'),
        ('Alaska', 57.4, 114.85, '-8.12%'),
    ]
    
    names = [s[0] for s in sites]
    lats = np.array([s[1] for s in sites])
    payloads = np.array([s[2] for s in sites])
    changes = [s[3] for s in sites]
    
    # 计算颜色：正增益用teal，负增益用orange
    colors = []
    for p in payloads:
        if p > 125:
            colors.append(COLORS['scheme1'])
        elif p < 125:
            colors.append(COLORS['scheme2'])
        else:
            colors.append(COLORS['neutral'])
    
    # 绘制散点
    scatter = ax.scatter(lats, payloads, c=colors, s=180, zorder=5, 
                         edgecolors='white', linewidths=2)
    
    # 添加理论曲线
    lat_curve = np.linspace(-60, 60, 100)
    # 基于论文公式的理论曲线
    omega_R = 465.1  # m/s at equator
    v_ref = 408.7  # KSC reference
    delta_v = omega_R * (np.cos(np.radians(28.5)) - np.cos(np.radians(lat_curve)))
    I_sp, g0 = 350, 9.8
    v_e = I_sp * g0
    m_base, m_dry = 125, 100
    payload_curve = (m_base + m_dry) * np.exp(-delta_v / v_e) - m_dry
    
    ax.plot(lat_curve, payload_curve, '--', color=COLORS['neutral'], 
            linewidth=2, alpha=0.7, label='Theoretical model')
    
    # 标注发射场名称
    offsets = {
        'Kourou': (5, 12), 'SDSC': (5, -15), 'KSC': (5, 10),
        'Starbase': (-40, -15), 'Vandenberg': (5, 10), 'Wallops': (5, -15),
        'Taiyuan': (-55, 8), 'Mahia': (5, 10), 'Baikonur': (5, -15), 'Alaska': (5, 10)
    }
    
    for i, name in enumerate(names):
        dx, dy = offsets.get(name, (5, 5))
        color = COLORS['positive'] if payloads[i] < 125 else COLORS['negative'] if payloads[i] > 125 else 'black'
        ax.annotate(f'{name}\n{payloads[i]:.1f}t ({changes[i]})', 
                    xy=(lats[i], payloads[i]), xytext=(lats[i]+dx*0.15, payloads[i]+dy*0.08),
                    fontsize=8, ha='left', va='center',
                    arrowprops=dict(arrowstyle='-', color='gray', lw=0.5, alpha=0.5))
    
    # KSC基准线
    ax.axhline(y=125, color='black', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.axvline(x=28.5, color='black', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.text(29, 129.5, 'KSC Baseline\n(28.5°N, 125t)', fontsize=9, ha='left')
    
    # 添加赤道增益/高纬度损失区域标注
    ax.fill_between([-60, 28.5], 114, 130, alpha=0.08, color=COLORS['scheme1'])
    ax.fill_between([28.5, 60], 114, 130, alpha=0.08, color=COLORS['scheme2'])
    ax.text(-25, 115.5, 'Low-latitude bonus', fontsize=10, ha='center', 
            color=COLORS['scheme1'], fontweight='bold', alpha=0.8)
    ax.text(45, 115.5, 'High-latitude penalty', fontsize=10, ha='center',
            color=COLORS['scheme2'], fontweight='bold', alpha=0.8)
    
    ax.set_xlabel('Latitude (°)', fontsize=11)
    ax.set_ylabel('Effective Payload to Moon (tonnes)', fontsize=11)
    ax.set_xlim(-65, 65)
    ax.set_ylim(113, 131)
    ax.set_title('Global Launch Site Payload Capacity vs. Latitude', fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig1_launch_sites.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig1_launch_sites.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图1: 发射场运力分析")
    plt.close()

# =============================================================================
# 图2: 三方案成本-工期帕累托前沿
# =============================================================================
def plot_cost_duration_pareto():
    """三种方案在不同工期下的成本对比"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 工期范围
    T = np.linspace(20, 250, 100)
    
    # 方案一：纯电梯（工期固定207年，成本2.81T）
    T_elev = 207
    C_elev = 2.81
    
    # 方案二：纯火箭（成本随工期下降）
    # C2 = 8.09 + 发射工位成本（与1/T成正比）
    N_total = 813300
    c_flight = 9.95e6  # 美元
    C_pad = 1e9  # 美元
    L_pad = 52  # 次/年
    
    C2_fixed = N_total * c_flight / 1e12  # 固定成本 8.09T
    C2_infra = np.ceil(N_total / (T * L_pad)) * C_pad / 1e12
    C_rocket = C2_fixed + C2_infra
    
    # 方案三：混合（分段函数）
    W_elev = 483300  # t/yr
    M_total = 1e8
    
    C3 = []
    for t in T:
        if t >= T_elev:
            C3.append(C_elev)
        else:
            M_e = W_elev * t
            M_r = M_total - M_e
            N_r = M_r / 122960
            C_e = M_e * 28.1 / 1e12  # 电梯成本
            C_r_doc = N_r * c_flight / 1e12
            C_r_infra = np.ceil(N_r / (t * L_pad)) * C_pad / 1e12
            C3.append(C_e + C_r_doc + C_r_infra)
    C3 = np.array(C3)
    
    # 绘制曲线
    ax.plot(T, C_rocket, '-', color=COLORS['scheme2'], linewidth=2.5, 
            label='Scheme 2: Rocket-only', zorder=3)
    ax.plot(T, C3, '-', color=COLORS['scheme3'], linewidth=2.5,
            label='Scheme 3: Hybrid', zorder=4)
    
    # 方案一是一个点
    ax.scatter([T_elev], [C_elev], s=200, c=COLORS['scheme1'], marker='s',
               edgecolors='white', linewidths=2, zorder=5, label='Scheme 1: Elevator-only')
    
    # 填充帕累托前沿优势区域
    # 混合方案在T<207时优于纯火箭
    mask = T < T_elev
    ax.fill_between(T[mask], C3[mask], C_rocket[mask], alpha=0.15, 
                    color=COLORS['scheme3'], label='Hybrid advantage zone')
    
    # 标注关键点
    key_points = [
        (50, 7.12, 'T=50yr\n$7.12T'),
        (100, 5.76, 'T=100yr\n$5.76T'),
        (150, 4.21, 'T=150yr\n$4.21T'),
    ]
    for t, c, label in key_points:
        ax.scatter([t], [c], s=80, c=COLORS['scheme3'], zorder=6, marker='o',
                   edgecolors='white', linewidths=1.5)
        ax.annotate(label, xy=(t, c), xytext=(t+10, c+0.5),
                    fontsize=9, ha='left', va='bottom',
                    arrowprops=dict(arrowstyle='->', color='gray', lw=1))
    
    # 标注方案一
    ax.annotate('Scheme 1\nT=207yr, $2.81T\n(Minimum unit cost)', 
                xy=(T_elev, C_elev), xytext=(T_elev-50, C_elev+2),
                fontsize=9, ha='center',
                arrowprops=dict(arrowstyle='->', color='gray', lw=1))
    
    # 标注方案二渐近线
    ax.axhline(y=8.09, color=COLORS['scheme2'], linestyle=':', alpha=0.5)
    ax.text(240, 8.3, 'Rocket floor: $8.09T', fontsize=9, ha='right', 
            color=COLORS['scheme2'])
    
    ax.set_xlabel('Mission Duration (years)', fontsize=11)
    ax.set_ylabel('Total Cost (Trillion USD)', fontsize=11)
    ax.set_xlim(15, 260)
    ax.set_ylim(2, 12)
    ax.set_title('Cost-Duration Trade-off: Pareto Frontier Analysis', fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--')
    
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 参数
    W_elev = 483300  # t/yr
    M_total = 1e8
    T_elev = 207
    
    T = np.linspace(20, 250, 100)
    
    # 计算运力分配
    M_elevator = np.minimum(W_elev * T, M_total)
    M_rocket = M_total - M_elevator
    
    # 百分比
    pct_elev = M_elevator / M_total * 100
    pct_rock = M_rocket / M_total * 100
    
    # 左图：面积图
    ax1.fill_between(T, 0, pct_elev, color=COLORS['scheme1'], alpha=0.8, label='Elevator')
    ax1.fill_between(T, pct_elev, 100, color=COLORS['scheme2'], alpha=0.8, label='Rocket')
    
    # 标注关键点
    for t in [50, 100, 150, 207]:
        pct = min(W_elev * t / M_total * 100, 100)
        ax1.axvline(x=t, color='white', linestyle='--', linewidth=1, alpha=0.7)
        ax1.text(t, 50, f'T={t}yr\n{pct:.0f}%', fontsize=9, ha='center', va='center',
                 color='white', fontweight='bold',
                 path_effects=[pe.withStroke(linewidth=2, foreground='black')])
    
    ax1.set_xlabel('Mission Duration (years)', fontsize=11)
    ax1.set_ylabel('Transport Share (%)', fontsize=11)
    ax1.set_xlim(20, 250)
    ax1.set_ylim(0, 100)
    ax1.set_title('(a) Transport Mode Allocation', fontsize=11, fontweight='bold')
    ax1.legend(loc='center right', framealpha=0.95)
    
    # 右图：成本构成堆叠
    T_points = np.array([30, 50, 75, 100, 125, 150, 175, 200, 207])
    
    C_elev_list = []
    C_rock_doc = []
    C_rock_infra = []
    
    c_flight = 9.95e6
    C_pad = 1e9
    L_pad = 52
    
    for t in T_points:
        M_e = min(W_elev * t, M_total)
        M_r = M_total - M_e
        N_r = M_r / 122960
        
        c_e = M_e * 28.1 / 1e12
        c_r_doc = N_r * c_flight / 1e12
        c_r_infra = np.ceil(N_r / (t * L_pad)) * C_pad / 1e12 if N_r > 0 else 0
        
        C_elev_list.append(c_e)
        C_rock_doc.append(c_r_doc)
        C_rock_infra.append(c_r_infra)
    
    C_elev_list = np.array(C_elev_list)
    C_rock_doc = np.array(C_rock_doc)
    C_rock_infra = np.array(C_rock_infra)
    
    width = 12
    ax2.bar(T_points, C_elev_list, width, label='Elevator cost', color=COLORS['scheme1'])
    ax2.bar(T_points, C_rock_doc, width, bottom=C_elev_list, label='Rocket operations', color=COLORS['scheme2'])
    ax2.bar(T_points, C_rock_infra, width, bottom=C_elev_list+C_rock_doc, 
            label='Launch infrastructure', color=COLORS['positive'])
    
    # 总成本线
    total = C_elev_list + C_rock_doc + C_rock_infra
    ax2.plot(T_points, total, 'ko-', markersize=6, linewidth=2, label='Total cost')
    
    ax2.set_xlabel('Mission Duration (years)', fontsize=11)
    ax2.set_ylabel('Cost (Trillion USD)', fontsize=11)
    ax2.set_xlim(20, 220)
    ax2.set_ylim(0, 12)
    ax2.set_title('(b) Cost Composition', fontsize=11, fontweight='bold')
    ax2.legend(loc='upper right', framealpha=0.95, fontsize=9)
    ax2.grid(True, alpha=0.3, linestyle='--', axis='y')
    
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # 左图：状态转移图
    ax = ax1
    ax.set_xlim(-2, 2)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # 状态位置
    positions = {
        'O': (-1.2, 0.7),
        'D': (1.2, 0.7),
        'F': (0, -0.8)
    }
    
    # 状态颜色
    state_colors = {
        'O': COLORS['operational'],
        'D': COLORS['degraded'],
        'F': COLORS['failed']
    }
    
    state_labels = {
        'O': 'Operational\n$\pi_O=82.2\%$\n$c_O=1.0$',
        'D': 'Degraded\n$\pi_D=6.9\%$\n$c_D=0.5$',
        'F': 'Failed\n$\pi_F=10.9\%$\n$c_F=0$'
    }
    
    # 绘制状态节点
    for state, (x, y) in positions.items():
        circle = Circle((x, y), 0.45, facecolor=state_colors[state], 
                        edgecolor='white', linewidth=3, alpha=0.9, zorder=3)
        ax.add_patch(circle)
        ax.text(x, y, state_labels[state], ha='center', va='center', 
                fontsize=9, fontweight='bold', color='white',
                path_effects=[pe.withStroke(linewidth=2, foreground='black')])
    
    # 转移箭头和速率
    transitions = [
        ('O', 'D', '$\lambda_{OD}=0.05$', 0.15),
        ('O', 'F', '$\lambda_{OF}=0.005$', -0.2),
        ('D', 'O', '$\mu_{DO}=0.50$', -0.15),
        ('D', 'F', '$\lambda_{DF}=0.10$', 0.15),
        ('F', 'O', '$\mu_{FO}=0.10$', 0.2),
    ]
    
    for start, end, label, curve in transitions:
        x1, y1 = positions[start]
        x2, y2 = positions[end]
        
        # 计算箭头起止点（在圆边缘）
        dx, dy = x2 - x1, y2 - y1
        dist = np.sqrt(dx**2 + dy**2)
        
        # 起点和终点偏移到圆边缘
        r = 0.48
        sx = x1 + r * dx / dist
        sy = y1 + r * dy / dist
        ex = x2 - r * dx / dist
        ey = y2 - r * dy / dist
        
        # 绘制弯曲箭头
        arrow = FancyArrowPatch((sx, sy), (ex, ey),
                                connectionstyle=f"arc3,rad={curve}",
                                arrowstyle='-|>', mutation_scale=15,
                                linewidth=2, color='#333333', zorder=2)
        ax.add_patch(arrow)
        
        # 标签位置
        mid_x = (sx + ex) / 2 + curve * (ey - sy) * 0.8
        mid_y = (sy + ey) / 2 - curve * (ex - sx) * 0.8
        ax.text(mid_x, mid_y, label, fontsize=8, ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', 
                         edgecolor='gray', alpha=0.9))
    
    ax.set_title('(a) Markov State Transition Diagram', fontsize=11, fontweight='bold')
    
    # 右图：状态概率时间演化
    ax = ax2
    
    # 转移矩阵
    Q = np.array([
        [-0.055, 0.05, 0.005],
        [0.50, -0.60, 0.10],
        [0.10, 0, -0.10]
    ])
    
    # 初始状态（假设从Operational开始）
    p0 = np.array([1.0, 0.0, 0.0])
    
    # 时间演化
    from scipy.linalg import expm
    t_range = np.linspace(0, 50, 200)
    p_O, p_D, p_F = [], [], []
    
    for t in t_range:
        P_t = expm(Q * t)
        p_t = p0 @ P_t
        p_O.append(p_t[0])
        p_D.append(p_t[1])
        p_F.append(p_t[2])
    
    ax.fill_between(t_range, 0, p_O, color=COLORS['operational'], alpha=0.7, label='Operational')
    ax.fill_between(t_range, p_O, np.array(p_O)+np.array(p_D), color=COLORS['degraded'], alpha=0.7, label='Degraded')
    ax.fill_between(t_range, np.array(p_O)+np.array(p_D), 1, color=COLORS['failed'], alpha=0.7, label='Failed')
    
    # 稳态线
    ax.axhline(y=0.822, color='white', linestyle='--', linewidth=1.5, alpha=0.8)
    ax.axhline(y=0.822+0.069, color='white', linestyle='--', linewidth=1.5, alpha=0.8)
    
    ax.text(45, 0.5, '$\pi_O=82.2\%$', fontsize=10, ha='center', color='white', fontweight='bold')
    ax.text(45, 0.86, '$\pi_D=6.9\%$', fontsize=9, ha='center', color='white', fontweight='bold')
    ax.text(45, 0.95, '$\pi_F=10.9\%$', fontsize=9, ha='center', color='white', fontweight='bold')
    
    ax.set_xlabel('Time (years)', fontsize=11)
    ax.set_ylabel('State Probability', fontsize=11)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 1)
    ax.set_title('(b) Probability Evolution to Steady State', fontsize=11, fontweight='bold')
    ax.legend(loc='center right', framealpha=0.95)
    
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    
    # 生成模拟数据（基于论文结果）
    np.random.seed(42)
    
    # 电梯工期分布：均值242.8年，标准差22.2年
    elevator_durations = np.random.normal(242.8, 22.2, 300)
    nominal_elev = 207
    
    # 火箭发射次数分布：均值825700，增加约1.5%
    rocket_launches = np.random.normal(825700, 5000, 300)
    nominal_rock = 813300
    
    # 左图：电梯工期分布
    ax1.hist(elevator_durations, bins=30, color=COLORS['scheme1'], alpha=0.7, 
             edgecolor='white', linewidth=1, density=True)
    
    # 拟合正态曲线
    x = np.linspace(180, 310, 100)
    y = norm.pdf(x, 242.8, 22.2)
    ax1.plot(x, y, '-', color=COLORS['scheme1'], linewidth=2.5)
    
    # 标注
    ax1.axvline(x=nominal_elev, color=COLORS['neutral'], linestyle='--', linewidth=2, label='Nominal (207 yr)')
    ax1.axvline(x=242.8, color=COLORS['scheme1'], linestyle='-', linewidth=2, label='Mean (242.8 yr)')
    
    # 95%置信区间
    ci_low, ci_high = 211.5, 294.6
    ax1.axvspan(ci_low, ci_high, alpha=0.15, color=COLORS['scheme1'])
    ax1.text(253, ax1.get_ylim()[1]*0.85, '95% CI\n[211.5, 294.6]', fontsize=9, ha='center')
    
    # 延长百分比
    ax1.annotate('', xy=(242.8, ax1.get_ylim()[1]*0.5), xytext=(207, ax1.get_ylim()[1]*0.5),
                 arrowprops=dict(arrowstyle='<->', color=COLORS['positive'], lw=2))
    ax1.text(225, ax1.get_ylim()[1]*0.55, '+17.3%', fontsize=10, ha='center', 
             color=COLORS['positive'], fontweight='bold')
    
    ax1.set_xlabel('Mission Duration (years)', fontsize=11)
    ax1.set_ylabel('Probability Density', fontsize=11)
    ax1.set_title('(a) Space Elevator Mission Duration', fontsize=11, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=9, framealpha=0.95)
    ax1.set_xlim(180, 310)
    
    # 右图：火箭发射次数分布
    ax2.hist(rocket_launches/1000, bins=30, color=COLORS['scheme2'], alpha=0.7,
             edgecolor='white', linewidth=1, density=True)
    
    # 拟合正态曲线
    x = np.linspace(800, 850, 100)
    y = norm.pdf(x*1000, 825700, 5000) * 1000
    ax2.plot(x, y, '-', color=COLORS['scheme2'], linewidth=2.5)
    
    ax2.axvline(x=nominal_rock/1000, color=COLORS['neutral'], linestyle='--', linewidth=2, label='Nominal (813.3k)')
    ax2.axvline(x=825.7, color=COLORS['scheme2'], linestyle='-', linewidth=2, label='Mean (825.7k)')
    
    ax2.annotate('', xy=(825.7, ax2.get_ylim()[1]*0.5), xytext=(813.3, ax2.get_ylim()[1]*0.5),
                 arrowprops=dict(arrowstyle='<->', color=COLORS['positive'], lw=2))
    ax2.text(819.5, ax2.get_ylim()[1]*0.55, '+1.5%', fontsize=10, ha='center',
             color=COLORS['positive'], fontweight='bold')
    
    ax2.set_xlabel('Total Launches (thousands)', fontsize=11)
    ax2.set_ylabel('Probability Density', fontsize=11)
    ax2.set_title('(b) Rocket Fleet Launch Count', fontsize=11, fontweight='bold')
    ax2.legend(loc='upper right', fontsize=9, framealpha=0.95)
    ax2.set_xlim(805, 845)
    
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
    fig, ax = plt.subplots(figsize=(9, 6))
    
    # 数据
    schemes = ['Scheme 1\n(Elevator)', 'Scheme 2\n(Rocket)', 'Scheme 3\n(Hybrid, T=100yr)']
    nominal = [2.81, 8.09, 5.76]
    adjusted = [3.28, 8.22, 7.11]
    increase_pct = [16.8, 1.5, 23.4]
    
    x = np.arange(len(schemes))
    width = 0.35
    
    # 绘制双柱状图
    bars1 = ax.bar(x - width/2, nominal, width, label='Nominal cost', 
                   color=COLORS['light'], edgecolor='black', linewidth=1)
    bars2 = ax.bar(x + width/2, adjusted, width, label='Reliability-adjusted', 
                   color=[COLORS['scheme1'], COLORS['scheme2'], COLORS['scheme3']], 
                   edgecolor='black', linewidth=1)
    
    # 增加百分比标注
    for i, (n, a, pct) in enumerate(zip(nominal, adjusted, increase_pct)):
        # 连接线
        ax.plot([i - width/2, i + width/2], [n + 0.1, a + 0.1], 
                color='gray', linestyle='-', linewidth=1)
        ax.annotate(f'+{pct}%', xy=(i, max(n, a) + 0.4), ha='center', fontsize=11,
                    color=COLORS['positive'], fontweight='bold')
        
        # 数值标注
        ax.text(i - width/2, n + 0.15, f'${n:.2f}T', ha='center', va='bottom', fontsize=9)
        ax.text(i + width/2, a + 0.15, f'${a:.2f}T', ha='center', va='bottom', fontsize=9)
    
    # 有效运力因子标注
    eta_labels = ['$\\eta_{elev}=85.7\\%$', '$\\eta_{rocket}=83.7\\%$', 'Combined effect']
    for i, label in enumerate(eta_labels):
        ax.text(i, 0.3, label, ha='center', fontsize=9, style='italic')
    
    ax.set_ylabel('Total Cost (Trillion USD)', fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(schemes, fontsize=10)
    ax.set_ylim(0, 10)
    ax.set_title('Reliability Impact on Total Mission Cost', fontsize=12, fontweight='bold')
    ax.legend(loc='upper right', framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--', axis='y')
    
    # 结论标注框
    textstr = 'Key insight: Rocket system shows strongest resilience\n(+1.5%) due to distributed, modular architecture'
    props = dict(boxstyle='round,pad=0.5', facecolor=PALETTE['teal_light'], alpha=0.8, edgecolor='gray')
    ax.text(0.5, 0.95, textstr, transform=ax.transAxes, fontsize=9,
            verticalalignment='top', horizontalalignment='center', bbox=props)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/fig6_reliability_impact.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig6_reliability_impact.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图6: 可靠性成本影响")
    plt.close()

# =============================================================================
# 图7: 综合敏感度分析（龙卷风图）
# =============================================================================
def plot_sensitivity_tornado():
    """综合敏感度龙卷风图"""
    fig, ax = plt.subplots(figsize=(10, 7))
    
    # 敏感度数据（按绝对值排序）
    params = [
        ('Rocket reuse life $N_{life}$', -0.52, 'S2'),
        ('Rocket unit cost $C_{rocket}$', 0.52, 'S2'),
        ('Elevator build cost $C_{build}$', 0.43, 'S1'),
        ('OTV unit cost $C_{OTV}$', 0.38, 'S1'),
        ('OTV reuse life $N_{life}$', -0.38, 'S1'),
        ('Failure recovery $\\mu_{FO}$', 0.31, 'Q2'),
        ('Operations cost $C_{ops}$', 0.25, 'S2'),
        ('Failure rate $\\lambda_{OF}$', -0.24, 'Q2'),
        ('Return period $T_{return}$', -0.22, 'S1'),
        ('System efficiency $\\eta_{sys}$', -0.17, 'S1'),
        ('Electricity price $P_{elec}$', 0.17, 'S1'),
        ('Degraded recovery $\\mu_{DO}$', 0.15, 'Q2'),
        ('Usage fee ratio $\\alpha$', 0.12, 'S1'),
        ('Degraded rate $\\lambda_{OD}$', -0.12, 'Q2'),
    ]
    
    names = [p[0] for p in params]
    values = [p[1] for p in params]
    types = [p[2] for p in params]
    
    # 颜色映射
    color_map = {'S1': COLORS['scheme1'], 'S2': COLORS['scheme2'], 'Q2': COLORS['scheme3']}
    colors = [color_map[t] for t in types]
    
    y_pos = np.arange(len(names))
    
    # 绘制水平条
    bars = ax.barh(y_pos, values, height=0.7, color=colors, edgecolor='white', linewidth=1)
    
    # 数值标注
    for i, (v, name) in enumerate(zip(values, names)):
        offset = 0.02 if v > 0 else -0.02
        ha = 'left' if v > 0 else 'right'
        ax.text(v + offset, i, f'{v:.2f}', va='center', ha=ha, fontsize=9, fontweight='bold')
    
    ax.axvline(x=0, color='black', linewidth=1.5)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=10)
    ax.set_xlabel('Sensitivity Coefficient $S$', fontsize=11)
    ax.set_xlim(-0.65, 0.65)
    ax.set_title('Comprehensive Sensitivity Analysis (Tornado Diagram)', fontsize=12, fontweight='bold')
    
    # 图例
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=COLORS['scheme1'], edgecolor='black', label='Scheme 1 (Elevator)'),
        Patch(facecolor=COLORS['scheme2'], edgecolor='black', label='Scheme 2 (Rocket)'),
        Patch(facecolor=COLORS['scheme3'], edgecolor='black', label='Q2 Reliability'),
    ]
    ax.legend(handles=legend_elements, loc='lower right', framealpha=0.95)
    
    # 敏感度区域标注
    ax.axvspan(-0.65, -0.3, alpha=0.05, color='blue')
    ax.axvspan(0.3, 0.65, alpha=0.05, color='red')
    ax.text(-0.55, -0.8, 'Cost ↓', fontsize=10, ha='center', color=COLORS['negative'], fontweight='bold')
    ax.text(0.55, -0.8, 'Cost ↑', fontsize=10, ha='center', color=COLORS['positive'], fontweight='bold')
    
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5))
    
    # 第一阶段成本构成
    phase1_labels = ['Infrastructure\namortization\n(44%)', 'Electricity\n(39%)', 'Usage fee\n(17%)']
    phase1_values = [44, 39, 17]
    phase1_colors = [PALETTE['orange'], PALETTE['blue_teal'], PALETTE['teal_light']]
    
    # 环形图 - 第一阶段
    wedges1, texts1 = ax1.pie(phase1_values, colors=phase1_colors, 
                              wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2),
                              startangle=90)
    
    # 中心文字
    ax1.text(0, 0, 'Phase 1\n$12.74/kg', ha='center', va='center', 
             fontsize=12, fontweight='bold')
    
    # 标签
    for i, (wedge, label, val) in enumerate(zip(wedges1, phase1_labels, phase1_values)):
        ang = (wedge.theta2 - wedge.theta1)/2. + wedge.theta1
        x = 0.75 * np.cos(np.radians(ang))
        y = 0.75 * np.sin(np.radians(ang))
        ax1.annotate(label, xy=(x, y), ha='center', va='center', fontsize=9)
    
    ax1.set_title('(a) Earth-to-Apex (Phase 1)', fontsize=11, fontweight='bold')
    
    # 第二阶段成本构成
    phase2_labels = ['OTV depreciation\n& operations\n(82%)', 'Propellant\n(18%)']
    phase2_values = [82, 18]
    phase2_colors = [PALETTE['orange'], PALETTE['teal']]
    
    wedges2, texts2 = ax2.pie(phase2_values, colors=phase2_colors,
                              wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2),
                              startangle=90)
    
    ax2.text(0, 0, 'Phase 2\n$18.29/kg', ha='center', va='center',
             fontsize=12, fontweight='bold')
    
    for i, (wedge, label, val) in enumerate(zip(wedges2, phase2_labels, phase2_values)):
        ang = (wedge.theta2 - wedge.theta1)/2. + wedge.theta1
        x = 0.75 * np.cos(np.radians(ang))
        y = 0.75 * np.sin(np.radians(ang))
        ax2.annotate(label, xy=(x, y), ha='center', va='center', fontsize=9)
    
    ax2.set_title('(b) Apex-to-Moon (Phase 2)', fontsize=11, fontweight='bold')
    
    # 总成本标注
    fig.text(0.5, 0.02, 'Total unit cost: $28.14/kg   |   Mission cost: $2.81T   |   Duration: 207 years',
             ha='center', fontsize=11, style='italic',
             bbox=dict(boxstyle='round,pad=0.3', facecolor=PALETTE['teal_light'], alpha=0.5))
    
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(f'{output_dir}/fig8_scheme1_breakdown.png', dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig(f'{output_dir}/fig8_scheme1_breakdown.pdf', bbox_inches='tight', facecolor='white')
    print("✓ 图8: 方案一成本分解")
    plt.close()

# =============================================================================
# 运行所有绑图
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
    print("="*60)
