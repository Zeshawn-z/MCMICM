import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima import auto_arima
from scipy.fft import rfft, rfftfreq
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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'long_cycle_results')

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

def analyze_and_fit_cycles(series, lake_name):
    print(f"\nAnalyzing Long-term Cycles for {lake_name}...")
    
    # Detrend marginally for FFT (subtract mean)
    # FFT works best on stationary signals, just centering here
    y = series.values
    y_centered = y - np.mean(y)
    n = len(y)
    
    # 1. FFT 频谱分析 (找到 hidden cycles)
    yf = rfft(y_centered)
    xf = rfftfreq(n, 1/12) # Sampling rate = 1/month -> Frequency unit is 1/year
    
    # Power Spectrum
    power = np.abs(yf)
    

    # Ignore the DC component (0 frequency) and very high freq (noise)
    mask = (xf > 0.02) & (xf < 0.5) 
    xf_filtered = xf[mask]
    power_filtered = power[mask]
    
    top_indices = np.argsort(power_filtered)[-3:][::-1]
    top_freqs = xf_filtered[top_indices]
    top_periods = 1 / top_freqs

    # 2. Construct Fourier Terms
    df = pd.DataFrame({'y': series})
    df['t'] = np.arange(len(df))
    
    # 强制分离：先用线性回归（Linear Regression）提取长周期，再用 SARIMA 处理残差
    # 这样可以保证长周期的影响被强制保留，而不是在 ARIMA 步骤中被忽略
    from sklearn.linear_model import LinearRegression
    
    periods_to_fit = [p for p in top_periods if p > 1.5]
    fourier_cols = []
    
    for i, period_years in enumerate(periods_to_fit):
        period_months = period_years * 12
        omega = 2 * np.pi / period_months
        df[f'sin_{i}'] = np.sin(omega * df['t'])
        df[f'cos_{i}'] = np.cos(omega * df['t'])
        fourier_cols.extend([f'sin_{i}', f'cos_{i}'])
        
    split_date = pd.Timestamp('2017-01-01')
    train = df[df.index < split_date]
    test = df[df.index >= split_date]
    
    # Step A: Fit Long Cycles (Baseline) with Linear Regression
    lr = LinearRegression()
    lr.fit(train[fourier_cols], train['y'])
    
    # Predict cyclic baseline
    train_cycle = lr.predict(train[fourier_cols])
    test_cycle = lr.predict(test[fourier_cols])
    
    # Step B: Fit Residuls with SARIMA
    train_resid = train['y'] - train_cycle
    
    print(f"  Long Cycle Amplitude (Max-Min): {train_cycle.max() - train_cycle.min():.2f}")
    print(f"  Fitting SARIMA to residual noise...")
    
    model = auto_arima(train_resid, seasonal=True, m=12,
                       start_p=0, start_q=0, max_p=2, max_q=2, d=None, D=1,
                       error_action='ignore', suppress_warnings=True,
                       stepwise=True)
                       
    forecast_resid = model.predict(n_periods=len(test))
    
    # Combine
    final_forecast = test_cycle + forecast_resid
    
    # Visualization
    plt.figure(figsize=(14, 8))
    
    # Plot 1: The extracted Long Cycle
    plt.subplot(2, 1, 1)
    # Full history cycle
    full_cycle = lr.predict(df[fourier_cols])
    plt.plot(df.index, df['y'], color='lightgray', label='Original Data')
    plt.plot(df.index, full_cycle, color='blue', linewidth=2, label='Extracted Long-Term Cycle (Baseline)')
    plt.title(f'Detected Long Cycles ({", ".join([f"{p:.1f}y" for p in periods_to_fit])}) - {lake_name}')
    plt.legend()

    # Plot 2: Final Forecast
    plt.subplot(2, 1, 2)
    start_plot = train.index[-120]
    plt.plot(train.index[train.index >= start_plot], train.loc[train.index >= start_plot, 'y'], label='Historical', color='gray')
    plt.plot(test.index, test['y'], label='Actual', color='green')
    plt.plot(test.index, final_forecast, label='Final Forecast (Cycle + SARIMA)', color='red', linestyle='--', linewidth=2)
    plt.title(f'Final Composition Forecast - {lake_name}')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_LongCycle_Forced.png"))
    plt.close()
    print(f"  Saved result {lake_name}_LongCycle_Forced.png")
    
    return # End function early to replace old logic completely
    
    # Plot Forecast
    plt.subplot(2, 2, (3, 4)) # Bottom full width
    plot_start = train.index[-180] # Last 15 years
    plt.plot(train.index[train.index >= plot_start], train.loc[train.index >= plot_start, 'y'], label='Historical', color='gray', alpha=0.5)
    plt.plot(test.index, y_test, label='Actual Data', color='green', linewidth=1.5)
    plt.plot(test.index, forecast, label='Fourier-ARIMAX Forecast', color='red', linestyle='--', linewidth=2)
    
    plt.title(f'NBS Forecast with Long-term Cycles ({", ".join([f"{p:.1f}y" for p in top_periods])}) - {lake_name}')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_LongCycle_ARIMAX.png"))
    plt.close()
    print(f"  Saved result to {lake_name}_LongCycle_ARIMAX.png")

def main():
    print("--- LONG-TERM CYCLE (FOURIER + ARIMAX) ANALYSIS ---")
    print("Goal: Identify multi-year cycles (e.g., 10-year) to predict recurrent extremes.")
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            analyze_and_fit_cycles(nbs, lake_name)

if __name__ == "__main__":
    main()
