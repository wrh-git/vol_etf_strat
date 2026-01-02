# System Architecture

## Overview
This document describes the high-level architecture of the volatility ETF backtesting system.

## System Components

### 1. Data Layer
**Purpose**: Fetch, validate, and cache market data

**Components**:
- `data_fetcher.py`: API integration for market data sources
- `data_cache.py`: Local caching mechanism to minimize API calls
- `data_validator.py`: Data quality checks and cleaning

**Data Flow**:
```
API Sources → Data Fetcher → Validator → Cache → Strategy Engine
```

### 2. Strategy Layer
**Purpose**: Define and implement trading strategies

**Components**:
- `base_strategy.py`: Abstract base class for all strategies
- `strategies/`: Directory containing specific strategy implementations
  - `mean_reversion.py`
  - `trend_following.py`
  - `volatility_breakout.py`
  - `pairs_trading.py`

**Interface**:
- Each strategy implements: `generate_signals()`, `calculate_positions()`
- Strategies are parameterizable for optimization

### 3. Backtesting Engine
**Purpose**: Execute strategies against historical data

**Components**:
- `backtest_engine.py`: Main backtesting orchestrator
- `portfolio.py`: Position and cash management
- `transaction_cost_model.py`: Slippage and commission calculations
- `position_sizer.py`: Position sizing algorithms

**Process**:
1. Initialize portfolio with starting capital
2. Iterate through historical data chronologically
3. Generate signals from strategy
4. Execute trades (respecting constraints)
5. Track P&L and positions

### 4. Analytics Layer
**Purpose**: Calculate performance metrics and generate insights

**Components**:
- `performance_metrics.py`: Calculate Sharpe, Sortino, max drawdown, etc.
- `risk_analysis.py`: Compute risk statistics
- `benchmark_comparison.py`: Compare against benchmarks

**Key Metrics**:
- Returns: Total return, CAGR, monthly/annual returns
- Risk: Volatility, max drawdown, downside deviation
- Risk-adjusted: Sharpe ratio, Sortino ratio, Calmar ratio
- Trading: Win rate, profit factor, average trade

### 5. Reporting Layer
**Purpose**: Visualize and export results

**Components**:
- `report_generator.py`: Create summary reports
- `visualization.py`: Generate charts and plots
- `export.py`: Export results to CSV/Excel

**Outputs**:
- Equity curve plots
- Drawdown charts
- Monthly returns heatmap
- Performance summary tables
- Trade-by-trade logs

## Directory Structure
```
vol_etf_strat/
├── data/
│   ├── cache/          # Cached market data
│   └── raw/            # Raw data files
├── src/
│   ├── data/           # Data layer
│   ├── strategies/     # Strategy implementations
│   ├── backtesting/    # Backtesting engine
│   ├── analytics/      # Performance analytics
│   └── reporting/      # Reporting and visualization
├── tests/              # Unit and integration tests
├── notebooks/          # Jupyter notebooks for exploration
├── results/            # Backtest results (not in git)
├── docs/               # Additional documentation
└── scripts/            # Utility scripts
```

## Design Principles

### 1. Separation of Concerns
- Each layer has a single, well-defined responsibility
- Minimal coupling between layers
- Clear interfaces between components

### 2. Extensibility
- Easy to add new strategies without modifying core engine
- Pluggable data sources
- Customizable performance metrics

### 3. Reproducibility
- All backtests are deterministic with same inputs
- Random seed management for any stochastic components
- Complete parameter logging

### 4. Performance
- Vectorized operations using pandas/numpy where possible
- Caching to avoid redundant API calls
- Lazy loading of large datasets

## Data Models

### OHLCV Data
```python
{
    'timestamp': datetime,
    'open': float,
    'high': float,
    'low': float,
    'close': float,
    'volume': int,
    'symbol': str
}
```

### Trade Record
```python
{
    'timestamp': datetime,
    'symbol': str,
    'action': 'BUY' | 'SELL',
    'quantity': int,
    'price': float,
    'commission': float,
    'slippage': float
}
```

### Position
```python
{
    'symbol': str,
    'quantity': int,
    'entry_price': float,
    'current_price': float,
    'unrealized_pnl': float
}
```

## Security Considerations

- API keys stored in environment variables only
- No sensitive data in logs
- Data cache directory excluded from git
- Results directory excluded from git (may contain proprietary signals)

## Future Architecture Enhancements

- Add parallel backtesting for parameter optimization
- Implement event-driven architecture for real-time capability
- Add database layer for large-scale data storage
- Create REST API for backtest execution
- Add web dashboard for interactive analysis

## Dependencies

See `requirements.txt` for complete list. Key dependencies:
- pandas: Data manipulation
- backtrader: Backtesting framework
- yfinance: Market data
- matplotlib/plotly: Visualization

## Testing Strategy

- Unit tests for each component
- Integration tests for full backtest runs
- Validation against known benchmark results
- Performance tests for large datasets

---

**Last Updated**: 2026-01-01
**Status**: Initial design phase
