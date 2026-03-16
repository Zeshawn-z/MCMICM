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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hybrid_results')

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

def fit_hybrid_model(series, lake_name):
    print(f"\nProcessing {lake_name} with Hybrid Model (Baseline + Dynamic Amplitude)...")
    
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 50: return

    # --- Step 1: Extract Long-Term Baseline (Linear Regression on Fourier Terms) ---
    # Find cycles
    y = train.values
    y_centered = y - np.mean(y)
    n = len(y)
    yf = rfft(y_centered)
    xf = rfftfreq(n, 1/12)
    power = np.abs(yf)
    mask = (xf > 0.033) & (xf < 0.5) 
    xf_filtered = xf[mask]
    power_filtered = power[mask]
    top_indices = np.argsort(power_filtered)[-3:][::-1]
    top_freqs = xf_filtered[top_indices]
    top_periods = 1 / top_freqs

    periods_to_fit = [p for p in top_periods if p > 2.0]
    
    # Construct Fourier features on FULL dataset to easy predict
    df_full = pd.DataFrame({'y': series})
    df_full['t'] = np.arange(len(df_full))
    
    fourier_cols = []
    if periods_to_fit:
        for i, period_years in enumerate(periods_to_fit):
            period_months = period_years * 12
            omega = 2 * np.pi / period_months
            df_full[f'sin_{i}'] = np.sin(omega * df_full['t'])
            df_full[f'cos_{i}'] = np.cos(omega * df_full['t'])
            fourier_cols.extend([f'sin_{i}', f'cos_{i}'])
            
        lr = LinearRegression()
        # Train ONLY on training set
        train_mask = df_full.index < split_date
        lr.fit(df_full.loc[train_mask, fourier_cols], df_full.loc[train_mask, 'y'])
        
        # Predict baseline for everyone
        df_full['Baseline'] = lr.predict(df_full[fourier_cols])
    else:
        df_full['Baseline'] = train.mean() 

    # --- Step 2: Calculate Residuals & Annual Volatility ---
    # Residual = Actual - Baseline
    df_full['Residual'] = df_full['y'] - df_full['Baseline']
    
    # We only look at TRAIN residuals to learn the "Standard Shape" and "Volatility Pattern"
    train_df = df_full[df_full.index < split_date].copy()
    train_df['Year'] = train_df.index.year
    train_df['Month'] = train_df.index.month
    
    # Calculate Annual Std (Volatility)
    annual_vol = train_df.groupby('Year')['Residual'].std()
    
    # Normalize Residuals using their yearly volatility to get "Pure Shape"
    # Z = Residual / Annual_Std
    train_df = train_df.merge(annual_vol.rename('AnnStd'), on='Year')
    train_df['Z_score'] = train_df['Residual'] / train_df['AnnStd']
    
    # Average Z-score per month -> "Standard Seasonal Shape"
    seasonal_shape = train_df.groupby('Month')['Z_score'].mean()
    
    # --- Step 3: Forecast Volatility (The "Scale") ---
    # We model the Annual Volatility time series
    print("  Modeling Annual Volatility (The Scaling Factor)...")
    vol_model = auto_arima(annual_vol, seasonal=False, suppress_warnings=True)
    
    test_years = sorted(list(set(test.index.year))) if len(test) > 0 else range(2017, 2026)
    n_test_years = len(test_years)
    pred_vols = vol_model.predict(n_periods=n_test_years)
    
    # --- Step 4: Construct Hybrid Forecast ---
    forecast_list = []
    
    for i, year in enumerate(test_years):
        # 1. Get Baseline for this year (already computed in df_full['Baseline'])
        # We need to extract the relevant months
        mask_year = (df_full.index.year == year)
        baseline_vals = df_full.loc[mask_year, 'Baseline']
        
        # 2. Get Predicted Volatility for this year
        vol = pred_vols.iloc[i] if hasattr(pred_vols, 'iloc') else pred_vols[i]
        
        # 3. Apply Volatility to Standard Shape
        # We iterate through months present in this year
        for date, baseline in baseline_vals.items():
            month = date.month
            shape = seasonal_shape.loc[month]
            
            # THE CORE FORMULA:
            # Result = Baseline(Long Cycle) + [ Volatility(Predicted) * Shape(Standard) ]
            predicted_value = baseline + (vol * shape)
            
            forecast_list.append({'Date': date, 'Forecast': predicted_value, 'Base': baseline, 'Vol': vol})
            
    forecast_df = pd.DataFrame(forecast_list).set_index('Date')
    
    # --- Visualization ---
    plt.figure(figsize=(14, 8))
    
    # Subplot 1: Volatility Model (Verify "Scale" prediction)
    plt.subplot(2, 1, 1)
    plt.plot(annual_vol.index, annual_vol, marker='o', label='Historical Volatility', color='blue')
    plt.plot(test_years, pred_vols, marker='x', label='Predicted Volatility', color='red', linestyle='--')
    plt.title(f'Annual Volatility Model - {lake_name} (Predicting the "Size" of extremes)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Subplot 2: Final Forecast
    plt.subplot(2, 1, 2)
    # Plot recent history
    plot_start = train.index[-120]
    plt.plot(train.index[train.index >= plot_start], train.loc[train.index >= plot_start], label='Historical', color='gray', alpha=0.5)
    
    if len(test) > 0:
        plt.plot(test.index, test, label='Actual Data', color='green', linewidth=1.5)
    
    # Plot Baseline
    # plt.plot(forecast_df.index, forecast_df['Base'], label='Long Cycle Baseline', color='blue', linestyle=':', alpha=0.6)
    
    # Plot Final Hybrid Forecast
    plt.plot(forecast_df.index, forecast_df['Forecast'], label='Hybrid Forecast (Baseline + Scaled Seasonality)', 
             color='red', linewidth=2.5, linestyle='--')
    
    plt.title(f'Hybrid Extreme Forecast - {lake_name}')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Hybrid.png"))
    plt.close()
    print(f"  Saved {lake_name}_Hybrid.png")

def main():
    print("--- HYBRID EXTREME FORECASTING ---")
    print("Strategy: 1. Forced Long-Cycle Baseline")
    print("          2. Multiplicative Volatility Scaling (for extreme peaks)")
    
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            fit_hybrid_model(nbs, lake_name)

if __name__ == "__main__":
    main()
