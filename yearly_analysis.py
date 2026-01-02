import yfinance as yf
import pandas as pd

# Download with proper handling
svix_data = yf.download('SVIX', start='2022-03-28', end='2026-01-01', progress=False)
vxz_data = yf.download('VXZ', start='2022-03-28', end='2026-01-01', progress=False)

# Extract close prices
if isinstance(svix_data.columns, pd.MultiIndex):
    svix_close = svix_data[('Close', 'SVIX')]
else:
    svix_close = svix_data['Close']

if isinstance(vxz_data.columns, pd.MultiIndex):
    vxz_close = vxz_data[('Close', 'VXZ')]
else:
    vxz_close = vxz_data['Close']

df = pd.DataFrame({'SVIX': svix_close, 'VXZ': vxz_close}).dropna()

print("\n" + "="*70)
print("ANNUAL PERFORMANCE ANALYSIS - Why Gemini Results Differ")
print("="*70)

years = {
    '2022 (Partial - Mar-Dec)': (df.index[0], '2022-12-31'),
    '2023 (Full Year)': ('2023-01-01', '2023-12-31'),
    '2024 (Full Year)': ('2024-01-01', '2024-12-31'),
    '2025 (Partial - Jan-Dec)': ('2025-01-01', df.index[-1])
}

for label, (start, end) in years.items():
    mask = (df.index >= start) & (df.index <= end)
    period_data = df[mask]
    if len(period_data) > 1:
        svix_ret = (period_data['SVIX'].iloc[-1] / period_data['SVIX'].iloc[0] - 1) * 100
        vxz_ret = (period_data['VXZ'].iloc[-1] / period_data['VXZ'].iloc[0] - 1) * 100
        print(f"\n{label}:")
        print(f"  SVIX Return: {svix_ret:+7.2f}%")
        print(f"  VXZ Return:  {vxz_ret:+7.2f}%")
        print(f"  Trading Days: {len(period_data)}")

# Gemini period (2024-2025)
print("\n" + "-"*70)
print("GEMINI ANALYSIS PERIOD (2024-2025 Combined):")
print("-"*70)
gemini_mask = (df.index >= '2024-01-01') & (df.index <= '2025-12-31')
gemini_data = df[gemini_mask]
if len(gemini_data) > 1:
    svix_ret = (gemini_data['SVIX'].iloc[-1] / gemini_data['SVIX'].iloc[0] - 1) * 100
    vxz_ret = (gemini_data['VXZ'].iloc[-1] / gemini_data['VXZ'].iloc[0] - 1) * 100
    days = len(gemini_data)
    years_elapsed = days / 252
    svix_cagr = ((1 + svix_ret/100) ** (1/years_elapsed) - 1) * 100
    vxz_cagr = ((1 + vxz_ret/100) ** (1/years_elapsed) - 1) * 100
    
    print(f"  SVIX Return: {svix_ret:+7.2f}% (CAGR: {svix_cagr:+.2f}%)")
    print(f"  VXZ Return:  {vxz_ret:+7.2f}% (CAGR: {vxz_cagr:+.2f}%)")
    print(f"  Trading Days: {days} ({years_elapsed:.2f} years)")

# Full period
print("\n" + "-"*70)
print("OUR ANALYSIS PERIOD (Full Lifespan - Mar 2022 to Dec 2025):")
print("-"*70)
svix_ret = (df['SVIX'].iloc[-1] / df['SVIX'].iloc[0] - 1) * 100
vxz_ret = (df['VXZ'].iloc[-1] / df['VXZ'].iloc[0] - 1) * 100
days = len(df)
years_elapsed = days / 252
svix_cagr = ((1 + svix_ret/100) ** (1/years_elapsed) - 1) * 100
vxz_cagr = ((1 + vxz_ret/100) ** (1/years_elapsed) - 1) * 100

print(f"  SVIX Return: {svix_ret:+7.2f}% (CAGR: {svix_cagr:+.2f}%)")
print(f"  VXZ Return:  {vxz_ret:+7.2f}% (CAGR: {vxz_cagr:+.2f}%)")
print(f"  Trading Days: {days} ({years_elapsed:.2f} years)")

print("\n" + "="*70)
print("CONCLUSION: Check if 2022-2023 dragged down overall performance")
print("="*70 + "\n")
