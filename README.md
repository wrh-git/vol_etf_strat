# Volatility ETF Strategy Backtesting

A Python-based backtesting framework for evaluating volatility ETF trading strategies using historical market data.

## Overview

This project provides a comprehensive backtesting system for testing various trading strategies on volatility ETFs (such as VXX, UVXY, SVXY). It includes data collection, strategy implementation, backtesting engine, performance analytics, and reporting capabilities.

## Features

- **Multiple Data Sources**: Integration with Yahoo Finance, Alpha Vantage, and other market data APIs
- **Strategy Framework**: Extensible base classes for implementing custom strategies
- **Backtesting Engine**: Realistic simulation with transaction costs and slippage
- **Performance Analytics**: Comprehensive metrics including Sharpe ratio, max drawdown, CAGR
- **Visualization**: Equity curves, drawdown charts, and performance reports
- **Security**: Secure credential management with environment variables

## Target ETFs

- VIX-related ETFs: VXX, VIXY, SVXY, UVXY
- Broader volatility strategy ETFs
- S&P 500 ETFs for baseline comparison

## Prerequisites

- Python 3.8 or higher
- Git
- API keys for market data sources (optional but recommended)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd vol_etf_strat
```

### 2. Set Up Virtual Environment

```bash
# The virtual environment is already included
# Activate it:

# On Windows (Git Bash/MINGW64):
. venv/Scripts/activate

# On Windows (PowerShell):
venv\Scripts\Activate.ps1

# On Linux/Mac:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: Installing `ta-lib` may require additional steps. If you encounter issues, you can use `pandas-ta` as an alternative (already included in requirements).

### 4. Configure Environment Variables

```bash
# Copy the template
cp .env.template .env

# Edit .env and add your API keys
# Never commit .env to version control!
```

Required environment variables:
- `ALPHAVANTAGE_API_KEY`: Your Alpha Vantage API key (optional)
- `YAHOO_FINANCE_API_KEY`: Your Yahoo Finance API key (if required)

## Project Structure

```
vol_etf_strat/
├── src/                    # Source code
│   ├── data/              # Data fetching and caching
│   ├── strategies/        # Strategy implementations
│   ├── backtesting/       # Backtesting engine
│   ├── analytics/         # Performance analytics
│   └── reporting/         # Reporting and visualization
├── tests/                 # Unit and integration tests
├── notebooks/             # Jupyter notebooks for exploration
├── results/               # Backtest results (not in git)
├── data/                  # Cached data (not in git)
├── docs/                  # Additional documentation
├── project_spec.md        # Detailed project specification
├── architecture.md        # System architecture documentation
├── project_status.md      # Current project status and milestones
└── README.md             # This file
```

## Usage

### Quick Start

```python
# Example: Run a simple backtest (to be implemented)
from src.data.data_fetcher import fetch_data
from src.strategies.mean_reversion import MeanReversionStrategy
from src.backtesting.backtest_engine import BacktestEngine

# Fetch data
data = fetch_data('VXX', start_date='2020-01-01', end_date='2023-12-31')

# Create strategy
strategy = MeanReversionStrategy(lookback=20, threshold=1.5)

# Run backtest
engine = BacktestEngine(initial_capital=100000)
results = engine.run(data, strategy)

# Analyze results
print(results.summary())
results.plot_equity_curve()
```

## Development

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/ tests/
flake8 src/ tests/
```

### Jupyter Notebooks

```bash
jupyter notebook
```

## Documentation

- **[Project Specification](project_spec.md)**: Detailed requirements and goals
- **[Architecture](architecture.md)**: System design and component overview
- **[Project Status](project_status.md)**: Current progress and milestones
- **[Changelog](changelog.md)**: Version history and changes
- **[CLAUDE.md](CLAUDE.md)**: Guidance for AI-assisted development

## Security

⚠️ **Important Security Notes**:

- Never commit API keys or credentials to version control
- Always use `.env` files for sensitive configuration
- The `.gitignore` is configured to exclude sensitive files
- Review all commits to ensure no secrets are included

## Roadmap

See [project_status.md](project_status.md) for detailed milestones and progress.

**Current Phase**: Setup
**Next Phase**: Data Collection

### Upcoming Milestones

1. ✅ Project Setup
2. ⏳ Data Collection Module
3. ⏳ Core Backtesting Engine
4. ⏳ Strategy Implementation
5. ⏳ Analytics & Reporting
6. ⏳ Testing & Validation

## Contributing

This is currently a personal project. If you'd like to contribute:

1. Follow the existing code structure
2. Write tests for new features
3. Update documentation as needed
4. Ensure no sensitive data is committed

## Disclaimer

This software is for educational and research purposes only. Past performance does not guarantee future results. Trading involves risk. Do not use this system for live trading without thorough testing and understanding of the risks involved.

## License

[To be determined]

## Contact

[Your contact information]

---

**Last Updated**: 2026-01-01
**Status**: Initial Setup Phase
