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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'volatility_analysis')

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

def analyze_and_simulate_volatility(series, lake_name):
    print(f"\nAnalyzing Volatility for {lake_name}...")
    
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 50: return

    # --- Step 1: Fourier Baseline (The Deterministic "Mean") ---
    # Determine dominant long cycles
    y = train.values
    y_centered = y - np.mean(y)
    n = len(y)
    yf = rfft(y_centered)
    xf = rfftfreq(n, 1/12)
    
    # Filter for long periods (>10 years only) 
    # We purposefully exclude 2-10 year cycles (ENSO, NAO, etc.) from the Deterministic Baseline
    # so they contribute to the "Volatility/Risk" component instead of being smoothed out.
    mask = (xf > 0.0) & (xf < 0.5)
    xf_filtered = xf[mask]
    power_filtered = np.abs(yf)[mask]
    
    # Pick top frequency
    top_indices = np.argsort(power_filtered)[-3:][::-1]
    top_freqs = xf_filtered[top_indices]
    periods = 1 / top_freqs
    periods = periods[periods > 10.0] # Only keep > 10 years (The truly slow/geological cycles)
    
    df_full = pd.DataFrame({'y': series})
    df_full['t'] = np.arange(len(df_full))
    
    fourier_cols = []
    for i, p in enumerate(periods):
        omega = 2 * np.pi / (p * 12)
        df_full[f'sin_{i}'] = np.sin(omega * df_full['t'])
        df_full[f'cos_{i}'] = np.cos(omega * df_full['t'])
        fourier_cols.extend([f'sin_{i}', f'cos_{i}'])
        
    # Fit Linear Regression for Baseline
    lr = LinearRegression()
    train_mask = df_full.index < split_date
    lr.fit(df_full.loc[train_mask, fourier_cols], df_full.loc[train_mask, 'y'])
    df_full['Baseline'] = lr.predict(df_full[fourier_cols])
    
    # --- Step 2: Get Residuals ---
    df_full['Residual'] = df_full['y'] - df_full['Baseline']
    residuals_train = df_full.loc[train_mask, 'Residual']
    
    # --- Step 3: Fit SARIMA on Residuals (The Stochastic Structure) ---
    print("  Fitting SARIMA on Residuals...")
    # Using small orders for speed, focusing on seasonality
    sarima_model = auto_arima(residuals_train, seasonal=True, m=12, 
                              start_p=1, start_q=1, max_p=2, max_q=2,
                              suppress_warnings=True, error_action='ignore')
    
    # Predict Mean Residuals for Test Set
    n_periods = len(test)
    if n_periods == 0: n_periods = 120 # Predict 10 years if no test data
    
    sarima_pred, sarima_conf = sarima_model.predict(n_periods=n_periods, return_conf_int=True)
    
    # --- Step 4: ANALYZE THE VOLATILITY (The Variance) ---
    # We look at the squared errors of the SARIMA model on the training set
    # Or simply the rolling std of the residuals if we assume SARIMA captured the correlation
    
    # Let's compute Rolling Standard Deviation of the Residuals
    # This represents "How much the weather fluctuates around the seasonal norm"
    rolling_vol = residuals_train.rolling(window=12).std()
    rolling_vol = rolling_vol.dropna()
    
    # Is Volatility itself predictable? 
    # Let's fit a simple model to the Volatility
    # (e.g., does volatility increase over time?)
    vol_X = np.arange(len(rolling_vol)).reshape(-1, 1)
    
    # Weight recent data more heavily for trend (Climate Change Focus)
    weights = np.linspace(0.1, 1.0, len(rolling_vol))
    vol_lr = LinearRegression()
    vol_lr.fit(vol_X, rolling_vol, sample_weight=weights)
    
    # Predict future volatility Trend
    future_steps = np.arange(len(rolling_vol), len(rolling_vol) + n_periods).reshape(-1, 1)
    pred_vol_trend = vol_lr.predict(future_steps)

    # CLIMATE CHECK: If trend is decreasing, force it to be at least flat or slightly increasing (0.5% per year)
    # Rationale: In a warming climate, volatility is expected to increase, not decrease.
    current_vol = rolling_vol.iloc[-1]
    last_val = pred_vol_trend[-1]
    if last_val < current_vol:
        print("  [Climate Adjustment] Detected decreasing historical volatility. Enforcing floor/increase due to climate risk.")
        # Force a shallow increase (e.g. 0.5% growth per year)
        growth_rate = 1.0005 ** np.arange(1, n_periods + 1) # ~6% increase over 10 years
        base_vol = max(current_vol, rolling_vol.mean())
        pred_vol_trend = base_vol * growth_rate

    # Average Volatility (Baseline noise)
    avg_vol = rolling_vol.mean()
    print(f"  Average Volatility (StdDev): {avg_vol:.2f} mm")
    
    # --- Step 5: GENERATE REALISTIC SIMULATION ---
    # Realism comes from RANDOM sampling from the noise distribution, scaled by our Volatility analysis
    
    # deterministic part
    future_baseline = df_full.loc[df_full.index >= split_date, 'Baseline']
    if len(future_baseline) < n_periods: # Extend baseline if needed
        # (This handles the case where we predict beyond dataset)
        future_t = np.arange(len(df_full), len(df_full) + (n_periods - len(future_baseline)))
        future_feats = pd.DataFrame(index=range(len(future_t)))
        for i, p in enumerate(periods):
            omega = 2 * np.pi / (p * 12)
            future_feats[f'sin_{i}'] = np.sin(omega * future_t)
            future_feats[f'cos_{i}'] = np.cos(omega * future_t)
        
        extended_baseline = lr.predict(future_feats)
        future_baseline_vals = np.concatenate([future_baseline.values, extended_baseline])
    else:
        future_baseline_vals = future_baseline.values[:n_periods]
    
    # Combine
    final_mean_pred = future_baseline_vals + sarima_pred.values
    
    # Generate 1 Simulation Path (A "Possible Future")
    # Noise = RandomNormal * Predicted_Volatility_Trend
    np.random.seed(42) # For reproducibility in this demo
    random_noise = np.random.normal(0, 1, size=n_periods)
    
    # Use the predicted volatility trend (or just average if trend is weak)
    # We use the trend to capture "Climate Change" effects if volatility is increasing
    simulated_fluctuation = random_noise * pred_vol_trend
    
    final_simulation = final_mean_pred + simulated_fluctuation
    
    # Create DataFrame for plotting
    pred_index = test.index if len(test) == n_periods else pd.date_range(start=split_date, periods=n_periods, freq='MS')
    
    # --- Visualization ---
    fig, axes = plt.subplots(3, 1, figsize=(12, 12))
    
    # Plot 1: Volatility Analysis
    axes[0].plot(rolling_vol.index, rolling_vol, color='orange', label='Historical 12-m Rolling Volatility')
    # Plot linear trend of volatility
    axes[0].plot(rolling_vol.index, vol_lr.predict(vol_X), color='red', linestyle='--', label='Volatility Trend')
    axes[0].set_title(f'{lake_name} - Volatility Analysis (Is weather getting more extreme?)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Plot 2: Volatility Spectrum (Is Volatility Cyclic?)
    # FFT on Volatility
    vol_vals = rolling_vol.values
    vf = rfft(vol_vals - np.mean(vol_vals))
    xf_vol = rfftfreq(len(vol_vals), 1/12)
    axes[1].plot(1/xf_vol[1:], np.abs(vf)[1:])
    axes[1].set_title('Spectrum of Volatility (Does "Chaos" return in cycles?)')
    axes[1].set_xlabel('Period (Years)')
    axes[1].set_xlim(0, 20)
    axes[1].grid(True, alpha=0.3)
    
    # Plot 3: The "Realistic" Forecast vs "Mean" Forecast
    plot_start = train.index[-120]
    axes[2].plot(train.index[train.index >= plot_start], train.loc[train.index >= plot_start], label='History', color='gray')
    if len(test) > 0:
        axes[2].plot(test.index, test, label='Actual Data', color='green', linewidth=2)
        
    axes[2].plot(pred_index, final_mean_pred, label='Mean Prediction (Smooth)', color='blue', linestyle='--')
    axes[2].plot(pred_index, final_simulation, label='Simulated Reality (With Volatility)', color='red', alpha=0.8)
    
    axes[2].set_title(f'{lake_name} - Realistic Simulation vs Standard Forecast')
    axes[2].legend()
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Volatility_Sim.png"))
    plt.close()
    print(f"  Saved {lake_name}_Volatility_Sim.png")

def main():
    print("--- VOLATILITY ANALYSIS & SIMULATION ---")
    print("Step 1: Extract Fourier Baseline")
    print("Step 2: Fit SARIMA on Residuals")
    print("Step 3: Analyze Volatility (Rolling Std) of Residuals")
    print("Step 4: Generate 'Simulation' using Forecast + Volatility-Weighted Noise")
    
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            analyze_and_simulate_volatility(nbs, lake_name)

if __name__ == "__main__":
    main()
