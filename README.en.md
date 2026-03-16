# MCM/ICM Workspace (English)

This repository contains modeling, analysis, and visualization code for multiple MCM/ICM tasks.

## Repository Layout

- 2024D/: Great Lakes water-level and hydrology modeling workflow
- dataset/: input CSV data (lakes, rivers, precipitation, evaporation, runoff)
- processed_data/: cleaned and transformed intermediate data
- *_analysis.py: model-specific scripts (SARIMA, UCM, quantile, hybrid, etc.)
- *_results/: generated figures, summaries, and model outputs
- 2026B/: water planning, reliability analysis, cost modeling, and paper figures
- q1_visualization.py, q2.py, question2_reliability_analysis.py: core question workflows
- s1_cost.py, s2_cost.py, s3_cost.py: scheme-level cost analyses
- paper_figures.py, paper_figures_v2.py: publication-style figure generation
- *_results/: generated results by module
- 2026D/: reserved workspace for problem D tasks

## Environment Setup

Recommended Python version: 3.10+

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -U pip
pip install numpy pandas matplotlib scipy scikit-learn statsmodels pmdarima seaborn openpyxl
```

If a script reports a missing package, install it with:

```bash
pip install <package-name>
```

## Quick Start

Run from repository root:

```bash
python 2024D/preprocess_data.py
python 2024D/sarima_analysis.py
python 2024D/result_verify.py
python 2026B/q1_visualization.py
python 2026B/question2_reliability_analysis.py
python 2026B/optimize_scheme3.py
```

Most scripts write outputs into the corresponding *_results/ directory.

## Data and Output Conventions

- Keep raw input data in each task folder (for example, 2024D/dataset/).
- Keep generated outputs in matching result folders (for example, 2024D/sarima_results/).
- Do not commit local virtual environments and Python cache files.

## Notes

- Some scripts depend on relative paths; run them from repository root unless noted otherwise.
- A few scripts are plotting-focused and may require a GUI backend, depending on your environment.
- If fonts are missing on your machine, update plotting font settings in 2026B/plot_config.py.

## Suggested Workflow

1. Preprocess data.
2. Run one analysis module at a time.
3. Verify outputs with result verification scripts.
4. Generate final figures for reports.

## License

No license file is currently provided in this repository.
If you plan to publish this code, add an explicit license.
