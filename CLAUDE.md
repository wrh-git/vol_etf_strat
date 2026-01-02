# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Context

**Project**: Volatility ETF Strategy Backtesting Framework
**Purpose**: Backtest trading strategies on volatility ETFs using historical market data
**Phase**: Setup (Milestone 1)
**Language**: Python 3.8+

This project implements a backtesting system for evaluating volatility ETF trading strategies with realistic transaction costs, comprehensive performance metrics, and detailed reporting.

## Project Methodology: Plan-Setup-Build (PSB)

This project follows the PSB methodology:

1. **Plan**: Define requirements and architecture (see `project_spec.md`)
2. **Setup**: Establish infrastructure and development environment (current phase)
3. **Build**: Implement features incrementally following the architecture

### Key PSB Documents

- `project_spec.md`: Complete project requirements and technical specifications
- `architecture.md`: System design and component architecture
- `project_status.md`: Current milestones, progress, and task tracking
- `changelog.md`: Version history and changes

**Always consult these documents** before making architectural decisions or implementing new features.

## Development Environment

### Python Environment Setup

Virtual environment is located in `venv/` directory.

**Activate virtual environment:**
```bash
# Windows (Git Bash/MINGW64)
. venv/Scripts/activate

# On first setup, install dependencies:
./venv/Scripts/python.exe -m pip install -r requirements.txt
```

**Run Python scripts:**
```bash
./venv/Scripts/python.exe script_name.py
```

**Run tests:**
```bash
pytest tests/
```

**Format code:**
```bash
black src/ tests/
flake8 src/ tests/
```

## Project Architecture

### Directory Structure

```
src/
├── data/           # Data fetching, validation, and caching
├── strategies/     # Trading strategy implementations
├── backtesting/    # Backtesting engine and portfolio management
├── analytics/      # Performance metrics and risk analysis
└── reporting/      # Visualization and report generation
```

### Component Overview

1. **Data Layer** (`src/data/`):
   - Fetch data from Yahoo Finance, Alpha Vantage APIs
   - Cache locally to minimize API calls
   - Validate and clean data

2. **Strategy Layer** (`src/strategies/`):
   - Base class: `base_strategy.py` defines interface
   - Each strategy implements: `generate_signals()`, `calculate_positions()`
   - Strategies are parameterizable for optimization

3. **Backtesting Engine** (`src/backtesting/`):
   - Execute strategies against historical data
   - Track positions, cash, and P&L
   - Model transaction costs (commission, slippage)

4. **Analytics Layer** (`src/analytics/`):
   - Calculate Sharpe ratio, Sortino ratio, max drawdown, CAGR
   - Risk analysis and drawdown statistics
   - Benchmark comparisons

5. **Reporting Layer** (`src/reporting/`):
   - Generate equity curves, drawdown charts
   - Export results to CSV/Excel
   - Strategy comparison reports

### Data Flow

```
API Sources → Data Fetcher → Validator → Cache
                                            ↓
Strategy ← Backtest Engine ← Historical Data
    ↓
Signals → Portfolio Manager → Trades
                                ↓
            Performance Analytics → Reports & Visualizations
```

## Coding Conventions

### Strategy Implementation

All strategies must inherit from `BaseStrategy` and implement:

```python
class CustomStrategy(BaseStrategy):
    def generate_signals(self, data):
        """Generate buy/sell signals from market data"""
        pass

    def calculate_positions(self, signals, portfolio):
        """Calculate position sizes based on signals"""
        pass
```

### Data Handling

- Use pandas DataFrames for OHLCV data
- Column names: `['timestamp', 'open', 'high', 'low', 'close', 'volume', 'symbol']`
- Always use timezone-aware timestamps (UTC)
- Cache data in `data/cache/` directory

### Backtesting Principles

**Critical constraints to avoid look-ahead bias:**
- Never access future data when generating signals
- Trades execute at next bar's open (not current bar's close)
- Account for realistic transaction costs
- Model slippage based on volume

### Performance Metrics

Standard metrics to calculate:
- **Returns**: Total return, CAGR, monthly/annual returns
- **Risk**: Volatility, max drawdown, downside deviation
- **Risk-adjusted**: Sharpe ratio, Sortino ratio, Calmar ratio
- **Trading**: Win rate, profit factor, average trade P&L

## Security Constraints

### Environment Variables

**CRITICAL**: Never commit sensitive data to git.

- All API keys must be in `.env` file (git-ignored)
- Use `python-dotenv` to load environment variables
- Template provided in `.env.template`

```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv('ALPHAVANTAGE_API_KEY')
```

### Git Exclusions

The `.gitignore` excludes:
- `.env` files and credentials
- `data/` directory (may contain proprietary data)
- `results/` directory (may contain proprietary signals)
- Any files matching: `*api_key*`, `*secret*`, `*password*`, `*token*`

**Always verify no secrets before committing!**

## Development Workflow

### Before Starting New Features

1. Check `project_status.md` for current milestone and tasks
2. Review `architecture.md` for design patterns
3. Ensure virtual environment is activated
4. Pull latest changes (if working with others)

### Implementing New Features

1. Create feature branch: `git checkout -b feature/feature-name`
2. Write code following architecture patterns
3. Write unit tests in `tests/`
4. Update relevant documentation
5. Update `changelog.md`
6. Test thoroughly before committing

### Adding New Strategies

1. Create new file in `src/strategies/`
2. Inherit from `BaseStrategy`
3. Implement required methods
4. Add unit tests
5. Document parameters and logic
6. Update strategy registry (if applicable)

### Testing Requirements

- Write unit tests for all new modules
- Test edge cases (missing data, market crashes, low volume)
- Validate backtest results match expected behavior
- Performance test with large datasets

## Common Commands

### Data Operations

```bash
# Fetch historical data for an ETF
python scripts/fetch_data.py --symbol VXX --start 2020-01-01 --end 2023-12-31

# Validate cached data
python scripts/validate_data.py

# Clear cache
rm -rf data/cache/*
```

### Running Backtests

```bash
# Run single strategy backtest
python scripts/run_backtest.py --strategy mean_reversion --symbol VXX

# Compare multiple strategies
python scripts/compare_strategies.py --symbols VXX,UVXY --strategies mean_reversion,trend_following

# Optimize strategy parameters
python scripts/optimize.py --strategy mean_reversion --param lookback --range 10:50:5
```

### Analysis and Reporting

```bash
# Generate performance report
python scripts/generate_report.py --backtest-id <id>

# Export results to CSV
python scripts/export_results.py --output results/summary.csv
```

## Important Constraints

### Data Quality

- Always validate data before backtesting
- Handle missing data appropriately (forward fill for prices)
- Check for stock splits and adjust prices accordingly
- Be aware of survivorship bias in ETF data

### Backtesting Accuracy

- **No look-ahead bias**: Only use data available at signal generation time
- **Realistic costs**: Always include commission and slippage
- **Execution timing**: Signals at close, execute at next open
- **Liquidity**: Consider volume constraints for large positions

### Performance Considerations

- Use vectorized pandas operations (avoid loops when possible)
- Cache expensive computations
- Lazy-load data (don't load all symbols into memory)
- Profile code for bottlenecks before optimizing

## Project Goals & Success Metrics

**Primary Goal**: Successfully backtest volatility ETF strategies with realistic performance metrics

**Success Metrics**:
- Backtest at least 3 distinct strategies
- Calculate comprehensive risk-adjusted metrics
- Generate clear performance visualizations
- Complete analysis on 5+ years of data

**Out of Scope** (for now):
- Live trading execution
- Real-time data streaming
- Machine learning integration
- Options strategies

See `project_spec.md` for complete requirements.

## Current Milestone: Setup

**Current Tasks**:
- [x] Create PSB documentation
- [x] Initialize git repository
- [x] Configure security (.gitignore, .env.template)
- [x] Define dependencies (requirements.txt)
- [ ] Install dependencies
- [ ] Create src/ directory structure
- [ ] Implement initial data fetcher

**Next Milestone**: Data Collection (implement data fetching and caching)

See `project_status.md` for detailed progress tracking.

## Resources

- **Backtesting Framework**: backtrader documentation
- **Data Source**: yfinance, Alpha Vantage API docs
- **Technical Analysis**: pandas-ta, ta-lib documentation
- **Volatility ETFs**: Research VXX, UVXY, SVXY mechanics

## Notes for Claude Code

- Always check `project_status.md` before starting work
- Follow architecture patterns defined in `architecture.md`
- Maintain security: never commit secrets, always use .env
- Write tests for new code
- Update documentation when changing architecture
- Keep `changelog.md` current
- Focus on current milestone (don't skip ahead)
- Backtest accuracy is critical - avoid look-ahead bias

## Questions or Issues?

Refer to:
1. `project_spec.md` for requirements clarification
2. `architecture.md` for design decisions
3. `project_status.md` for current priorities
4. `README.md` for usage examples
