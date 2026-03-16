import pandas as pd
import os

base_dir = r"H:\Projects\MCMICM\2024D\dataset"
evap_file = os.path.join(base_dir, "evaporation_eri.csv")

print(f"--- Testing {evap_file} ---")
try:
    # 模拟 sarima_analysis.py 中的读取方式
    df = pd.read_csv(evap_file, comment='#')
    
    print("Columns:", df.columns.tolist())
    print("Index name:", df.index.name)
    print("Head(2):\n", df.head(2))
    
    # Check if index is the year
    print("\nIndex values type:", type(df.index[0]))
    print("Index values sample:", df.index[:5])
    
    # 检查原始脚本逻辑
    if 'Year' not in df.columns:
        print("\n'Year' not in columns. Current processing would do:")
        print(f"Rename {df.columns[0]} to 'Year'")
        # This confirms my suspicion if columns[0] is 'Jan'
        
except Exception as e:
    print(e)
