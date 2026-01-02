"""Quick script to analyze performance by year"""
import pandas as pd
import yfinance as yf
from datetime import datetime

# Download data
svix = yf.download('SVIX', start='2022-03-28', end='2026-01-01', progress=False)
vxz = yf.download('VXZ', start='2022-03-28', end='2026-01-01', progress=False)

df = pd.DataFrame({'SVIX': svix['Close'], 'VXZ': vxz['Close']}).dropna()
df['Year'] = df.index.year

print("\n" + "="*60)
print("ANNUAL PERFORMANCE BREAKDOWN")
print("="*60)

for year in [2022, 2023, 2024, 2025]:
    year_data = df[df['Year'] == year]
    if len(year_data) > 1:
        svix_ret = (year_data['SVIX'].iloc[-1] / year_data['SVIX'].iloc[0] - 1) * 100
        vxz_ret = (year_data['VXZ'].iloc[-1] / year_data['VXZ'].iloc[0] - 1) * 100
        print(f"\n{year}:")
        print(f"  SVIX: {svix_ret:+.2f}%")
        print(f"  VXZ:  {vxz_ret:+.2f}%")
        print(f"  Days: {len(year_data)}")

print("\n" + "="*60)
print("2024-2025 COMBINED (Gemini Period):")
data_24_25 = df[df['Year'].isin([2024, 2025])]
if len(data_24_25) > 1:
    svix_ret = (data_24_25['SVIX'].iloc[-1] / data_24_25['SVIX'].iloc[0] - 1) * 100
    vxz_ret = (data_24_25['VXZ'].iloc[-1] / data_24_25['VXZ'].iloc[0] - 1) * 100
    print(f"  SVIX: {svix_ret:+.2f}%")
    print(f"  VXZ:  {vxz_ret:+.2f}%")
    print(f"  Days: {len(data_24_25)}")
print("="*60)
