import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from pmdarima import auto_arima
from scipy.fft import rfft, rfftfreq
from sklearn.linear_model import LinearRegression, HuberRegressor
from sklearn.preprocessing import PolynomialFeatures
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
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'modulated_results')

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

def analyze_modulated_seasonality(series, lake_name):
    print(f"\nProcessing {lake_name} with Modulated Seasonality Model...")
    
    split_date = pd.Timestamp('2017-01-01')
    train = series[series.index < split_date]
    test = series[series.index >= split_date]
    
    if len(train) < 50: return

    # --- Step 1: Extract Long-Term Trend (Fourier > 8 years) ---
    y = train.values
    y_centered = y - np.mean(y)
    n = len(y)
    yf = rfft(y_centered)
    xf = rfftfreq(n, 1/12)
    
    mask = (xf > 0.0) & (xf < 0.125) # Frequency < 0.125 (Period > 8 years)
    xf_filtered = xf[mask]
    power_filtered = np.abs(yf)[mask]
    
    top_indices = np.argsort(power_filtered)[-5:][::-1]
    top_freqs = xf_filtered[top_indices]
    periods = 1 / top_freqs
    
    # Build Fourier Features for Regression
    df_full = pd.DataFrame({'y': series})
    df_full['t'] = np.arange(len(df_full))
    
    fourier_cols = []
    for i, p in enumerate(periods):
        omega = 2 * np.pi / (p * 12)
        df_full[f'sin_{i}'] = np.sin(omega * df_full['t'])
        df_full[f'cos_{i}'] = np.cos(omega * df_full['t'])
        fourier_cols.extend([f'sin_{i}', f'cos_{i}'])
        
    lr_trend = LinearRegression()
    train_mask = df_full.index < split_date
    lr_trend.fit(df_full.loc[train_mask, fourier_cols], df_full.loc[train_mask, 'y'])
    df_full['Trend'] = lr_trend.predict(df_full[fourier_cols])
    
    # Residuals after removing long trend
    df_full['Residual'] = df_full['y'] - df_full['Trend']
    
    # --- Step 2: Analyze Seasonal Amplitude (Modulation) ---
    # We calculate the yearly Envelope (Standard Deviation of Residuals per year)
    df_full['Year'] = df_full.index.year
    df_full['Month'] = df_full.index.month
    
    annual_stats = df_full[df_full.index < split_date].groupby('Year')['Residual'].agg(['std', 'mean'])
    annual_stats.columns = ['Amplitude', 'Mean_Resid']
    
    # Strategy: Predict the Amplitude
    # Hypothesis: Amplitude might depend on the Trend Level (Higher Water -> More Volatile?)
    # or Amplitude has its own cycle.
    
    # Let's try to regress Amplitude against the Year Mean Trend
    trend_annual = df_full[df_full.index < split_date].groupby('Year')['Trend'].mean()
    
    analysis_df = pd.DataFrame({
        'Amplitude': annual_stats['Amplitude'], 
        'Trend_Level': trend_annual
    }).dropna()
    
    # Check correlation
    corr = analysis_df.corr().iloc[0, 1]
    print(f"  Correlation between Long-Cycle Trend and Seasonal Amplitude: {corr:.2f}")
    
    # Fit a model to predict Amplitude
    # Model: Amplitude ~ Trend_Level + Quadratic(Trend) + Trend_Cycle(Fourier)
    # We use a robust regressor to ignore outliers
    
    amp_X = analysis_df[['Trend_Level']]
    amp_y = analysis_df['Amplitude']
    
    # We use polynomial features to capture non-linear relationships (e.g. extremums are volatile)
    poly = PolynomialFeatures(degree=2)
    amp_X_poly = poly.fit_transform(amp_X)
    
    amp_model = HuberRegressor() # Robust regression
    amp_model.fit(amp_X_poly, amp_y)
    
    # Predict Amplitude for the whole period
    df_full['Trend_Annual'] = df_full.groupby('Year')['Trend'].transform('mean')
    
    # Needs to match column name used in training: 'Trend_Level'
    X_pred_input = df_full[['Trend_Annual']].rename(columns={'Trend_Annual': 'Trend_Level'})
    X_pred_amp = poly.transform(X_pred_input)
    
    df_full['Predicted_Amplitude'] = amp_model.predict(X_pred_amp)
    
    # Ensure Amplitude is positive
    df_full['Predicted_Amplitude'] = df_full['Predicted_Amplitude'].apply(lambda x: max(x, annual_stats['Amplitude'].min()))
    
    # --- Step 3: Normalize Residuals and Predict Shape ---
    # Normalize: Remove the breathing amplitude
    df_full['Normalized_Residual'] = df_full['Residual'] / df_full['Predicted_Amplitude']
    
    # Now fit SARIMA on the NORMALIZED residuals
    # Since amplitude is handled, SARIMA focuses on the Shape (Timing/Pattern)
    train_norm = df_full.loc[train_mask, 'Normalized_Residual']
    
    print("  Fitting SARIMA to Normalized Seasonal Pattern...")
    sarima_model = auto_arima(train_norm, seasonal=True, m=12,
                              start_p=1, start_q=1, max_p=2, max_q=2, D=1,
                              suppress_warnings=True, error_action='ignore')
    
    # Forecast Normalized Shape
    n_periods = len(test)
    shape_forecast = sarima_model.predict(n_periods=n_periods)
    
    # --- Step 4: Reconstruct and Scale ---
    # Get the Trend and Predicted Amplitude for test period
    test_trend = df_full.loc[~train_mask, 'Trend'].values
    test_amp = df_full.loc[~train_mask, 'Predicted_Amplitude'].values
    
    # Ensure lengths match
    if len(shape_forecast) > len(test_trend):
        shape_forecast = shape_forecast[:len(test_trend)]
    
    # The Core Formula: Forecast = Trend + ( Shape * Amplitude )
    # This directly answers "How to use features to scale": We used Trend to predict Amplitude
    final_forecast = test_trend + (shape_forecast.values * test_amp)
    
    # --- Visualization ---
    plt.figure(figsize=(12, 10))
    
    # Subplot 1: Amplitude Analysis
    plt.subplot(3, 1, 1)
    plt.scatter(analysis_df['Trend_Level'], analysis_df['Amplitude'], alpha=0.6, label='History Points')
    # sorting for line plot
    sort_idx = np.argsort(analysis_df['Trend_Level'])
    plt.plot(analysis_df['Trend_Level'].iloc[sort_idx], amp_model.predict(amp_X_poly)[sort_idx], color='red', label='Scaling Function (Trend -> Amp)')
    plt.title(f'{lake_name}: Correlation (Trend vs Volatility) = {corr:.2f}')
    plt.xlabel('Long-Term Water Level (Trend)')
    plt.ylabel('Annual Seasonal Amplitude (Std)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Subplot 2: Components
    plt.subplot(3, 1, 2)
    plt.plot(df_full.index, df_full['Trend'], label='Long Term Trend', color='blue')
    plt.plot(df_full.index, df_full['Predicted_Amplitude']*10, label='Predicted Amplitude (x10 scaled)', color='orange', linestyle='--')
    plt.title('Components Evolution: Trend and Modulated Amplitude')
    plt.legend()
    
    # Subplot 3: Final Forecast
    plt.subplot(3, 1, 3)
    plot_start = train.index[-120]
    plt.plot(train.index[train.index >= plot_start], train.loc[train.index >= plot_start], label='History', color='gray')
    if len(test) > 0:
        plt.plot(test.index, test, label='Actual', color='green', linewidth=2)
    plt.plot(test.index, final_forecast, label='Modulated Forecast', color='red', linestyle='--', linewidth=2)
    plt.title(f'{lake_name} Final Forecast: Shape Scaled by Trend Phase')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, f"{lake_name}_Modulated.png"))
    plt.close()
    print(f"  Saved {lake_name}_Modulated.png")

def main():
    print("--- MODULATED SEASONALITY FORECASTING ---")
    print("Strategy: Decompose -> Trend -> Predict Amplitude based on Trend -> Predict Normalized Shape")
    
    for lake_name, info in LAKE_AREAS.items():
        nbs = calculate_nbs(lake_name, info)
        if nbs is not None:
            analyze_modulated_seasonality(nbs, lake_name)

if __name__ == "__main__":
    main()
