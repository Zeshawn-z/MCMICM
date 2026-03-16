import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima import auto_arima
from scipy.fft import rfft, rfftfreq
from sklearn.linear_model import LinearRegression
import calendar
import warnings

# 忽略警告
warnings.filterwarnings("ignore")
try:
    plt.rcParams['font.sans-serif'] = ['SimHei'] 
    plt.rcParams['axes.unicode_minus'] = False 
except:
    pass

# 配置路径
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'processed_data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'final_optimized_results')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

LAKE_AREAS = {
    'Superior': {'code': 'sup', 'area_km2': 82100},
    'Michigan': {'code': 'mic', 'area_km2': 57800},
    'Huron':    {'code': 'hur', 'area_km2': 59600},
    'Erie':     {'code': 'eri', 'area_km2': 25700},
    'Ontario':  {'code': 'ont', 'area_km2': 18960}
}
MONTH_MAP = {'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}

def load_data(file_path):
    try:
        df = pd.read_csv(file_path)
    except:
        return None
    df_melted = df.melt(id_vars=['Year'], var_name='Month', value_name='Value')
    df_melted['MonthNum'] = df_melted['Month'].map(MONTH_MAP)
    df_melted['Date'] = pd.to_datetime(df_melted['Year'].astype(str) + '-' + df_melted['MonthNum'].astype(str) + '-01')
    df_melted['Value'] = pd.to_numeric(df_melted['Value'], errors='coerce')
    df_melted.dropna(subset=['Value'], inplace=True)
    return df_melted.sort_values('Date').set_index('Date')['Value']

def get_days_in_month(row_idx):
    return calendar.monthrange(row_idx.year, row_idx.month)[1]

def calculate_nbs(lake_name, info):
    code = info['code']
    area_km2 = info['area_km2']
    area_m2 = area_km2 * 1e6
    p_path = os.path.join(DATA_DIR, f'prc_{code}_lake.csv')
    e_path = os.path.join(DATA_DIR, f'evaporation_{code}.csv')
    r_path = os.path.join(DATA_DIR, f'runoff_{code}_arm.csv')
    
    P = load_data(p_path)
    E = load_data(e_path)
    R = load_data(r_path)
    
    if P is None or E is None or R is None: return None
    
    common = P.index.intersection(E.index).intersection(R.index)
    P, E, R = P.loc[common], E.loc[common], R.loc[common]
    
    secs = pd.Series(common, index=common).apply(lambda x: get_days_in_month(x)*86400)
    R_mm = (R * secs * 1000) / area_m2
    return P + R_mm - E

def analyze_and_simulate_optimized(series, lake_name):
    print(f"\nAnalyzing Optimized Model for {lake_name}...")
    
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 50: return

    # --- Step 1: Enhanced Fourier Baseline (Long Cycles + Annual Cycle) ---
    # We explicitly model the 1-year cycle in the Regression to ensure "Intra-year trend" is captured deterministically
    y = train.values
    y_centered = y - np.mean(y)
    n = len(y)
    yf = rfft(y_centered)
    xf = rfftfreq(n, 1/12)
    
    # Filter for long periods (>10 years)
    mask_long = (xf > 0.0) & (xf < 0.1) 
    xf_filtered = xf[mask_long]
    power_filtered = np.abs(yf)[mask_long]
    
    top_indices = np.argsort(power_filtered)[-3:][::-1]
    top_freqs = xf_filtered[top_indices]
    periods = 1 / top_freqs
    periods = list(periods)
    
    # CRITICAL ADDITION: Force fit the 1-year cycle (Seasonality) and 0.5-year (Semiannual)
    # This ensures the "Shape" is robustly captured by Sine/Cosine
    periods.append(1.0) 
    periods.append(0.5)
    
    df_full = pd.DataFrame({'y': series})
    df_full['t'] = np.arange(len(df_full))
    
    fourier_cols = []
    for i, p in enumerate(periods):
        omega = 2 * np.pi / (p * 12)
        df_full[f'sin_{i}'] = np.sin(omega * df_full['t'])
        df_full[f'cos_{i}'] = np.cos(omega * df_full['t'])
        fourier_cols.extend([f'sin_{i}', f'cos_{i}'])
        
    lr = LinearRegression()
    train_mask = df_full.index < split_date
    lr.fit(df_full.loc[train_mask, fourier_cols], df_full.loc[train_mask, 'y'])
    df_full['Baseline'] = lr.predict(df_full[fourier_cols])
    
    # --- Step 2: Residuals & Volatility ---
    df_full['Residual'] = df_full['y'] - df_full['Baseline']
    residuals_train = df_full.loc[train_mask, 'Residual']
    
    # Rolling Volatility (12-month)
    rolling_vol = residuals_train.rolling(window=12, center=True).std()
    rolling_vol = rolling_vol.bfill().ffill()  # Updated fillna usage

    
    # --- Step 3: Climate-Adjusted Volatility Trend ---
    vol_X = np.arange(len(rolling_vol)).reshape(-1, 1)
    
    # Weighted regression for volatility (Trust recent years more)
    weights = np.linspace(0.1, 1.0, len(rolling_vol))
    vol_lr = LinearRegression()
    vol_lr.fit(vol_X, rolling_vol, sample_weight=weights)
    
    n_periods = len(test)
    if n_periods == 0: n_periods = 120
    
    future_steps = np.arange(len(rolling_vol), len(rolling_vol) + n_periods).reshape(-1, 1)
    pred_vol_trend = vol_lr.predict(future_steps)

    # Force Increasing Volatility (Climate Assumption)
    current_vol = rolling_vol.iloc[-1]
    last_val = pred_vol_trend[-1]
    if last_val < current_vol:
        print("  [Climate Adjustment] Enforcing volatility growth.")
        growth_rate = 1.0005 ** np.arange(1, n_periods + 1) 
        base_vol = max(current_vol, rolling_vol.mean())
        pred_vol_trend = base_vol * growth_rate

    # --- Step 4: SARIMA on Residuals (Structure correction) ---
    print("  Fitting SARIMA to modify residuals...")
    # Since we removed 1-year cycle in Baseline, we use seasonal=False or weak seasonality
    # But residuals might still have stochastic seasonality. Let's keep seasonal=True but simple
    sarima_model = auto_arima(residuals_train, seasonal=True, m=12,
                              start_p=1, start_q=1, max_p=2, max_q=2, D=0, 
                              suppress_warnings=True, error_action='ignore')
    
    sarima_pred = sarima_model.predict(n_periods=n_periods)
    
    # --- Step 5: Construct Final Simulation ---
    # Baseline (Long + Annual) + SARIMA (Structure) + Volatility Noise
    
    future_baseline = df_full.loc[df_full.index >= split_date, 'Baseline']
    # Handle extension if needed
    if len(future_baseline) < n_periods:
        future_t = np.arange(len(df_full), len(df_full) + (n_periods - len(future_baseline)))
        future_feats = pd.DataFrame(index=range(len(future_t)))
        for i, p in enumerate(periods):
            omega = 2 * np.pi / (p * 12)
            future_feats[f'sin_{i}'] = np.sin(omega * future_t)
            future_feats[f'cos_{i}'] = np.cos(omega * future_t)
        
        extended_baseline = lr.predict(future_feats)
        mask_existing = df_full.index >= split_date
        future_baseline_vals = np.concatenate([df_full.loc[mask_existing, 'Baseline'].values, extended_baseline])
    else:
        future_baseline_vals = future_baseline.values[:n_periods]
    
    # Mean Forecast
    final_mean_pred = future_baseline_vals + sarima_pred.values
    
    # Simulation (The "Realistic" path)
    np.random.seed(2025) # Fixed seed for stable demo
    # We simulate multiple paths and pick the one that looks "most realistic" (e.g. median variance) or just one realization
    random_noise = np.random.normal(0, 1, size=n_periods)
    simulated_fluctuation = random_noise * pred_vol_trend
    
    final_simulation = final_mean_pred + simulated_fluctuation

    # --- Metrics ---
    # Calculate simple accuracy on Test if available
    mae = np.mean(np.abs(final_simulation - test.values)) if len(test) > 0 else 0
    print(f"  Simulation MAE: {mae:.2f} (Note: Simulation is for envelope/style, not exact point match)")

    # --- Visualization ---
    pred_index = test.index if len(test) == n_periods else pd.date_range(start=split_date, periods=n_periods, freq='MS')
    
    plt.figure(figsize=(14, 7))
    plot_start = train.index[-120]
    
    # Plot History
    plt.plot(train.index[train.index >= plot_start], train.loc[train.index >= plot_start], label='History', color='gray', alpha=0.5)
    
    # Plot Actual
    if len(test) > 0:
        plt.plot(test.index, test, label='Actual Data', color='green', linewidth=2)
    
    # Plot Baseline Components
    # plt.plot(pred_index, future_baseline_vals, label='Deterministic Baseline (Trends)', color='blue', linestyle=':', alpha=0.5)
    
    # Plot Final Simulation
    plt.plot(pred_index, final_simulation, label='Optimized Forecast (Trend + Season + Volatility)', color='red', linewidth=1.5)
    
    # Plot Envelope
    plt.fill_between(pred_index, 
                     final_mean_pred - 1.96*pred_vol_trend, 
                     final_mean_pred + 1.96*pred_vol_trend, 
                     color='red', alpha=0.1, label='95% Extreme Confidence Interval')
    
    plt.title(f'{lake_name} - Optimized Fourier-SARIMA-Volatility Model')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Optimized.png"))
    plt.close()
    print(f"  Saved {lake_name}_Optimized.png")

def main():
    print("--- OPTIMIZED MODEL (Restoring Fourier+SARIMA with Fixes) ---")
    print("Improvements:")
    print("1. Included 1-Year & 0.5-Year cycles in Baseline for accurate Intra-year shape.")
    print("2. Kept Climate-Adjusted Volatility scaling for Realistic Extremes.")
    print("3. Combined into Robust simulation.")
    
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            analyze_and_simulate_optimized(nbs, lake_name)

if __name__ == "__main__":
    main()
