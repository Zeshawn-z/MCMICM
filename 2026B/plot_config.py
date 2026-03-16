# -*- coding: utf-8 -*-
"""
统一绘图配置文件
MCM/ICM 2026B - 月球基地建设物流方案

所有脚本应导入此文件以保持配色和样式一致
使用方法: from plot_config import COLORS, setup_plot_style
"""

import matplotlib.pyplot as plt
from matplotlib import rcParams

# ============================================================================
# 主题色板 (可在此处统一更换)
# ============================================================================
PALETTE = {
    # 粉紫色系主题
    'purple_light':  '#B6B3D6',  # 淡紫色
    'lavender':      '#CFCCE3',  # 薰衣草紫
    'gray_purple':   '#D5D3DE',  # 灰紫色
    'warm_gray':     '#D5D1D1',  # 暖灰色
    'peach_light':   '#F6DFD6',  # 浅桃色
    'coral_light':   '#F8B2A2',  # 浅珊瑚色
    'coral':         '#F1837A',  # 珊瑚色
    'rose':          '#E9687A',  # 玫瑰红
}

# ============================================================================
# 语义化配色映射 (基于主题色板)
# ============================================================================
COLORS = {
    # 三种方案配色 - 粉紫色系
    'scheme1':      PALETTE['purple_light'], # 太空电梯 - 淡紫色
    'scheme2':      PALETTE['coral'],        # 火箭运输 - 珊瑚色
    'scheme3':      PALETTE['rose'],         # 混合方案 - 玫瑰红
    'elevator':     PALETTE['purple_light'], # 同 scheme1
    'rocket':       PALETTE['coral'],        # 同 scheme2
    'hybrid':       PALETTE['rose'],         # 同 scheme3
    
    # 敏感度分析配色
    'positive':     PALETTE['coral'],        # 正敏感度/成本增加
    'negative':     PALETTE['purple_light'], # 负敏感度/成本降低
    
    # 可靠性状态配色
    'operational':  PALETTE['lavender'],     # 正常运行
    'degraded':     PALETTE['coral_light'],  # 降级运行
    'failed':       PALETTE['rose'],         # 故障停机
    
    # 辅助色
    'primary':      PALETTE['purple_light'], # 主色
    'secondary':    PALETTE['coral'],        # 次要色
    'tertiary':     PALETTE['rose'],         # 第三色
    'accent':       PALETTE['lavender'],     # 强调色
    'neutral':      PALETTE['warm_gray'],    # 中性色
    'light':        PALETTE['peach_light'],  # 浅色背景
    
    # 特殊用途
    'infra':        PALETTE['coral_light'],  # 基础设施
    'total':        PALETTE['rose'],         # 总计
    'nominal':      PALETTE['purple_light'], # 名义值
    'dark':         '#4A4063',               # 深色（用于阴影）- 深紫
}

# ============================================================================
# 绘图样式配置
# ============================================================================
def setup_plot_style(context='paper'):
    """
    设置统一的绘图样式
    
    Parameters:
    -----------
    context : str
        'paper' - 用于论文，较小字体
        'poster' - 用于海报，较大字体
        'presentation' - 用于演示文稿
    """
    
    # 基础字体大小 - 论文用大字体
    base_sizes = {
        'paper': {'font': 20, 'label': 22, 'title': 24, 'tick': 18, 'legend': 18},
        'poster': {'font': 28, 'label': 32, 'title': 36, 'tick': 24, 'legend': 24},
        'presentation': {'font': 24, 'label': 28, 'title': 32, 'tick': 22, 'legend': 22},
    }
    
    sizes = base_sizes.get(context, base_sizes['paper'])
    
    plt.style.use('seaborn-v0_8-whitegrid')
    
    rcParams.update({
        # 字体设置
        'font.family': 'serif',
        'font.serif': ['Times New Roman', 'DejaVu Serif'],
        'mathtext.fontset': 'stix',
        'axes.unicode_minus': False,
        
        # 字体大小
        'font.size': sizes['font'],
        'axes.labelsize': sizes['label'],
        'axes.titlesize': sizes['title'],
        'xtick.labelsize': sizes['tick'],
        'ytick.labelsize': sizes['tick'],
        'legend.fontsize': sizes['legend'],
        
        # 图形质量
        'figure.dpi': 150,
        'savefig.dpi': 300,
        
        # 线条和边框
        'axes.linewidth': 0.8,
        'grid.linewidth': 0.5,
        'lines.linewidth': 1.8,
        'grid.alpha': 0.3,
        
        # 图例
        'legend.framealpha': 0.95,
        'legend.edgecolor': '0.8',
    })

def get_scheme_colors():
    """返回三种方案的配色列表"""
    return [COLORS['scheme1'], COLORS['scheme2'], COLORS['scheme3']]

def get_gradient(n=5):
    """返回n个渐变色（从蓝青到橙色）"""
    from matplotlib.colors import LinearSegmentedColormap
    import numpy as np
    
    colors = [PALETTE['blue_teal'], PALETTE['teal'], PALETTE['beige'], 
              PALETTE['orange_light'], PALETTE['orange_dark']]
    cmap = LinearSegmentedColormap.from_list('custom', colors, N=n)
    return [cmap(i/(n-1)) for i in range(n)]

# ============================================================================
# 便捷函数
# ============================================================================
def color_by_sign(values):
    """根据值的正负返回颜色列表"""
    return [COLORS['positive'] if v > 0 else COLORS['negative'] for v in values]

def add_scheme_legend(ax, schemes=[1, 2, 3], loc='best'):
    """添加方案图例"""
    from matplotlib.patches import Patch
    labels = {1: 'Scheme 1 (Elevator)', 2: 'Scheme 2 (Rocket)', 3: 'Scheme 3 (Hybrid)'}
    colors_map = {1: COLORS['scheme1'], 2: COLORS['scheme2'], 3: COLORS['scheme3']}
    
    elements = [Patch(facecolor=colors_map[s], edgecolor='black', label=labels[s]) 
                for s in schemes]
    ax.legend(handles=elements, loc=loc, framealpha=0.95)

# ============================================================================
# 初始化：导入时自动设置基础样式
# ============================================================================
if __name__ != '__main__':
    # 被导入时自动设置基础样式
    setup_plot_style('paper')
