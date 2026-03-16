# MCM/ICM 工作区

English version: [README.en.md](README.en.md)

本仓库包含多个 MCM/ICM 题目的建模、分析与可视化代码。

## 仓库结构

- 2024D/: 五大湖水位与水文建模流程
- dataset/: 输入 CSV 数据（湖泊、河流、降水、蒸发、径流）
- processed_data/: 清洗后的中间数据
- *_analysis.py: 各类模型脚本（SARIMA、UCM、分位数、混合模型等）
- *_results/: 图表、摘要和模型输出结果
- 2026B/: 用水规划、可靠性分析、成本建模与论文图表
- q1_visualization.py、q2.py、question2_reliability_analysis.py: 核心问题脚本
- s1_cost.py、s2_cost.py、s3_cost.py: 各方案成本分析
- paper_figures.py、paper_figures_v2.py: 论文风格图表生成
- *_results/: 各模块结果输出目录
- 2026D/: D 题预留工作目录

## 环境配置

建议 Python 版本：3.10+

1. 创建并激活虚拟环境。
2. 安装依赖：

```bash
pip install -U pip
pip install numpy pandas matplotlib scipy scikit-learn statsmodels pmdarima seaborn openpyxl
```

如果脚本提示缺少包，可执行：

```bash
pip install <包名>
```

## 快速开始

在仓库根目录执行：

```bash
python 2024D/preprocess_data.py
python 2024D/sarima_analysis.py
python 2024D/result_verify.py
python 2026B/q1_visualization.py
python 2026B/question2_reliability_analysis.py
python 2026B/optimize_scheme3.py
```

大多数脚本会将输出写入对应的 *_results/ 目录。

## 数据与输出约定

- 原始输入数据放在各题目目录（例如 2024D/dataset/）。
- 生成结果放在对应结果目录（例如 2024D/sarima_results/）。
- 不要提交本地虚拟环境和 Python 缓存文件。

## 说明

- 部分脚本依赖相对路径，建议从仓库根目录运行。
- 部分脚本以绘图为主，可能需要 GUI 图形后端。
- 若本机缺少字体，可在 2026B/plot_config.py 中调整字体设置。

## 建议流程

1. 先做数据预处理。
2. 按模块逐个运行分析脚本。
3. 使用结果验证脚本检查输出。
4. 生成最终报告图表。
