"""
SVIX/VXZ ETF Analysis Script

This script analyzes the SVIX (Short VIX Futures) and VXZ (Mid-term VIX Futures)
volatility ETF spread strategy by calculating:
- Rolling 6-month beta
- Drift from target ratio
- Performance metrics (Sharpe, Sortino, Max Drawdown, CAGR)
- Cumulative returns and visualizations

Based on the strategy documented in vol_etf_idea.txt
"""

import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from scipy import stats

# Configuration
SVIX_INCEPTION = "2022-03-28"  # SVIX launch date
ROLLING_WINDOW = 126  # Trading days (≈6 months)
DRIFT_THRESHOLD = 0.10  # 10% drift triggers rebalance
RISK_FREE_RATE = 0.04  # 4% annual risk-free rate


def download_etf_data(ticker, start_date, end_date):
    """
    Download end-of-day price data from Yahoo Finance

    Parameters:
    -----------
    ticker : str
        ETF ticker symbol
    start_date : str
        Start date in YYYY-MM-DD format
    end_date : str
        End date in YYYY-MM-DD format

    Returns:
    --------
    pd.DataFrame
        DataFrame with OHLCV data and timestamp index
    """
    print(f"Downloading {ticker} data...")
    try:
        data = yf.download(ticker, start=start_date, end=end_date, progress=False)
        if data.empty:
            raise ValueError(f"No data returned for {ticker}")
        print(f"  -> Downloaded {len(data)} days of data")
        return data
    except Exception as e:
        print(f"  -> Error downloading {ticker}: {e}")
        raise


def get_svix_vxz_data():
    """
    Get SVIX and VXZ data from SVIX inception to present

    Returns:
    --------
    pd.DataFrame
        Combined DataFrame with SVIX and VXZ close prices
    """
    start_date = SVIX_INCEPTION
    end_date = datetime.today().strftime('%Y-%m-%d')

    print(f"\n{'='*60}")
    print(f"Data Download: {start_date} to {end_date}")
    print(f"{'='*60}")

    # Download both ETFs
    svix_data = download_etf_data('SVIX', start_date, end_date)
    vxz_data = download_etf_data('VXZ', start_date, end_date)

    # Extract close prices (handle both single and multi-level columns)
    if isinstance(svix_data.columns, pd.MultiIndex):
        svix_close = svix_data[('Close', 'SVIX')]
    else:
        svix_close = svix_data['Close']

    if isinstance(vxz_data.columns, pd.MultiIndex):
        vxz_close = vxz_data[('Close', 'VXZ')]
    else:
        vxz_close = vxz_data['Close']

    # Create combined DataFrame with close prices
    df = pd.DataFrame({
        'SVIX': svix_close,
        'VXZ': vxz_close
    })

    # Remove any rows with missing data
    df = df.dropna()

    print(f"\nCombined dataset: {len(df)} trading days")
    print(f"Date range: {df.index[0].date()} to {df.index[-1].date()}")
    print(f"{'='*60}\n")

    return df


def calculate_rolling_beta(df, window=ROLLING_WINDOW):
    """
    Calculate 6-month rolling beta of SVIX vs VXZ

    Beta = Cov(R_SVIX, R_VXZ) / Var(R_VXZ)

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with SVIX and VXZ close prices
    window : int
        Rolling window size in trading days (default 126 = 6 months)

    Returns:
    --------
    pd.Series
        Rolling beta values (negative, indicating inverse relationship)
    """
    print(f"Calculating {window}-day rolling beta...")

    # Calculate daily returns
    svix_returns = df['SVIX'].pct_change()
    vxz_returns = df['VXZ'].pct_change()

    # Calculate rolling covariance and variance
    rolling_cov = svix_returns.rolling(window).cov(vxz_returns)
    rolling_var = vxz_returns.rolling(window).var()

    # Beta = Covariance / Variance
    rolling_beta = rolling_cov / rolling_var

    # Calculate statistics
    valid_beta = rolling_beta.dropna()
    avg_beta = valid_beta.mean()
    std_beta = valid_beta.std()

    print(f"  -> Average rolling beta: {avg_beta:.3f}")
    print(f"  -> Std dev of beta: {std_beta:.3f}")
    print(f"  -> Beta range: [{valid_beta.min():.3f}, {valid_beta.max():.3f}]")

    return rolling_beta


def calculate_drift(df, rolling_beta):
    """
    Calculate drift from target VXZ:SVIX ratio

    The target ratio changes dynamically based on the rolling beta.
    Drift is measured as the percentage deviation from the current beta-based target.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with SVIX and VXZ close prices
    rolling_beta : pd.Series
        Rolling beta values

    Returns:
    --------
    tuple
        (drift_series, rebalance_signals)
        - drift_series: Percentage drift from target ratio
        - rebalance_signals: Boolean series indicating when to rebalance
    """
    print(f"Calculating drift from target ratio (threshold: {DRIFT_THRESHOLD*100}%)...")

    # Target ratio is the absolute value of rolling beta
    # If beta = -3.5, target ratio is 3.5:1 (VXZ:SVIX)
    target_ratio = rolling_beta.abs()

    # Simulate actual ratio evolution
    # Start at target ratio, then track how it drifts due to price movements
    actual_ratio = pd.Series(index=df.index, dtype=float)
    rebalance_signals = pd.Series(index=df.index, dtype=bool)

    # Initialize with first valid target ratio
    first_valid_idx = target_ratio.first_valid_index()
    if first_valid_idx is None:
        print("  -> Warning: No valid beta values found")
        return pd.Series(dtype=float), pd.Series(dtype=bool)

    # Start at the target ratio
    actual_ratio.loc[first_valid_idx] = target_ratio.loc[first_valid_idx]
    rebalance_signals.loc[first_valid_idx] = False

    # Track ratio evolution
    for i in range(1, len(df)):
        current_date = df.index[i]
        prev_date = df.index[i-1]

        if pd.isna(target_ratio.loc[current_date]):
            continue

        # Calculate returns
        svix_return = (df['SVIX'].iloc[i] - df['SVIX'].iloc[i-1]) / df['SVIX'].iloc[i-1]
        vxz_return = (df['VXZ'].iloc[i] - df['VXZ'].iloc[i-1]) / df['VXZ'].iloc[i-1]

        # Update actual ratio based on returns
        # If we had ratio R = VXZ_value / SVIX_value yesterday
        # Today: new_ratio = (VXZ_value * (1 + vxz_return)) / (SVIX_value * (1 + svix_return))
        #                  = R * (1 + vxz_return) / (1 + svix_return)
        prev_ratio = actual_ratio.loc[prev_date]
        if pd.notna(prev_ratio):
            actual_ratio.loc[current_date] = prev_ratio * (1 + vxz_return) / (1 + svix_return)
        else:
            actual_ratio.loc[current_date] = target_ratio.loc[current_date]

        # Calculate drift percentage
        current_target = target_ratio.loc[current_date]
        current_actual = actual_ratio.loc[current_date]
        drift_pct = abs((current_actual - current_target) / current_target)

        # Check if rebalance is needed
        if drift_pct > DRIFT_THRESHOLD:
            rebalance_signals.loc[current_date] = True
            # Reset to target after rebalance
            actual_ratio.loc[current_date] = current_target
        else:
            rebalance_signals.loc[current_date] = False

    # Calculate drift as percentage
    drift_series = ((actual_ratio - target_ratio) / target_ratio) * 100

    # Statistics
    rebalance_count = rebalance_signals.sum()
    avg_drift = drift_series.abs().mean()
    max_drift = drift_series.abs().max()

    print(f"  -> Rebalance signals triggered: {rebalance_count} times")
    print(f"  -> Average absolute drift: {avg_drift:.2f}%")
    print(f"  -> Maximum absolute drift: {max_drift:.2f}%")

    return drift_series, rebalance_signals


def calculate_returns_with_rebalancing(df, rolling_beta, rebalance_signals, initial_capital=100000):
    """
    Calculate returns with actual position tracking and rebalancing

    Simulates a real portfolio that:
    1. Starts with initial capital allocated at target ratio
    2. Tracks actual dollar positions daily
    3. Rebalances to target ratio when drift exceeds threshold
    4. Calculates true portfolio returns based on actual positions

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with SVIX and VXZ close prices
    rolling_beta : pd.Series
        Rolling beta values for dynamic target ratio
    rebalance_signals : pd.Series
        Boolean series indicating rebalance days
    initial_capital : float
        Starting portfolio value (default $100,000)

    Returns:
    --------
    pd.DataFrame
        DataFrame with actual positions, returns, and portfolio values
    """
    print(f"Calculating returns with actual position tracking (${initial_capital:,.0f} initial capital)...")

    # Initialize tracking arrays
    portfolio_value = pd.Series(index=df.index, dtype=float)
    svix_shares = pd.Series(index=df.index, dtype=float)
    vxz_shares = pd.Series(index=df.index, dtype=float)
    svix_value = pd.Series(index=df.index, dtype=float)
    vxz_value = pd.Series(index=df.index, dtype=float)
    actual_ratio = pd.Series(index=df.index, dtype=float)
    rebalance_count = 0

    # Find first valid beta
    first_valid_idx = rolling_beta.first_valid_index()
    if first_valid_idx is None:
        print("  -> Error: No valid beta values")
        return None

    first_valid_pos = df.index.get_loc(first_valid_idx)

    # Initial allocation at target ratio
    target_ratio_initial = abs(rolling_beta.iloc[first_valid_pos])
    svix_allocation = initial_capital / (1 + target_ratio_initial)
    vxz_allocation = initial_capital * target_ratio_initial / (1 + target_ratio_initial)

    svix_shares.iloc[first_valid_pos] = svix_allocation / df['SVIX'].iloc[first_valid_pos]
    vxz_shares.iloc[first_valid_pos] = vxz_allocation / df['VXZ'].iloc[first_valid_pos]
    svix_value.iloc[first_valid_pos] = svix_allocation
    vxz_value.iloc[first_valid_pos] = vxz_allocation
    portfolio_value.iloc[first_valid_pos] = initial_capital
    actual_ratio.iloc[first_valid_pos] = target_ratio_initial

    # Track positions day by day
    for i in range(first_valid_pos + 1, len(df)):
        current_date = df.index[i]
        prev_date = df.index[i-1]

        # Carry forward shares (no trading unless rebalancing)
        svix_shares.iloc[i] = svix_shares.iloc[i-1]
        vxz_shares.iloc[i] = vxz_shares.iloc[i-1]

        # Calculate current position values
        svix_value.iloc[i] = svix_shares.iloc[i] * df['SVIX'].iloc[i]
        vxz_value.iloc[i] = vxz_shares.iloc[i] * df['VXZ'].iloc[i]
        portfolio_value.iloc[i] = svix_value.iloc[i] + vxz_value.iloc[i]

        # Calculate actual ratio
        if svix_value.iloc[i] > 0:
            actual_ratio.iloc[i] = vxz_value.iloc[i] / svix_value.iloc[i]
        else:
            actual_ratio.iloc[i] = actual_ratio.iloc[i-1]

        # Check if we need to rebalance
        if pd.notna(rolling_beta.iloc[i]) and rebalance_signals.iloc[i]:
            rebalance_count += 1
            target_ratio_current = abs(rolling_beta.iloc[i])

            # Rebalance to target ratio
            total_value = portfolio_value.iloc[i]
            new_svix_allocation = total_value / (1 + target_ratio_current)
            new_vxz_allocation = total_value * target_ratio_current / (1 + target_ratio_current)

            svix_shares.iloc[i] = new_svix_allocation / df['SVIX'].iloc[i]
            vxz_shares.iloc[i] = new_vxz_allocation / df['VXZ'].iloc[i]
            svix_value.iloc[i] = new_svix_allocation
            vxz_value.iloc[i] = new_vxz_allocation
            actual_ratio.iloc[i] = target_ratio_current

    # Calculate returns
    portfolio_returns = portfolio_value.pct_change()
    svix_returns = df['SVIX'].pct_change()
    vxz_returns = df['VXZ'].pct_change()

    # Cumulative returns
    portfolio_cumulative = (portfolio_value / initial_capital) - 1
    svix_cumulative = (1 + svix_returns).cumprod() - 1
    vxz_cumulative = (1 + vxz_returns).cumprod() - 1

    # Create results DataFrame
    returns_df = pd.DataFrame({
        'portfolio_value': portfolio_value,
        'svix_value': svix_value,
        'vxz_value': vxz_value,
        'svix_shares': svix_shares,
        'vxz_shares': vxz_shares,
        'actual_ratio': actual_ratio,
        'target_ratio': rolling_beta.abs(),
        'portfolio_daily': portfolio_returns,
        'svix_daily': svix_returns,
        'vxz_daily': vxz_returns,
        'portfolio_cumulative': portfolio_cumulative,
        'svix_cumulative': svix_cumulative,
        'vxz_cumulative': vxz_cumulative
    })

    final_value = portfolio_value.iloc[-1]
    total_return = (final_value / initial_capital - 1) * 100

    print(f"  -> Initial capital: ${initial_capital:,.2f}")
    print(f"  -> Final portfolio value: ${final_value:,.2f}")
    print(f"  -> Total return: {total_return:.2f}%")
    print(f"  -> Actual rebalances executed: {rebalance_count}")
    print(f"  -> SVIX buy-and-hold return: {svix_cumulative.iloc[-1]*100:.2f}%")
    print(f"  -> VXZ buy-and-hold return: {vxz_cumulative.iloc[-1]*100:.2f}%")

    return returns_df


def calculate_performance_metrics(returns_series, name="Asset", risk_free_rate=RISK_FREE_RATE):
    """
    Calculate comprehensive risk/return metrics

    Parameters:
    -----------
    returns_series : pd.Series
        Daily returns series
    name : str
        Asset name for display
    risk_free_rate : float
        Annual risk-free rate (default 4%)

    Returns:
    --------
    dict
        Dictionary with CAGR, Sharpe, Sortino, Max Drawdown
    """
    # Remove NaN values
    returns = returns_series.dropna()

    if len(returns) == 0:
        return {'CAGR': 0, 'Sharpe': 0, 'Sortino': 0, 'Max_Drawdown': 0}

    # 1. CAGR (Compound Annual Growth Rate)
    total_return = (1 + returns).prod() - 1
    days = len(returns)
    years = days / 252  # 252 trading days per year
    cagr = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

    # 2. Sharpe Ratio
    daily_rf = (1 + risk_free_rate) ** (1/252) - 1
    excess_returns = returns - daily_rf
    sharpe = (excess_returns.mean() / excess_returns.std()) * np.sqrt(252) if excess_returns.std() > 0 else 0

    # 3. Sortino Ratio (only downside deviation)
    downside_returns = excess_returns[excess_returns < 0]
    downside_std = downside_returns.std()
    sortino = (excess_returns.mean() / downside_std) * np.sqrt(252) if downside_std > 0 else 0

    # 4. Maximum Drawdown
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()

    return {
        'CAGR': cagr,
        'Sharpe': sharpe,
        'Sortino': sortino,
        'Max_Drawdown': max_drawdown
    }


def print_metrics_table(metrics_svix, metrics_vxz, metrics_portfolio):
    """Print performance metrics in a formatted table"""
    print(f"\n{'='*60}")
    print("PERFORMANCE METRICS")
    print(f"{'='*60}")
    print(f"{'Metric':<20} {'SVIX':>12} {'VXZ':>12} {'Portfolio':>12}")
    print(f"{'-'*60}")
    print(f"{'CAGR':<20} {metrics_svix['CAGR']*100:>11.2f}% {metrics_vxz['CAGR']*100:>11.2f}% {metrics_portfolio['CAGR']*100:>11.2f}%")
    print(f"{'Sharpe Ratio':<20} {metrics_svix['Sharpe']:>12.3f} {metrics_vxz['Sharpe']:>12.3f} {metrics_portfolio['Sharpe']:>12.3f}")
    print(f"{'Sortino Ratio':<20} {metrics_svix['Sortino']:>12.3f} {metrics_vxz['Sortino']:>12.3f} {metrics_portfolio['Sortino']:>12.3f}")
    print(f"{'Max Drawdown':<20} {metrics_svix['Max_Drawdown']*100:>11.2f}% {metrics_vxz['Max_Drawdown']*100:>11.2f}% {metrics_portfolio['Max_Drawdown']*100:>11.2f}%")
    print(f"{'='*60}\n")


def create_dashboard(df, rolling_beta, drift_series, rebalance_signals, returns_df):
    """
    Create 2x2 dashboard with key visualizations

    Parameters:
    -----------
    df : pd.DataFrame
        Price data
    rolling_beta : pd.Series
        Rolling beta values
    drift_series : pd.Series
        Drift percentage values
    rebalance_signals : pd.Series
        Boolean rebalance signals
    returns_df : pd.DataFrame
        Returns data with actual position tracking
    """
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle('SVIX/VXZ Volatility Spread Analysis (With Rebalancing)', fontsize=16, fontweight='bold')

    # 1. Cumulative Returns
    ax1.plot(returns_df.index, returns_df['svix_cumulative'] * 100, label='SVIX Buy & Hold', linewidth=2, color='red', alpha=0.7)
    ax1.plot(returns_df.index, returns_df['vxz_cumulative'] * 100, label='VXZ Buy & Hold', linewidth=2, color='blue', alpha=0.7)
    ax1.plot(returns_df.index, returns_df['portfolio_cumulative'] * 100, label='Rebalanced Portfolio', linewidth=2.5, color='green')
    ax1.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    ax1.set_title('Cumulative Returns (Actual Position Tracking)', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Return (%)')
    ax1.legend(loc='best')
    ax1.grid(True, alpha=0.3)

    # 2. Rolling Beta
    ax2.plot(rolling_beta.index, rolling_beta, label='6-Month Rolling Beta', linewidth=2, color='purple')
    ax2.axhline(y=-3.2, color='orange', linestyle='--', label='Historical Avg (-3.2)', linewidth=1.5)
    ax2.fill_between(rolling_beta.index, -3.2*1.1, -3.2*0.9, alpha=0.2, color='orange', label='±10% Drift Zone')
    ax2.set_title('Rolling Beta (SVIX vs VXZ)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Beta')
    ax2.legend(loc='best')
    ax2.grid(True, alpha=0.3)

    # 3. Actual vs Target Ratio
    if 'actual_ratio' in returns_df.columns and 'target_ratio' in returns_df.columns:
        ax3.plot(returns_df.index, returns_df['actual_ratio'], label='Actual Ratio (VXZ:SVIX)', linewidth=2, color='darkblue')
        ax3.plot(returns_df.index, returns_df['target_ratio'], label='Target Ratio (Beta-based)', linewidth=2, color='orange', linestyle='--', alpha=0.7)

        # Highlight rebalance points
        rebal_dates = rebalance_signals[rebalance_signals].index
        if len(rebal_dates) > 0:
            ax3.scatter(rebal_dates, returns_df.loc[rebal_dates, 'actual_ratio'], color='red', s=50, zorder=5,
                       label=f'Rebalance Events ({len(rebal_dates)})')

        ax3.set_title('Actual vs Target Ratio Over Time', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Ratio (VXZ:SVIX)')
        ax3.legend(loc='best')
        ax3.grid(True, alpha=0.3)
    else:
        # Fallback to drift if actual ratio not available
        ax3.plot(drift_series.index, drift_series, label='Drift %', linewidth=2, color='darkblue')
        ax3.axhline(y=10, color='red', linestyle='--', label='Rebalance Threshold (+10%)', linewidth=1.5)
        ax3.axhline(y=-10, color='red', linestyle='--', label='Rebalance Threshold (-10%)', linewidth=1.5)
        ax3.axhline(y=0, color='black', linestyle='-', alpha=0.3, linewidth=0.8)

        rebal_dates = rebalance_signals[rebalance_signals].index
        if len(rebal_dates) > 0:
            ax3.scatter(rebal_dates, drift_series.loc[rebal_dates], color='red', s=50, zorder=5, label=f'Rebalance ({len(rebal_dates)}x)')

        ax3.set_title('Drift from Target Ratio', fontsize=12, fontweight='bold')
        ax3.set_ylabel('Drift (%)')
        ax3.legend(loc='best')
        ax3.grid(True, alpha=0.3)

    # 4. Drawdown Chart
    portfolio_cumulative = returns_df['portfolio_cumulative']
    running_max = (1 + portfolio_cumulative).expanding().max()
    drawdown = ((1 + portfolio_cumulative) - running_max) / running_max * 100

    ax4.fill_between(drawdown.index, drawdown, 0, color='red', alpha=0.3, label='Drawdown')
    ax4.plot(drawdown.index, drawdown, color='darkred', linewidth=2)
    ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3, linewidth=0.8)
    ax4.set_title('Portfolio Drawdown', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Drawdown (%)')
    ax4.legend(loc='best')
    ax4.grid(True, alpha=0.3)

    # Format x-axes
    for ax in [ax1, ax2, ax3, ax4]:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

    plt.tight_layout()
    return fig


def main():
    """Main execution flow"""
    print("\n" + "="*60)
    print("SVIX/VXZ VOLATILITY ETF SPREAD ANALYSIS")
    print("="*60)

    # 1. Download data
    df = get_svix_vxz_data()

    # 2. Calculate rolling beta
    rolling_beta = calculate_rolling_beta(df)

    # 3. Calculate drift
    drift_series, rebalance_signals = calculate_drift(df, rolling_beta)

    # 4. Calculate returns with actual position tracking
    returns_df = calculate_returns_with_rebalancing(df, rolling_beta, rebalance_signals)

    # 5. Calculate performance metrics
    metrics_svix = calculate_performance_metrics(returns_df['svix_daily'], 'SVIX')
    metrics_vxz = calculate_performance_metrics(returns_df['vxz_daily'], 'VXZ')
    metrics_portfolio = calculate_performance_metrics(returns_df['portfolio_daily'], 'Portfolio')

    # 6. Print metrics
    print_metrics_table(metrics_svix, metrics_vxz, metrics_portfolio)

    # 7. Create visualizations
    print("Generating visualizations...")
    fig = create_dashboard(df, rolling_beta, drift_series, rebalance_signals, returns_df)

    # 8. Save and display
    output_file = 'svix_vxz_analysis.png'
    fig.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"  -> Dashboard saved to: {output_file}")

    plt.show()

    print("\nAnalysis complete!")


if __name__ == "__main__":
    main()
